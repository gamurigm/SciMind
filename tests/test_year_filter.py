import asyncio
import os
from agents.writer_agent import writer_node
from app.schemas import Paper, PaperStatus
from dotenv import load_dotenv

load_dotenv()

async def test_writer_with_year_filter():
    print('--- Testing Writer Agent with Year Filter & Mermaid ---')
    
    # Mock Papers with different years
    # Current year 2025: Allowed range 2021-2025
    mock_papers = [
        Paper(
            id='p1', title='Recent Study on LLMs 2024', 
            url='http://example.com/1', abstract='Very recent study on LLMs.', 
            authors=['Smith, J.'], year=2024, source='arxiv', status=PaperStatus.APPROVED,
            content='Content of 2024 paper.'
        ),
        Paper(
            id='p2', title='Old Transformer Paper 2017', 
            url='http://example.com/2', abstract='Old transformer architecture.', 
            authors=['Vaswani, A.'], year=2017, source='arxiv', status=PaperStatus.APPROVED,
            content='Content of 2017 paper (should be filtered out).'
        ),
        Paper(
            id='p3', title='Future Study 2023', 
            url='http://example.com/3', abstract='LLMs in medical imaging.', 
            authors=['Garcia, M.'], year=2023, source='arxiv', status=PaperStatus.APPROVED,
            content='Content of 2023 paper.'
        ),
        Paper(
            id='p4', title='Edge Case 2021', 
            url='http://example.com/4', abstract='Transition to modern LLMs.', 
            authors=['Brown, L.'], year=2021, source='arxiv', status=PaperStatus.APPROVED,
            content='Content of 2021 paper (should be included).'
        ),
        Paper(
            id='p5', title='Borderline 2020', 
            url='http://example.com/5', abstract='Deep learning basics.', 
            authors=['Wilson, K.'], year=2020, source='arxiv', status=PaperStatus.APPROVED,
            content='Content of 2020 paper (should be filtered out).'
        )
    ]
    
    state = {
        'papers': mock_papers,
        'query': 'LLMs in Engineering 2025',
        'protocol': {
            'research_topic': 'LLM Applications',
            'research_questions': [{'id': 'RQ1', 'question': 'What are the current trends?'}]
        },
        'prisma': {
            'identification': {'name': 'Identification', 'count': 50},
            'duplicates_removed': {'name': 'Duplicates Removed', 'count': 10},
            'screening': {'name': 'Screening', 'count': 40},
            'excluded_screening': {'name': 'Excluded', 'count': 20},
            'eligibility': {'name': 'Eligibility', 'count': 20},
            'excluded_eligibility': {'name': 'Excluded Eligibility', 'count': 10},
            'included': {'name': 'Included', 'count': 10} # Original count
        },
        'graph_session_id': 'test_year_filter_session',
        'sub_questions': ['Recent trends in 2024', 'What to expect in 2025?'],
        'documents': []
    }
    
    print('Starting writer_node to verify year filtering (Expected: 3 papers included)...')
    result = await writer_node(state)
    print('\n--- Result ---')
    print(f'Documents created: {len(result.get("documents", []))}')
    for doc in result.get('documents', []):
        print(f'- {doc.title} ({doc.type}): {doc.path}')
        
    # Check output directory for visualization
    viz_path = os.path.join('outputs', 'test_year_filter_session', 'visualizations', 'yearly_trend.png')
    if os.path.exists(viz_path):
        print(f'Visualization created at: {viz_path}')
    else:
        print('Warning: Visualization NOT found at expected path.')

if __name__ == '__main__':
    asyncio.run(test_writer_with_year_filter())
