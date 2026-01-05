import os
import datetime
import shutil
import re
import asyncio
import pandas as pd
import logging
from typing import Any, List, Dict, Tuple
from app.services.latex_service import generate_and_compile_pdf
from app.services.visualization_service import VisualizationService
from app.services.title_service import generate_enhanced_title, get_previous_titles_from_session
from app.services.prisma_graph_service import generate_prisma_mermaid
from app.services.latex_blocks import get_quality_methodology_block, get_quality_table_block
from app.schemas import DocumentArtifact
from nim_client import get_async_client, MODELS

logger = logging.getLogger("scimind.services.writer")

class WriterService:
    """
    Service Layer for complex report generation.
    Handles data normalization, statistical analysis, AI drafting, and LaTeX compilation.
    """
    
    def __init__(self):
        self.viz_service = VisualizationService()
        self.output_dir = "outputs"
        os.makedirs(self.output_dir, exist_ok=True)

    def _normalize_paper(self, p: Any) -> Dict[str, Any]:
        if isinstance(p, dict): return p
        if hasattr(p, "model_dump"): return p.model_dump()
        if hasattr(p, "dict"): return p.dict()
        return {}

    def _sanitize_latex(self, text: str) -> str:
        if not text: return ""
        
        # Handle common unicode characters first
        replacements = {
            '‘': '`', '’': "'", '“': '``', '”': "''",
            '–': '--', '—': '---', '…': '...',
            ' ': ' ',  # non-breaking space
        }
        for old, new in replacements.items():
            text = text.replace(old, new)

        # Handle special LaTeX characters using regex for single-pass replacement
        # This prevents double-escaping (e.g. \ -> \textbackslash{} -> \textbackslash\{\})
        special_chars = {
            '&': r'\&',
            '$': r'\$',
            '%': r'\%',
            '_': r'\_',
            '#': r'\#',
            '{': r'\{',
            '}': r'\}',
            '~': r'\textasciitilde{}',
            '^': r'\textasciicircum{}',
            '\\': r'\textbackslash{}',
        }
        
        pattern = re.compile('|'.join(re.escape(key) for key in special_chars.keys()))
        return pattern.sub(lambda m: special_chars[m.group()], text)

    def _sanitize_url_for_bibtex(self, url: str) -> str:
        r"""
        Sanitizes a URL for inclusion in a BibTeX field.
        Escapes % to \% to prevent it from being treated as a comment.
        """
        if not url: return ""
        # Only escape % for BibTeX. \url{} handles most other chars.
        # We do NOT use _sanitize_latex here because it would break the URL structure.
        return url.replace('%', '\\%')

    def _sanitize_bib_key(self, name: str) -> str:
        clean = re.sub(r'[^a-zA-Z0-9]', '', str(name).split(',')[0].split(' ')[0])
        return clean if clean else "Paper"

    async def generate_error_report(self, session_id, query, error_msg):
        title = f"Report Generation Error: {query}"
        md_content = f"# {title}\n\n"
        md_content += f"**Error**\n\n{error_msg}\n\n"
        md_content += "## Troubleshooting\n\n1. Check if papers were found in the search step.\n2. Check if papers were approved in the screening step.\n3. Check if full text content was successfully extracted.\n"
        
        # Save draft
        # Handle graph_ prefix or existing session_ prefix to avoid double prefixing
        if session_id.startswith("graph_") or session_id.startswith("session_"):
            dir_name = session_id
        else:
            dir_name = f"session_{session_id}"
            
        md_file = f"draft_report.md"
        md_path = os.path.join(self.output_dir, dir_name, md_file)
        os.makedirs(os.path.dirname(md_path), exist_ok=True)
        
        with open(md_path, "w", encoding="utf-8") as f: f.write(md_content)
        
        docs = [
            DocumentArtifact(id=f"draft_md_{session_id}", type="markdown", title=f"Error Report - {title}", path=md_path, created_at=datetime.datetime.now().isoformat()),
        ]
        
        return {
            "draft_sections": {"Error": error_msg},
            "result_synthesis": md_content,
            "pdf_status": "failed",
            "current_step": "complete",
            "documents": docs,
            "draft_path": md_path
        }

    async def generate_report(self, state: Any) -> Dict[str, Any]:
        """Main entry point for report generation."""
        # 1. Extract and Normalize State
        papers = getattr(state, "papers", []) if not isinstance(state, dict) else state.get("papers", [])
        query = getattr(state, "query", "") if not isinstance(state, dict) else state.get("query", "")
        protocol = getattr(state, "protocol", {}) if not isinstance(state, dict) else state.get("protocol", {})
        prisma = getattr(state, "prisma", {}) if not isinstance(state, dict) else state.get("prisma", {})
        session_id = (getattr(state, "graph_session_id", None) or getattr(state, "session_id", "latest")) if not isinstance(state, dict) else (state.get("graph_session_id") or state.get("session_id", "latest"))
        
        all_papers_dict = [self._normalize_paper(p) for p in papers]
        approved_papers = [p for p in all_papers_dict if p.get("status") == "approved"]
        
        if not approved_papers:
            return await self.generate_error_report(session_id, query, "No approved papers found with valid content. Please check the search and screening steps.")

        # 2. Year Range and Stats
        protocol_dict = protocol if isinstance(protocol, dict) else protocol.model_dump() if hasattr(protocol, "model_dump") else {}
        year_range = protocol_dict.get("date_range", (2020, 2025))
        
        # Filter and Stats
        original_count = len(approved_papers)
        approved_papers = [p for p in approved_papers if self._is_valid_year(p, year_range)]
        excluded_by_year = original_count - len(approved_papers)
        
        stats = self._calculate_stats(approved_papers, year_range)
        
        # 3. Visualizations - Generate ALL including PRISMA PNG
        viz_files = self.viz_service.generate_all_visualizations(session_id, approved_papers, prisma or {})
        
        # 4. PRISMA Data (Mermaid for Markdown editor)
        prisma_counts = self._get_prisma_counts(prisma, len(approved_papers), excluded_by_year)
        mermaid_prisma = generate_prisma_mermaid(prisma_counts)

        # 5. Async Content Generation (Sections & Contributions)
        sections_draft = await self._generate_sections(query, approved_papers, protocol_dict, stats)
        contributions = await self._get_contributions(approved_papers)
        
        # 6. LaTeX Assembly
        bib_content, cite_map = self._generate_bibtex(approved_papers)
        latex_body = self._assemble_latex(sections_draft, stats, viz_files, approved_papers, contributions, prisma_counts)
        
        # 7. Final Artifacts
        return await self._save_draft_and_store(session_id, query, sections_draft, mermaid_prisma, approved_papers, protocol_dict, stats, latex_body, bib_content)

    async def _save_draft_and_store(self, session_id, query, draft, mermaid, papers, protocol, stats, latex_body, bib_content):
        # Enhance Title
        res_topic = protocol.get("research_topic", query)
        
        # Extract research questions
        rqs = protocol.get("research_questions", [])
        research_questions = []
        for rq in rqs:
            if isinstance(rq, dict):
                research_questions.append(rq.get("question", ""))
            elif hasattr(rq, "question"):
                research_questions.append(rq.question)
            elif isinstance(rq, str):
                research_questions.append(rq)
        
        if not research_questions:
            research_questions = [query]

        title_res = await generate_enhanced_title(
            research_topic=res_topic, 
            research_questions=research_questions, 
            session_id=session_id
        )
        title = title_res.get("title", query)
        
        # Fixed paths per session
        # Handle graph_ prefix or existing session_ prefix to avoid double prefixing
        if session_id.startswith("graph_") or session_id.startswith("session_"):
            dir_name = session_id
        else:
            dir_name = f"session_{session_id}"
            
        session_dir = os.path.join(self.output_dir, dir_name)
        md_path = os.path.join(session_dir, "draft_report.md")  # Always same name
        os.makedirs(session_dir, exist_ok=True)
        
        # Construct Markdown content (Draft)
        # We now include visuals via standard markdown syntax if possible
        # For this version, we will just dump sections.
        md_content = f"# {title}\n\n"
        md_content += f"**Abstract**\n\n{draft.get('Abstract')}\n\n"
        md_content += f"## Introduction\n\n{draft.get('Introduction')}\n\n"
        
        # Explicitly List Research Questions in Markdown
        md_content += f"## Research Questions\n\nThe following research questions guided this systematic review:\n\n"
        for i, rq in enumerate(research_questions):
            md_content += f"{i+1}. {rq}\n"
        md_content += "\n"

        md_content += f"## Methodology\n\n{draft.get('Methodology')}\n\n"
        
        # PRISMA (Mermaid) - Note: LaTeX compiler won't render mermaid, but we can try to use the TikZ one if we want consistency
        # For now, let's just put a placeholder or the mermaid code
        md_content += f"## PRISMA Flow Diagram\n\n![PRISMA Flow](prisma_flow.png)\n\n"
        
        # Stats
        md_content += f"## Results\n\n### Statistical Analysis\n\n"
        # Access viz results from stats if stored? 
        # Ideally we know the filename. 
        # We need to re-find the viz filename. For now hardcoded common ones or passed in args?
        # In _generate_visualizations we copied "yearly_trend.png" to build dir. We should also look in session dir.
        # Let's assume standard names.
        md_content += f"![Yearly Trend](yearly_trend.png)\n\n"
        md_content += f"{draft.get('Statistical Analysis')}\n\n"
        
        md_content += f"### Thematic Synthesis\n\n{draft.get('Results: Thematic Synthesis')}\n\n"
        
        # New Section in Markdown
        md_content += f"### Analysis of Research Questions\n\n{draft.get('Analysis of Research Questions')}\n\n"

        md_content += f"## Discussion\n\n{draft.get('Discussion')}\n\n"
        md_content += f"## Conclusion\n\n{draft.get('Conclusion')}\n\n"
        
        with open(md_path, "w", encoding="utf-8") as f: f.write(md_content)
        
        # Initial Compilation for "First Pass" PDF
        comp_res = await generate_and_compile_pdf(
            session_id=session_id, 
            title=title, 
            author="SciMind", 
            latex_content=latex_body, # Original generated body
            bib_content=bib_content
        )
        
        pdf_path = comp_res.get("pdf")
        
        docs = [
            DocumentArtifact(id=f"draft_md_{session_id}", type="markdown", title=f"Draft Report - {title}", path=md_path, created_at=datetime.datetime.now().isoformat()),
        ]
        if pdf_path and os.path.exists(pdf_path):
            docs.append(DocumentArtifact(id=f"pdf_{session_id}", type="pdf", title=f"Final Report - {title}", path=pdf_path, created_at=datetime.datetime.now().isoformat()))
            
        return {
            "draft_sections": draft,
            "result_synthesis": md_content,
            "pdf_status": "generated" if pdf_path else "failed",
            "current_step": "complete",
            "documents": docs,
            "draft_path": md_path
        }

    async def compile_from_markdown(self, session_id: str, markdown_content: str, title: str = "SLR Report"):
        """Compiles a PDF from a raw Markdown string (e.g. from the editor)."""
        from app.services.latex_service import sanitize_markdown_to_latex
        
        # Convert MD to LaTeX Body
        latex_body = sanitize_markdown_to_latex(markdown_content)
        
        # We need to reconstruct BibTeX? 
        # For now, we reuse the LAST known bib content if possible, or regenerate from Session Repo.
        # This is strictly "Compile what I see".
        # If the user added citations manually like \cite{foo}, we can't easily guess.
        # Strategy: Fetch papers from SessionRepo to rebuild BibTeX every time.
        from app.repositories.session_repository import session_repo
        session = session_repo.get_by_id(session_id)
        bib_content = ""
        if session:
            # Rebuild BibTeX from session papers
            papers_dicts = session.get("papers", [])
            bib_content, _ = self._generate_bibtex(papers_dicts)
            
        return await generate_and_compile_pdf(
            session_id=session_id,
            title=title,
            author="SciMind (Edited)",
            latex_content=latex_body,
            bib_content=bib_content
        )

    def _is_valid_year(self, p, year_range):
        try:
            y = int(p.get("year", 0))
            return year_range[0] <= y <= year_range[1]
        except: return False

    def _calculate_stats(self, papers, year_range):
        stats = {"years": {}, "sources": {}, "quality_scores": [], "total": len(papers)}
        for p in papers:
            y = str(p.get("year", "Unknown"))
            stats["years"][y] = stats["years"].get(y, 0) + 1
            src = str(p.get("source", "Unknown")).split('.')[-1].capitalize()
            stats["sources"][src] = stats["sources"].get(src, 0) + 1
            q = p.get("quality", {})
            score = q.get("normalized_score") if isinstance(q, dict) else getattr(q, "normalized_score", 0)
            stats["quality_scores"].append(score or 0)
        
        stats["avg_quality"] = sum(stats["quality_scores"]) / len(stats["quality_scores"]) if stats["quality_scores"] else 0
        return stats

    def _generate_visualizations(self, session_id, papers, year_range):
        viz_results = {}
        try:
            viz_dir = self.viz_service._ensure_dir(session_id)
            path = self.viz_service.plot_yearly_trend(viz_dir, pd.DataFrame(papers), year_range=year_range)
            if path:
                target = os.path.join(os.getcwd(), "Latex_IEEE_template", os.path.basename(path))
                shutil.copy(path, target)
                viz_results["yearly_trend"] = os.path.basename(path)
        except Exception as e:
            logger.error(f"Visualization error: {e}")
        return viz_results

    def _get_prisma_counts(self, prisma, included_count, excluded_by_year):
        p_dict = prisma if isinstance(prisma, dict) else prisma.model_dump() if hasattr(prisma, "model_dump") else {}
        counts = {}
        for s in ["identification", "duplicates_removed", "screening", "excluded_screening", "eligibility", "excluded_eligibility", "included"]:
            stage = p_dict.get(s, {})
            counts[s] = stage.get("count", 0) if isinstance(stage, dict) else 0
        
        counts["included"] = included_count
        counts["excluded_eligibility"] += excluded_by_year
        return counts

    async def _generate_sections(self, query, papers, protocol, stats):
        client = get_async_client("writing")
        sections = ["Abstract", "Introduction", "Methodology", "Statistical Analysis", "Results: Thematic Synthesis", "Analysis of Research Questions", "Discussion", "Conclusion"]
        
        # Extract keywords for better context
        keywords = protocol.get("keywords", []) or protocol.get("search_terms", [])
        if not keywords:
             keywords = [query]
        keywords_str = ", ".join(keywords) if isinstance(keywords, list) else str(keywords)

        # Prepare context
        papers_context = ""
        for i, p in enumerate(papers):
            # Use standard citation format [1], [2] etc.
            papers_context += f"REF_ID: [{i+1}] (ID: {p.get('id')})\nTitle: {p.get('title')}\nAbstract: {p.get('abstract')}\n\n"

        # Extract Research Questions for context
        rqs = protocol.get("research_questions", []) or protocol.get("initial_questions", [])
        if not rqs: rqs = ["General analysis of the topic."]
        rqs_str = "\n".join([f"- {q.get('question', q) if isinstance(q, dict) else q}" for q in rqs])

        async def _write(name):
            special_instr = ""
            if name == "Analysis of Research Questions":
                special_instr = "CRITICAL: Structure this section Question by Question. For each Research Question, explicitly list the papers (e.g., [1], [5]) that address it and explain WHY/HOW they answer it. Be specific about the evidence."

            prompt = f"""Role: Senior Research Writer. 
Task: Write the '{name}' section for a Systematic Literature Review (SLR) on '{query}'.

Target Keywords: {keywords_str}

Research Questions (RQs):
{rqs_str}

Source data (Abstracts):
{papers_context}

Instructions:
1. **LANGUAGE**: Write in academic SPANISH.
2. **GOAL**: The narrative MUST be driven by the 'Research Questions'. Analyze how the findings answer these RQs.
3. **CONCEPT SYNTHESIS**: Do NOT just list summaries (e.g., "Paper [1] says... Paper [2] says..."). Instead, synthesize concepts (e.g., "Several studies [1], [3], [5] identify X as a key factor, whereas [2] contradicts this by...").
4. **CITATION PRECISION**: Cite papers using ONLY the format [1], [2], etc. Ensure every citation ACCURATELY supports the specific statement attached to it. Do not halllucinate content not present in the abstracts.
5. **TONE**: Maintain a high-quality, objective, critical scientific tone.
6. **FORMATTING**: 
   - Do NOT use 'CITACION', 'REF', or author names.
   - Do NOT include a 'References' or 'Bibliografía' section.
   - Do NOT include headers/titles for the section itself.
7. **KEYWORDS**: Integrate 'Target Keywords' naturally to ensure domain relevance.
{special_instr}
"""
            for model in ["meta/llama-3.1-70b-instruct", MODELS["writing"]]:
                try:
                    resp = await client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}], timeout=150)
                    return name, resp.choices[0].message.content.strip()
                except: continue
            return name, f"Automatic summary for {name} regarding {query}."

        results = await asyncio.gather(*[_write(s) for s in sections])
        return dict(results)

    async def _get_contributions(self, papers):
        client = get_async_client("writing")
        contributions = {}
        semaphore = asyncio.Semaphore(12)
        
        async def _process_single(p):
            async with semaphore:
                prompt = f"Write a 1-sentence 'Aporte' in Spanish for the paper '{p.get('title')}'. Return JSON: {{\"id\": \"{p.get('id')}\", \"aporte\": \"...\"}}."
                try:
                    resp = await client.chat.completions.create(model=MODELS["writing"], messages=[{"role": "user", "content": prompt}], response_format={"type": "json_object"}, timeout=40)
                    import json
                    data = json.loads(resp.choices[0].message.content)
                    return data.get("id"), data.get("aporte")
                except:
                    return p.get("id"), "Estudio analítico de relevancia."

        tasks = [_process_single(p) for p in papers]
        results = await asyncio.gather(*tasks)
        for pid, aporte in results:
            if pid: contributions[pid] = aporte
        return contributions

    def _generate_bibtex(self, papers):
        bib = []
        cite_map = {}
        for i, p in enumerate(papers):
            authors = p.get("authors", [])
            if isinstance(authors, str): authors = [authors]
            if not authors: authors = ["Unknown"]
            
            # Prioritize real year from paper metadata
            year = p.get('year')
            if year is None or str(year).lower() in ['none', 'n.d.', '']:
                # Try to extract from other fields
                year = p.get('publication_date', '').split('-')[0] if p.get('publication_date') else None
                if not year or not str(year).isdigit():
                    year = '2024'  # Final fallback
                    logger.warning(f"Paper {p.get('id', i)} missing year, using fallback: {year}")
            
            year = str(year).strip()
            
            key = f"{self._sanitize_bib_key(authors[0] if authors else 'Paper')}{year}_{i}"
            cite_map[p.get("id")] = key  # Store actual BibTeX key for citations
            
            title = self._sanitize_latex(p.get('title', 'Untitled'))
            url = p.get('url', '')
            # Escape % in URL for BibTeX to avoid it being treated as a comment
            url_bib = self._sanitize_url_for_bibtex(url)
            
            # Use @misc instead of @electronic for better compatibility
            # Simplified title braces to avoid forced capitalization/bolding issues
            bib.append(f"@misc{{{key},\n  author = {{{' and '.join([self._sanitize_latex(a) for a in authors])}}},\n  title = {{{title}}},\n  year = {{{year}}},\n  howpublished = {{\\url{{{url_bib}}}}},\n  note = {{Accessed: {datetime.datetime.now().strftime('%Y-%m-%d')}}}\n}}")
        return "\n\n".join(bib), cite_map

    def _assemble_latex(self, draft, stats, viz, papers, contributions, prisma_counts):
        logger.info(f"Assembling LaTeX document with {len(papers)} papers")
        
        # Helper to truncate long strings
        def truncate(text, max_len=180):
            if not text: return ""
            text = str(text)
            return text if len(text) <= max_len else text[:max_len-3] + "..."
        
        # Generate contributions table rows
        table_rows = ""
        for i, p in enumerate(papers):
            titulo = self._sanitize_latex(truncate(p.get("title"), 80))
            autores = self._sanitize_latex(truncate(", ".join(p.get("authors", [])), 50))
            aporte = self._sanitize_latex(truncate(contributions.get(p.get("id"), ""), 120))
            year = p.get('year') if p.get('year') not in [None, 'None', ''] else 'n.d.'
            table_rows += f"{i+1} & {titulo} & {autores} & {year} & {aporte} \\\\ \\hline\n"

        # Quality table (only if quality exists on at least one paper)
        quality_rows = ""
        has_quality = False
        for i, p in enumerate(papers):
            q = p.get("quality") if isinstance(p, dict) else None
            rel = p.get("relevance_score") if isinstance(p, dict) else None
            if isinstance(q, dict) and ("normalized_score" in q or "total_score" in q):
                has_quality = True
                year = p.get('year') if p.get('year') not in [None, 'None', ''] else 'n.d.'
                title_short = self._sanitize_latex(truncate(p.get("title"), 70))
                try:
                    qn = float(q.get("normalized_score", 0.0) or 0.0)
                except Exception:
                    qn = 0.0
                q_pct = round(qn * 100, 1)
                try:
                    rel_f = float(rel) if rel is not None else 0.0
                except Exception:
                    rel_f = 0.0
                pass_flag = "Sí" if bool(q.get("passes_threshold")) else "No"
                quality_rows += f"{i+1} & {year} & {title_short} & {rel_f:.2f} & {q_pct:.1f}\\% & {pass_flag} \\\\ \\hline\n"

        quality_block = ""
        if has_quality:
            methodology_text = get_quality_methodology_block()
            table_text = get_quality_table_block(quality_rows if quality_rows else "1 & n.d. & n.d. & 0.00 & 0.0\\% & No \\\\ \\hline")
            quality_block = f"{methodology_text}\n{table_text}"

        # Generate year distribution table
        year_table_rows = ""
        years_data = stats.get("years", {})
        if years_data:
            for year, count in sorted(years_data.items()):
                percentage = (count / stats.get("total", 1)) * 100
                year_table_rows += f"{year} & {count} & {percentage:.1f}\\% \\\\ \\hline\n"
            logger.info(f"Generated year distribution table with {len(years_data)} entries")
        else:
            year_table_rows = "n.d. & 0 & 0\\% \\\\ \\hline\n"
            logger.warning("No year data available for distribution table")
        
        # Generate source distribution table
        source_table_rows = ""
        sources_data = stats.get("sources", {})
        if sources_data:
            for source, count in sorted(sources_data.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / stats.get("total", 1)) * 100
                source_table_rows += f"{self._sanitize_latex(source[:30])} & {count} & {percentage:.1f}\\% \\\\ \\hline\n"
            logger.info(f"Generated source distribution table with {len(sources_data)} entries")
        else:
            source_table_rows = "Unknown & 0 & 0\\% \\\\ \\hline\n"
            logger.warning("No source data available for distribution table")

        # Check which visualizations exist and generate LaTeX conditionally
        prisma_figure = ""
        if viz.get("prisma_flow"):
            prisma_figure = f"""
\\begin{{figure*}}[h]
\\centering
\\includegraphics[width=0.65\\linewidth]{{prisma_flow.png}}
\\caption{{Diagrama de flujo PRISMA.}}
\\label{{fig:prisma}}
\\end{{figure*}}
"""
            logger.info("PRISMA diagram PNG included")
        else:
            logger.warning("PRISMA diagram PNG not available, skipping figure")
        
        # Yearly trend visualization
        yearly_trend_fig = ""
        if viz.get("yearly_trend"):
            yearly_trend_fig = f"""
\\begin{{figure}}[h]
\\centering
\\includegraphics[width=0.8\\linewidth]{{yearly_trend.png}}
\\caption{{Tendencia de publicación anual.}}
\\label{{fig:yearly}}
\\end{{figure}}
"""
            logger.info("Yearly trend PNG included")
        else:
            logger.warning("Yearly trend PNG not available, skipping figure")
        
        return f"""
\\begin{{abstract}}
{self._sanitize_latex(draft.get("Abstract"))}
\\end{{abstract}}

\\section{{Introducción}}
{self._sanitize_latex(draft.get("Introduction"))}

\\section{{Metodología}}
{self._sanitize_latex(draft.get("Methodology"))}

{quality_block}

{prisma_figure}

\\section{{Resultados}}

\\subsection{{Análisis Estadístico}}

{yearly_trend_fig}

\\begin{{table}}[h]
\\centering
\\caption{{Distribución por Año de Publicación.}}
\\label{{tab:year-dist}}
\\small
\\begin{{tabular}}{{|c|c|c|}}
\\hline
\\textbf{{Año}} & \\textbf{{Cantidad}} & \\textbf{{Porcentaje}} \\\\ \\hline
{year_table_rows}
\\end{{tabular}}
\\end{{table}}

\\begin{{table}}[h]
\\centering
\\caption{{Distribución por Fuente de Datos.}}
\\label{{tab:source-dist}}
\\small
\\begin{{tabular}}{{|l|c|c|}}
\\hline
\\textbf{{Fuente}} & \\textbf{{Cantidad}} & \\textbf{{Porcentaje}} \\\\ \\hline
{source_table_rows}
\\end{{tabular}}
\\end{{table}}

{self._sanitize_latex(draft.get("Statistical Analysis"))}

\\subsection{{Síntesis Temática}}
{self._sanitize_latex(draft.get("Results: Thematic Synthesis"))}

\\subsection{{Análisis de Preguntas de Investigación}}
{self._sanitize_latex(draft.get("Analysis of Research Questions"))}

\\section{{Discusión}}
{self._sanitize_latex(draft.get("Discussion"))}

\\onecolumn
\\section{{Tabla de Contribuciones}}
\\footnotesize
\\begin{{longtable}}{{|c|p{{4cm}}|p{{2.5cm}}|c|p{{6.5cm}}|}}
\\hline
\\textbf{{N°}} & \\textbf{{Título}} & \\textbf{{Autores}} & \\textbf{{Año}} & \\textbf{{Aporte}} \\\\ \\hline
{table_rows}
\\end{{longtable}}
\\normalsize

\\twocolumn
\\section{{Conclusión}}
{self._sanitize_latex(draft.get("Conclusion"))}

\\bibliographystyle{{IEEEtran}}
\\bibliography{{Bibliography}}
"""

    def _generate_tikz_prisma(self, counts):
        # Simplified TikZ generator
        return r"""\begin{tikzpicture}[node distance=1.2cm, auto, block/.style={rectangle, draw, fill=blue!10, text width=6cm, text centered}] \node [block] (ident) {Identification (n=""" + str(counts["identification"]) + r")}; \end{tikzpicture}"



# Singleton
writer_service = WriterService()
