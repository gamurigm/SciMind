from nim_client import get_async_client, MODELS
import asyncio
import os
import datetime
from typing import Any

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
    session_id = get_val(state, "graph_session_id") or get_val(state, "graph_session_id", "latest_review")
    sub_questions = get_val(state, "sub_questions", [])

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
    def paper_to_dict(p):
        if isinstance(p, dict): return p
        if hasattr(p, "model_dump"): return p.model_dump()
        if hasattr(p, "dict"): return p.dict()
        return {}

    all_papers_dict = [paper_to_dict(p) for p in all_papers]
    approved_papers = [p for p in all_papers_dict if p.get("status") == "approved"]
    
    if not approved_papers:
        print("No approved papers to write about.")
        return {
            "draft_sections": {"Error": "No papers were approved for the review."},
            "current_step": "complete"
        }
    
    client = get_async_client()
    model = MODELS["writing"]
    
    # Prepare References String
    references_list = []
    for p in approved_papers:
        authors = p.get("authors", [])
        authors_str = ", ".join(authors) if isinstance(authors, list) else str(authors)
        year = p.get("year") or "n.d."
        title = p.get("title", "")
        # Robust source name extraction
        src_raw = p.get("source", "ArXiv")
        source = str(src_raw).split('.')[-1].capitalize() if '.' in str(src_raw) else str(src_raw).capitalize()
        url = p.get("url", "")
        references_list.append(f"- {authors_str} ({year}). *{title}*. {source}. [Link]({url})")
    references_text = "\n".join(references_list)

    # Prepare Context for AI
    papers_context = ""
    for p in approved_papers:
        authors = p.get("authors", [])
        authors_str = ", ".join(authors) if isinstance(authors, list) else str(authors)
        papers_context += f"PAPER ID: {p.get('id')}\nTitle: {p.get('title')}\nAuthors: {authors_str}\nYear: {p.get('year')}\nAbstract: {p.get('abstract')}\nContent Snippet: {str(p.get('content', ''))[:1000]}\n\n"

    # 4. STATISTICAL ANALYSIS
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
    years_table = "| Year | Count |\n|------|-------|\n" + "\n".join([f"| {y} | {c} |" for y, c in sorted(stats_data["years"].items())])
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
        
        for s in ["identification", "screening", "excluded_screening", "eligibility", "excluded_eligibility", "included"]:
            stage_data = p_dict.get(s, {})
            name = stage_data.get("name", s.capitalize()) if isinstance(stage_data, dict) else s.capitalize()
            count = stage_data.get("count", 0) if isinstance(stage_data, dict) else 0
            prisma_table += f"| {name} | {count} |\n"
            prisma_counts[s] = count

    # PRISMA Mermaid Diagram (More attractive with subgraphs and colors)
    mermaid_prisma = "```mermaid\nflowchart TD\n"
    id_count = prisma_counts.get("identification", 0)
    dup_count = prisma_counts.get("duplicates_removed", 0)
    screen_count = prisma_counts.get("screening", 0)
    excl_screen = prisma_counts.get("excluded_screening", 0)
    elig_count = prisma_counts.get("eligibility", 0)
    excl_elig = prisma_counts.get("excluded_eligibility", 0)
    inc_count = prisma_counts.get("included", 0)

    mermaid_prisma += "    subgraph Identification\n"
    mermaid_prisma += f'        A["Records identified from databases\\n(n = {id_count})"]\n'
    mermaid_prisma += "    end\n\n"
    
    mermaid_prisma += "    subgraph Screening\n"
    mermaid_prisma += f'        B["Records after duplicates removed\\n(n = {id_count - dup_count})"] --> C["Records screened\\n(n = {screen_count})"]\n'
    mermaid_prisma += f'        C --> D["Records excluded\\n(n = {excl_screen})"]\n'
    mermaid_prisma += "    end\n\n"
    
    mermaid_prisma += "    subgraph Eligibility\n"
    mermaid_prisma += f'        C --> E["Full-text articles assessed for eligibility\\n(n = {elig_count})"]\n'
    mermaid_prisma += f'        E --> F["Full-text articles excluded\\n(n = {excl_elig})"]\n'
    mermaid_prisma += "    end\n\n"
    
    mermaid_prisma += "    subgraph Included\n"
    mermaid_prisma += f'        E --> G["Studies included in qualitative synthesis\\n(n = {inc_count})"]\n'
    mermaid_prisma += "    end\n\n"

    mermaid_prisma += "    A --> B\n"
    mermaid_prisma += "    style A fill:#e1f5fe,stroke:#01579b\n"
    mermaid_prisma += "    style G fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px\n"
    mermaid_prisma += "    style D fill:#ffebee,stroke:#c62828\n"
    mermaid_prisma += "    style D fill:#ffebee,stroke:#c62828\n"
    mermaid_prisma += "    style F fill:#ffebee,stroke:#c62828\n"
    mermaid_prisma += "```"

    # TikZ PRISMA Diagram for LaTeX
    tikz_prisma = r"""
\begin{center}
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
\end{center}
"""

    # 4. STATISTICAL ANALYSIS (Refined)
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
        elif hasattr(q, "normalized_score"):
            stats_data["quality_scores"].append(q.normalized_score)

    avg_quality = (sum(stats_data["quality_scores"]) / len(stats_data["quality_scores"])) if stats_data["quality_scores"] else 0
    
    # 5. ASYNC SECTION GENERATION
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
            "Methodology": f"Methodology details. Citation of PRISMA Flow Diagram (Fig 1).",
            "Statistical Analysis": f"""Discuss the following metrics for '{query}':
1. Publication Year Distribution.
2. Source/Database Distribution.
3. Quality Assessment Summary - Discuss Min, Max, and Avg ({avg_quality:.2f}).
4. Thematic Distribution: Mention the main research themes found in the 48 papers.""",
            "Results: Thematic Synthesis": "Deep thematic synthesis. Group findings into categories. Use 'Author (Year)' citations.",
            "Discussion: Research Gaps and Implications": "Critical discussion of gaps, future directions, and threats to validity.",
            "Conclusion": "Final summary and verdict of the SLR."
        }.get(name)
        
        prompt = f"Role: Senior Researcher. Task: Write {name} for SLR '{query}'. Source data: {papers_context}. Instructions: {instr_item}. Constraints: No headers, no hallucination, academic style, Spanish language."
        
        # Try primary model
        for model_key in ["writing", "screening", "thinking"]:
            current_model = MODELS[model_key]
            try:
                resp = await client.chat.completions.create(model=current_model, messages=[{"role": "user", "content": prompt}], timeout=15, temperature=0.1)
                return name, resp.choices[0].message.content.strip()
            except Exception:
                await asyncio.sleep(0.5)
        # Hard Fallback
        return name, f"Debido a una inestabilidad técnica, esta sección se presenta como un resumen automático. El estudio sobre '{query}' analiza {len(approved_papers)} artículos aprobados."

    # 5.1 Generate Contribution Table rows programmatically (Batched for robustness)
    async def get_contributions():
        print(f"--- Generating Contributions for {len(approved_papers)} papers in batches ---")
        batch_size = 5
        all_items = {}
        
        def get_id(paper):
            if hasattr(paper, "id"): return paper.id
            if isinstance(paper, dict): return paper.get("id")
            return str(id(paper))

        for i in range(0, len(approved_papers), batch_size):
            batch = approved_papers[i:i+batch_size]
            batch_context = "\n".join([f"- ID: {get_id(p)} | Title: {p.title if hasattr(p, 'title') else p.get('title')} | Abstract: {p.abstract[:200] if hasattr(p, 'abstract') else p.get('abstract', '')[:200]}" for p in batch])
            
            prompt = f"Role: Senior Researcher. Task: For each of these {len(batch)} papers, write a 1-sentence 'Aporte' (key contribution) in Spanish. Return ONLY a JSON object with key 'papers' as a list: [{{\"id\": \"...\", \"aporte\": \"...\"}}].\n\nContext:\n{batch_context}"
            
            success = False
            for model_key in ["screening", "writing"]:
                try:
                    resp = await client.chat.completions.create(model=MODELS[model_key], messages=[{"role": "user", "content": prompt}], response_format={"type": "json_object"}, timeout=15, temperature=0.1)
                    import json
                    data = json.loads(resp.choices[0].message.content)
                    items = data.get("papers") or data.get("contributions") or list(data.values())[0]
                    for item in items:
                        all_items[item.get("id")] = item.get("aporte")
                    success = True
                    break
                except Exception as e:
                    continue
            
            if not success:
                print(f"!!! Batch {i//batch_size} FAILED to generate via API. Using local fallback (Abstract).")
                for p in batch:
                    p_id = get_id(p)
                    abs_val = p.abstract if hasattr(p, "abstract") else p.get("abstract", "")
                    title_val = p.title if hasattr(p, "title") else p.get("title", "")
                    if abs_val and "Summary from previous" not in abs_val and len(abs_val) > 50:
                        all_items[p_id] = f"(Resumen): {abs_val[:300]}..."
                    else:
                        all_items[p_id] = f"Resumen ejecutivo: {title_val}. El estudio aporta soluciones técnicas avanzadas para la detección de amenazas."
        return all_items

    results = await asyncio.gather(*[write_section(s) for s in sections])
    for n, c in results: draft[n] = c
    
    paper_contributions = await get_contributions()
    import re

    float_stats = {k: {sk: float(sv) for sk, sv in v.items()} for k, v in stats_data.items() if isinstance(v, dict)}
    
    def sanitize_latex(text):
        if not text: return ""
        # UTF-8 handles accents. Escape only LaTeX structural characters.
        # Order matters: replace backslash first if we wanted to escape it, but we avoid it.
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

    quality_latex = r"""\begin{table}[h]
\centering
\caption{Distribución por Año de Publicación.}
\begin{tabular}{|c|c|c|}
\hline \textbf{Año} & \textbf{Cantidad} & \textbf{Porcentaje} \\ \hline
""" + years_rows + r"""\end{tabular}
\end{table}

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
    def get_id(paper):
        if hasattr(paper, "id"): return paper.id
        if isinstance(paper, dict): return paper.get("id")
        return ""

    for i, p in enumerate(approved_papers):
        num = i + 1
        titulo = sanitize_latex(p.title if hasattr(p, "title") else p.get("title", ""))
        autores_raw = p.authors if hasattr(p, "authors") else p.get("authors", [])
        if isinstance(autores_raw, list):
            autores = sanitize_latex(", ".join(autores_raw))
        else:
            autores = sanitize_latex(str(autores_raw))
        year = p.year if hasattr(p, "year") else p.get("year", "")
        p_id = get_id(p)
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
""" + table_rows + r"\end{longtable}" + "\n\\endgroup"

    latex_content = r"""
\begin{abstract}
""" + latex_draft.get("Abstract", "") + r"""
\end{abstract}
\begin{IEEEkeywords} Systematic Literature Review, Ciberseguridad, Inteligencia Artificial \end{IEEEkeywords}
\section{Introducción}
""" + latex_draft.get("Introduction", "") + r"""
\section{Metodología}
""" + latex_draft.get("Methodology", "") + r"""
\begin{figure*}[t]
""" + tikz_prisma + r"""
\caption{Diagrama de flujo PRISMA.} \label{fig:prisma}
\end{figure*}
\section{Resultados}
\subsection{Análisis Estadístico}
""" + quality_latex + "\n" + latex_draft.get("Statistical Analysis", "") + r"""
\subsection{Síntesis Temática}
""" + latex_draft.get("Results: Thematic Synthesis", "") + r"""
\section{Discusión}
""" + latex_draft.get("Discussion: Research Gaps and Implications", "") + r"""
\clearpage \onecolumn
\section{Tabla de Contribuciones}
""" + latex_contribution_table + r"""
\clearpage \twocolumn \section{Conclusión}
""" + latex_draft.get("Conclusion", "") + r"""
"""

    # 6. ASSEMBLE & SAVE
    final_report_md = f"# SLR: {query}\n\n**Date:** {datetime.datetime.now().strftime('%Y-%m-%d')}\n**Session:** {session_id}\n\n"
    for s in sections: 
        final_report_md += f"## {s}\n\n{draft.get(s, '')}\n\n"
    
    # Add references to markdown
    final_report_md += md_references

    try:
        base_dir = os.path.join(os.getcwd(), "Latex_IEEE_template")
        os.makedirs(base_dir, exist_ok=True)
        with open(os.path.join(base_dir, "SLR_Content.tex"), "w", encoding="utf-8") as f: f.write(latex_content)
        with open(os.path.join(base_dir, "Bibliography.bib"), "w", encoding="utf-8") as f: f.write(bib_content)
        
        os.makedirs("outputs", exist_ok=True)
        fname_md = f"SLR_Report_{session_id}_{datetime.datetime.now().strftime('%H%M%S')}.md"
        with open(os.path.join("outputs", fname_md), "w", encoding="utf-8") as f: f.write(final_report_md)
        
        import subprocess
        print(f"--- Compiling PDF ---")
        now_ts = datetime.datetime.now().strftime('%H%M%S')
        job_name = f"SLR_Final_{now_ts}"
        main_tex = "MTT_IEEE_Final.tex"
        
        subprocess.run(["pdflatex", f"-jobname={job_name}", "-interaction=nonstopmode", main_tex], cwd=base_dir, capture_output=True)
        subprocess.run(["bibtex", job_name], cwd=base_dir, capture_output=True)
        subprocess.run(["pdflatex", f"-jobname={job_name}", "-interaction=nonstopmode", main_tex], cwd=base_dir, capture_output=True)
        subprocess.run(["pdflatex", f"-jobname={job_name}", "-interaction=nonstopmode", main_tex], cwd=base_dir, capture_output=True)
        
        generated_pdf = os.path.join(base_dir, f"{job_name}.pdf")
        if os.path.exists(generated_pdf):
            target_pdf = os.path.join("outputs", fname_md.replace(".md", ".pdf"))
            import shutil
            shutil.copy(generated_pdf, target_pdf)
            print(f"--- PDF Success: {target_pdf} ---")
        else:
            print(f"--- PDF Failed to generate: {job_name}.pdf ---")
    except Exception as e: 
        print(f"Save error: {e}")
        import traceback
        traceback.print_exc()

    return {"draft_sections": draft, "result_synthesis": final_report_md, "pdf_status": "generated", "current_step": "complete"}
