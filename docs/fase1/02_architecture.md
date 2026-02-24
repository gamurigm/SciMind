
# 2. Arquitectura del Sistema e Infraestructura

La arquitectura sigue un patrón **Cliente-Servidor Moderno** con separación estricta de responsabilidades.

## 3. Arquitectura del Sistema

### 3.1 Tech Stack
-   **Backend**: Python 3.11+ con **FastAPI**.
    -   *Justificación*: Python es el estándar en IA. FastAPI ofrece el mayor rendimiento (asíncrono) y autodocumentación (OpenAPI).
-   **Frontend**: **Next.js 15** (App Router) + **Tailwind CSS 4**.
    -   *Justificación*: Next.js permite renderizado híbrido y excelente manejo de estado. Tailwind 4 para estilos modernos y performantes.
-   **Bases de Datos**:
    -   **PostgreSQL (con `pgvector`)**: Para almacenamiento relacional (sesiones, usuarios) y búsqueda vectorial semántica.
    -   **Neo4j**: Base de datos de grafos nativa para almacenar el conocimiento interconectado (Papers, Autores, Conceptos).
-   **Orquestación**: **Docker Compose** para unificar todos los servicios.

### 3.2 Patrones de Diseño Implementados
1.  **Repository Pattern**: `app/repositories/`. Abstrae el acceso a datos. Permite cambiar de DB sin tocar la lógica de negocio.
    -   *Ejemplo*: `SessionRepository` maneja la persistencia en Postgres.
2.  **Service Pattern**: `app/services/`. Contiene la lógica de negocio pura.
    -   *Ejemplo*: `GraphService` orquesta la extracción con LLMs y la guarda en Neo4j.
3.  **Factory Pattern**: `nim_client.py`. Centraliza la creación de clientes de IA (OpenAI, NVIDIA NIM) para facilitar el cambio de modelos.

## 12. Diagramas de Arquitectura

### 12.1 Diagrama de Componentes (Arquitectura Lógica)
Vista detallada de módulos internos.

```mermaid
graph TB
    subgraph "Frontend Layer"
        NextJS[Next.js App UI]
    end
    
    subgraph "Backend Layer (FastAPI)"
        API[API Router]
        
        subgraph "Services"
            S_Graph[Graph Service]
            S_RAG[RAG Service]
            S_Writer[Writer Service]
            S_Search[Search Service]
        end
        
        subgraph "Agents"
            A_Screen[Screener Agent]
            A_Graph[Graph Agent]
            A_Write[Writer Agent]
        end
        
        subgraph "Repositories"
            R_Graph[Graph Repo]
            R_Vector[Vector Repo]
            R_Session[Session Repo]
        end
    end
    
    subgraph "Infrastructure Layer"
        DB_Graph[(Neo4j 5.15)]
        DB_Vector[(Postgres 17)]
        Cloud_AI[NVIDIA NIM Cloud]
    end

    NextJS -->|JSON/REST| API
    API --> S_Graph
    API --> S_RAG
    API --> S_Writer
    
    S_Graph --> A_Graph
    S_RAG --> R_Vector
    S_RAG --> R_Graph
    
    A_Graph -->|LLM Calls| Cloud_AI
    A_Screen -->|LLM Calls| Cloud_AI
    A_Write -->|LLM Calls| Cloud_AI
    
    R_Graph --> DB_Graph
    R_Vector --> DB_Vector
    
    %% Styling
    style Cloud_AI fill:#76b900,color:white
    style DB_Graph fill:#018bff,color:white
    style DB_Vector fill:#336791,color:white
```

### 12.2 Diagrama de Despliegue (Infraestructura Docker)
Cómo se ejecutan los contenedores en la red `scimind_net`.

```mermaid
graph TB
    subgraph "Host: Windows (WSL2)"
        subgraph "Docker Network: scimind_net"
            C_Front[Container: Frontend<br/>Port 3000]
            C_Back[Container: Backend<br/>Port 8000]
            C_Neo4j[Container: Neo4j<br/>Ports 7474, 7687]
            C_PG[Container: Postgres<br/>Port 5432]
        end
    end
    
    Internet((Internet))
    
    C_Front -->|Internal HTTP| C_Back
    C_Back -->|Bolt| C_Neo4j
    C_Back -->|AsyncPG| C_PG
    C_Back -->|HTTPS| Internet
    
    Internet -->|Access| External_APIs[NVIDIA / ArXiv / Google]
    
    style C_Front fill:#e1f5fe,stroke:#01579b
    style C_Back fill:#e8f5e9,stroke:#1b5e20
    style C_Neo4j fill:#fff3e0,stroke:#e65100
    style C_PG fill:#f3e5f5,stroke:#4a148c
```

### 14. Diagramas de Estructura y Comportamiento (UML Detallado)

#### 14.1 Diagrama de Paquetes
Organización del código fuente siguiendo `Clean Architecture`.

```mermaid
graph TB
    subgraph Root["SciMind Root"]
        subgraph App["app (Backend Core)"]
            API["api (Endpoints)"]
            Core["core (Config)"]
            Services["services (Logic)"]
            Repos["repositories (Data)"]
        end
        
        subgraph Agents["agents (AI Logic)"]
            Screen["screener_agent.py"]
            Graph["graph_agent.py"]
            Write["writer_agent.py"]
        end
        
        subgraph UI["ui (Frontend)"]
            Pages["app/pages"]
            Comps["components"]
        end
    end

    API --> Services
    Services --> Repos
    Services --> Agents
    
    style Root fill:#f5f5f5,stroke:#333
    style App fill:#e3f2fd,stroke:#1565c0
    style Agents fill:#fff3e0,stroke:#e65100
```
