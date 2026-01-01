import os
import asyncio
import asyncpg
from dotenv import load_dotenv

load_dotenv()

async def test_conn():
    url = os.getenv("POSTGRES_URL")
    print(f"Testing connection to: {url}")
    try:
        conn = await asyncpg.connect(url)
        print("CONNECTION SUCCESSFUL")
        await conn.close()
    except Exception as e:
        print(f"CONNECTION FAILED: {e}")

if __name__ == "__main__":
    asyncio.run(test_conn())
