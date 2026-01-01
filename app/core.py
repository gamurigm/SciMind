from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Optional, Any
try:
    from app.schemas import ResearchState
except ImportError:
    from .schemas import ResearchState

# Import ASYNC agents
from agents.supervisor_agent import supervisor_node
from agents.search_agent import search_node
from agents.screener_agent import screener_node
from agents.parser_agent import parser_node
from agents.writer_agent import writer_node
from agents.graph_agent import graph_node

# Conditional edge logic (can remain sync or async)
def should_continue_after_plan(state: Any):
    if isinstance(state, dict):
        approved = state.get("plan_approved")
    else:
        approved = state.plan_approved
        
    if approved:
        return "search"
    return "__interrupt__"

def create_planning_only_graph():
    """
    Creates a graph that runs ONLY the supervisor planning step.
    Used by the /plan endpoint.
    """
    # Use ResearchState schema if possible, or dict for flexibility but strict validation via agents logic
    # LangGraph prefers we pass the state schema to StateGraph
    workflow = StateGraph(ResearchState) # Pydantic ResearchState from schemas.py
    
    workflow.add_node("supervisor", supervisor_node)
    workflow.set_entry_point("supervisor")
    workflow.add_edge("supervisor", END)
    
    return workflow.compile()


def create_execution_graph():
    """
    Creates a graph that runs from search onwards (after plan is approved).
    Used by the /execute endpoint.
    All nodes are now natively ASYNC.
    """
    workflow = StateGraph(ResearchState) # Using Pydantic Model
    
    workflow.add_node("search", search_node)
    workflow.add_node("screener", screener_node)
    workflow.add_node("parser", parser_node)
    
    # Real async Graphiti node
    workflow.add_node("graph_builder", graph_node)

    workflow.add_node("writer", writer_node)
    
    workflow.set_entry_point("search")
    
    workflow.add_edge("search", "screener")
    workflow.add_edge("screener", "parser")
    workflow.add_edge("parser", "graph_builder")
    workflow.add_edge("graph_builder", "writer")
    workflow.add_edge("writer", END)
    
    return workflow.compile()


def create_graph(with_checkpointer: bool = True):
    """
    Complete Graph (Plan + Execute).
    Uses conditional edges to pause for user approval.
    """
    workflow = StateGraph(ResearchState)
    
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("search", search_node)
    workflow.add_node("screener", screener_node)
    workflow.add_node("parser", parser_node)
    
    # Real async Graphiti node
    workflow.add_node("graph_builder", graph_node)
    
    workflow.add_node("writer", writer_node)
    
    workflow.set_entry_point("supervisor")
    
    workflow.add_conditional_edges(
        "supervisor",
        should_continue_after_plan,
        {
            "search": "search",
            "__interrupt__": END
        }
    )
    
    workflow.add_edge("search", "screener")
    workflow.add_edge("screener", "parser")
    workflow.add_edge("parser", "graph_builder")
    workflow.add_edge("graph_builder", "writer")
    workflow.add_edge("writer", END)
    
    if with_checkpointer:
        from langgraph.checkpoint.memory import MemorySaver
        memory = MemorySaver()
        return workflow.compile(checkpointer=memory)
    
    return workflow.compile()
