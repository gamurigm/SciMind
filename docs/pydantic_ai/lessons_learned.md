# Lecciones Aprendidas de Pydantic AI - Plan de Implementación

Este documento resume las lecciones aprendidas del análisis de la documentación de Pydantic AI y propone un plan de implementación para mejorar SciMind.

## 1. RAG (Retrieval-Augmented Generation)

### Lecciones Clave:
- **Embeddings especializados**: Pydantic AI usa embeddings para búsqueda semántica en documentos
- **Contexto estructurado**: Los documentos se estructuran para facilitar la recuperación
- **Integración con LLMs**: El RAG se integra directamente en el flujo de generación

### Implementación Propuesta:
- [ ] Mejorar el servicio RAG existente (`app/services/rag_service.py`) para usar embeddings más efectivos
- [ ] Implementar búsqueda semántica en los papers almacenados
- [ ] Crear un índice de embeddings para búsqueda rápida
- [ ] Integrar RAG en el writer_agent para mejorar el contexto de generación

## 2. Streaming de Markdown

### Lecciones Clave:
- **Streaming incremental**: Permite mostrar resultados mientras se generan
- **Formato estructurado**: El markdown se puede generar de forma incremental
- **Mejor UX**: Los usuarios ven progreso en tiempo real

### Implementación Propuesta:
- [ ] Implementar streaming en los endpoints de generación de documentos
- [ ] Usar Server-Sent Events (SSE) o WebSockets para el frontend
- [ ] Actualizar la UI para mostrar contenido mientras se genera
- [ ] Aplicar streaming en `writer_agent.py` para mostrar secciones conforme se generan

## 3. Multi-Agent Applications (Delegación y Dependencias)

### Lecciones Clave:
- **Delegación de tareas**: Los agentes pueden delegar trabajo a otros agentes
- **Dependencias explícitas**: Definir claramente qué agentes dependen de otros
- **Orquestación**: Un supervisor coordina múltiples agentes

### Implementación Propuesta:
- [ ] Mejorar el `supervisor_agent.py` para manejar delegación explícita
- [ ] Definir dependencias entre agentes (search -> screener -> writer)
- [ ] Implementar un sistema de colas para tareas delegadas
- [ ] Crear un diagrama de flujo visual de las dependencias entre agentes

## 4. Function Tools (Registro vía Decorador)

### Lecciones Clave:
- **Decoradores para herramientas**: Simplifica el registro de funciones como herramientas
- **Validación automática**: Pydantic valida automáticamente los parámetros
- **Documentación integrada**: Las docstrings se usan como descripciones

### Implementación Propuesta:
- [ ] Crear un decorador `@tool` para registrar funciones como herramientas
- [ ] Integrar con el sistema de agentes existente
- [ ] Usar Pydantic para validación de parámetros
- [ ] Generar documentación automática de herramientas disponibles

## 5. Graph (Grafos de Agentes)

### Lecciones Clave:
- **Grafos de estado**: Los agentes se organizan en grafos con estados compartidos
- **Transiciones condicionales**: Las transiciones entre nodos pueden ser condicionales
- **Paralelización**: Múltiples agentes pueden ejecutarse en paralelo

### Implementación Propuesta:
- [ ] Refactorizar el workflow actual a un grafo explícito
- [ ] Definir estados y transiciones entre agentes
- [ ] Implementar ejecución paralela donde sea posible
- [ ] Crear visualización del grafo de agentes en la UI

## Prioridades de Implementación

### Fase 1 (Corto Plazo - 1-2 semanas):
1. **Streaming de Markdown**: Mejorar UX con feedback en tiempo real
2. **Function Tools con Decoradores**: Simplificar el registro de herramientas

### Fase 2 (Mediano Plazo - 2-4 semanas):
3. **Mejoras en RAG**: Implementar búsqueda semántica mejorada
4. **Multi-Agent Delegation**: Mejorar la orquestación de agentes

### Fase 3 (Largo Plazo - 1-2 meses):
5. **Graph-based Workflow**: Refactorizar a un sistema basado en grafos

## Notas Técnicas

- Todas las implementaciones deben mantener compatibilidad con el código existente
- Los cambios deben ser incrementales y probables
- Priorizar mejoras que impacten directamente la experiencia del usuario
- Documentar todos los cambios en el código y en la documentación del proyecto

## Referencias

- [Pydantic AI RAG Example](./examples_rag.md)
- [Pydantic AI Streaming](./examples_stream-markdown.md)
- [Pydantic AI Multi-Agent](./multi-agent-applications_agent_delegation_and_dependencies.md)
- [Pydantic AI Tools](./tools_registering_function_tools_via_decorator.md)
- [Pydantic AI Graph](./graph.md)


