from neo4j import GraphDatabase
import os
import sys

# Default params matching graph_agent.py
URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
USER = os.getenv("NEO4J_USER", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

print(f"Testing connection to {URI} with user {USER}...")

try:
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    driver.verify_connectivity()
    print("SUCCESS: Neo4j is up and accepting connections.")
    driver.close()
except Exception as e:
    print(f"FAILURE: Could not connect to Neo4j. Error: {e}")
    sys.exit(1)
