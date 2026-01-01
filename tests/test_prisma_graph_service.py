"""
Tests for PRISMA Graph Service using pydantic-graph.
"""
import pytest
from app.services.prisma_graph_service import generate_prisma_mermaid, prisma_graph, IdentificationNode

def test_prisma_graph_structure():
    """Test that the PRISMA graph structure is valid."""
    # Verify graph can be created
    assert prisma_graph is not None
    
    # Verify we can generate mermaid code from the graph
    try:
        mermaid_code = prisma_graph.mermaid_code(start_node=IdentificationNode())
        assert mermaid_code is not None
        assert "stateDiagram" in mermaid_code or "mermaid" in mermaid_code.lower()
    except ImportError:
        # pydantic-graph not installed, skip this test
        pytest.skip("pydantic-graph not installed")

def test_generate_prisma_mermaid():
    """Test generating PRISMA Mermaid diagram."""
    prisma_counts = {
        "identification": 100,
        "duplicates_removed": 10,
        "screening": 90,
        "excluded_screening": 20,
        "eligibility": 70,
        "excluded_eligibility": 15,
        "included": 55,
    }
    
    mermaid = generate_prisma_mermaid(prisma_counts)
    
    # Verify it's a valid Mermaid diagram
    assert "```mermaid" in mermaid
    assert "flowchart TD" in mermaid
    assert "subgraph Identification" in mermaid
    assert "subgraph Screening" in mermaid
    assert "subgraph Eligibility" in mermaid
    assert "subgraph Included" in mermaid
    
    # Verify counts are included
    assert "n = 100" in mermaid  # identification
    assert "n = 55" in mermaid   # included
    
    # Verify styling
    assert "style" in mermaid

def test_generate_prisma_mermaid_empty_counts():
    """Test with empty counts."""
    mermaid = generate_prisma_mermaid({})
    
    assert "```mermaid" in mermaid
    assert "n = 0" in mermaid  # Should have default 0 counts

