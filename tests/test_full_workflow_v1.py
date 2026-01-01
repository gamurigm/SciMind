import asyncio
import os
import uuid
from main_graph import create_graph
from schemas import (
    ResearchState, 
    SLRProtocol, 
    ResearchQuestion, 
    QuestionType, 
    InclusionExclusionCriteria, 
    Criterion,
    SearchSource,
    SearchStrategy
)

async def run_full_workflow():
    print("=== SciMind: Full Workflow Test ===")
    
    # 1. Initialize State
    topic = "Impact of Machine Learning on Climate Change Adaptation"
    protocol = SLRProtocol(
        research_topic=topic,
        research_title=f"SLR: {topic}",
        active_sources=[SearchSource.ARXIV, SearchSource.SEMANTIC_SCHOLAR] # Using ArXiv and Semantic Scholar for better coverage
    )
    
    state = ResearchState(
        protocol=protocol,
        query=topic,
        current_step="protocol_definition"
    )
    
    # Create the graph
    app = create_graph(with_checkpointer=True)
    
    # Thread configuration for LangGraph checkpointer
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    
    # 2. Planning Step (Supervisor)
    print("\nPhase 1: Planning...")
    async for event in app.astream(state, config, stream_mode="values"):
        # In stream_mode="values", the event is the full state dict or object
        current_step = event.get("current_step") if isinstance(event, dict) else event.current_step
        if current_step == "awaiting_approval":
            state = event # Save the state where it stopped
            break
            
    plan_md = state.get("plan_markdown") if isinstance(state, dict) else state.plan_markdown
    print(f"Plan Generated: {plan_md[:100]}...")
    
    # 3. Simulate Approval
    print("\nPhase 2: Approving Plan and Executing Search/Processing...")
    
    # Update local state
    if isinstance(state, dict):
        state["plan_approved"] = True
        state["current_step"] = "search"
        # Check if protocol is a dict or object
        protocol = state["protocol"]
        if isinstance(protocol, dict):
            if not protocol.get("search_strategy", {}).get("source_queries"):
                 from schemas import SearchQuery
                 protocol["search_strategy"]["source_queries"] = [
                     {"source": SearchSource.ARXIV, "query_string": topic}
                 ]
        else:
            if not protocol.search_strategy.source_queries:
                 from schemas import SearchQuery
                 protocol.search_strategy.source_queries = [
                     SearchQuery(source=SearchSource.ARXIV, query_string=topic)
                 ]
    else:
        state.plan_approved = True
        state.current_step = "search"
        if not state.protocol.search_strategy.source_queries:
             from schemas import SearchQuery
             state.protocol.search_strategy.source_queries = [
                 SearchQuery(source=SearchSource.ARXIV, query_string=topic)
             ]

    # Persistent update to the checkpoint before resuming
    await app.aupdate_state(config, state)

    # Run the rest of the workflow (passing None to resume from checkpoint)
    try:
        async for event in app.astream(None, config, stream_mode="values"):
            step = event.get("current_step") if isinstance(event, dict) else event.current_step
            print(f"Current Step: {step}")
            if step == "complete":
                state = event
                print("\nWorkflow completed successfully!")
                break
    except Exception as e:
        print(f"Error during workflow execution: {e}")
        import traceback
        traceback.print_exc()

    # 4. Final Result
    # In LangGraph, the return value of the node is merged into the state.
    # writer_agent returns {"draft_sections": draft, "result_synthesis": full_report, "current_step": "complete"}
    # But ResearchState schema doesn't have "result_synthesis" as a top-level field.
    # It will be in the state if it's a dict, but if it's a Pydantic ResearchState, it might be dropped unless added.
    
    # Let's check the report in the file anyway
    print("\nChecking for generated report file...")
    outputs_dir = os.path.join(os.getcwd(), "outputs")
    if os.path.exists(outputs_dir):
        files = [f for f in os.listdir(outputs_dir) if f.startswith("SLR_Report_")]
        if files:
            newest = sorted(files, key=lambda x: os.path.getmtime(os.path.join(outputs_dir, x)))[-1]
            print(f"Final Report found: {newest}")
            with open(os.path.join(outputs_dir, newest), "r", encoding="utf-8") as f:
                content = f.read()
                print("\nReport Preview (500 chars):")
                print(content[:500])
        else:
            print("No report file found in outputs/")
    else:
        print("Outputs directory not found.")

if __name__ == "__main__":
    asyncio.run(run_full_workflow())
