import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

print("Testing imports...")
print("Importing os, uuid, itertools, dotenv, datetime...")
import os
import uuid
import itertools
from dotenv import load_dotenv
from datetime import datetime
print("Done.")

print("Importing ChatOpenAI...")
from langchain_openai import ChatOpenAI
print("Done.")

print("Importing Neo4jGraph...")
from langchain_community.graphs import Neo4jGraph
print("Done.")

print("Importing LLMGraphTransformer from submodule...")
from langchain_experimental.graph_transformers.llm import LLMGraphTransformer
print("Done.")

print("Importing RecursiveCharacterTextSplitter...")
from langchain_text_splitters import RecursiveCharacterTextSplitter
print("Done.")

print("Importing Document...")
from langchain_core.documents import Document
print("Done.")

print("Importing ChatOpenAI...")
from langchain_openai import ChatOpenAI
print("Done.")

print("Importing GraphDatabase from neo4j...")
from neo4j import GraphDatabase
print("Done.")

print("All imports successful!")
