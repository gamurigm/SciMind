"""Test the Search Query Generator Agent directly"""
import asyncio
import os
import sys

# Add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

async def test_search_generation():
    from agents.search_query_generator_agent import generate_search_queries
    
    questions = [
        "What are the main ML algorithms for intrusion detection in IoT?",
        "Which datasets are used for benchmarking?"
    ]
    topic = "Machine Learning for IoT Intrusion Detection"
    
    print(f"Testing with topic: {topic}")
    print("-" * 50)
    
    try:
        result = await generate_search_queries(topic, questions)
        print("\nSUCCESS! Generated Query Strategy:")
        print(f"Base Boolean Query: {result.base_boolean_query}")
        
        print("\n--- Terms ---")
        print(f"Primary: {result.terms.primary_terms}")
        print(f"Synonyms: {result.terms.synonyms}")
        print(f"Excluded: {result.terms.excluded_terms}")
        
        print("\n--- Source Queries ---")
        for q in result.queries:
            print(f"\nSOURCE: {q.source.upper()}")
            print(f"Query: {q.query}")
            print(f"Explanation: {q.explanation}")
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_search_generation())
