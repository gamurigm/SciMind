
# 4. Backend, APIs y Servicios

El backend expone una REST API estructurada modularmente en `app/api/endpoints/`.

## 5. APIs y Servicios (Backend)

-   **`/protocol`**: Gestión de protocolos de investigación (RQs, criterios).
-   **`/search`**: Orquestador de búsqueda (ArXiv, Google, Scrapers).
-   **`/graph`**: Endpoints para iniciar la construcción del grafo y consultarlo (Cypher query generation).
-   **`/rag`**: Servicio de RAG Híbrido. Combina resultados de búsqueda vectorial (similaridad semántica) con resultados de grafo (conexiones explícitas).
-   **`/editor`**: API para el editor en vivo de documentos (Markdown/LaTeX).

### 5.1 Servicios Clave (`app/services/`)
-   **`GraphService`**: Define la ontología del grafo. Instruye al LLM para usar verbos específicos (`PROPOSES`, `EVALUATED_ON`, `API_LIMITATION`) garantizando consistencia.
-   **`WriterService`**: Maneja la compilación de LaTeX a PDF y la estructura del documento.
-   **`ScraperService`**: Utiliza **Crawl4AI** y **Playwright** para extraer texto completo de URLs externas cuando el PDF no está disponible.
-   **`PDFService`**: Gestión de descarga con fallbacks inteligentes (Directo -> Sci-Hub Cache).

### 12.3 Diagrama de Clases Avanzado (Estructura de Código)

```mermaid
classDiagram
    %% Services
    class GraphService {
        +process_paper(paper_data)
        +finalize_session(session_id)
        -_get_transformer()
    }
    
    class RAGService {
        +retrieve(query, mode="hybrid")
    }

    class WriterService {
        +generate_report(state)
        +compile_latex()
    }

    %% Agents
    class GraphAgent {
        +graph_node(state)
        +asyncio.Semaphore(10)
    }
    
    class ScreenerAgent {
        +screener_node(state)
        -model: Llama_8B
    }

    %% Factories & Cores
    class ModelFactory {
        +get_nvidia_chat(model_key)
        +get_graph_transformer()
    }

    %% Relationships
    GraphAgent ..> GraphService : delegates
    ScreenerAgent ..> ModelFactory : uses
    WriterService ..> RAGService : uses for context
    GraphService ..> ModelFactory : gets transformer
    
    %% Styles
    style GraphService fill:#ffe0b2
    style RAGService fill:#ffe0b2
    style WriterService fill:#ffe0b2
    style GraphAgent fill:#b2dfdb
    style ScreenerAgent fill:#b2dfdb
```

### 12.5 Diagrama de Flujo: Descarga de PDFs (Fallback Strategy)

```mermaid
graph TD
    Start("URL / DOI") --> Cache{"Check Local DB"}
    Cache -->|Found| Return["Return Cached PDF"]
    Cache -->|Miss| Direct["Try Direct Download"]
    
    Direct -->|"200 OK"| Validate{"Is Valid PDF?"}
    Direct -->|"403/404"| SciHub["Fallback: Sci-Hub Mirrors"]
    
    Validate -->|Yes| Store["Save to DB"]
    Validate -->|"No (Captcha/HTML)"| SciHub
    
    SciHub -->|"Mirror 1 (.se)"| SH_Down["Download from Frame"]
    SciHub -->|"Mirror 2 (.st)"| SH_Down
    SciHub -->|"Mirror 3 (.ru)"| SH_Down
    
    SH_Down --> Validate2{"Is Valid PDF?"}
    Validate2 -->|Yes| Store
    Validate2 -->|No| Fail("Download Failed")
    
    Store --> Return
    
    style SciHub fill:#ffeba1,stroke:#f57f17
    style Return fill:#b9f6ca,stroke:#00c853
    style Fail fill:#ffcdd2,stroke:#c62828
```

## 7. Justificación de Dependencias
-   **`fastapi`, `uvicorn`**: Rendimiento asíncrono para concurrencia.
-   **`asyncpg`**: Driver de Postgres de alto rendimiento.
-   **`langchain-*`**: Integración agnóstica de LLMs.
-   **`crawl4ai`, `playwright`**: Scraping dinámico (JS render) para IEEE/ACM.
-   **`logfire`**: Observabilidad y tracing.
