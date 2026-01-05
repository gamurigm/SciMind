import asyncio
import time
import logging
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from unittest.mock import MagicMock, patch

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test_async_graph")

async def test_parallel_execution():
    """
    Verifies that GraphService.process_paper runs blocking tasks in parallel
    without blocking the main event loop.
    """
    # 1. Setup Mocks BEFORE imports to prevent real connection attempts
    
    # Mock Neo4j interactions to avoid real connection checks
    with patch("app.repositories.graph_repository.GraphDatabase.driver"), \
         patch("app.repositories.graph_repository.Neo4jGraph"):
        
        # Now we can safely import services
        from app.services.graph_service import graph_service
        from app.repositories.graph_repository import graph_repo
        
        # Inject slow mocks into the service instance
        
        # TEXT SPLITTER
        mock_splitter = MagicMock()
        def slow_split(*args, **kwargs):
            logger.info("  Start slow split...")
            time.sleep(1.0) 
            logger.info("  End slow split")
            return [MagicMock()]
        mock_splitter.create_documents.side_effect = slow_split
        
        # We need to patch where RecursiveCharacterTextSplitter is used or imported
        # But since we can't easily patch the class instantiation inside the method 
        # without patching the class itself in the module:
        
        # TRANSFORMER
        mock_transformer = MagicMock()
        def slow_transform(*args, **kwargs):
            logger.info("  Start slow transform...")
            time.sleep(1.0)
            logger.info("  End slow transform")
            return []
        mock_transformer.convert_to_graph_documents.side_effect = slow_transform
        
        # REPO
        # We need to mock the methods on the repo instance attached to the service
        graph_service.repo = MagicMock() # Replace the real repo with a mock
        def slow_persist(*args, **kwargs):
            logger.info("  Start slow persist...")
            time.sleep(0.5)
            logger.info("  End slow persist")
        graph_service.repo.add_paper_metadata.side_effect = slow_persist
        graph_service.repo.manual_add_graph_documents.side_effect = MagicMock()
        graph_service.repo.connect_entities_to_paper.side_effect = MagicMock()
        
        # Inject the mock transformer
        graph_service.transformer = mock_transformer
        
        # Patch the TextSplitter class used inside process_paper
        with patch("app.services.graph_service.RecursiveCharacterTextSplitter", return_value=mock_splitter):
             
            # 2. Execution
            num_papers = 3
            papers = [{"title": f"Paper {i}", "content": "test content", "year": 2024} for i in range(num_papers)]
            session_id = "test_session"
            
            logger.info(f"Starting processing of {num_papers} papers...")
            logger.info("Expected serial time: ~2.5s per paper * 3 = 7.5s")
            logger.info("Expected parallel time: ~2.5s (plus overhead)")
            
            start_time = time.perf_counter()
            
            # Run concurrently
            tasks = [graph_service.process_paper(p, session_id) for p in papers]
            results = await asyncio.gather(*tasks)
            
            end_time = time.perf_counter()
            total_time = end_time - start_time
            
            logger.info(f"Total execution time: {total_time:.4f}s")
            
            # 3. Verification
            if total_time < 4.0:
                print("SUCCESS: Execution was parallel!")
            else:
                print(f"FAILURE: Execution took {total_time:.2f}s, likely serial.")

if __name__ == "__main__":
    try:
        if sys.platform == 'win32':
             asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        asyncio.run(test_parallel_execution())
    except Exception as e:
        logger.error(f"Test failed with error: {e}", exc_info=True)
