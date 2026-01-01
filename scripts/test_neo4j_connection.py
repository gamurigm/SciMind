
import os
import sys
from neo4j import GraphDatabase, basic_auth
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def test_connection():
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    username = os.getenv("NEO4J_USERNAME", "neo4j")
    password = os.getenv("NEO4J_PASSWORD")

    print(f"Testing connection to: {uri}")
    print(f"User: {username}")
    
    if not password:
        print("Error: NEO4J_PASSWORD not found in environment variables.")
        return

    try:
        driver = GraphDatabase.driver(uri, auth=basic_auth(username, password))
        driver.verify_connectivity()
        print("Successfully connected to Neo4j!")
        driver.close()
    except Exception as e:
        print(f"Failed to connect: {e}")
        # Helpful debugging for WSL/Windows issues
        print("\nTroubleshooting tips:")
        print("1. If running in WSL2, ensure you can access 'localhost' from Windows.")
        print("2. Check if Neo4j is actually running in WSL (`sudo service neo4j status` or docker PS).")
        print("3. Ensure 'dbms.default_listen_address=0.0.0.0' is set in neo4j.conf within WSL if using a bridged IP.")

if __name__ == "__main__":
    test_connection()
