
# 1. Visión General, Objetivos y Análisis

**SciMind** es un marco de trabajo (framework) avanzado para la Revisión Sistemática de Literatura (SLR) impulsado por Inteligencia Artificial. Su objetivo principal es transformar el proceso manual, lento y propenso a errores de la investigación académica en un flujo de trabajo automatizado, inteligente y verificable.

### 1.1 Justificación
La investigación científica moderna enfrenta un crecimiento exponencial en la publicación de papers. Los investigadores dedican semanas o meses solo a la búsqueda y filtrado de literatura. SciMind resuelve esto mediante:
- **Automatización de Búsqueda**: Integración con múltiples fuentes (ArXiv, Google Scholar).
- **Lectura e Interpretación Semántica**: Uso de LLMs para entender el contenido, no solo palabras clave.
- **Generación de Grafos de Conocimiento**: Conexión de conceptos entre múltiples papers para descubrir relaciones no obvias.

### 1.2 Lo que se resolvió
- **Cuellos de botella en la lectura**: Procesamiento paralelo de papers via LLMs.
- **Alucinaciones**: Implementación de RAG (Retrieval-Augmented Generation) Híbrido (Vectorial + Grafos) para fundamentar cada afirmación en fuentes reales.
- **Complejidad de Infraestructura**: Uso de contenedores Docker para orquestar bases de datos complejas (Neo4j, Postgres).

---

## 2. Análisis y Diseño
El diseño de SciMind se basa en una arquitectura **Agéntica Modular**. En lugar de un proceso lineal monolítico, el sistema utiliza agentes especializados que colaboran para cumplir tareas complejas.

### 2.1 Diseño de la Investigación
El sistema emula el flujo de un investigador humano:
1.  **Definición de Protocolo**: El usuario define preguntas de investigación (RQs) y criterios de inclusión/exclusión.
2.  **Búsqueda Exploratoria**: Agentes generan queries optimizadas.
3.  **Filtrado Inteligente (Screening)**: Un modelo "Screener" evalúa relevancia basándose en abstractos.
4.  **Lectura Profunda y Extracción (Graph Builder)**: Extracción de entidades y relaciones (Metodología, Resultados, Métricas).
5.  **Síntesis y Escritura**: Generación de reportes académicos en formato LaTeX/PDF.
