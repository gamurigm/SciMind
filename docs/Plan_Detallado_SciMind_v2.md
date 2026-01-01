# Plan Maestro de Desarrollo: SciMind (Sistema de Revisión Sistemática de Literatura Multi-Agente)

Este documento detalla la arquitectura, selección de modelos y plan de implementación para **SciMind**, un sistema avanzado de agentes autónomos para la realización de Revisiones Sistemáticas de Literatura (SLR).

## 1. Análisis de Recursos Existentes (`researchApp`)

Basado en el análisis preliminar de los directorios en `researchApp`, hemos identificado patrones clave a integrar:

*   **`gpt-researcher`**: Patrón de "Investigador" que divide una pregunta compleja en sub-preguntas de búsqueda. Adoptaremos su estrategia de *búsqueda iterativa* y *agregación de contextos*.
*   **`AgentX-Papers`**: Enfoque específico en dominios académicos.
*   **`open_deep_research`**: Metodología de investigación profunda recursiva.

**Conclusión para SciMind**: No reinvetaremos la rueda. Usaremos **LangGraph** para orquestar un flujo que imite la robustez de `gpt-researcher` pero con modelos especializados de **NVIDIA NIM** para cada etapa.

---

## 2. Estrategia de Modelos (NVIDIA NIM) - Selección Exacta

Hemos asignado roles estrictos a los 4 modelos seleccionados por el usuario para maximizar sus capacidades arquitectónicas:

| Rol del Agente | Modelo Asignado | Justificación y Función |
| :--- | :--- | :--- |
| **Cerebro (Thinking Engine)** | **Qwen3-Next-80B-A3B-Thinking** | **Planificación y Razonamiento**. Usaremos su capacidad de "pensamiento" (CoT) para orquestar la investigación, descomponer preguntas complejas y evaluar caminos lógicos intencionales. |
| **Parser Estructural** | **nemotron-parse** | **Identificación de Estructura**. Herramienta especializada en la ingesta de documentos académicos. Su función principal es entender el layout, tablas y fórmulas de los PDFs y convertirlos a un formato estructurado y limpio. |
| **Redactor Principal** | **Devstral 2 123B Instruct 2512** | **Escritura y Síntesis**. Modelo de gran escala (123B) encargado de la síntesis masiva de textos y la redacción final del artículo, asegurando alta coherencia y seguimiento de instrucciones complejas. |
| **Screener / Filtro** | **Nemotron-3-Nano-30B-A3B** | **Eficiencia**. Modelo ligero pero capaz, ideal para tareas de alto volumen como revisar cientos de abstracts, filtrar candidatos relevantes y clasificar información rápidamente. |

---

## 3. Arquitectura del Sistema (LangGraph + Pydantic)

La arquitectura se basará en un **StateGraph** de LangGraph con un estado compartido tipado estrictamente con Pydantic.

### 3.1. Estado Compartido (Pydantic)
```python
from pydantic import BaseModel, Field
from typing import List, Optional

class Paper(BaseModel):
    title: str
    url: str
    abstract: str
    content: Optional[str] = None
    structure_data: Optional[dict] = None # Output de nemotron-parse
    status: str = "pending" # pending, approved, rejected

class ResearchState(BaseModel):
    query: str
    sub_questions: List[str]
    papers: List[Paper] = []
    draft_sections: dict = {}
    reasoning_traces: List[str] = [] # Logs del Qwen3 Thinking
```

### 3.2. Flujo de Agentes (Grafo)

1.  **Thinking Agent (Qwen3-Next-80B)**: Recibe el tema, "piensa" y genera el plan de ataque.
2.  **Search Agent (Auxiliar)**: Ejecuta búsquedas en APIs externas.
3.  **Screener Agent (Nemotron-3-Nano)**: Clasifica resultados (Inclusión/Exclusión).
4.  **Parser Agent (nemotron-parse)**: Procesa los PDFs aceptados, extrayendo estructura limpia.
5.  **Writer Agent (Devstral 2 123B)**: Redacta el contenido final basado en la estructura extraída y el plan.

**Diagrama de Flujo:**
`User -> Qwen3(Thinking) -> Search -> Nemotron-3(Screening) -> nemotron-parse(Structure) -> Devstral(Writing) -> User`

---

## 4. Integración con Vercel AI SDK

### Análisis de Viabilidad
Sí, es **muy conveniente** utilizar Vercel AI SDK, específicamente la librería **AI SDK Core** y **AI SDK RSC** (React Server Components).

*   **Por qué**: LangGraph corre en el servidor (Python). Vercel AI SDK permite "streamear" el estado del grafo a la UI en tiempo real.
*   **Implementación**:
    *   **Backend**: FastAPI exponiendo el grafo de LangGraph.
    *   **Frontend**: Next.js con `useChat` o `useObject` de Vercel AI SDK.
    *   **Visualización**: Podemos usar `vercel/ai-sdk` para mostrar "tool calls" (e.g., "Buscando en Arxiv...", "Leyendo PDF...").
    *   **Vercel Workflow**: La visualización de grafos de Vercel es conceptualmente similar a LangGraph Studio. Podemos replicar esa UX.

---

## 5. Plan de Acción Inmediato

1.  **Setup del Entorno**:
    *   Instalar `langgraph`, `langchain-nvidia-ai-endpoints`, `pydantic`.
    *   Configurar claves de API de NVIDIA.
2.  **Prototipo del "Search & Screen"**:
    *   Crear el `SearchAgent` y conectar con `Nemotron-3-Nano-30B-A3B`.
3.  **Implementar Nemotron-Parse**:
    *   Probar la "ingestión" de documentos PDF reales.
4.  **Orquestación**:
    *   Conectar todo en un Grafo dirigido por `Qwen3-Next-80B-A3B-Thinking`.
5.  **UI**:
    *   Levantar un Next.js simple para visualizar el proceso.

---

**Siguientes pasos:**
1.  Confirmar acceso a los endpoints de estos modelos específicos.
2.  Comenzar la codificación.
