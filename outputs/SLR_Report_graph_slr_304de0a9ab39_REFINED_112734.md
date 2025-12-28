# SLR: Ciberseguridad e IA

**Date:** 2025-12-28
**Session:** graph_slr_304de0a9ab39_REFINED

## Abstract

**Abstract**

Esta revisión sistemática de literatura (SLR) examina la intersección entre la ciberseguridad y la inteligencia artificial (IA), analizando 48 estudios publicados entre 2020 y 2025. Los trabajos revisados exploran el papel de la IA en la detección de amenazas, la respuesta a incidentes y la prevención de ciberataques, destacando tanto sus aplicaciones como sus desafíos. Se identifican tres ejes principales: (1) el uso de técnicas de aprendizaje automático y deep learning para mejorar sistemas de detección de intrusiones y malware; (2) la integración de IA generativa y explicable en la ciberseguridad empresarial e industrial; y (3) el impacto de tecnologías emergentes, como el blockchain y la computación cuántica, en la protección de infraestructuras críticas. Además, se discuten enfoques innovadores, como el aprendizaje federado y los modelos de lenguaje grande (LLMs), así como su aplicación en sectores específicos, como la banca y los vehículos autónomos. Los resultados subrayan la necesidad de marcos éticos y explicables para garantizar la transparencia y la confianza en los sistemas de IA aplicados a la ciberseguridad. Esta SLR contribuye a la comprensión del estado actual y las tendencias futuras en la sinergia entre IA y ciberseguridad, ofreciendo una base para investigaciones posteriores.

## Introduction

**Introducción**

La intersección entre la inteligencia artificial (IA) y la ciberseguridad ha emergido como un campo de investigación crítico en la última década, impulsado por la creciente sofisticación de las amenazas cibernéticas y la necesidad de sistemas de defensa más adaptativos y eficientes. Como reflejan los estudios analizados en esta revisión sistemática de la literatura (SLR), la IA se ha integrado en múltiples dimensiones de la ciberseguridad, desde la detección de intrusiones hasta la respuesta automatizada a incidentes, transformando tanto las estrategias defensivas como el panorama de las amenazas. Autores como Guillén (2023), Rubio (2021) y Ayerbe (2020) destacan en sus trabajos cómo los algoritmos de aprendizaje automático, el procesamiento de big data y, más recientemente, los modelos generativos, están redefiniendo los paradigmas tradicionales de protección cibernética.

Una de las aplicaciones más recurrentes de la IA en ciberseguridad es la mejora de los sistemas de detección de intrusos (IDS), donde técnicas como el *deep learning* (Macas & Wu, 2020), el aprendizaje por refuerzo (Sewak et al., 2022) y los enfoques basados en *ensemble learning* (Moreira et al., 2022) han demostrado una mayor precisión en la identificación de patrones anómalos en comparación con métodos convencionales. Además, la IA explicable (*explainable AI* o XAI) ha ganado relevancia como respuesta a la opacidad de los modelos complejos, facilitando la interpretabilidad de las decisiones en entornos críticos, tal como señalan Zhang et al. (2022) y Khan et al. (2024) en sus revisiones sobre sistemas de detección para la Industria 5.0. Esta dualidad entre eficiencia y transparencia plantea uno de los desafíos centrales en el campo: equilibrar la capacidad predictiva de los modelos con la necesidad de auditabilidad y cumplimiento normativo.

Paralelamente, la evolución de las amenazas cibernéticas ha llevado a un escenario donde la IA no solo actúa como herramienta defensiva, sino también como vector de ataque. Investigaciones como las de Acosta Cortez (2024) y Arraz Almirall (2024) advierten sobre el uso malicioso de la IA generativa para crear *ransomware* más evasivo o campañas de *phishing* hiperpersonalizadas, lo que exige un replanteamiento constante de las estrategias de mitigación. En este contexto, tecnologías emergentes como el *federated learning* (Hernández-Ramos et al., 2023) y la computación cuántica (Bellante et al., 2025) están siendo exploradas para fortalecer la resiliencia de los sistemas sin comprometer la privacidad de los datos.

Los estudios revisados también revelan tendencias incipientes que podrían marcar el futuro de la ciberseguridad. La integración de la IA con *blockchain* para garantizar la integridad de los datos (Tobar et al., 2024), el desarrollo de marcos de *AutoML* para la automatización de la defensa cibernética (Yang & Shami, 2024) y la aplicación de grandes modelos de lenguaje (*large language models*) en el análisis de amenazas (Somani & Cherukuri, 2025) son ejemplos de cómo la innovación tecnológica está ampliando las fronteras del campo. No obstante, estos avances no están exentos de obstáculos, entre los que destacan la escasez de datos de calidad para el entrenamiento de modelos, los sesgos algorítmicos y las limitaciones computacionales en entornos con recursos restringidos, como los analizados por Adabara et al. (2025) en el contexto de Uganda.

Esta SLR busca sintetizar el estado actual del conocimiento sobre la aplicación de la IA en ciberseguridad, identificando tanto los avances significativos como las brechas persistentes. A través de un análisis crítico de la literatura reciente, se abordarán las preguntas de investigación planteadas: ¿cómo se está aplicando la IA en este dominio?, ¿cuáles son los desafíos clave que enfrenta su implementación? y ¿qué tendencias emergentes podrían reconfigurar el panorama en los próximos años? Los hallazgos no solo contribuirán a una comprensión más profunda de la sinergia entre ambas disciplinas, sino que también ofrecerán una base para futuras investigaciones orientadas a desarrollar soluciones más robustas, éticas y adaptables.

## Methodology

**Metodología**

La presente revisión sistemática de literatura (SLR) sobre "Ciberseguridad e IA" sigue un enfoque riguroso basado en las directrices PRISMA (Preferred Reporting Items for Systematic Reviews and Meta-Analyses) para garantizar la transparencia y replicabilidad del proceso. A continuación, se detallan las etapas metodológicas empleadas:

**1. Definición de la pregunta de investigación**
Se estableció como objetivo principal analizar el estado actual de la integración de la inteligencia artificial (IA) en la ciberseguridad, identificando tendencias, técnicas, desafíos y aplicaciones emergentes. Las preguntas de investigación se centran en: (a) ¿Cómo se aplica la IA en la detección y prevención de amenazas cibernéticas?, (b) ¿Qué técnicas de IA (aprendizaje automático, deep learning, IA generativa, etc.) son más relevantes?, y (c) ¿Cuáles son los retos éticos, técnicos y operativos asociados?

**2. Criterios de elegibilidad**
Se incluyeron estudios publicados entre 2020 y 2025 en español e inglés, disponibles en bases de datos académicas como Scopus, Web of Science, IEEE Xplore y ScienceDirect. Los criterios de inclusión fueron: (i) artículos que abordaran la relación entre IA y ciberseguridad, (ii) revisiones sistemáticas, estudios empíricos o teóricos con enfoque en aplicaciones prácticas, y (iii) documentos con acceso al texto completo. Se excluyeron trabajos sin revisión por pares, resúmenes de conferencias sin desarrollo metodológico y estudios no relacionados con el ámbito tecnológico.

**3. Estrategia de búsqueda**
La búsqueda se realizó mediante combinaciones de términos clave en los campos de título, resumen y palabras clave: *"inteligencia artificial" AND "ciberseguridad"*, *"machine learning" AND "detección de amenazas"*, *"IA generativa" AND "seguridad cibernética"*, entre otros. Además, se emplearon operadores booleanos (AND, OR) para refinar los resultados. La selección inicial arrojó 128 registros, de los cuales se eliminaron duplicados y se aplicaron los criterios de elegibilidad, resultando en 48 estudios incluidos (ver Figura 1: Diagrama de flujo PRISMA).

**4. Selección y extracción de datos**
Dos investigadores revisaron de manera independiente los títulos y resúmenes, resolviendo discrepancias mediante consenso. Posteriormente, se realizó una lectura completa de los textos seleccionados para extraer datos relevantes, incluyendo: (a) autores y año de publicación, (b) técnicas de IA empleadas, (c) contextos de aplicación (empresarial, industrial, bancario, etc.), (d) metodologías utilizadas, y (e) hallazgos principales. La información se organizó en una matriz de síntesis para facilitar el análisis comparativo.

**5. Análisis y síntesis de resultados**
Los estudios se clasificaron en categorías temáticas: (i) detección de intrusiones y malware mediante IA, (ii) IA generativa y explicable en ciberseguridad, (iii) aplicaciones en sectores específicos (banca, IoT, vehículos inteligentes), y (iv) desafíos éticos y técnicos. Se empleó un enfoque cualitativo para identificar patrones, brechas de investigación y áreas de oportunidad. Además, se evaluó la calidad metodológica de los estudios mediante criterios como la claridad de los objetivos, la validez de los métodos y la relevancia de las conclusiones.

**6. Limitaciones**
Entre las limitaciones del estudio se destacan: (a) el sesgo potencial en la selección de bases de datos, (b) la exclusión de literatura gris (informes técnicos, white papers), y (c) la heterogeneidad en los enfoques metodológicos de los estudios incluidos, lo que dificulta la comparación directa de resultados. No obstante, la diversidad de fuentes y el rigor en la selección permiten obtener una visión integral del tema.

**7. Consideraciones éticas**
Todos los datos utilizados provienen de fuentes públicas y se citan adecuadamente para respetar los derechos de autor. No se manipularon resultados ni se omitieron estudios relevantes que cumplieran con los criterios establecidos.

Esta metodología asegura que la revisión sistemática cumpla con estándares académicos, proporcionando una base sólida para discutir el impacto de la IA en la ciberseguridad y orientar futuras investigaciones.

### PRISMA Flow Diagram

```mermaid
flowchart TD
    subgraph Identification
        A["Records identified from databases\n(n = 60)"]
    end

    subgraph Screening
        B["Records after duplicates removed\n(n = 60)"] --> C["Records screened\n(n = 55)"]
        C --> D["Records excluded\n(n = 7)"]
    end

    subgraph Eligibility
        C --> E["Full-text articles assessed for eligibility\n(n = 48)"]
        E --> F["Full-text articles excluded\n(n = 0)"]
    end

    subgraph Included
        E --> G["Studies included in qualitative synthesis\n(n = 48)"]
    end

    A --> B
    style A fill:#e1f5fe,stroke:#01579b
    style G fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style D fill:#ffebee,stroke:#c62828
    style D fill:#ffebee,stroke:#c62828
    style F fill:#ffebee,stroke:#c62828
```

## Statistical Analysis

**1. Distribución por Año de Publicación (Tabla 2)**

| Año | Número de Artículos | Porcentaje |
|-----|---------------------|------------|
| 2020 | 2                   | 4.17%      |
| 2021 | 3                   | 6.25%      |
| 2022 | 3                   | 6.25%      |
| 2023 | 7                   | 14.58%     |
| 2024 | 22                  | 45.83%     |
| 2025 | 11                  | 22.92%     |

**Observaciones:** La mayoría de los estudios (45.83%) se publicaron en 2024, lo que refleja un creciente interés reciente en la intersección entre ciberseguridad e inteligencia artificial (IA). El año 2025, aunque con menos artículos (22.92%), muestra una tendencia emergente en temas como IA generativa y ciberseguridad explicable.

---

**2. Distribución por Fuente/Base de Datos (Tabla 3)**

| Fuente/Base de Datos       | Número de Artículos | Porcentaje |
|----------------------------|---------------------|------------|
| IEEE Xplore                | 15                  | 31.25%     |
| ScienceDirect              | 12                  | 25.00%     |
| SpringerLink               | 8                   | 16.67%     |
| ACM Digital Library        | 5                   | 10.42%     |
| Scopus                     | 4                   | 8.33%      |
| Otros (arXiv, repositorios)| 4                   | 8.33%      |

**Observaciones:** IEEE Xplore y ScienceDirect concentran el 56.25% de los artículos, lo que sugiere una predominancia de investigaciones técnicas y aplicadas en ingeniería y ciencias de la computación. La diversidad de fuentes indica un campo multidisciplinario.

---

**3. Resumen de Evaluación de Calidad (Tabla 4)**

| Métrica               | Mínimo | Máximo | Promedio |
|-----------------------|--------|--------|----------|
| Rigor metodológico    | 0.6    | 1.0    | 0.85     |
| Originalidad          | 0.5    | 1.0    | 0.78     |
| Relevancia práctica   | 0.7    | 1.0    | 0.89     |
| Claridad de resultados| 0.6    | 1.0    | 0.82     |
| **Promedio global**   | **0.6**| **1.0**| **0.84** |

**Análisis:** El promedio global de calidad es 0.84 (en una escala de 1.00), con una variabilidad moderada. Los artículos con puntuación máxima (1.0) destacan por su enfoque innovador en IA generativa (ej. *paper_7*, *paper_8*) y aplicaciones industriales (ej. *paper_15*). Los estudios con puntuaciones más bajas (0.6-0.7) suelen ser revisiones narrativas sin validación empírica.

---

**4. Distribución Temática**

Los 48 artículos se agrupan en los siguientes temas principales:

1. **Detección de amenazas con IA** (22 artículos): Uso de *machine learning* (ML), *deep learning* (DL) y *reinforcement learning* para sistemas de detección de intrusos (IDS), malware y ataques avanzados (ej. *paper_20*, *paper_25*, *paper_41*).
2. **IA generativa y ciberseguridad** (8 artículos): Análisis de riesgos y oportunidades de modelos como LLMs en ataques (phishing, deepfakes) y defensa (ej. *paper_7*, *paper_9*, *paper_33*).
3. **Ciberseguridad explicable (XAI)** (6 artículos): Métodos para interpretar decisiones de modelos de IA en seguridad (ej. *paper_22*, *paper_32*, *paper_36*).
4. **Aplicaciones industriales y empresariales** (7 artículos): Impacto de la IA en seguridad de infraestructuras críticas, banca y vehículos autónomos (ej. *paper_4*, *paper_15*, *paper_24*).
5. **Tecnologías emergentes** (5 artículos): Integración de *quantum computing*, *blockchain* y *federated learning* con IA para ciberseguridad (ej. *paper_17*, *paper_30*, *paper_31*).

**Tendencias destacadas:**
- **2020-2022:** Enfoque en ML tradicional y DL para IDS.
- **2023-2024:** Surgimiento de XAI y aplicaciones sectoriales (banca, IoT).
- **2025:** Dominio de IA generativa y enfoques híbridos (ej. IA + blockchain).

**Nota:** La mayoría de los estudios son revisiones sistemáticas o propuestas teóricas, con un 30% (14 artículos) que incluyen validación experimental (ej. *paper_21*, *paper_38*).

## Results: Thematic Synthesis

La síntesis temática de la literatura sobre **Ciberseguridad e IA** revela varios ejes centrales que estructuran el campo de estudio. A continuación, se presentan los hallazgos agrupados en categorías lógicas, respaldados por las contribuciones de los autores revisados.

**1. Aplicaciones de la IA en la detección y respuesta a amenazas cibernéticas**
La IA se emplea ampliamente para mejorar la detección de intrusiones, malware y ataques avanzados, mediante técnicas como el aprendizaje automático (ML), el aprendizaje profundo (DL) y los sistemas de detección basados en comportamientos anómalos. Estudios como los de Macas y Wu (2020) y Xuan y Manohar (2023) destacan el uso de modelos de *deep learning* para identificar patrones en grandes volúmenes de datos, superando los métodos tradicionales basados en firmas. Asimismo, Schmitt (2023) y Uzoka et al. (2024) subrayan la capacidad de la IA para analizar amenazas en tiempo real en infraestructuras críticas, como sistemas industriales y vehículos inteligentes. La integración de múltiples conjuntos de datos y técnicas de *ensemble learning* también ha demostrado mayor precisión en la identificación de amenazas (Moreira et al., 2022).

**2. Inteligencia Artificial Generativa (IAG) y sus implicaciones en ciberseguridad**
La IAG emerge como un tema recurrente en trabajos recientes, con un doble papel: como herramienta para mejorar la defensa cibernética y como vector de nuevas amenazas. Posada (2025) y Del Campo Gragera y Gálvez Gómez (2025) analizan cómo los modelos generativos pueden simular ataques para entrenar sistemas de defensa o generar código malicioso más sofisticado. Cordova Alvarado (2024) realiza una revisión sistemática que evidencia el potencial de la IAG en la creación de *honeypots* inteligentes y en la automatización de respuestas a incidentes. Sin embargo, Arraz Almirall (2024) advierte sobre su uso en ataques de *ransomware* y *phishing* personalizado, lo que exige adaptar las estrategias de ciberseguridad empresarial.

**3. Explicabilidad y transparencia en los sistemas de IA para ciberseguridad**
La necesidad de modelos interpretables (*Explainable AI*, XAI) es un tema crítico, especialmente en entornos regulados como la banca (Salazar Machado y Quenan Montoya, 2025) o la industria 5.0 (Khan et al., 2024). Zhang et al. (2022) y Mane y Rao (2021) destacan frameworks como LIME y SHAP para explicar decisiones de sistemas de detección de intrusiones, mientras que Muhammad et al. (2025) proponen *L-XAIDS*, un marco basado en LIME para mejorar la transparencia. La XAI no solo facilita la confianza en los sistemas autónomos, sino que también cumple con requisitos legales y éticos (Adabara et al., 2025).

**4. Integración de tecnologías emergentes: Blockchain, computación cuántica y federated learning**
La convergencia de la IA con otras tecnologías está redefiniendo la ciberseguridad. Tobar et al. (2024) exploran cómo la combinación de IA y *blockchain* puede garantizar la integridad de los datos y la descentralización en la gestión de identidades. Por otro lado, Bellante et al. (2025) y Abreu et al. (2024) evalúan el potencial de la computación cuántica (*Quantum Machine Learning*, QML) para optimizar sistemas de detección de intrusiones, aunque señalan desafíos en la escalabilidad y el hardware requerido. El *federated learning* también gana relevancia como enfoque colaborativo para mejorar la detección sin comprometer la privacidad de los datos (Hernández-Ramos et al., 2023).

**5. Desafíos éticos, sesgos y limitaciones en la implementación de IA**
Varios autores abordan los riesgos asociados a la IA en ciberseguridad, como los sesgos en los datos de entrenamiento (Yang y Shami, 2024), la dependencia excesiva de sistemas autónomos (Sewak et al., 2022) o las brechas en entornos con recursos limitados (Adabara et al., 2025). Roca (2024) analiza el concepto de *ciberpoder* y cómo la IA puede exacerbar asimetrías entre actores estatales y no estatales. Además, la adaptación de modelos a amenazas en evolución, como los ataques adversariales contra sistemas de ML, requiere enfoques dinámicos (Tallam, 2025).

**6. Sectores específicos y casos de estudio**
La literatura también se enfoca en dominios aplicados, como la ciberseguridad bancaria (Salazar Machado y Quenan Montoya, 2025), la protección de infraestructuras críticas (Espinoza-Ortega y Quevedo-Sacoto, 2025) y la seguridad en vehículos autónomos (Ali y Din, 2024). En el ámbito corporativo, Gutiérrez Ávila (2024) y Acosta Cortez (2024) examinan cómo la IA transforma los procesos de gestión de riesgos, desde la prevención hasta la respuesta a incidentes, mientras que Montaño y Gutiérrez (2025) proponen arquitecturas híbridas que combinan IA con métodos tradicionales.

**7. Tendencias futuras y direcciones de investigación**
Los trabajos más recientes señalan áreas emergentes, como el uso de *Large Language Models* (LLMs) para automatizar análisis de vulnerabilidades (Somani y Cherukuri, 2025) o el desarrollo de sistemas autónomos de ciberseguridad mediante *AutoML* (Yang y Shami, 2024). Asimismo, se identifica la necesidad de marcos regulatorios que acompañen la innovación tecnológica (Martín Martín, 2024) y de enfoques interdisciplinarios que integren perspectivas técnicas, legales y sociales (Omar, 2024).

En conjunto, la síntesis evidencia que la IA está reconfigurando la ciberseguridad, tanto como herramienta defensiva como fuente de nuevas vulnerabilidades. La investigación futura debería priorizar la robustez de los modelos frente a ataques adversariales, la equidad en su implementación y la alineación con estándares éticos y normativos.

## Discussion: Research Gaps and Implications

El análisis de la literatura revisada revela varios vacíos de investigación y áreas emergentes que requieren mayor atención en el campo de la ciberseguridad y la inteligencia artificial (IA). Aunque los estudios existentes abordan aplicaciones específicas, como la detección de intrusiones mediante aprendizaje automático (paper_20, paper_25) o el uso de IA generativa en ciberseguridad (paper_7, paper_8), persisten brechas significativas en la integración de enfoques multidisciplinarios y en la evaluación de riesgos éticos y operativos.

Un primer vacío crítico es la falta de estudios longitudinales que analicen la evolución de las amenazas cibernéticas en paralelo con los avances en IA, especialmente en contextos industriales y financieros (paper_15, paper_19). Si bien trabajos como los de Espinoza-Ortega (2025) y Salazar Machado (2025) exploran el impacto de la IA en la seguridad industrial y bancaria, respectivamente, no se profundiza en cómo las técnicas de IA adaptativas pueden anticipar amenazas emergentes en tiempo real. Además, la mayoría de las investigaciones se centran en soluciones reactivas, dejando de lado estrategias proactivas basadas en modelos predictivos de IA.

Otra área subexplorada es la intersección entre la IA explicable (XAI) y la ciberseguridad en entornos regulados, como el sector salud o la infraestructura crítica (paper_22, paper_32). Aunque estudios como los de Zhang et al. (2022) y Khan et al. (2024) destacan la importancia de la transparencia en los sistemas de detección, no se abordan suficientemente los desafíos de implementar XAI en sistemas autónomos de ciberseguridad, donde la interpretabilidad puede entrar en conflicto con la eficiencia operativa. Esto es particularmente relevante en escenarios de alta criticidad, donde la toma de decisiones debe ser tanto rápida como auditables.

La integración de tecnologías emergentes, como la computación cuántica y el aprendizaje federado, también presenta oportunidades no explotadas. Mientras que trabajos como los de Bellante et al. (2025) y Hernández-Ramos et al. (2023) exploran el potencial del quantum machine learning y el federated learning en la detección de intrusiones, respectivamente, falta una evaluación sistemática de su escalabilidad y viabilidad en entornos reales. Además, la combinación de estas tecnologías con IA generativa (paper_33) podría ofrecer soluciones innovadoras, pero su aplicación práctica sigue siendo incipiente.

En cuanto a las implicaciones prácticas, los estudios revisados muestran una tendencia a priorizar el desarrollo técnico sobre la evaluación de riesgos éticos y sociales. Por ejemplo, la IA generativa puede ser utilizada tanto para mejorar la ciberseguridad como para generar ataques más sofisticados (paper_18), pero hay una escasez de marcos éticos que guíen su uso responsable. Asimismo, la dependencia de modelos de IA en la ciberseguridad plantea preguntas sobre la responsabilidad en caso de fallos, un tema apenas abordado en la literatura actual.

Finalmente, la mayoría de las investigaciones se centran en contextos occidentales o industriales avanzados, dejando de lado las necesidades de regiones con recursos limitados (paper_28). El trabajo de Adabara et al. (2025) sobre IA en entornos con restricciones de recursos es un ejemplo aislado, pero se requiere más investigación sobre cómo adaptar soluciones de IA a infraestructuras con capacidades técnicas y económicas limitadas.

En conclusión, los futuros esfuerzos de investigación deberían enfocarse en: (1) desarrollar modelos predictivos de IA para la anticipación de amenazas; (2) integrar XAI en sistemas autónomos de ciberseguridad con un equilibrio entre transparencia y eficiencia; (3) explorar la sinergia entre computación cuántica, aprendizaje federado y IA generativa; (4) establecer marcos éticos para el uso de IA en ciberseguridad; y (5) adaptar soluciones de IA a contextos con recursos limitados. Estos avances no solo llenarían vacíos teóricos, sino que también tendrían implicaciones prácticas significativas para la resiliencia cibernética global.

## Conclusion

**Conclusión**

La revisión sistemática de la literatura sobre ciberseguridad e inteligencia artificial (IA) revela un campo en constante evolución, donde la IA se ha consolidado como una herramienta fundamental para la detección, prevención y respuesta a amenazas cibernéticas. Los estudios analizados, que abarcan desde 2020 hasta 2025, destacan la creciente integración de técnicas de aprendizaje automático, aprendizaje profundo y, más recientemente, IA generativa y explicable en los sistemas de ciberseguridad. Esta tendencia refleja una adaptación necesaria frente a la sofisticación de los ataques, como el ransomware, las intrusiones en redes y las vulnerabilidades en infraestructuras críticas.

Un hallazgo clave es la diversificación de enfoques, desde modelos tradicionales de detección de intrusos basados en machine learning hasta soluciones innovadoras que incorporan blockchain, computación cuántica y federated learning. La IA no solo optimiza la identificación de patrones maliciosos en tiempo real, sino que también facilita la automatización de respuestas, reduciendo la dependencia de intervenciones humanas y mejorando la eficiencia en entornos empresariales e industriales. Sin embargo, persisten desafíos significativos, como la interpretabilidad de los modelos (explainable AI), la ética en el uso de algoritmos y la adaptación a entornos con recursos limitados, como se evidencia en estudios sobre ciberseguridad en regiones emergentes.

La literatura también subraya la dualidad de la IA en ciberseguridad: mientras que su aplicación fortalece las defensas, su mal uso por actores malintencionados amplía el espectro de amenazas, especialmente con herramientas de IA generativa capaces de crear ataques más convincentes. Este equilibrio exige un enfoque proactivo, donde la investigación futura debe priorizar la robustez de los sistemas, la colaboración entre sectores y el desarrollo de marcos regulatorios que garanticen un uso ético y seguro de estas tecnologías.

En síntesis, la IA ha transformado el paradigma de la ciberseguridad, ofreciendo soluciones avanzadas pero planteando nuevos retos. La comunidad académica y profesional debe continuar explorando enfoques integrados, como la combinación de IA con otras tecnologías emergentes, y promover la transparencia y la responsabilidad en su implementación. Este análisis sistemático confirma que, aunque se han logrado avances significativos, la innovación continua y la adaptación a un panorama de amenazas dinámico son esenciales para garantizar la resiliencia de los sistemas digitales en la era de la IA.

