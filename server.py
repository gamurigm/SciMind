"""
SciMind API Server - v3 Refactored
Modular architecture using Repository, Service, and Router patterns.
"""
import sys
import asyncio
import logging
import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logfire

# Repositories & Services
from app.repositories.session_repository import session_repo

# Routers
from app.api.endpoints.protocol import router as protocol_router
from app.api.endpoints.search import router as search_router
from app.api.endpoints.graph import router as graph_router
from app.api.endpoints.sessions import router as sessions_router
from app.api.endpoints.rag import router as rag_router
from app.api.endpoints.artifacts import router as artifacts_router
from app.api.endpoints.editor import router as editor_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/server_debug.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("scimind")

# Configure Logfire
logfire.configure(send_to_logfire='if-token-present')
logfire.instrument_asyncpg() 
# Attempt to instrument pydantic-ai if available
try:
    logfire.instrument_pydantic() # Base Pydantic
    logfire.instrument_pydantic_ai() # PydanticAI integration
except Exception as e:
    logger.warning(f"Logfire Pydantic instrumentation warning: {e}")

# Fix for Windows Event Loop issues
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("=== Initializing SciMind API v3 - Refactored Architecture ===")
    yield
    print("Shutting down SciMind API")
    session_repo.save_all()

app = FastAPI(
    lifespan=lifespan,
    title="SciMind API",
    description="AI-powered Systematic Literature Review with Modular Refactoring",
    version="3.1.0"
)

logfire.instrument_fastapi(app)

# Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    response = await call_next(request)
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173", # Vite default
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static Files
os.makedirs("outputs", exist_ok=True)
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

# Include Modular Routers
app.include_router(protocol_router)
app.include_router(search_router)
app.include_router(graph_router)
app.include_router(sessions_router)
app.include_router(rag_router)
app.include_router(artifacts_router)
app.include_router(editor_router)

@app.get("/")
def root():
    return {
        "status": "SciMind API v3 (Refactored) is running",
        "patterns_implemented": [
            "Repository Pattern (Session Persistence)",
            "Service Layer (Business Logic Coordination)",
            "Factory Pattern (Model Client Creation)",
            "FastAPI Router Modularization"
        ]
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
