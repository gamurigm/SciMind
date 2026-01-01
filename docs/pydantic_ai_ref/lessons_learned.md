# Pydantic AI Lessons Learned

Following the scraping of the documentation, here are the key takeaways for SciMind's architecture.

## 1. Advanced RAG Patterns
- **Vector Search**: Use `pgvector` with `asyncpg` for seamless PostgreSQL integration. The `<->` operator in SQL is efficient for L2 distance.
- **Context Management**: Tools should return structured markdown to the agent to maintain high-quality context.

## 2. Multi-Agent & Delegation
- **Shared Usage**: When an agent delegates to another via a tool, pass `usage=ctx.usage` to maintain consistent usage tracking across the multi-agent system.
- **Hand-off**: Prefer programmatic hand-offs for simple sequential tasks and Graphs for cyclic or state-heavy workflows.

## 3. Stateful Workflows (Graphs)
- **Persistence**: Implementing `BaseStatePersistence` is essential for long-running SLR tasks. This allows "pausing" the process for human review (Human-in-the-loop).
- **Visualization**: Use `Graph.mermaid_code()` to provide users with a visual representation of the SLR generation process in the UI.

## 4. Streaming Performance
- Use `agent.run_stream` for all long-running generation tasks to improve perceived performance in the React frontend.

## 5. Tooling Best Practices
- Use `@agent.tool` for any tool that requires access to database pools (via `deps`).
- Ensure all tool docstrings are descriptive, as they define the LLM's interface.
