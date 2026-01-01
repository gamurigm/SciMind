# Function Tools - Pydantic AI

Function tools provide a mechanism for models to perform actions and retrieve extra information.

## Registering Tools
- `@agent.tool`: access to `RunContext`.
- `@agent.tool_plain`: no context needed.
- `tools` argument in `Agent` constructor.

## Example

```python
import random
from pydantic_ai import Agent, RunContext

agent = Agent('google-gla:gemini-2.5-flash', deps_type=str)

@agent.tool_plain
def roll_dice() -> str:
    """Roll a six-sided die and return the result."""
    return str(random.randint(1, 6))

@agent.tool
def get_player_name(ctx: RunContext[str]) -> str:
    """Get the player's name."""
    return ctx.deps
```

## Tool Schema
Pydantic AI extracts the docstring and parameter descriptions to build the JSON schema for the model.
