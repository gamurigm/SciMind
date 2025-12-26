"""
SciMind Main Graph - v2 with Human-in-the-Loop and Knowledge Graph
"""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Annotated, List, Dict, Literal
import operator

from .schemas import ResearchState

# Routing function for Human-in-the-Loop
def should_continue_after_plan(state: dict) -> Literal["search", "__interrupt__"]:
    """
    Determines if we should continue to search or wait for user approval.
    Returns "__interrupt__" to pause and wait for user input.
    """
    if state.get("plan_approved", False):
        return "search"
    # Return to interrupt - the API will handle resumption
    return "__interrupt__"


def create_graph(with_checkpointer: bool = True):
    """
    Creates the SciMind research workflow graph.
    
    Args:
        with_checkpointer: If True, enables state persistence for HitL workflow.
    """
    workflow = StateGraph(dict)
    
    # Import agents
    from .agents.supervisor_agent import supervisor_node
    from .agents.search_agent import search_node
    from .agents.screener_agent import screener_node
    from .agents.parser_agent import parser_node
    from .agents.writer_agent import writer_node
    
    # Import graph agent (async, but we wrap it for sync usage)
    import asyncio
    from .agents.graph_agent import graph_node
    
    def graph_node_sync(state: dict) -> dict:
        """Synchronous wrapper for the async graph_node."""
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If we're already in an async context, use run_until_complete won't work
                # Create a new loop in a thread or use asyncio.run in a new thread
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, graph_node(state))
                    return future.result()
            else:
                return loop.run_until_complete(graph_node(state))
        except RuntimeError:
            return asyncio.run(graph_node(state))
    
    # Add Nodes
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("search", search_node)
    workflow.add_node("screener", screener_node)
    workflow.add_node("parser", parser_node)
    workflow.add_node("graph_builder", graph_node_sync)  # NEW: Knowledge Graph node
    workflow.add_node("writer", writer_node)
    
    # Define Flow with Human-in-the-Loop
    workflow.set_entry_point("supervisor")
    
    # Conditional edge after supervisor for plan approval
    workflow.add_conditional_edges(
        "supervisor",
        should_continue_after_plan,
        {
            "search": "search",
            "__interrupt__": END  # Pauses here, API can resume with approved state
        }
    )
    
    # Linear flow after approval
    workflow.add_edge("search", "screener")
    workflow.add_edge("screener", "parser")
    workflow.add_edge("parser", "graph_builder")  # NEW: Build graph after parsing
    workflow.add_edge("graph_builder", "writer")
    workflow.add_edge("writer", END)
    
    # Compile with or without checkpointer
    if with_checkpointer:
        checkpointer = MemorySaver()
        app = workflow.compile(checkpointer=checkpointer)
    else:
        app = workflow.compile()
    
    return app


def create_planning_only_graph():
    """
    Creates a graph that ONLY runs the supervisor (for plan generation).
    Used by the /plan endpoint.
    """
    workflow = StateGraph(dict)
    
    from .agents.supervisor_agent import supervisor_node
    
    workflow.add_node("supervisor", supervisor_node)
    workflow.set_entry_point("supervisor")
    workflow.add_edge("supervisor", END)
    
    return workflow.compile()


def create_execution_graph():
    """
    Creates a graph that runs from search onwards (after plan is approved).
    Used by the /execute endpoint.
    """
    workflow = StateGraph(dict)
    
    from .agents.search_agent import search_node
    from .agents.screener_agent import screener_node
    from .agents.parser_agent import parser_node
    from .agents.writer_agent import writer_node
    
    import asyncio
    from .agents.graph_agent import graph_node
    
    def graph_node_sync(state: dict) -> dict:
        try:
            return asyncio.run(graph_node(state))
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                return loop.run_until_complete(graph_node(state))
            finally:
                loop.close()
    
    workflow.add_node("search", search_node)
    workflow.add_node("screener", screener_node)
    workflow.add_node("parser", parser_node)
    workflow.add_node("graph_builder", graph_node_sync)
    workflow.add_node("writer", writer_node)
    
    workflow.set_entry_point("search")
    workflow.add_edge("search", "screener")
    workflow.add_edge("screener", "parser")
    workflow.add_edge("parser", "graph_builder")
    workflow.add_edge("graph_builder", "writer")
    workflow.add_edge("writer", END)
    
    return workflow.compile()


if __name__ == "__main__":
    print("--- Starting SciMind Graph (v2) ---")
    
    # For testing, run the planning-only graph
    planning_graph = create_planning_only_graph()
    
    initial_state = {
        "query": "Deep Learning applications in Climate Change",
        "sub_questions": [], 
        "papers": [],
        "draft_sections": {},
        "current_step": "planning",
        "plan_approved": False,
        "plan_markdown": "",
        "user_feedback": None,
        "graph_session_id": None
    }
    
    # Step 1: Generate plan
    plan_result = planning_graph.invoke(initial_state)
    
    print("\n=== Generated Plan ===")
    print(plan_result.get("plan_markdown", "No plan generated"))
    print("\n[In a real scenario, user would review and approve here]")
    
    # Step 2: Simulate approval and execute
    plan_result["plan_approved"] = True
    
    execution_graph = create_execution_graph()
    final_state = execution_graph.invoke(plan_result)
    
    print("\n\n=== Final Result ===")
    draft = final_state.get("draft_sections", {})
    for section, content in draft.items():
        print(f"\n[{section}]\n{content[:200]}...\n")
