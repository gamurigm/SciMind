
import asyncio
import os
import sys
from pathlib import Path

# Add root to sys.path
sys.path.append(str(Path(__file__).parent))

from agents.question_improver_agent import improve_questions

async def test():
    questions = ["What is the impact of AI in medicine?", "How to use transformer models?"]
    topic = "AI in Medicine"
    result = await improve_questions(questions, topic)
    print("RESULT TYPE:", type(result))
    print("IMPROVED QUESTIONS TYPE:", type(result.improved_questions))
    if len(result.improved_questions) > 0:
        print("FIRST ITEM TYPE:", type(result.improved_questions[0]))
        print("FIRST ITEM DUMP:", result.improved_questions[0].model_dump())

if __name__ == "__main__":
    asyncio.run(test())
