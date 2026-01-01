"""
Utility to clear Neo4j database or specific sessions.
Non-interactive version for automation.
"""
import os
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

def clear_all():
    print(f"Connecting to {NEO4J_URI}...")
    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        
        with driver.session() as session:
            print("Executing: MATCH (n) DETACH DELETE n")
            result = session.run("MATCH (n) DETACH DELETE n")
            summary = result.consume()
            print(f"Deleted {summary.counters.nodes_deleted} nodes and {summary.counters.relationships_deleted} relationships.")
            
        driver.close()
        print("Database cleared.")
    except Exception as e:
        print(f"ERROR: Could not clear Neo4j: {e}")

if __name__ == "__main__":
    clear_all()
