# Análisis de Migración: LangGraph → Pydantic Graph

## Estado Actual (LangGraph)

### Arquitectura Actual
- **Framework**: LangGraph (parte de LangChain)
- **Archivo principal**: `app/core.py`
- **Flujo**: supervisor → search → screener → parser → graph_builder → writer
- **Estado**: `ResearchState` (Pydantic model)
- **Transiciones condicionales**: `should_continue_after_plan()` function

### Estructura Actual
```python
workflow = StateGraph(ResearchState)
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("search", search_node)
# ... más nodos
workflow.add_conditional_edges("supervisor", should_continue_after_plan, {...})
```

## Diseño Propuesto con Pydantic Graph

### Nodos como BaseNode[ResearchState]

```python
@dataclass
class SupervisorNode(BaseNode[ResearchState]):
    async def run(self, ctx: GraphRunContext[ResearchState]) -> SearchNode | End:
        if ctx.state.plan_approved:
            return SearchNode()
        else:
            return End(None)  # Wait for approval

@dataclass
class SearchNode(BaseNode[ResearchState]):
    async def run(self, ctx: GraphRunContext[ResearchState]) -> ScreenerNode:
        # Execute search logic
        return ScreenerNode()

@dataclass
class ScreenerNode(BaseNode[ResearchState]):
    async def run(self, ctx: GraphRunContext[ResearchState]) -> ParserNode:
        # Execute screening logic
        return ParserNode()

@dataclass
class ParserNode(BaseNode[ResearchState]):
    async def run(self, ctx: GraphRunContext[ResearchState]) -> GraphBuilderNode:
        # Execute parsing logic
        return GraphBuilderNode()

@dataclass
class GraphBuilderNode(BaseNode[ResearchState]):
    async def run(self, ctx: GraphRunContext[ResearchState]) -> WriterNode:
        # Execute graph building logic
        return WriterNode()

@dataclass
class WriterNode(BaseNode[ResearchState, None, None]):
    async def run(self, ctx: GraphRunContext[ResearchState]) -> End[None]:
        # Execute writing logic
        return End(None)
```

### Grafo de Ejecución

```python
research_graph = Graph(
    nodes=[
        SupervisorNode,
        SearchNode,
        ScreenerNode,
        ParserNode,
        GraphBuilderNode,
        WriterNode,
    ],
    state_type=ResearchState
)
```

### Visualización Automática

```python
# Generar diagrama del workflow automáticamente
diagram_code = research_graph.mermaid_code(start_node=SupervisorNode())
# Esto genera un diagrama que muestra todo el flujo
```

## Comparación: LangGraph vs Pydantic Graph

### LangGraph (Actual)

**Ventajas:**
- ✅ Maduro y estable
- ✅ Gran comunidad y documentación
- ✅ Integración con LangChain
- ✅ Features avanzadas (checkpointing, streaming)
- ✅ Ya implementado y funcionando

**Desventajas:**
- ❌ Más pesado (más dependencias)
- ❌ Menos type-safe
- ❌ No genera diagramas automáticamente
- ❌ Más configuración necesaria

### Pydantic Graph (Propuesto)

**Ventajas:**
- ✅ Más ligero
- ✅ Type-safe (validación en tiempo de compilación)
- ✅ Genera diagramas automáticamente
- ✅ Python puro, menos dependencias
- ✅ Mejor integración con Pydantic (ya lo usamos)

**Desventajas:**
- ❌ Menos maduro
- ❌ Menos features (no tiene checkpointing avanzado)
- ❌ Curva de aprendizaje (generics avanzados)
- ❌ Menos ejemplos en la comunidad

## Plan de Migración (Opcional Futuro)

### Fase 1: Prueba de Concepto
1. Crear un grafo simple con pydantic-graph
2. Migrar un solo agente (ej: writer) como prueba
3. Comparar performance y facilidad de uso

### Fase 2: Migración Parcial
1. Mantener LangGraph para el flujo principal
2. Usar pydantic-graph para sub-workflows específicos
3. Evaluar beneficios reales

### Fase 3: Migración Completa (Solo si Fase 2 es exitosa)
1. Migrar todos los nodos a pydantic-graph
2. Reemplazar `app/core.py` con implementación pydantic-graph
3. Actualizar tests y documentación

## Recomendación

**Por ahora: NO migrar**

**Razones:**
1. LangGraph ya está funcionando bien
2. La migración sería un esfuerzo significativo
3. Los beneficios no son críticos en este momento
4. Mejor enfocarse en features nuevas

**Cuándo considerar migración:**
- Si LangGraph se vuelve un cuello de botella
- Si necesitamos features específicas de pydantic-graph
- Si queremos reducir dependencias
- Si la generación automática de diagramas se vuelve crítica

## Uso Actual: Solo para Diagramas PRISMA

Por ahora, usamos pydantic-graph **solo para generar diagramas PRISMA**:
- Define la estructura del flujo PRISMA
- Valida que las transiciones sean correctas
- Genera diagramas Mermaid automáticamente
- No ejecuta lógica, solo estructura

Esto nos da los beneficios de pydantic-graph sin el riesgo de migrar todo el sistema.

