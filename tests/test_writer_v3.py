import asyncio
import os
import sys

# Add SciMind to path
sys.path.append(os.path.join(os.getcwd(), "SciMind"))

from agents.writer_agent import writer_node
from schemas import ResearchState, SLRProtocol, Paper, SearchSource, PaperStatus

async def main():
    from schemas import ResearchState, SLRProtocol, Paper, SearchSource, PaperStatus, PRISMAMatrix, PRISMAStage, QualityAssessment, ScreeningDecision
    
    # Mock some papers
    paper1 = Paper(
        id="p1",
        title="Deep Learning for Climate Adaptation",
        url="https://arxiv.org/abs/2409.18574",
        abstract="This paper explores reinforcement learning for flood adaptation in urban environments.",
        authors=["Costa, M.", "Petersen, M."],
        year=2024,
        source=SearchSource.ARXIV,
        status=PaperStatus.APPROVED,
        content="""
        Methodology: We used a deep reinforcement learning agent (PPO) to control flood gates in Copenhagen. 
        Data: 50 years of rainfall records and urban topology.
        Results: The RL approach reduced flood damage by 35% compared to static rules. 
        Table 1: Damage reduction by zone. Zone A: 40%, Zone B: 25%, Zone C: 45%.
        Discussion: The model adapts to changing rainfall intensities predicted for 2050.
        Conclusion: RL is robust for climate adaptation in complex urban environments.
        """,
        quality=QualityAssessment(paper_id="p1", scores={"Q1": 1, "Q2": 1, "Q3": 1, "Q4": 0, "Q5": 1}, total_score=4, normalized_score=0.8, passes_threshold=True),
        screening=ScreeningDecision(paper_id="p1", included=True, score=0.9, reasoning="Directly addresses climate adaptation.")
    )
    
    paper2 = Paper(
        id="p2",
        title="Model-Agnostic Interpretability",
        url="https://arxiv.org/abs/1606.05386",
        abstract="A study on making machine learning models transparent using LIME.",
        authors=["Ribeiro, M.", "Singh, S."],
        year=2016,
        source=SearchSource.ARXIV,
        status=PaperStatus.APPROVED,
        content="""
        Methodology: We propose LIME, which explains individual predictions by learning an interpretable model locally around the prediction.
        Evaluation: Tested on various classifiers (SVM, RF, CNN). 
        Findings: Users trust models more when given LIME explanations. 
        Example: In a flu prediction model, LIME identified the 'sneezing' feature as the primary contributor to a specific prediction.
        Limitations: Computationally expensive for very high-dimensional data.
        """,
        quality=QualityAssessment(paper_id="p2", scores={"Q1": 1, "Q2": 1, "Q3": 1, "Q4": 1, "Q5": 1}, total_score=5, normalized_score=1.0, passes_threshold=True),
        screening=ScreeningDecision(paper_id="p2", included=True, score=0.8, reasoning="Important for model local interpretability.")
    )
    
    protocol = SLRProtocol(
        research_topic="Machine Learning for Climate Change",
        research_title="Applications of AI in Climate Adaptation and Mitigation",
        active_sources=[SearchSource.ARXIV, SearchSource.SCOPUS]
    )
    
    # Mock PRISMA matrix
    prisma = PRISMAMatrix(
        identification=PRISMAStage(name="Identification", count=150),
        duplicates_removed=PRISMAStage(name="Duplicates Removed", count=20),
        screening=PRISMAStage(name="Screening", count=130),
        excluded_screening=PRISMAStage(name="Excluded (Screening)", count=110),
        eligibility=PRISMAStage(name="Eligibility", count=20),
        excluded_eligibility=PRISMAStage(name="Excluded (Eligibility)", count=18),
        included=PRISMAStage(name="Included", count=2)
    )
    
    state = ResearchState(
        protocol=protocol,
        query="Machine Learning for Climate Change",
        sub_questions=["How does RL help in flood adaptation?", "How can we make climate models interpretable?"],
        papers=[paper1, paper2],
        prisma=prisma,
        graph_session_id="test_writing_v4"
    )
    
    # Run writer node
    result = await writer_node(state)
    
    print("\nReport Synthesis Preview (First 500 chars):")
    print(result["result_synthesis"][:500])
    
    print("\nGenerated Sections:")
    for section in result["draft_sections"]:
        print(f"- {section} ({len(result['draft_sections'][section])} chars)")

if __name__ == "__main__":
    asyncio.run(main())
