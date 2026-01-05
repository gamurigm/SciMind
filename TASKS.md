# SciMind - Development Tasks History

## Sprint 1: Backend Setup & RAG Service (Completed)
- [x] **Setup & Clean Architecture**:
    - [x] Modularizar `server.py` (Refactorizado con Routers).
    - [x] Extraer lógica de sesiones a `app/repositories/session_repository.py`.
    - [x] Implementar Patrón Factory en `nim_client.py`.
- [x] **RAG Service (Basic)**:
    - [x] `app/services/rag_service.py` y endpoint `/v1/embeddings`.
    - [x] Integración inicial con Neo4j para GraphRAG.

## Sprint 2: Research & Analysis Services (Completed)
- [x] **Servicios de Análisis**:
    - [x] `app/services/research_service.py` para lógica de negocio.
    - [x] `app/services/stats_service.py` para análisis estadístico.
    - [x] `app/services/visualization_service.py` (PRISMA, Tendencias, Nube de palabras).
- [x] **Query Generation**:
    - [x] Queries basadas en research questions (`agents/search_query_generator_agent.py`.

## Sprint 3: Document Generation & LaTeX (Completed)
- [x] **LaTeX Service**:
    - [x] Conversión robusta MD->LaTeX.
    - [x] Plantilla dinámica (`Latex_IEEE_template`).
    - [x] Títulos únicos generados por IA (`app/services/title_service.py`).
- [x] **PDF Compilation**:
    - [x] Generación de BibTeX y tablas.
    - [x] Compilación automatizada de PDFs.

## Sprint 4: UI & Artifacts (Completed)
- [x] **Document Viewer**:
    - [x] Endpoint `GET /api/documents/{id}`.
    - [x] UI page `ui/app/document/[id]/page.tsx` con visor PDF y lista de secciones.
- [x] **Artifacts System**:
    - [x] CRUD de Artifacts y marcadores de texto.
    - [x] Editor WYSIWYG/Markdown para artifacts.
    - [x] Pipeline de compilación diferida (Artifacts -> LaTeX -> PDF).

## Sprint 5: UI Polish & UX (Completed)
- [x] **UX Enhancements**:
    - [x] Loading Animation ("Tejiendo el Grafo...").
    - [x] Frases de espera creativas.
    - [x] Reemplazo de `alert/confirm` por componentes React (`ConfirmDialog`, `Toast`).
    - [x] Autosave mejorado y manejo de conflictos de edición.

## Sprint 6: GraphRAG & Knowledge Explorer (Completed)
- [x] **GraphRAG Deepening**:
    - [x] Arreglar Neo4j settings y usar `LLMGraphTransformer`.
    - [x] Implementar buscador semántico en Grafo.
- [x] **UI Explorer**:
    - [x] Página `ui/app/explore/[id]/page.tsx`.
    - [x] Visualización de relaciones (Source -> Fact -> Target).

## Sprint 7: PDF & Project Cleanup (Completed - Dec 28)
- [x] **LaTeX Fixes**:
    - [x] Corregir ubicación de referencias (después del texto, no después del Abstract).
    - [x] Evitar prefijo "Resumen:" duplicado.
- [x] **Project Cleanup**:
    - [x] Mover tests a `tests/`, scripts a `scripts/`, logs a `logs/`.

## Sprint 8: System Hardening & Advanced RAG (Completed - Jan 2026)
- [x] **Backend Architecture**:
    - [x] Implementar almacenamiento de PDFs en DB (`stored_documents`) para evitar dependencia de filesystem local.
    - [x] Crear `PDFService` con corrección automática de URLs de Arxiv y fallback robusto a **SciHub**.
    - [x] Refactorizar `LatexService` para usar entornos de compilación aislados (`outputs/{session_id}/build_...`).
- [x] **Advanced Retrieval**:
    - [x] Implementar métrica de **Similitud Coseno** en PostgreSQL/pgvector.
    - [x] Implementar **Cognitive Re-ranking** (LLM-based) para mejorar relevancia de búsquedas.
- [x] **Observability**:
    - [x] Integrar **Logfire** para trazabilidad completa (FastAPI, AsyncPG, PydanticAI).

## Sprint 9: Enterprise Architecture & SOLID Refactoring (Completed - 2026-01-01 11:20:00)
- [x] **Dependency Inversion Principle (DIP)**:
    - [x] Definir interfaces abstractas en `app/core/interfaces.py` para Repositorios y Proveedores.
    - [x] Implementar sistema de **Dependency Injection** centralizado en `app/core/dependencies.py`.
    - [x] Refactorizar todos los routers de FastAPI para usar inyección de dependencias nativa.
- [x] **Single Responsibility Principle (SRP)**:
    - [x] Dividir `ResearchService` en servicios atómicos: `SessionService`, `ProtocolService`, `SearchOrchestrator` y `ReviewService`.
    - [x] Desacoplar `RAGService` de la persistencia (creación de `VectorRepository`, `EmbeddingProvider` y `LLMReranker`).
    - [x] Desacoplar `PDFService` del almacenamiento (creación de `DocumentRepository`).
    - [x] Refactorizar `Graph Agent` y `Writer Agent` extrayendo lógica de negocio a `GraphService`, `GraphRepository` y `WriterService`.
- [x] **System Hardening & Concurrency**:
    - [x] Implementar control de concurrencia con `asyncio.Lock` en `ReviewService` para evitar grafos duplicados.
    - [x] Centralizar creación de modelos y transformadores en `app/core/model_factory.py`.
    - [x] Mejorar el seguimiento de **Logs** y **Progreso** en tiempo real durante la generación del reporte.
    - [x] Resolver inconsistencias de serialización de Pydantic en almacenamiento de Artifacts y Documents.

## Sprint 10: Live Report Editor (Completed - 2026-01-01 11:54:05)
- [x] **Backend Refactoring for Live Editing**:
    - [x] Refactorizar `WriterService` para desacoplar la generación del borrador (Markdown) de la compilación del PDF.
    - [x] Actualizar `LatexService` para soportar sintaxis de imágenes Markdown (`![Caption](image.png)`) convirtiéndolas a entornos `figure` de LaTeX.
    - [x] Crear endpoints `/api/editor` para obtener, guardar y compilar borradores del reporte en tiempo real.
    - [x] Implementar transferencia de assets (gráficos/diagramas) entre directorios de sesión y de compilación.
- [x] **System Stability**:
    - [x] Resolver importación circular entre `LatexService` y `PDFService`.
    - [x] Crear scripts de verificación de API para asegurar la integridad de los nuevos flujos.

## Sprint 11: Editor Debugging & UX Evolution (Completed - 2026-01-01 13:40:00)
- [x] **Critical Bug Squashing**:
    - [x] Resolver error `AttributeError: 'coroutine' object has no attribute 'get'` mediante la implementación correcta de `await` en `WriterService.compile_from_markdown` y el endpoint del editor.
    - [x] Corregir la persistencia de datos en el editor implementando un sistema de **Auto-Save** basado en `localStorage`.
    - [x] Resolver conflictos de procesos antiguos (puerto 8000) habilitando `uvicorn --reload` para un desarrollo dinámico.
- [x] **Premium User Experience (Live Editor)**:
    - [x] Implementar sistema de notificaciones **Glassmorphism Toast** para feedback en tiempo real.
    - [x] Añadir **Success Splash Overlay** tras la compilación exitosa del PDF.
    - [x] Corregir renderizado del visor PDF (iframe) mediante la reestructuración del DOM y manejo de eventos `onload`.
    - [x] Desplegar el editor como una herramienta interna mediante el endpoint `GET /editor`.
- [x] **Environment Hardening**:
    - [x] Refactorizar `run.py` para manejar de forma inteligente rutas con espacios (OneDrive), puertos ocupados y procesos zombis de Python.
    - [x] Fortalecer observabilidad con Logfire mediante manejo de errores robusto en la instrumentación de FastAPI y AsyncPG.

## Sprint 12: Quality Appraisal Alignment (Completed - 2026-01-01 21:00:36)
- [x] **Qualitative Quality Methodology Wording**:
    - [x] Ajustar el texto del PDF para que la evaluación de calidad se enmarque explícitamente como un checklist cualitativo (tipo CASP/JBI) y que coincida con los criterios Q1--Q5 del screener.
    - [x] Archivo modificado: `app/services/writer_service.py`.



fix warnings:
WARNING:tensorflow:From C:\Users\gamur\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\LocalCache\local-packages\Python312\site-packages\tf_keras\src\losses.py:2976: The name tf.losses.sparse_softmax_cross_entropy is deprecated. Please use tf.compat.v1.losses.sparse_softmax_cross_entropy instead.

## Sprint 13: Integrated RAG Service (Completed)
- [x] **RAG Integration**:
    - [x] Integrar servicio de búsqueda vectorial (`/v1/retrieve`) en la interfaz de usuario.
    - [x] Crear componente `ResearchAssistant` para búsqueda semántica desde el editor en vivo.
    - [x] Permitir inserción directa de fragmentos recuperados en el editor Markdown.

## Sprint 14: UI Header & Navigation Overhaul (Completed - 2026-01-05)
- [x] **Header & Navigation**:
    - [x] Rediseñar el header para ser minimalista y con efecto glassmorphism.
    - [x] Implementar barra de progreso interactiva (6 segmentos clickeables) en el header.
    - [x] Transformar el GlassDock (hamburger) en un **punto neón minimalista** cuando está colapsado.
    - [x] Sincronizar alineación visual entre el punto neón, el logo y el header global.
- [x] **Documentation & Usability**:
    - [x] Crear un **Centro de Documentación** modal ultra-moderno con pestañas (Workflow, Tips, FAQ).
    - [x] Implementar sistema de notificaciones **Premium Toasts** para feedback informativo y de errores.
    - [x] Optimizar la legibilidad global incrementando los tamaños de fuente base y mejorando el contraste.
- [x] **Functional Routing**:
    - [x] Crear página de listado de sesiones active (`/slrs`) conectada a la API.
    - [x] Implementar página de configuración (`/settings`) para gestión de API y fuentes de búsqueda.

## Sprint 15: Performance Optimization (Current)
- [x] **Parallel Graph Generation**:
    - [x] Refactor `agents/graph_agent.py` to use `asyncio.gather` for parallel paper processing.
    - [x] Implement `asyncio.Semaphore` to manage concurrency limits for external APIs (NIM).
    - [x] Optimize `WriterService` context gathering to run in parallel with graph finalization if possible.