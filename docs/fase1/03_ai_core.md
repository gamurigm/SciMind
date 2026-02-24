
# 3. Núcleo de IA y Agentes

SciMind se distingue por su integración profunda con **NVIDIA NIM** y su orquestación mediante **LangGraph**.

## 4. Agentes y NVIDIA NIM (NVIDIA Inference Microservices)

### 4.1 Configuración de Modelos (`nim_client.py`)
El sistema no depende de un solo modelo. Utiliza una estrategia de "Modelo Correcto para la Tarea Correcta":
-   **Thinking (Razonamiento)**: `qwen/qwen3-next-80b-a3b-thinking`. Usado para planificar y descomponer preguntas complejas.
-   **Writing (Escritura)**: `meta/llama-3.1-405b-instruct`. Un modelo masivo capaz de generar prosa académica de alta calidad.
-   **Screening (Filtrado)**: `meta/llama-3.1-8b-instruct`. Modelo ligero y rápido para evaluar miles de abstracts en segundos.
-   **Parsing (Extracción)**: `nvidia/nemotron-parse`. Especializado en extraer estructuras JSON limpias de texto desordenado.
-   **Embedding**: `nvidia/llama-3.2-nemoretriever-300m-embed-v2`. Genera representaciones vectoriales de alta calidad para la búsqueda semántica.

### 4.2 Agentes Principales
1.  **Graph Agent (`agents/graph_agent.py`)**:
    -   Construye el Grafo de Conocimiento.
    -   Usa `asyncio.Semaphore(10)` para procesar 10 papers en paralelo, maximizando el throughput sin saturar la API de NVIDIA.
    -   Utiliza `LLMGraphTransformer` de LangChain para convertir texto en nodos y aristas (e.g., `(Paper A)-[USES_METHOD]->(Transformer)`).
2.  **Screener Agent**: Clasifica papers como "Aprobado" o "Rechazado" con justificación, basado en los criterios del protocolo.
3.  **Writer Agent**: Redacta el paper final sección por sección, consultando tanto el Grafo como la Base Vectorial (RAG Híbrido).

## 10. Mapeo Completo de Modelos

| Agente / Componente | Modelo NVIDIA NIM | Rol y Justificación |
| :--- | :--- | :--- |
| **Screener Agent** | `meta/llama-3.1-8b-instruct` | **Velocidad**. Filtrado rápido y barato. |
| **Graph Agent** | `meta/llama-3.1-405b` | **Precisión**. Extracción de entidades compleja. |
| **Writer Agent** | `meta/llama-3.1-405b` | **Calidad**. Redacción prosaica. |
| **Search Agent** | `qwen/qwen3-80b` | **Razonamiento**. Planificación y desglose. |

## 11. Workflow de Agentes (Flujo Completo)

Diagrama de flujo generado por LangGraph que muestra la ejecución real.

```mermaid
graph TD
    __start__([Start])
    supervisor(supervisor)
    search(search)
    screener(screener)
    parser(parser)
    graph_builder(graph_builder)
    writer(writer)
    __end__([End])

    __start__ --> supervisor
    supervisor -.-> search
    supervisor -.-> __end__
    search --> screener
    screener --> parser
    parser --> graph_builder
    graph_builder --> writer
    writer --> __end__

    classDef default fill:#f2f0ff,stroke:#333,stroke-width:1px
    classDef first fill:#b9f6ca,stroke:#00c853
    classDef last fill:#ff8a80,stroke:#d50000
    class __start__ first
    class __end__ last
```

## 13. Orquestación con LangGraph

SciMind utiliza **LangGraph** para gestionar el flujo de ejecución de los agentes.

### 13.1 Grafo de Estados (StateGraph)
La lógica central se define en `app/core_legacy.py` mediante un `StateGraph` tipado con Pydantic.

```python
# Definición del flujo en código (Simplificado)
workflow = StateGraph(ResearchState)

# Nodos (Agentes)
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("search", search_node)
workflow.add_node("screener", screener_node)
workflow.add_node("graph_builder", graph_node)
workflow.add_node("writer", writer_node)

# Aristas (Flujo)
workflow.add_conditional_edges("supervisor", should_continue_after_plan)
workflow.add_edge("search", "screener")
workflow.add_edge("screener", "graph_builder")
workflow.add_edge("graph_builder", "writer")
```
