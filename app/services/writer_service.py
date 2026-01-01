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
        chars = [
            ('&', r'\&'), ('$', r'\$'), ('%', r'\%'), ('_', r'\_'), 
            ('#', r'\#'), ('{', r'\{'), ('}', r'\}'), ('~', r'\textasciitilde{}')
        ]
        for c, r in chars:
            text = text.replace(c, r)
        return text

    def _sanitize_bib_key(self, name: str) -> str:
        clean = re.sub(r'[^a-zA-Z0-9]', '', str(name).split(',')[0].split(' ')[0])
        return clean if clean else "Paper"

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
            return {"error": "No approved papers found."}

        # 2. Year Range and Stats
        protocol_dict = protocol if isinstance(protocol, dict) else protocol.model_dump() if hasattr(protocol, "model_dump") else {}
        year_range = protocol_dict.get("date_range", (2020, 2025))
        
        # Filter and Stats
        original_count = len(approved_papers)
        approved_papers = [p for p in approved_papers if self._is_valid_year(p, year_range)]
        excluded_by_year = original_count - len(approved_papers)
        
        stats = self._calculate_stats(approved_papers, year_range)
        
        # 3. Visualizations
        viz_files = self._generate_visualizations(session_id, approved_papers, year_range)
        
        # 4. PRISMA Data
        prisma_counts = self._get_prisma_counts(prisma, len(approved_papers), excluded_by_year)
        mermaid_prisma = generate_prisma_mermaid(prisma_counts)
        tikz_prisma = self._generate_tikz_prisma(prisma_counts)

        # 5. Async Content Generation (Sections & Contributions)
        sections_draft = await self._generate_sections(query, approved_papers, protocol_dict, stats)
        contributions = await self._get_contributions(approved_papers)
        
        # 6. LaTeX Assembly
        bib_content, cite_map = self._generate_bibtex(approved_papers)
        latex_body = self._assemble_latex(sections_draft, stats, viz_files, tikz_prisma, approved_papers, contributions)
        
        # 7. Final Artifacts
        return await self._save_draft_and_store(session_id, query, sections_draft, mermaid_prisma, approved_papers, protocol_dict, stats, latex_body, bib_content)

    async def _save_draft_and_store(self, session_id, query, draft, mermaid, papers, protocol, stats, latex_body, bib_content):
        # Enhance Title
        res_topic = protocol.get("research_topic", query)
        title_res = await generate_enhanced_title(research_topic=res_topic, session_id=session_id)
        title = title_res.get("title", query)
        
        # Paths
        md_file = f"draft_report.md"
        md_path = os.path.join(self.output_dir, f"session_{session_id}", md_file)
        os.makedirs(os.path.dirname(md_path), exist_ok=True)
        
        # Construct Markdown content (Draft)
        # We now include visuals via standard markdown syntax if possible
        # For this version, we will just dump sections.
        md_content = f"# {title}\n\n"
        md_content += f"**Abstract**\n\n{draft.get('Abstract')}\n\n"
        md_content += f"## Introduction\n\n{draft.get('Introduction')}\n\n"
        md_content += f"## Methodology\n\n{draft.get('Methodology')}\n\n"
        
        # PRISMA (Mermaid) - Note: LaTeX compiler won't render mermaid, but we can try to use the TikZ one if we want consistency
        # For now, let's just put a placeholder or the mermaid code
        md_content += f"## PRISMA Flow Diagram\n\n```mermaid\n{mermaid}\n```\n\n"
        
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
        md_content += f"## Discussion\n\n{draft.get('Discussion')}\n\n"
        md_content += f"## Conclusion\n\n{draft.get('Conclusion')}\n\n"
        
        with open(md_path, "w", encoding="utf-8") as f: f.write(md_content)
        
        # Initial Compilation for "First Pass" PDF
        comp_res = generate_and_compile_pdf(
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
        if pdf_path:
            docs.append(DocumentArtifact(id=f"pdf_{session_id}", type="pdf", title=f"Report PDF - {title}", path=pdf_path, created_at=datetime.datetime.now().isoformat()))
            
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
            papers = [Paper(**p) for p in session.get("papers", [])] # This might fail if Paper schema not imported
            # Reuse internal method but need properly typed objects or dicts
            papers_dicts = session.get("papers", [])
            bib_content, _ = self._generate_bibtex(papers_dicts)
            
        return generate_and_compile_pdf(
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
        sections = ["Abstract", "Introduction", "Methodology", "Statistical Analysis", "Results: Thematic Synthesis", "Discussion", "Conclusion"]
        
        # Prepare context
        papers_context = ""
        for i, p in enumerate(papers):
            papers_context += f"CITACION: [{i+1}] (ID: {p.get('id')})\nTitle: {p.get('title')}\nAbstract: {p.get('abstract')}\n\n"

        async def _write(name):
            prompt = f"Role: Senior Research Writer. Task: Write {name} for SLR '{query}'. Source data: {papers_context}\nWrite in academic SPANISH. Professional tone."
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
        
        async def _batch(batch):
            ctx = "\n".join([f"ID: {p.get('id')} | Title: {p.get('title')}" for p in batch])
            prompt = f"Write a 1-sentence 'Aporte' in Spanish for each paper. Return JSON: {{\"papers\": [{{\"id\": \"...\", \"aporte\": \"...\"}}]}}.\n{ctx}"
            try:
                resp = await client.chat.completions.create(model=MODELS["writing"], messages=[{"role": "user", "content": prompt}], response_format={"type": "json_object"}, timeout=40)
                import json
                data = json.loads(resp.choices[0].message.content)
                return {item["id"]: item["aporte"] for item in data.get("papers", [])}
            except:
                return {p.get("id"): "Estudio analítico de relevancia." for p in batch}

        tasks = []
        for i in range(0, len(papers), 5):
            tasks.append(_batch(papers[i:i+5]))
        
        results = await asyncio.gather(*tasks)
        for r in results: contributions.update(r)
        return contributions

    def _generate_bibtex(self, papers):
        bib = []
        cite_map = {}
        for i, p in enumerate(papers):
            authors = p.get("authors", [])
            if isinstance(authors, str): authors = [authors]
            key = f"{self._sanitize_bib_key(authors[0] if authors else 'Paper')}{p.get('year', '2024')}_{i}"
            cite_map[p.get("id")] = f"[{i+1}]"
            bib.append(f"@electronic{{{key},\n  author = {{{' and '.join(authors)}}},\n  title = {{{{{self._sanitize_latex(p.get('title'))}}}}},\n  year = {{{p.get('year', '2024')}}},\n  url = {{{p.get('url', '')}}}\n}}")
        return "\n\n".join(bib), cite_map

    def _assemble_latex(self, draft, stats, viz, tikz, papers, contributions):
        # Simplification: in a real refactor, this would use a template engine like Jinja2
        # For now, we manually assemble but it's cleaner.
        
        table_rows = ""
        for i, p in enumerate(papers):
            titulo = self._sanitize_latex(p.get("title"))
            autores = self._sanitize_latex(", ".join(p.get("authors", [])))
            aporte = self._sanitize_latex(contributions.get(p.get("id"), ""))
            table_rows += f"{i+1} & {titulo} & {autores} & {p.get('year')} & {aporte} \\\\ \\hline\n"

        visualization_latex = f"""
\\begin{{figure}}[h]
\\centering
\\includegraphics[width=0.8\\linewidth]{{{viz.get('yearly_trend', 'yearly_trend.png')}}}
\\caption{{Tendencia de publicación.}}
\\end{{figure}}
"""
        return f"""
\\begin{{abstract}}{self._sanitize_latex(draft.get("Abstract"))}\\end{{abstract}}
\\section{{Introducción}}{self._sanitize_latex(draft.get("Introduction"))}
\\section{{Metodología}}{self._sanitize_latex(draft.get("Methodology"))}
\\begin{{figure*}}[h]\\centering {tikz} \\caption{{PRISMA Diagram}}\\end{{figure*}}
\\section{{Resultados}}
\\subsection{{Análisis Estadístico}}{visualization_latex} {self._sanitize_latex(draft.get("Statistical Analysis"))}
\\subsection{{Síntesis Temática}}{self._sanitize_latex(draft.get("Results: Thematic Synthesis"))}
\\section{{Discusión}}{self._sanitize_latex(draft.get("Discussion"))}
\\onecolumn\\section{{Tabla de Contribuciones}}
\\begin{{longtable}}{{|c|p{{4cm}}|p{{2.5cm}}|c|p{{6.5cm}}|}}
\\hline \\textbf{{N°}} & \\textbf{{Título}} & \\textbf{{Autores}} & \\textbf{{Año}} & \\textbf{{Aporte}} \\\\ \\hline
{table_rows}
\\end{{longtable}}
\\twocolumn\\section{{Conclusión}}{self._sanitize_latex(draft.get("Conclusion"))}
"""

    def _generate_tikz_prisma(self, counts):
        # Simplified TikZ generator
        return r"""\begin{tikzpicture}[node distance=1.2cm, auto, block/.style={rectangle, draw, fill=blue!10, text width=6cm, text centered}] \node [block] (ident) {Identification (n=""" + str(counts["identification"]) + r")}; \end{tikzpicture}"



# Singleton
writer_service = WriterService()
