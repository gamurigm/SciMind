"""
Quick test for the new graph_agent with LLMGraphTransformer.
"""
import asyncio
import sys
sys.path.insert(0, ".")

from agents.graph_agent import graph_node, get_graph_stats, get_neo4j_graph

# Sample paper for testing
TEST_PAPER = {
    "title": "Deep Learning for Natural Language Processing: A Survey",
    "authors": ["John Smith", "Jane Doe", "Bob Johnson"],
    "year": 2024,
    "status": "approved",
    "content": """
    This paper presents a comprehensive survey of deep learning techniques for natural language processing (NLP).
    
    We analyze transformer-based models including BERT, GPT, and T5. These models use self-attention mechanisms
    to capture long-range dependencies in text.
    
    Our methodology involves systematic review of 150 papers published between 2018-2024.
    
    Key findings:
    1. Transformer models achieve 95% accuracy on sentiment analysis benchmarks.
    2. BERT outperforms traditional RNN approaches by 12% on named entity recognition.
    3. GPT-4 demonstrates emergent reasoning capabilities not seen in smaller models.
    
    Limitations include high computational costs and potential bias in training data.
    
    The framework proposed, called NLPBench, provides standardized evaluation metrics including
    F1-score, BLEU, and perplexity across multiple datasets like GLUE and SuperGLUE.
    """,
    "categories": ["cs.CL", "cs.AI"]
}

async def test_graph_agent():
    print("=" * 60)
    print("TESTING NEW GRAPH AGENT (LangChain Mode)")
    print("=" * 60)
    
    # Create state with test paper
    state = {
        "papers": [TEST_PAPER],
        "graph_session_id": "test_session_001",
        "reasoning_traces": []
    }
    
    print("\n1. Initializing graph_node...")
    print("DEBUG: Calling graph_node(state)...")
    result = await graph_node(state)
    print(f"\nDEBUG: graph_node(state) returned: {result}")
    
    # Check graph stats
    print("\n2. Checking graph statistics...")
    stats = get_graph_stats()
    print(f"\nGraph Stats:")
    print(f"  Nodes: {stats.get('nodes', {})}")
    print(f"  Relationships: {stats.get('relationships', {})}")
    print(f"  Orphan nodes: {stats.get('orphan_nodes', 0)}")
    
    # Show some actual data
    print("\n3. Sample graph data...")
    try:
        graph = get_neo4j_graph()
        
        # Show papers with summary
        papers = graph.query("MATCH (p:Paper) RETURN p.title as title, p.summary as summary LIMIT 5")
        print("\nPapers in Graph:")
        for p in papers:
            sum_str = (p['summary'][:300] + "...") if p.get('summary') else "None"
            print(f"  - Title: {p['title']}")
            print(f"    Summary: {sum_str}")
        
        # Show relationships with some properties
        rels = graph.query("""
            MATCH (a)-[r]->(b) 
            RETURN 
                labels(a)[0] as from_type, 
                a.id as from_id,
                a.description as from_desc,
                type(r) as rel, 
                labels(b)[0] as to_type,
                b.id as to_id,
                b.description as to_desc
            LIMIT 20
        """)
        print(f"\nRelationships sample (with properties):")
        for r in rels:
            from_info = f"{r['from_type']}({r['from_id']})"
            to_info = f"{r['to_type']}({r['to_id']})"
            print(f"  {from_info:30} --[{r['rel']}]--> {to_info}")
            if r['from_desc']: print(f"    > Origin Desc: {r['from_desc'][:100]}...")
            if r['to_desc']:   print(f"    > Target Desc: {r['to_desc'][:100]}...")
            
    except Exception as e:
        print(f"Error querying graph: {e}")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_graph_agent())
