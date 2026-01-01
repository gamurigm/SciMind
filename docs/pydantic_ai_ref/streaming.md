# Stream markdown - Pydantic AI

This example shows how to stream markdown from an agent, using the [rich](https://github.com/Textualize/rich) library to highlight the output in the terminal.

## Demonstrates:
- streaming text responses

## Example Code

```python
"""This example shows how to stream markdown from an agent, using the `rich` library to display the markdown.
"""
import asyncio
import os
import logfire
from rich.console import Console, ConsoleOptions, RenderResult
from rich.live import Live
from rich.markdown import CodeBlock, Markdown
from rich.syntax import Syntax
from rich.text import Text
from pydantic_ai import Agent
from pydantic_ai.models import KnownModelName

agent = Agent()

async def main():
    console = Console()
    prompt = 'Show me a short example of using Pydantic.'
    console.log(f'Asking: {prompt}...', style='cyan')
    
    with Live('', console=console, vertical_overflow='visible') as live:
        async with agent.run_stream(prompt) as result:
            async for message in result.stream_output():
                live.update(Markdown(message))
            console.log(result.usage())

if __name__ == '__main__':
    asyncio.run(main())
```
