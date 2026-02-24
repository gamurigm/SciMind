
# 5. Guía de Implementación y Evolución del Proyecto

Esta sección detalla paso a paso cómo se implementó SciMind y cómo ponerlo en marcha.

## 6. Implementación y Despliegue

### 6.1 Pasos de Despliegue (Production)
1.  **Base de Datos**: Iniciar contenedores `docker-compose up -d postgres neo4j`.
2.  **Inicialización**: `server.py` instrumenta **Logfire** e inicia FastAPI.
3.  **Ciclo de Vida**:
    -   Usuario crea proyecto en UI.
    -   Backend orquesta agentes.
    -   Resultados persisten en Neo4j/Postgres.
    -   UI actualiza status.

### 6.2 Historia de Implementación (Detallada)

### 6.2 Historia Técnica de Implementación (Deep Dive)
Esta sección desglosa la evolución arquitectónica del sistema, detallando las decisiones de diseño, patrones aplicados y componentes específicos modificados en cada etapa.

#### Etapa 1: Arquitectura Base y Servicios Core (Sprints 1-2)
**Enfoque Técnico**: Establecimiento de Clean Architecture y patrones de creación.
-   **Refactorización de Backend**:
    -   Migración de un `server.py` monolítico a una estructura modular basada en `APIRouter` en `app/routers/`.
    -   **Patrón Factory**: Implementación de `NIMClientFactory` en `nim_client.py` para instanciar clientes `AsyncOpenAI` configurados dinámicamente para distintos endpoints de NVIDIA NIM (Llama 3 vs Nemotron), gestionando claves API rotativas.
-   **Persistencia Híbrida**:
    -   **Neo4j**: Integración del driver `neo4j` asíncrono. Definición de restricciones de unicidad en nodos `(p:Paper)`.
    -   **PostgreSQL**: Configuración de `asyncpg` con pool de conexiones (`Min: 10`, `Max: 20`) y extensión `pgvector` para búsquedas de similitud (vectores de 4096 dimesiones para embeddings de NVIDIA).

#### Etapa 2: Motor de Generación Documental y UI Distribuida (Sprints 3-5)
**Enfoque Técnico**: Procesamiento de texto y renderizado de UI moderno.
-   **Pipeline LaTeX (`LatexService`)**:
    -   Uso de `jinja2` para la inyección de contenido dinámico en plantillas `.tex` (formato IEEE).
    -   **Compilación Aislada**: Ejecución de `pdflatex` y `bibtex` mediante `subprocess` en directorios temporales únicos por sesión (`outputs/{session_id}/build/`) para evitar condiciones de carrera en archivos auxiliares (`.aux`, `.log`).
    -   Algoritmo de limpieza de caracteres especiales LaTeX y normalización Unicode.
-   **Frontend Next.js (App Router)**:
    -   Implementación de **Server Components** para el listado inicial y **Client Components** para interactividad.
    -   Diseño "Glassmorphism" utilizando CSS Modules y `backdrop-filter: blur(16px)`.
    -   Sistema de gestión de estado global ligero con React Context para notificaciones `Toast`.

#### Etapa 3: GraphRAG y Lógica de Grafos (Sprints 6-7)
**Enfoque Técnico**: Extracción de conocimiento estructurado.
-   **GraphService & LLMGraphTransformer**:
    -   Implementación de cadenas de LangChain personalizadas para transformar texto no estructurado en triplas `(Sujeto, Predicado, Objeto)`.
    -   Uso de `RecursiveCharacterTextSplitter` con overlap de 200 tokens para mantener contexto en los nodos.
-   **Knowledge Explorer**: 
    -   Endpoint `/api/graph/explore` que ejecuta consultas Cypher dinámicas (`MATCH (n)-[r]->(m)`) optimizadas, limitando el retorno a subgrafos de vecindad inmediata para visualización eficiente en frontend (usando `react-force-graph`).

#### Etapa 4: Arquitectura Empresarial SOLID (Sprints 8-9) **[CRÍTICO]**
**Enfoque Técnico**: Desacoplamiento masivo y endurecimiento del sistema.
-   **Dependency Inversion (DIP)**:
    -   Definición de Protocolos/ABC en `app/core/interfaces.py` (e.g., `IDocumentRepository`, `ISearchProvider`).
    -   Inyección de dependencias en FastAPI usando `Depends()` que resuelve las implementaciones concretas (e.g., `PostgresDocumentRepository`).
-   **Single Responsibility (SRP)**:
    -   Desmonetización de `ResearchService`. Lógica de búsqueda movida a `SearchOrchestrator` (patrón Facade sobre ArXiv/Google/SciHub).
    -   Separación de `RAGService` en capas de: Recuperación (`VectorRepository`), Re-ranking (`NIMReranker`) y Generación.
-   **Hardening**: Implementación de almacenamiento BLOB para PDFs y lógica de "Retry-Backoff" en descargas fallidas.

#### Etapa 5: Capacidades de "Live Editor" (Sprints 10-12)
**Enfoque Técnico**: Sincronización de estado y feedback en tiempo real.
-   **Editor Arquitectura**:
    -   Separación del estado "Borrador" (Markdown en DB/Redis) del estado "Compilado" (PDF).
    -   Endpoints de polling eficientes para verificar estado de compilación.
    -   **Persistencia Optimista**: Uso de `localStorage` en el cliente para prevenir pérdida de datos ante interrupciones de red, sincronizando con backend via `debounced` saves.
-   **Websockets/SSE**: (Evaluado y reemplazado por Polling en esta fase por simplicidad de despliegue, planificado para futuro).

#### Etapa 6: Optimización de Rendimiento y Paralelismo (Sprints 13-15)
**Enfoque Técnico**: Concurrencia asíncrona avanzada (`asyncio`).
-   **Paralelismo en `GraphAgent`**:
    -   Refactorización de loops secuenciales `for paper in papers` a `asyncio.gather(*tasks)`.
    -   Implementación de **Semáforos** (`asyncio.Semaphore(5)`) para limitar llamadas concurrentes a NVIDIA NIM y evitar errores `429 Too Many Requests`.
-   **Pipeline de Escritura Paralela**:
    -   `WriterService` lanza tareas independientes para: Generación de Gráficos (Matplotlib), Búsqueda de Contexto (RAG), y Escritura de Secciones (Intro, Methods, Results, Discussion).
    -   Sincronización final con `await asyncio.gather()` antes de ensamblar el LaTeX.
-   **Observabilidad**: Instrumentación profunda con **Logfire** para tracear latencia de cada span (DB query, LLM call, File I/O).

#### Etapa 7: Ingeniería de Documentación (Semana 9 - Actual)
**Enfoque Técnico**: Documentación como Código (DaC).
-   **PlantUML Integration**:
    -   Creación de scripts en Python (`render_diagrams.py`) que interactúan con la API de Kroki para renderizar diagramas definidos en código.
    -   Uso de sintaxis avanzada PlantUML (`!theme`, `par`, `partition`) para modelar flujos asíncronos complejos.
-   **Modularización**: Estrategia de "Divide y Vencerás" aplicada a la documentación técnica, desacoplando dominios de conocimiento (Análisis vs Arquitectura vs Implementación).

### 12.4 Diagrama de Secuencia: Escritura Paralela (Implementada en Fase 4)

```mermaid
sequenceDiagram
    participant Agent as Writer Agent
    participant Service as WriterService
    participant LLM as NIM (Llama 405B)
    participant Viz as VizService
    participant LaTeX as LaTeX Compiler

    Agent->>Service: generate_report(state)
    
    par Visualizations
        Service->>Viz: generate_charts()
        Viz-->>Service: [trend.png, prisma.png]
    and Parallel Section Writing
        rect rgb(230, 240, 255)
            Note right of Service: asyncio.gather(*sections)
            Service->>LLM: Write "Intro"
            Service->>LLM: Write "Methods" 
            
            LLM-->>Service: Content "Intro"
            LLM-->>Service: Content "Methods"
        end
    end
    
    Service->>Service: assemble_latex()
    Service->>LaTeX: compile_pdf()
    LaTeX-->>Service: final_report.pdf
    Service-->>Agent: Success
```
