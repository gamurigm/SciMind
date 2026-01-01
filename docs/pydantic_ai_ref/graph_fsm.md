# Graphs

## Overview
Graphs and finite state machines (FSMs) are a powerful abstraction to model, execute, control and visualize complex workflows.
Pydantic-graph is an async graph and state machine library for Python where nodes and edges are defined using type hints.

## Key Components
- **BaseNode**: Subclasses define nodes for execution. Nodes are generally dataclasses.
- **GraphRunContext**: The context for the graph run, holding state and dependencies.
- **End**: Return value to indicate the graph run should end.
- **Graph**: The execution graph itself, made up of a set of node classes.

## Stateful Graphs
The "state" concept in pydantic-graph provides an optional way to access and mutate an object (often a dataclass or Pydantic model) as nodes run in a graph.

### Example: Vending Machine
```python
from __future__ import annotations
from dataclasses import dataclass
from rich.prompt import Prompt
from pydantic_graph import BaseNode, End, Graph, GraphRunContext

@dataclass
class MachineState:
    user_balance: float = 0.0
    product: str | None = None

@dataclass
class InsertCoin(BaseNode[MachineState]):
    async def run(self, ctx: GraphRunContext[MachineState]) -> CoinsInserted:
        return CoinsInserted(float(Prompt.ask('Insert coins')))

# ... other nodes like CoinsInserted, SelectProduct, Purchase ...

vending_machine_graph = Graph(nodes=[InsertCoin, CoinsInserted, SelectProduct, Purchase])
```

## State Persistence
Allows graph runs to be interrupted and resumed.
- **SimpleStatePersistence**: In-memory, latest snapshot only.
- **FullStatePersistence**: In-memory, list of snapshots.
- **FileStatePersistence**: JSON file-based snapshots.
- **BaseStatePersistence**: ABC for custom implementations (e.g., PostgreSQL).

### Iterating from Persistence
```python
async with count_down_graph.iter_from_persistence(persistence) as run:
    node_or_end = await run.next()
```

## Human In The Loop
State persistence makes it easy to handle user input by pausing the graph and resuming it later.

## Mermaid Diagrams
Generate diagrams using:
- `Graph.mermaid_code()`
- `Graph.mermaid_image()`
- `Graph.mermaid_save()`

Customize with `Edge(label='...')`, `BaseNode.docstring_notes`, and `highlighted_nodes`.
