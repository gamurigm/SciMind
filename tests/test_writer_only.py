import asyncio
import os
from agents.writer_agent import writer_node
from app.schemas import ResearchState, Paper, PaperStatus
from dotenv import load_dotenv

load_dotenv()

async def test_writer():
    print('--- Testing Writer Agent Only ---')
    
    # Mock State
    mock_papers = [
        Paper(
            id='p1', title='Deep Learning in Nuclear Medicine', 
            url='http://example.com/1', abstract='The impact of LLMs on nuclear medicine is profound.', 
            authors=['Alberts, I.', 'Mercolli, L.'], year=2023, source='arxiv', status=PaperStatus.APPROVED,
            content='# Deep Learning in Nuclear Medicine\n\nThis paper discusses how LLMs transform diagnosis...'
        ),
        Paper(
            id='p2', title='Transformers vary in efficiency', 
            url='http://example.com/2', abstract='Comparison of transformer architectures.', 
            authors=['Vaswani, A.'], year=2017, source='arxiv', status=PaperStatus.APPROVED,
            content='# Transformers\n\nAttention is all you need...'
        )
    ]
    
    state = {
        'papers': mock_papers,
        'query': 'Impact of LLMs on Science',
        'protocol': {
            'research_topic': 'Generative AI in Medicine',
            'research_questions': [{'id': 'RQ1', 'question': 'How does GenAI affect diagnostics?'}]
        },
        'graph_session_id': 'test_session_123',
        'sub_questions': ['What are the risks?', 'What are the benefits?'],
        'documents': []
    }
    
    print('Starting writer_node...')
    result = await writer_node(state)
    print('\n--- Result ---')
    print(f'Documents created: {len(result.get("documents", []))}')
    for doc in result.get('documents', []):
        print(f'- {doc.title} ({doc.type}): {doc.path}')

if __name__ == '__main__':
    asyncio.run(test_writer())
