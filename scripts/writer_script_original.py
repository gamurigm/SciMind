import asyncio
import os
import sys
import datetime
import re

# Add SciMind to path
sys.path.append(os.getcwd())

from agents.writer_agent import writer_node
from schemas import ResearchState, SLRProtocol, Paper, SearchSource, PaperStatus, PRISMAMatrix, PRISMAStage, QualityAssessment

async def main():
    # Use the most recent MD file to extract papers
    md_file = r"c:\Users\gamur\OneDrive - UNIVERSIDAD DE LAS FUERZAS ARMADAS ESPE\SciMind\SciMind\outputs\SLR_Report_graph_slr_304de0a9ab39_094739.md"
    if not os.path.exists(md_file):
        print(f"Error: File {md_file} not found")
        return

    with open(md_file, "r", encoding="utf-8") as f:
        md_content = f.read()

    # Pattern for older format: - Authors (Year). *Title*. Source. [Link](URL)
    ref_pattern = re.compile(r"[-*]\s+(.*?)\s+\((\d{4}|n\.d\.)\)\.\s+\*(.*?)\*\.\s+(.*?)\.\s+\[Link\]\((.*?)\)")
    matches = ref_pattern.findall(md_content)
    
    if not matches:
        # Try newer format: 1. Authors (Year). *Title*. [Link](URL)
        ref_pattern = re.compile(r"\d+\.\s+(.*?)\s+\((\d{4}|n\.d\.)\)\.\s+\*(.*?)\*\.\s+\[Link\]\((.*?)\)")
        matches = ref_pattern.findall(md_content)
        # Re-map matches to always have 5 groups (mock source if missing)
        matches = [(m[0], m[1], m[2], "Unknown", m[3]) for m in matches]

    print(f"Found {len(matches)} papers in markdown.")
    
    papers = []
    for i, m in enumerate(matches):
        authors_str, year_str, title, source_str, url = m
        year = int(year_str) if year_str.isdigit() else 2024
        
        p = Paper(
            id=f"paper_{i+1}",
            title=title,
            url=url,
            abstract="Summary from previous review...", 
            authors=authors_str.split(", "),
            year=year,
            source=SearchSource.ARXIV,
            status=PaperStatus.APPROVED,
            content=f"Title: {title}. Authors: {authors_str}. Year: {year}."
        )
        p.quality = QualityAssessment(paper_id=p.id, scores={"Q1": 1, "Q2": 1, "Q3": 1, "Q4": 1, "Q5": 1}, total_score=5, normalized_score=1.0, passes_threshold=True)
        papers.append(p)

    if not papers:
        print("No papers found. Aborting.")
        return

    protocol = SLRProtocol(
        research_topic="Ciberseguridad e IA",
        research_title="Systematic Literature Review: Artificial Intelligence in Cybersecurity (2020-2025)",
        active_sources=[SearchSource.ARXIV, SearchSource.GOOGLE_SCHOLAR, SearchSource.SEMANTIC_SCHOLAR]
    )
    
    prisma = PRISMAMatrix(
        identification=PRISMAStage(name="Identification", count=60),
        duplicates_removed=PRISMAStage(name="Duplicates Removed", count=5),
        screening=PRISMAStage(name="Screening", count=55),
        excluded_screening=PRISMAStage(name="Excluded (Screening)", count=7),
        eligibility=PRISMAStage(name="Eligibility", count=48),
        excluded_eligibility=PRISMAStage(name="Excluded (Eligibility)", count=0),
        included=PRISMAStage(name="Included", count=len(papers))
    )
    
    state = ResearchState(
        protocol=protocol,
        query="Ciberseguridad e IA",
        sub_questions=["How is AI being applied in cybersecurity?", "What are the key challenges?", "What are the emerging trends?"],
        papers=papers,
        prisma=prisma,
        graph_session_id="graph_slr_final_fix"
    )
    
    print(f"Running writer node for {len(papers)} papers...")
    result = await writer_node(state)
    print(f"Result Status: {result.get('pdf_status')}")

if __name__ == "__main__":
    asyncio.run(main())
