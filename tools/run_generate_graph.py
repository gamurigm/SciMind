import asyncio
import traceback
import sys
import os
# Ensure project root is on sys.path so `app` package can be imported when running this script
sys.path.insert(0, os.getcwd())
from app.services.research_service import research_service

async def run():
    try:
        res = await research_service.generate_knowledge_graph('slr_566e5ec8')
        print('RESULT:', res)
    except Exception as e:
        traceback.print_exc()

if __name__ == '__main__':
    asyncio.run(run())
