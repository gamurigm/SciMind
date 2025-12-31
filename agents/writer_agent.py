from nim_client import get_async_client, MODELS
import asyncio
import os
import datetime
import shutil
import re
from typing import Any
from app.services.latex_service import generate_and_compile_pdf, sanitize_markdown_to_latex
from app.services.visualization_service import VisualizationService
from app.services.title_service import generate_enhanced_title, get_previous_titles_from_session
from app.schemas import DocumentArtifact
import pandas as pd

async def writer_node(state: Any):
    print("--- Writer Agent: Drafting Comprehensive SLR (Async) ---")
    
    # 1. ROBUST STATE EXTRACTION
    # We use getattr and dict.get interchangeably but safely
    def get_val(obj, key, default=None):
        if isinstance(obj, dict):
            return obj.get(key, default)
        return getattr(obj, key, default)

    all_papers = get_val(state, "papers", [])
    query = get_val(state, "query", "")
    protocol = get_val(state, "protocol", None)
    prisma = get_val(state, "prisma", None)
    session_id = get_val(state, "graph_session_id") or get_val(state, "session_id", "latest_review")
    sub_questions = get_val(state, "sub_questions", [])
    existing_documents = get_val(state, "documents", [])
    
    new_documents = []

    # 1.1 GENERATE VISUALIZATIONS (Restricted to Yearly Trend only)
    print(f"--- Generating Visualizations for session: {session_id} ---")
    viz_service = VisualizationService()
    
    # Get Date Range from Protocol
    if protocol and hasattr(protocol, "date_range"):
        protocol_year_range = protocol.date_range
    elif isinstance(protocol, dict) and "date_range" in protocol:
        protocol_year_range = protocol["date_range"]
    else:
        protocol_year_range = (2020, 2025)
    
    # Normalize papers to dict for visualization service
    def paper_to_dict(p):
        if isinstance(p, dict): return p
        if hasattr(p, "model_dump"): return p.model_dump()
        if hasattr(p, "dict"): return p.dict()
        return {}
    
    all_papers_dict = [paper_to_dict(p) for p in all_papers]
    
    # We use identify/screening/included counts from prisma if available
    prisma_data = {}
    if prisma:
        if hasattr(prisma, "model_dump"): prisma_data = prisma.model_dump()
        elif hasattr(prisma, "dict"): prisma_data = prisma.dict()
        elif isinstance(prisma, dict): prisma_data = prisma
    
    # Generate Only Yearly Trend using the protocol's year range
    viz_results = {}
    try:
        yearly_path = viz_service.plot_yearly_trend(
            viz_service._ensure_dir(session_id), 
            pd.DataFrame(all_papers_dict),
            year_range=protocol_year_range
        )
        if yearly_path:
            viz_results["yearly_trend"] = yearly_path
    except Exception as e:
        print(f"Error generating yearly trend: {e}")
    
    # Copy images to template directory for LaTeX
    template_dir = os.path.join(os.getcwd(), "Latex_IEEE_template")
    viz_files = []
    
    # Process only the yearly trend
    if "yearly_trend" in viz_results and viz_results["yearly_trend"]:
        try:
            path = viz_results["yearly_trend"]
            target = os.path.join(template_dir, os.path.basename(path))
            shutil.copy(path, target)
            viz_files.append(os.path.basename(path))
        except Exception as e:
            print(f"Warning: Failed to copy yearly_trend: {e}")
    
    # 2. PROTOCOL & CRITERIA EXTRACTION
    if protocol is None:
        protocol_dict = {}
    elif hasattr(protocol, "model_dump"):
        protocol_dict = protocol.model_dump()
    elif hasattr(protocol, "dict"):
        protocol_dict = protocol.dict()
    elif isinstance(protocol, dict):
        protocol_dict = protocol
    else:
        protocol_dict = {}

    # Extract research questions safely
    raw_questions = protocol_dict.get("research_questions", [])
    research_questions = sub_questions if sub_questions else []
    if not research_questions:
        for q in raw_questions:
            if isinstance(q, dict):
                research_questions.append(q.get("question", str(q)))
            else:
                research_questions.append(getattr(q, "question", str(q)))

    criteria = protocol_dict.get("criteria", {})
    if isinstance(criteria, dict):
        inclusion = [c.get("description") for c in criteria.get("inclusion", []) if c.get("is_active", True)]
        exclusion = [c.get("description") for c in criteria.get("exclusion", []) if c.get("is_active", True)]
    else:
        inclusion = [getattr(c, "description", "") for c in getattr(criteria, "inclusion", []) if getattr(c, "is_active", True)]
        exclusion = [getattr(c, "description", "") for c in getattr(criteria, "exclusion", []) if getattr(c, "is_active", True)]
    
    sources = protocol_dict.get("active_sources", ["ArXiv", "Semantic Scholar"])
    
    # 3. PAPERS PROCESSING
    # Define paper_to_dict again if needed by scope (it was inside the viz block before, better to keep it accessible or avoid scoping issues)
    # Re-using the same function from earlier block if Python scope allows, but re-defining to be safe in this large function
    def paper_to_dict_safe(p):
        if isinstance(p, dict): return p
        if hasattr(p, "model_dump"): return p.model_dump()
        if hasattr(p, "dict"): return p.dict()
        return {}

    all_papers_dict = [paper_to_dict_safe(p) for p in all_papers]
    approved_papers = [p for p in all_papers_dict if p.get("status") == "approved"]
    
    if not approved_papers:
        print("No approved papers to write about.")
        return {
            "draft_sections": {"Error": "No papers were approved for the review."},
            "current_step": "complete"
        }
    
    client = get_async_client("writing")
    model = MODELS["writing"]
    
    # Helper function to extract paper ID
    def get_paper_id(paper):
        """Extract ID from paper object (dict or object with id attribute)."""
        if hasattr(paper, "id"):
            return paper.id
        if isinstance(paper, dict):
            return paper.get("id")
        return str(id(paper))

    # Prepare Citation Map and References String
    paper_id_to_citation = {get_paper_id(p): f"[{i+1}]" for i, p in enumerate(approved_papers)}
    
    references_list = []
    for i, p in enumerate(approved_papers):
        authors = p.get("authors", [])
        authors_str = ", ".join(authors) if isinstance(authors, list) else str(authors)
        year = p.get("year") or "n.d."
        title = p.get("title", "")
        # Robust source name extraction
        src_raw = p.get("source", "ArXiv")
        source = str(src_raw).split('.')[-1].capitalize() if '.' in str(src_raw) else str(src_raw).capitalize()
        url = p.get("url", "")
        references_list.append(f"{i+1}. {authors_str} ({year}). *{title}*. {source}. [Link]({url})")
    references_text = "\n".join(references_list)

    # Prepare Context for AI
    papers_context = ""
    for p in approved_papers:
        p_id = get_paper_id(p)
        citation = paper_id_to_citation.get(p_id, "[?]")
        authors = p.get("authors", [])
        authors_str = ", ".join(authors) if isinstance(authors, list) else str(authors)
        papers_context += f"CITACION: {citation} (ID: {p_id})\nTitle: {p.get('title')}\nAuthors: {authors_str}\nYear: {p.get('year')}\nAbstract: {p.get('abstract')}\nContent Snippet: {str(p.get('content', ''))[:1000]}\n\n"

    # 4. STATISTICAL ANALYSIS
    # Use protocol's year range
    min_year = protocol_year_range[0]
    max_year = protocol_year_range[1]
    
    # Filter papers by protocol year range
    def is_valid_year(p):
        try:
            y = int(p.get("year", 0))
            return min_year <= y <= max_year
        except:
            return False

    original_count = len(approved_papers)
    approved_papers = [p for p in approved_papers if is_valid_year(p)]
    excluded_by_year = original_count - len(approved_papers)

    stats_data = {"years": {}, "sources": {}, "quality_scores": [], "total_approved": len(approved_papers)}
    for p in approved_papers:
        y = str(p.get("year", "Unknown"))
        stats_data["years"][y] = stats_data["years"].get(y, 0) + 1
        
        src_raw = p.get("source", "Unknown")
        s = str(src_raw).split('.')[-1].capitalize() if '.' in str(src_raw) else str(src_raw).capitalize()
        stats_data["sources"][s] = stats_data["sources"].get(s, 0) + 1
        q = p.get("quality", {})
        if isinstance(q, dict):
            if q.get("normalized_score") is not None:
                stats_data["quality_scores"].append(q.get("normalized_score"))
        else:
            if hasattr(q, "normalized_score"):
                stats_data["quality_scores"].append(q.normalized_score)

    avg_quality = (sum(stats_data["quality_scores"]) / len(stats_data["quality_scores"])) if stats_data["quality_scores"] else 0
    
    # Ensure years_table shows the range defined in protocol
    year_range_list = range(min_year, max_year + 1)
    years_table_rows = []
    for y in year_range_list:
        count = stats_data["years"].get(str(y), 0)
        years_table_rows.append(f"| {y} | {count} |")
    
    years_table = "| Year | Count |\n|------|-------|\n" + "\n".join(years_table_rows)
    sources_table = "| Source | Count |\n|--------|-------|\n" + "\n".join([f"| {s} | {c} |" for s, c in sorted(stats_data["sources"].items())])
    
    quality_header = "| Paper | " + " | ".join([f"Q{i+1}" for i in range(5)]) + " | Total | Norm |\n"
    quality_header += "|-------|" + "|".join(["---" for _ in range(5)]) + "|-------|------|\n"
    q_rows = []
    for p in approved_papers:
        q = p.get("quality")
        if not q: continue
        if hasattr(q, "scores"):
            scores, total, norm = q.scores, q.total_score, q.normalized_score
        elif isinstance(q, dict):
            scores, total, norm = q.get("scores", {}), q.get("total_score", 0), q.get("normalized_score", 0)
        else: continue
        row = f"| {p.get('id', 'Unknown')} | "
        row += " | ".join([str(scores.get(f"Q{i+1}", "-")) if isinstance(scores, dict) else "-" for i in range(5)])
        row += f" | {total} | {norm:.2f} |"
        q_rows.append(row)
    quality_table = quality_header + "\n".join(q_rows)

    # PRISMA Table
    prisma_counts = {}
    prisma_table = "| Stage | Count |\n|-------|-------|\n"
    if prisma:
        if hasattr(prisma, "model_dump"): p_dict = prisma.model_dump()
        elif hasattr(prisma, "dict"): p_dict = prisma.dict()
        else: p_dict = prisma if isinstance(prisma, dict) else {}
        
        for s in ["identification", "duplicates_removed", "screening", "excluded_screening", "eligibility", "excluded_eligibility", "included"]:
            stage_data = p_dict.get(s, {})
            name = stage_data.get("name", s.capitalize()) if isinstance(stage_data, dict) else s.capitalize()
            count = stage_data.get("count", 0) if isinstance(stage_data, dict) else 0
            
            # Adjust included count if we filtered by year here
            if s == "included":
                count = len(approved_papers)
            elif s == "excluded_eligibility":
                count += excluded_by_year
                
            prisma_table += f"| {name} | {count} |\n"
            prisma_counts[s] = count
            
    # PRISMA Mermaid Diagram using pydantic-graph
    # Import the service that uses pydantic-graph structure
    from app.services.prisma_graph_service import generate_prisma_mermaid
    
    # Generate Mermaid diagram using pydantic-graph structure
    # The graph structure ensures the diagram matches the logical PRISMA flow
    mermaid_prisma = generate_prisma_mermaid(prisma_counts)

    # Note: TikZ PRISMA is deprecated as per user request, but kept for LaTeX fallback with updated counts
    id_count = prisma_counts.get("identification", 0)
    dup_count = prisma_counts.get("duplicates_removed", 0)
    screen_count = prisma_counts.get("screening", 0)
    excl_screen = prisma_counts.get("excluded_screening", 0)
    elig_count = prisma_counts.get("eligibility", 0)
    excl_elig = prisma_counts.get("excluded_eligibility", 0)
    inc_count = prisma_counts.get("included", 0)
    
    # TikZ PRISMA Diagram for LaTeX
    tikz_prisma = r"""
\begin{tikzpicture}[node distance=1.2cm, auto,
    block/.style={rectangle, draw, fill=blue!10, text width=6cm, text centered, rounded corners, minimum height=3em, font=\small},
    excl/.style={rectangle, draw, fill=red!5, text width=4cm, text centered, rounded corners, minimum height=3em, font=\footnotesize},
    inc/.style={rectangle, draw, fill=green!10, text width=6cm, text centered, rounded corners, minimum height=3em, font=\small\bfseries},
    line/.style={draw, -latex, thick}]
    
    \node [block] (ident) {Identification: Records identified from databases\\ (n = """ + str(id_count) + r""")};
    \node [block, below=of ident] (dup) {After Duplicates Removal\\ (n = """ + str(id_count - dup_count) + r""")};
    \node [block, below=of dup] (screen) {Screening: Records screened\\ (n = """ + str(screen_count) + r""")};
    \node [excl, right=of screen, xshift=1cm] (excl_screen) {Records excluded\\ (n = """ + str(excl_screen) + r""")};
    \node [block, below=of screen] (elig) {Eligibility: Full-text assessed for eligibility\\ (n = """ + str(elig_count) + r""")};
    \node [excl, right=of elig, xshift=1cm] (excl_elig) {Full-text articles excluded\\ (n = """ + str(excl_elig) + r""")};
    \node [inc, below=of elig] (inc) {Included: Studies included in synthesis\\ (n = """ + str(inc_count) + r""")};

    \path [line] (ident) -- (dup);
    \path [line] (dup) -- (screen);
    \path [line] (screen) -- (excl_screen);
    \path [line] (screen) -- (elig);
    \path [line] (elig) -- (excl_elig);
    \path [line] (elig) -- (inc);
\end{tikzpicture}
"""

    # 5. ASYNC SECTION GENERATION
    # Note: stats_data and avg_quality are already computed above (lines 154-171)
    sections = ["Abstract", "Introduction", "Methodology", "Statistical Analysis", "Results: Thematic Synthesis", "Discussion: Research Gaps and Implications", "Conclusion"]
    draft = {}

    async def write_section(name: str):
        mapping = {
            "Abstract": "Abstract",
            "Introduction": "Introduction",
            "Methodology": "Methodology",
            "Statistical Analysis": "Statistical Analysis",
            "Results: Thematic Synthesis": "Results: Thematic Synthesis",
            "Discussion: Research Gaps and Implications": "Discussion: Research Gaps and Implications",
            "Conclusion": "Conclusion"
        }
        instr_item = {
            "Abstract": f"Abstract for '{query}'. Total papers: {stats_data['total_approved']}.",
            "Introduction": f"Introduction for '{query}'. RQs: {research_questions}.",
            "Methodology": f"Methodology details. Review process followed PRISMA guidelines.",
            "Statistical Analysis": f"""Discuss the following metrics for '{query}':
1. Publication Year Distribution.
2. Source/Database Distribution.
3. Quality Assessment Summary - Discuss Min, Max, and Avg ({avg_quality:.2f}).
4. Thematic Distribution: Mention the main research themes found in the {len(approved_papers)} papers.""",
            "Results: Thematic Synthesis": "Deep thematic synthesis. Group findings into categories. Use 'Author (Year)' citations.",
            "Discussion: Research Gaps and Implications": "Critical discussion of gaps, future directions, and threats to validity.",
            "Conclusion": "Final summary and verdict of the SLR."
        }.get(name)
        
        prompt = f"""
Role: Senior Research Writer. 
Task: Write {name} for SLR '{query}'. 
Source data: {papers_context}

IMPORTANT: 

1. DO NOT use raw IDs like "PAPERID:xxx".
2. Write in academic professional SPANISH.
3. Instructions: {instr_item}
4. Constraints: No headers, no hallucination.
"""
        
        # Parallel-friendly client calls
        # User requested Llama. We use 70b (faster) then 405b (default)
        priority_models = ["meta/llama-3.1-70b-instruct", MODELS["writing"]]
        
        for current_model in priority_models:
            try:
                # Reduced timeout and better retry for parallelism -> Increased for robust long generation
                resp = await client.chat.completions.create(
                    model=current_model, 
                    messages=[{"role": "user", "content": prompt}], 
                    timeout=180, # Increased to 180s to prevent timeouts on long sections (Conclusion, etc.)
                    temperature=0.2
                )
                text = resp.choices[0].message.content.strip()
                # Final cleanup: Replace any missed PAPERID markers
                for p_id, cite in paper_id_to_citation.items():
                    text = text.replace(f"PAPERID:{p_id}", cite)
                    text = text.replace(f"ID:{p_id}", cite)
                    text = text.replace(p_id, cite)
                return name, text
            except Exception as e:
                print(f"Error in {name} with {current_model}: {e}")
                # Wait briefly before retry
                await asyncio.sleep(1)
        # Hard Fallback
        return name, f"Debido a una inestabilidad técnica (Timeout/Error API), esta sección se presenta como un resumen automático. El estudio sobre '{query}' analiza {len(approved_papers)} artículos aprobados."

    # 5.1 Generate Contribution Table rows programmatically (Parallel Batches)
    async def get_contributions():
        print(f"--- Generating Contributions for {len(approved_papers)} papers in parallel batches ---")
        batch_size = 5
        all_items = {}
        
        async def process_batch(batch_index, batch_papers):
            batch_context = "\n".join([f"- ID: {get_paper_id(p)} | Title: {p.title if hasattr(p, 'title') else p.get('title')} | Abstract: {p.abstract[:200] if hasattr(p, 'abstract') else p.get('abstract', '')[:200]}" for p in batch_papers])
            prompt = f"Role: Senior Researcher. Task: For each of these {len(batch_papers)} papers, write a 1-sentence 'Aporte' (key contribution) in Spanish. Return ONLY a JSON object with key 'papers' as a list: [{{\"id\": \"...\", \"aporte\": \"...\"}}].\n\nContext:\n{batch_context}"
            
            for model_key in ["screening", "writing"]:
                try:
                    resp = await client.chat.completions.create(model=MODELS[model_key], messages=[{"role": "user", "content": prompt}], response_format={"type": "json_object"}, timeout=20, temperature=0.1)
                    import json
                    data = json.loads(resp.choices[0].message.content)
                    items = data.get("papers") or data.get("contributions") or list(data.values())[0]
                    
                    batch_results = {}
                    for item in items:
                        batch_results[item.get("id")] = item.get("aporte")
                    return batch_results
                except Exception as e:
                    continue
            
            # Fallback for this batch
            fallback_results = {}
            print(f"!!! Batch {batch_index} FAILED to generate via API. Using local fallback.")
            for p in batch_papers:
                p_id = get_paper_id(p)
                abs_val = p.abstract if hasattr(p, "abstract") else p.get("abstract", "")
                title_val = p.title if hasattr(p, "title") else p.get("title", "")
                fallback_results[p_id] = f"(Resumen): {abs_val[:300]}..." if abs_val else f"Estudio sobre: {title_val}"
            return fallback_results

        tasks = []
        for i in range(0, len(approved_papers), batch_size):
            batch = approved_papers[i:i+batch_size]
            tasks.append(process_batch(i//batch_size, batch))
        
        results = await asyncio.gather(*tasks)
        for res in results:
            all_items.update(res)
            
        return all_items

    results = await asyncio.gather(*[write_section(s) for s in sections])
    for n, c in results: draft[n] = c
    
    paper_contributions = await get_contributions()

    float_stats = {k: {sk: float(sv) for sk, sv in v.items()} for k, v in stats_data.items() if isinstance(v, dict)}
    
    def sanitize_latex(text):
        if not text: return ""
        # Escape only LaTeX structural characters.
        chars = [
            ('&', r'\&'), ('$', r'\$'), ('%', r'\%'), ('_', r'\_'), 
            ('#', r'\#'), ('{', r'\{'), ('}', r'\}'), ('~', r'\textasciitilde{}')
        ]
        for c, r in chars:
            text = text.replace(c, r)
        return text

    def sanitize_bib_key(name):
        # Ensure the bib key is strictly alphanumeric
        clean = re.sub(r'[^a-zA-Z0-9]', '', str(name).split(',')[0].split(' ')[0])
        return clean if clean else "Paper"

    latex_draft = {n: sanitize_latex(c) for n, c in draft.items()}
    
    # Generate BibTeX and Markdown References
    bib_entries = []
    md_references = "## Referencias\n\n"
    for i, p in enumerate(approved_papers):
        authors = p.get("authors", [])
        if isinstance(authors, str): authors = [authors]
        primary_author = sanitize_bib_key(authors[0] if authors else f"Paper{i+1}")
        year = str(p.get("year") or "2024")
        bib_key = f"{primary_author}{year}_{i}"
        
        authors_bib = " and ".join(authors)
        title_latex = sanitize_latex(p.get("title", ""))
        url = p.get("url", "")
        
        bib_entries.append(f"@electronic{{{bib_key},\n  author = {{{authors_bib}}},\n  title = {{{{{title_latex}}}}},\n  year = {{{year}}},\n  url = {{{url}}}\n}}")
        
        # Markdown summary
        authors_md = ", ".join(authors)
        md_references += f"{i+1}. {authors_md} ({year}). *{p.get('title')}*. [Link]({url})\n"
    
    bib_content = "\n\n".join(bib_entries)

    # Statistical Tables as Native LaTeX
    years_rows = ""
    for y, c in sorted(stats_data["years"].items()):
        years_rows += f"{y} & {c} & {(c/len(approved_papers)*100):.1f}\\% \\\\ \\hline\n"
    
    sources_rows = ""
    for s, c in sorted(stats_data["sources"].items()):
        sources_rows += f"{s} & {c} & {(c/len(approved_papers)*100):.1f}\\% \\\\ \\hline\n"

    # LaTeX Charts (Only Yearly Trend + TikZ PRISMA)
    visualization_content = r"""
\begin{table}[h]
\centering
\caption{Distribución por Año de Publicación.}
\begin{tabular}{|c|c|c|}
\hline \textbf{Año} & \textbf{Cantidad} & \textbf{Porcentaje} \\ \hline
""" + years_rows + r"""\end{tabular}
\end{table}

\begin{figure}[h]
\centering
\includegraphics[width=0.8\linewidth]{yearly_trend.png}
\caption{Tendencia de publicación acumulada por año.}
\end{figure}

\begin{table}[h]
\centering
\caption{Distribución por Fuente de Datos.}
\begin{tabular}{|c|c|c|}
\hline \textbf{Fuente} & \textbf{Cantidad} & \textbf{Porcentaje} \\ \hline
""" + sources_rows + r"""\end{tabular}
\end{table}
"""

    # Build Contribution Table
    table_rows = ""

    for i, p in enumerate(approved_papers):
        num = i + 1
        titulo = sanitize_latex(p.title if hasattr(p, "title") else p.get("title", ""))
        autores_raw = p.authors if hasattr(p, "authors") else p.get("authors", [])
        if isinstance(autores_raw, list):
            autores = sanitize_latex(", ".join(autores_raw))
        else:
            autores = sanitize_latex(str(autores_raw))
        year = p.year if hasattr(p, "year") else p.get("year", "")
        p_id = get_paper_id(p)
        aporte = sanitize_latex(paper_contributions.get(p_id, "Error en procesamiento de aporte."))
        table_rows += f"{num} & {titulo} & {autores} & {year} & {aporte} \\\\ \\hline\n"

    latex_contribution_table = r"""
\begingroup
\small
\begin{longtable}{|c|p{4cm}|p{2.5cm}|c|p{6.5cm}|}
\caption{Contribuciones de los estudios seleccionados.} \label{tab:contributions} \\
\hline
\textbf{N°} & \textbf{Título} & \textbf{Autores} & \textbf{Año} & \textbf{Aporte Principal} \\ \hline
\endfirsthead
\multicolumn{5}{c}{{\bfseries \tablename\ \thetable{} -- continuación}} \\
\hline \textbf{N°} & \textbf{Título} & \textbf{Autores} & \textbf{Año} & \textbf{Aporte Principal} \\ \hline
\endhead
\hline \multicolumn{5}{|r|}{{Sigue en la siguiente página...}} \\ \hline
\endfoot
\hline \endlastfoot
\hline
""" + table_rows + r"\end{longtable}" + "\n\\endgroup"

    latex_content = r"""
\begin{abstract}
""" + latex_draft.get("Abstract", "") + r"""
\end{abstract}
\begin{IEEEkeywords} Systematic Literature Review, Ciberseguridad, Inteligencia Artificial \end{IEEEkeywords}
\section{Introducción}
""" + latex_draft.get("Introduction", "") + r"""
\section{Metodología}
""" + latex_draft.get("Metodología", latex_draft.get("Methodology", "")) + r"""
\begin{figure*}[h]
\centering
""" + tikz_prisma + r"""
\caption{Diagrama de flujo PRISMA (Identificación, Cribado, Elegibilidad e Inclusión) siguiendo la lógica de Pydantic-Graph.}
\end{figure*}
\section{Resultados}
\subsection{Análisis Estadístico}
""" + visualization_content + "\n" + latex_draft.get("Análisis estadístico", latex_draft.get("Statistical Analysis", "")) + r"""
\subsection{Síntesis Temática}
""" + latex_draft.get("Resultados: Síntesis temática", latex_draft.get("Results: Thematic Synthesis", "")) + r"""
\section{Discusión}
""" + latex_draft.get("Discusión: Brechas de investigación e implicaciones", latex_draft.get("Discussion: Research Gaps and Implications", "")) + r"""
\clearpage \onecolumn
\section{Tabla de Contribuciones}
""" + latex_contribution_table + r"""
\clearpage \twocolumn \section{Conclusión}
""" + latex_draft.get("Conclusión", latex_draft.get("Conclusion", "")) + r"""
"""

    # 6. ASSEMBLE & SAVE
    final_report_md = f"# SLR: {query}\n\n**Date:** {datetime.datetime.now().strftime('%Y-%m-%d')}\n**Session:** {session_id}\n\n"
    
    # Insert PRISMA Mermaid right after headers or Introduction/Methodology
    # But usually MD follows linear structure. We'll append it where Methodology is.
    
    for s in sections:
        final_report_md += f"## {s}\n\n{draft.get(s, '')}\n\n"
        if s == "Methodology":
             final_report_md += "### PRISMA Flow Diagram\n\n" + mermaid_prisma + "\n\n"

    # Add references to markdown
    final_report_md += md_references

    try:
        # Generate enhanced title using AI
        research_topic = protocol_dict.get("research_topic", query or "Systematic Literature Review")
        
        # Get previous titles from existing documents to avoid duplication
        state_dict = state if isinstance(state, dict) else state.model_dump() if hasattr(state, "model_dump") else {}
        previous_titles = get_previous_titles_from_session(state_dict)
        
        print(f"--- Generating enhanced title for session: {session_id} ---")
        title_result = await generate_enhanced_title(
            research_topic=research_topic,
            research_questions=research_questions,
            previous_titles=previous_titles,
            session_id=session_id
        )
        
        enhanced_title = title_result.get("title", query or "SLR Report")
        print(f"--- Generated title: {enhanced_title} ---")
        if title_result.get("reasoning"):
            print(f"--- Title reasoning: {title_result.get('reasoning')} ---")
        
        # Use Latex service to write template files and compile
        os.makedirs("outputs", exist_ok=True)
        fname_md = f"SLR_Report_{session_id}_{datetime.datetime.now().strftime('%H%M%S')}.md"
        md_path = os.path.join("outputs", fname_md)
        with open(md_path, "w", encoding="utf-8") as f: f.write(final_report_md)
        
        # Track MD document
        new_documents.append(DocumentArtifact(
            id=f"doc_md_{datetime.datetime.now().strftime('%H%M%S')}",
            type="markdown",
            title=f"SLR Report (Markdown) - {enhanced_title}",
            path=md_path,
            created_at=datetime.datetime.now().isoformat()
        ))

        # Use original latex_content directly as it is already LaTeX-ready
        latex_content_conv = latex_content

        res = generate_and_compile_pdf(session_id=session_id or "session", title=enhanced_title, author="SciMind SLR Generator", latex_content=latex_content_conv, bib_content=bib_content)
        if res.get("status") == "ok":
            print(f"--- PDF Success: {res.get('pdf')} ---")
            # Track PDF document
            new_documents.append(DocumentArtifact(
                id=f"doc_pdf_{datetime.datetime.now().strftime('%H%M%S')}",
                type="pdf",
                title=f"SLR Report (PDF) - {enhanced_title}",
                path=res.get("pdf"),
                created_at=datetime.datetime.now().isoformat()
            ))
        else:
            print("--- PDF generation failed via LatexService ---")
    except Exception as e: 
        print(f"Save error: {e}")
        import traceback
        traceback.print_exc()

    return {
        "draft_sections": draft, 
        "result_synthesis": final_report_md, 
        "pdf_status": "generated", 
        "current_step": "complete",
        "documents": existing_documents + new_documents
    }
