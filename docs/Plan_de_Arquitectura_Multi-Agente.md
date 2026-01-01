# Plan de Arquitectura y Implementación — Sistema de Agentes para Investigación Científica

## Resumen
Documento que describe la arquitectura multi-agente propuesta y un plan de implementación para un sistema que ayuda en la búsqueda, recuperación y redacción de artículos científicos. El sistema está pensado para ser iterativo: comenzar con agentes básicos e ir integrando funcionalidades avanzadas.

---

## 1. Diseño de la Arquitectura Multi-Agente
- Cada agente será un módulo independiente pero capaz de comunicarse con los demás.
- Establecer un canal de comunicación entre agentes (por ejemplo, mediante un bus de mensajes o llamadas API).
- Diseñar una base de conocimiento central (knowledge base) que almacene la literatura recopilada y los resultados intermedios.

---

## 2. Agente de Búsqueda y Revisión Sistemática (Search Agent)

### Funcionalidades
- a. Búsqueda automática en múltiples fuentes (Google Scholar, Scopus, etc.) usando palabras clave proporcionadas por el usuario.
- b. Filtrado de resultados basado en criterios de inclusión/exclusión (año, tema, impacto, metodología, etc.).
- c. Clasificación y organización de los artículos encontrados.
- d. Generación de resúmenes de los artículos más relevantes.
- e. Almacenamiento de la información en la base de conocimiento.

### Implementación
- a. Utilizar APIs de las fuentes de literatura (si están disponibles) o scraping (con las consideraciones legales y éticas).
- b. Implementar un módulo de filtrado configurable por el usuario.
- c. Usar técnicas de NLP para extraer información clave de los artículos (título, autores, resumen, año, etc.).
- d. Integrar con un sistema de base de datos (por ejemplo, SQLite o MongoDB) para almacenar la información.

---

## 3. Agente de Recuperación Aumentada de Conocimiento (RAG Agent)

### Funcionalidades
- a. Indexar la base de conocimiento (documentos recopilados por el Search Agent) usando embeddings y un vector store (FAISS o ChromaDB).
- b. Permitir búsquedas semánticas sobre la base de conocimiento.
- c. Combinar la información de la base de conocimiento con fuentes externas (si es necesario) para generar respuestas contextuales.
- d. Generar citas y referencias en formatos estándar (APA, IEEE, etc.).

### Implementación
- a. Seleccionar un modelo de embeddings (por ejemplo, sentence-transformers) y un vector store.
- b. Diseñar un sistema de recuperación que tome una consulta y retorne los documentos más relevantes.
- c. Integrar un modelo de generación de lenguaje (como GPT) para producir respuestas basadas en los documentos recuperados.
- d. Implementar un módulo de generación de citas que extraiga la información necesaria de los documentos y la formatee.

---

## 4. Agente Redactor de Artículos Científicos (Paper Writer Agent)

### Funcionalidades
- a. Asistir en la redacción de un artículo científico siguiendo la estructura IMRyD o IEEE.
- b. Generar un esquema (Table of Contents) del artículo.
- c. Redactar secciones específicas (abstract, introducción, etc.) integrando la información de la base de conocimiento y las respuestas del RAG Agent.
- d. Revisar y reescribir textos para mejorar la claridad y coherencia.

### Implementación
- a. Diseñar plantillas para cada sección del artículo.
- b. Utilizar el RAG Agent para obtener contenido relevante para cada sección.
- c. Implementar un sistema de generación de texto (usando un modelo de lenguaje) que pueda seguir las plantillas y integrar la información.
- d. Agregar funcionalidades de edición y revisión (por ejemplo, usando reglas de estilo o modelos de lenguaje para mejorar la calidad).

---

## 5. Integración y Orquestación
- Desarrollar un módulo central que orqueste la interacción entre los agentes (Orchestrator Agent).
- Crear una interfaz de usuario (CLI o web) para que el usuario pueda interactuar con el sistema.

---

## 6. Consideraciones Adicionales
- Gestión de dependencias y entorno: usar un entorno virtual y gestionar las dependencias con pipenv o poetry.
- Documentación: documentar cada agente y la API de comunicación.
- Testing: realizar pruebas unitarias e integración para cada agente.

> Nota: Este plan puede ser iterativo, comenzando con un agente básico y luego integrando los demás.

---

## Diagrama de Arquitectura (ASCII)

```
┌─────────────────────────────────────────────────┐
│              Orchestrator Agent                 │
│  - Coordina el flujo de trabajo entre agentes   │
│  - Gestiona el estado del proyecto              │
└─────────────────────────────────────────────────┘
         │               │               │
         ▼               ▼               ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│ Search Agent  │ │  RAG Agent    │ │ Writer Agent  │
│               │ │               │ │               │
└───────────────┘ └───────────────┘ └───────────────┘
         │               │               │
         └───────┬───────┘               │
                 ▼                       │
      ┌─────────────────────┐            │
      │  Knowledge Base     │◄───────────┘
      │  - Vector Store     │
      │  - Document DB      │
      └─────────────────────┘
```

---

## Plan de Implementación (refinado)
Basándome en los proyectos actuales del repositorio, se propone el siguiente enfoque iterativo:

1. Prototipo mínimo viable (MVP)
   - Implementar el `Search Agent` básico con búsqueda y almacenamiento en SQLite.
   - Indexar documentos simples y exponer una búsqueda semántica mínima con embeddings (puede ser local o servicio).
   - Interfaz CLI para iniciar búsquedas y listar resultados.

2. Integración RAG
   - Añadir el `RAG Agent` que use un vector store (ChromaDB o FAISS).
   - Integrar un LLM para respuestas contextuales usando los documentos recuperados.

3. Writer y Orquestador
   - Implementar el `Paper Writer Agent` con plantillas IMRyD.
   - Desarrollar el `Orchestrator Agent` para coordinar flujos (por ejemplo: búsqueda → indexación → generación de borrador).
   - Crear UI simple (web o streamlit) para flujo interactivo.

4. Robustez y calidad
   - Añadir módulos de filtrado avanzados y extracción NLP de metadatos.
   - Pruebas unitarias e integración para agentes y la capa de orquestación.
   - Documentación de API y guías de uso.

---

## Consideraciones, supuestos y siguientes pasos
- Suposiciones:
  - El sistema no realiza scraping de sitios que prohíban explícitamente el acceso; se priorizan APIs oficiales.
  - Los modelos de embeddings y LLMs usados pueden ser locales o via API según restricciones del usuario/entorno.
- Riesgos/Edge cases:
  - Fuentes con límites de tasa o bloqueo por scraping.
  - Documentos con metadatos incompletos.
  - Costes de uso de APIs de modelos y latencia.
- Siguientes pasos recomendados:
  1. Confirmar fuentes prioritarias (Google Scholar, Scopus, PubMed, arXiv).
  2. Decidir vector store (FAISS local vs ChromaDB).
  3. Implementar MVP del `Search Agent` y añadir tests básicos.

---

Entrega: este archivo está listo para usarse como guía y se puede guardar en el repositorio como `Plan_de_Arquitectura_Multi-Agente.md`.
