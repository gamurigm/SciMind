import os
import asyncio
import asyncpg
import json
from typing import List, Dict, Any
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.embedding_provider import NVIDIAEmbeddingProvider
from dotenv import load_dotenv

load_dotenv()

# Initialize embedding provider
embedding_provider = NVIDIAEmbeddingProvider()

async def ingest_pdfs_to_postgres(data_dir: str):
    """
    Ingests PDF documents from a directory into PostgreSQL for vector search.
    """
    if not os.path.exists(data_dir):
        print(f"Error: Directory {data_dir} not found.")
        return

    # 1. Setup Postgres Connection
    pg_url = os.getenv("POSTGRES_URL")
    if not pg_url:
        print("Error: POSTGRES_URL not set in .env")
        return
    
    print(f"Connecting to database: {pg_url}...")
    try:
        conn = await asyncpg.connect(pg_url)
        print("Connected to PostgreSQL successfully.")
    except Exception as e:
        print(f"Failed to connect to PostgreSQL: {e}")
        return
    
    # 2. Find PDF files (filter for real ones by size > 10KB)
    all_pdf_files = [f for f in os.listdir(data_dir) if f.lower().endswith('.pdf') and os.path.getsize(os.path.join(data_dir, f)) > 10000]
    pdf_files = all_pdf_files[:2] # Limit to 2 for testing
    print(f"Found {len(all_pdf_files)} valid PDF files in {data_dir}. Processing 2 for test.")
    
    # 3. Text Splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )
    
    for pdf_file in pdf_files:
        pdf_path = os.path.join(data_dir, pdf_file)
        print(f"Processing {pdf_file}...")
        
        try:
            loader = PyPDFLoader(pdf_path)
            pages = loader.load()
            chunks = text_splitter.split_documents(pages)
            print(f"  Created {len(chunks)} chunks.")
            
            # Batch process embeddings and ingestion
            for i, chunk in enumerate(chunks):
                content = chunk.page_content
                metadata = getattr(chunk, 'metadata', {})
                title = metadata.get('title') or pdf_file
                
                # Generate embedding using the provider
                embeddings = await embedding_provider.get_embeddings([content], input_type="passage")
                if embeddings:
                    # pgvector via asyncpg requires the vector as a string '[val1,val2,...]' or registered type
                    embedding_str = "[" + ",".join(map(str, embeddings[0])) + "]"
                    
                    # Insert into Postgres
                    await conn.execute(
                        """
                        INSERT INTO doc_sections (url, title, content, metadata, embedding)
                        VALUES ($1, $2, $3, $4, $5)
                        """,
                        pdf_path,
                        title,
                        content,
                        json.dumps(metadata),
                        embedding_str
                    )
            
            print(f"  Successfully indexed {pdf_file}")
            
        except Exception as e:
            print(f"  Error processing {pdf_file}: {e}")
            
    await conn.close()
    print("Ingestion to PostgreSQL complete.")

if __name__ == "__main__":
    # Assuming documents are in 'downloads' or 'data'
    data_path = os.path.join(os.getcwd(), "outputs")
    asyncio.run(ingest_pdfs_to_postgres(data_path))
