# 🧠 SciMind

![SciMind Interface Dashboard](docs/scimind_hero.png)

**SciMind** es un asistente avanzado impulsado por inteligencia artificial para la investigación científica, revisiones sistemáticas de literatura (SLR) y generación automatizada de reportes. Diseñado para simplificar, acelerar e incrementar la calidad del proceso académico.

---

## ✨ Capacidades Principales

*   **🎙 Agentes IA Especializados:** Arquitectura robusta con agentes para búsqueda semántica, extracción de conocimiento y redacción académica.
*   **🕸 GraphRAG y Recuperación Avanzada:** Usa bases de datos en grafos (Neo4j) y vectores (PostgreSQL/pgvector) para extraer relaciones (Source $\rightarrow$ Fact $\rightarrow$ Target) y brindar métricas confiables de papers.
*   **📊 Análisis y Visualización Dinámica:** Estadísticas automáticas, reportes tipo PRISMA, análisis de tendencias y nubes de palabras interactivas desde tu fuente bibliográfica.
*   **📝 Editor Interactivo en Vivo:** Interfaz de usuario "Glassmorphism" con un editor Markdown colaborativo y en tiempo real. 
*   **📄 Generador Automático a LaTeX y PDF:** Convierte tu investigación y resultados estructurados directamente a formato LaTeX profesional (IEEE templates incluido) con compilado de PDF y BibTeX dinámico.
*   **🛠 Scraping Inteligente:** Auto-recolección de documentos mediante integraciones a arXiv y sistemas de fallback en la web académica.

---

## 🚀 Guía Rápida de Usuario

Toda la aplicación está orientada a una experiencia limpia e intuitiva mediante una secuencia de pasos. Aquí tienes el flujo general:

1. **Configurar tu Investigación:** 
   Dirígete al dashboard principal (`/slrs`) e introduce un tema (Research Question) o protocolo para tu iteración de búsqueda (Sesión).
2. **Dejar que la IA Explore:** 
   ¡SciMind comenzará a "Tejer el Grafo"! Generará consultas, descargará papers automáticamente y armará un mapa de conocimiento conectando todos los hallazgos valiosos.
3. **Revisar en el Explorador de Grafo:** 
   Usando la vista interactiva (`Explore`), navega visualmente entra las conexiones que ha identificado la IA, validadando citas y marcadores textuales sobre cada documento.
4. **Editar en el Live Report Editor:** 
   Entra al editor vivo y revisa el borrador generado automáticamente. Siéntete libre de reestructurar y usar el **Asistente Integrado de Búsqueda** (RAG) in-app para inyectar nuevos fragmentos o referencias directamente sobre la redacción.
5. **Generar el PDF Final:** 
   Con un solo clic, SciMind convertirá toda tu obra maestra, bibliografía e imágenes en un documento profesional LaTeX y lo compilará al vuelo entregándote un reporte brillante listo para enviar.

---

*¡Potencia tu ciencia con respuestas rápidas y estructuradas garantizando un rigor metodológico excelente!*
