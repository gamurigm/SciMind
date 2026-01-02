import os
import re
import datetime
import subprocess
import shutil
import uuid
from pathlib import Path
import logging


# Use a specific logger
logger = logging.getLogger("scimind.services.latex")

# editor.py is in app/api/endpoints/ -> parents[3] is SciMind root
# latex_service.py is in app/services/ -> parents[2] is SciMind root
ROOT_DIR = Path(__file__).resolve().parents[2]

# Base template directory (READ-ONLY source - NEVER compile here!)
# All compilations happen in outputs/session_{id}/builds/build_{timestamp}/
BASE_TEMPLATE_PATH = ROOT_DIR / "Latex_IEEE_template"

def _ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def sanitize_markdown_to_latex(text: str) -> str:
    r"""
    Passthrough or very light sanitation for chunks that are purely text.
    Structural LaTeX commands (\section, etc) should NOT be passed here
    if they are already formatted.
    """
    if not text:
        return ""
    # Only do replacements if the text doesn't look like LaTeX already
    if "\\" in text and ("{" in text or "[" in text):
        return text
        
    # Basic conversions for bold and italic
    text = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", text)
    text = re.sub(r"\*(.+?)\*", r"\\textit{\1}", text)
    
    # 3. Headers (## Section -> \subsection{Section})
    # Note: We usually handle sections manually in assembly, but for free-text edits this helps
    text = re.sub(r"^### (.*)$", r"\\subsubsection{\1}", text, flags=re.MULTILINE)
    text = re.sub(r"^## (.*)$", r"\\subsection{\1}", text, flags=re.MULTILINE)
    
    # 4. Images (![Caption](filename.png))
    # We look for standard markdown image syntax
    # Regex explanation: ! [ caption ] ( filename )
    text = re.sub(
        r'!\[(.*?)\]\((.*?)\)', 
        r'\\begin{figure}[h]\n\\centering\n\\includegraphics[width=0.8\\linewidth]{\2}\n\\caption{\1}\n\\end{figure}', 
        text
    )
    
    return text

def setup_build_directory(session_id: str) -> Path:
    """Creates an isolated build directory in builds/ subdirectory with timestamp.
    
    IMPORTANT: Compilations ALWAYS happen in the session-specific build directory,
    NEVER in the base template directory (Latex_IEEE_template/).
    """
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Detect actual session directory (may have graph_ or session_ prefix)
    possible_dirs = [
        f"session_{session_id}",
        f"graph_{session_id}",
        session_id
    ]
    
    session_dir = None
    for d in possible_dirs:
        candidate = ROOT_DIR / "outputs" / d
        if candidate.exists():
            session_dir = candidate
            logger.info(f"Found session directory: {session_dir}")
            break
    
    if session_dir is None:
        # Default to session_ prefix if not found
        session_dir = ROOT_DIR / "outputs" / f"session_{session_id}"
        logger.warning(f"Session directory not found, using default: {session_dir}")
    
    builds_dir = session_dir / "builds"
    build_dir = builds_dir / f"build_{timestamp}"
    
    _ensure_dir(build_dir)
    
    # Copy all files from base template
    if BASE_TEMPLATE_PATH.exists():
        for item in os.listdir(BASE_TEMPLATE_PATH):
            s = BASE_TEMPLATE_PATH / item
            d = build_dir / item
            if s.is_file():
                shutil.copy2(s, d)
    else:
        logger.error(f"Base template not found at {BASE_TEMPLATE_PATH}")

    # Copy any assets (images) from the session output directory
    if session_dir.exists():
        for item in os.listdir(session_dir):
            if item.lower().endswith(('.png', '.jpg', '.jpeg')) and not item.startswith('.'):
                s = session_dir / item
                d = build_dir / item
                if s.is_file():
                    shutil.copy2(s, d)
                    logger.debug(f"Copied asset: {item}")
        
        # Also copy from visualizations subdirectory (PRISMA, charts, etc.)
        viz_dir = session_dir / "visualizations"
        if viz_dir.exists() and viz_dir.is_dir():
            for item in os.listdir(viz_dir):
                if item.lower().endswith(('.png', '.jpg', '.jpeg')) and not item.startswith('.'):
                    s = viz_dir / item
                    d = build_dir / item
                    if s.is_file():
                        shutil.copy2(s, d)
                        logger.debug(f"Copied visualization: {item}")
        
    return build_dir

def cleanup_build_directory(build_dir: Path, keep_pdf: bool = False):
    """Cleans up temporary LaTeX files after compilation."""
    temp_extensions = ['.aux', '.log', '.bbl', '.blg', '.out', '.toc', '.lof', '.lot', '.synctex.gz']
    try:
        for file in build_dir.iterdir():
            if file.is_file():
                if file.suffix in temp_extensions:
                    file.unlink()
                    logger.debug(f"Cleaned up: {file.name}")
                elif not keep_pdf and file.suffix == '.pdf':
                    file.unlink()
        logger.info(f"Cleaned temporary files in {build_dir.name}")
    except Exception as e:
        logger.warning(f"Error cleaning build directory: {e}")

def write_template_files(build_dir: Path, slr_content: str, bib_content: str, title: str, author: str):
    # Replace placeholders in main template
    main_template_path = build_dir / "MTT_IEEE_Final.tex"
    
    if main_template_path.exists():
        with open(main_template_path, "r", encoding="utf-8") as f:
            tpl = f.read()
        
        tpl = tpl.replace("[[TITLE]]", title or "SLR Report")
        tpl = tpl.replace("[[AUTHOR]]", author or "SciMind SLR Generator")
        tpl = tpl.replace("[[THANKS]]", "Manuscript generated by SciMind.")
        tpl = tpl.replace("[[JOURNAL]]", "SciMind SLR")
        tpl = tpl.replace("[[HEADER_TITLE]]", (title or "SLR").upper()[:50])
        
        # write main document with fixed name
        job_main = build_dir / "report.tex"
        with open(job_main, "w", encoding="utf-8") as f:
            f.write(tpl)
            
        # write SLR content and bibliography
        with open(build_dir / "SLR_Content.tex", "w", encoding="utf-8") as f:
            f.write(slr_content)
        with open(build_dir / "Bibliography.bib", "w", encoding="utf-8") as f:
            f.write(bib_content)
            
        return "report.tex"
    return ""

def compile_pdf(job_basename: str, cwd: str) -> str:
    # Run pdflatex and bibtex; be resilient if tools not present
    job_path = os.path.join(cwd, job_basename)
    base_name = os.path.splitext(job_basename)[0]
    pdf_name = os.path.join(cwd, f"{base_name}.pdf")
    
    logger.info(f"Compiling LaTeX in {cwd}...")

    try:
        # 1. pdflatex
        logger.debug(f"Executing: pdflatex -interaction=nonstopmode {job_basename} in {cwd}")
        res = subprocess.run(["pdflatex", "-interaction=nonstopmode", job_basename], cwd=cwd, check=False, capture_output=True)
        
        stdout = res.stdout.decode('utf-8', errors='replace')
        stderr = res.stderr.decode('utf-8', errors='replace')

        if res.returncode != 0:
            logger.error(f"pdflatex failed (code {res.returncode}).\nSTDOUT: {stdout[-1000:]}\nSTDERR: {stderr}")
        
        # 2. bibtex
        logger.debug(f"Executing: bibtex {base_name} in {cwd}")
        bib_res = subprocess.run(["bibtex", base_name], cwd=cwd, check=False, capture_output=True)
        bib_stdout = bib_res.stdout.decode('utf-8', errors='replace')
        bib_stderr = bib_res.stderr.decode('utf-8', errors='replace')
        
        if bib_res.returncode != 0:
             logger.error(f"bibtex failed (code {bib_res.returncode}).\nSTDOUT: {bib_stdout}\nSTDERR: {bib_stderr}")
        else:
             logger.debug(f"bibtex success.\nSTDOUT: {bib_stdout}")

        # 3. pdflatex (twice for refs)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", job_basename], cwd=cwd, check=False, capture_output=True)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", job_basename], cwd=cwd, check=False, capture_output=True)
    except Exception as e:
        logger.error(f"Compilation finished with exceptions (check log): {e}")

    return pdf_name if os.path.exists(pdf_name) else ""

async def generate_and_compile_pdf(session_id: str, title: str, author: str, latex_content: str, bib_content: str) -> dict:
    # 1. Setup isolated environment in builds/
    build_dir = setup_build_directory(session_id)
    
    # 2. Write files
    job_file = write_template_files(build_dir, latex_content, bib_content, title, author)
    if not job_file:
        return {"status": "error", "message": "Template initialization failed."}

    # 3. Compile
    pdf_path = compile_pdf(job_file, cwd=build_dir)
    
    if pdf_path:
        # 4. Copy to FIXED location: outputs/session_id/final_report.pdf
        # Handle graph_ prefix or existing session_ prefix to avoid double prefixing
        if session_id.startswith("graph_") or session_id.startswith("session_"):
            dir_name = session_id
        else:
            dir_name = f"session_{session_id}"
            
        session_dir = ROOT_DIR / "outputs" / dir_name
        session_dir.mkdir(parents=True, exist_ok=True)
        
        target_path = session_dir / "final_report.pdf"
        
        try:
            shutil.copy(pdf_path, target_path)
            logger.info(f"PDF copied to {target_path}")
            
            # 5. Clean up temporary LaTeX files
            cleanup_build_directory(build_dir, keep_pdf=False)
            
            # 6. Store in DB (Async call)
            with open(target_path, "rb") as f:
                content = f.read()
            
            try:
                 from app.repositories.document_repository import document_repo
                 
                 await document_repo.store_pdf(
                     session_id=session_id,
                     filename="final_report.pdf",
                     content=content,
                     url="generated://latex_service"
                 )
                 logger.info("PDF Report stored in DB.")
            except Exception as e:
                logger.warning(f"Could not store generated PDF in DB: {e}")

            return {"status": "ok", "pdf": str(target_path)}
        except Exception as e:
            logger.error(f"Error copying/saving PDF: {e}")
            return {"status": "error", "pdf": ""}
    
    return {"status": "error", "pdf": "", "message": "Compilation failed."}
