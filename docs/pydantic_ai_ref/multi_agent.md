# Multi-Agent Patterns - Pydantic AI

There are roughly five levels of complexity when building applications with Pydantic AI:
1. Single agent workflows
2. Agent delegation — agents using another agent via tools
3. Programmatic agent hand-off — one agent runs, then application code calls another agent
4. Graph based control flow — for complex cases, a graph-based state machine
5. Deep Agents — autonomous agents with planning and delegation

## Agent Delegation
"Agent delegation" refers to the scenario where an agent delegates work to another agent via a tool.

```python
from pydantic_ai import Agent, RunContext, UsageLimits

joke_selection_agent = Agent('openai:gpt-5')
joke_generation_agent = Agent('google-gla:gemini-2.5-flash', output_type=list[str])

@joke_selection_agent.tool
async def joke_factory(ctx: RunContext[None], count: int) -> list[str]:
    r = await joke_generation_agent.run(
        f'Please generate {count} jokes.',
        usage=ctx.usage,
    )
    return r.output
```

## Programmatic Agent Hand-off
Multiple agents are called in succession, with application code deciding which agent to call next.

```python
async def main():
    usage = RunUsage()
    opt_flight_details = await find_flight(usage)
    if opt_flight_details is not None:
        seat_preference = await find_seat(usage)
```
