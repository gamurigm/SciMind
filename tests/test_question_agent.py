"""Test the Question Improver Agent directly"""
import asyncio
import os
import sys

# Add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

async def test_improve():
    from agents.question_improver_agent import improve_questions
    
    questions = [
        "Cuales son los principales algoritmos de ML para deteccion de intrusiones?",
        "Que datasets se usan para entrenar modelos?"
    ]
    topic = "Machine Learning para deteccion de intrusiones en redes IoT"
    
    print(f"Testing with topic: {topic}")
    print(f"Questions: {questions}")
    print("-" * 50)
    
    try:
        result = await improve_questions(questions, topic)
        print("SUCCESS!")
        print(f"Improved questions: {len(result.improved_questions)}")
        for q in result.improved_questions:
            print(f"\n  Original: {q.original}")
            print(f"  Improved: {q.improved}")
            print(f"  Keywords: {q.keywords_extracted}")
        print(f"\nSuggested secondary: {result.suggested_secondary_questions}")
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_improve())
