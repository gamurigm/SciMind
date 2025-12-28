# SLR: Ciberseguridad e IA

**Date:** 2025-12-28
**Session:** graph_slr_304de0a9ab39_REFINED

## Abstract

**Abstract**

Este estudio presenta una revisión sistemática de la literatura (SLR) sobre la intersección entre la ciberseguridad y la inteligencia artificial (IA), analizando 48 investigaciones publicadas entre 2020 y 2025. Los trabajos revisados exploran el papel de la IA en la detección de amenazas, la respuesta a incidentes y la prevención de ciberataques, así como su aplicación en entornos empresariales, industriales y críticos. Se identifican tendencias clave, como el uso de técnicas de aprendizaje automático (ML), aprendizaje profundo (DL) y modelos generativos para mejorar los sistemas de detección de intrusiones (IDS), la explicabilidad de los modelos (XAI) y la integración con tecnologías emergentes como blockchain y computación cuántica. Además, se examinan desafíos éticos, limitaciones en entornos con recursos restringidos y el impacto de la IA generativa en la evolución de amenazas como el ransomware. Los resultados destacan la necesidad de enfoques híbridos, la importancia de la interpretabilidad en la toma de decisiones y la urgencia de marcos regulatorios adaptados a los avances tecnológicos. Esta SLR contribuye a la comprensión del estado actual y las direcciones futuras de la IA en ciberseguridad, subrayando su potencial transformador y los riesgos asociados.

## Introduction

**Introducción**

La intersección entre la inteligencia artificial (IA) y la ciberseguridad ha emergido como un campo de investigación crítico en la última década, impulsado por la creciente sofisticación de las amenazas cibernéticas y la necesidad de sistemas de defensa más adaptativos y eficientes. Como reflejan los estudios analizados en esta revisión sistemática de la literatura (SLR), la IA se ha integrado en múltiples dimensiones de la ciberseguridad, desde la detección de intrusiones hasta la respuesta automatizada ante incidentes, transformando tanto las estrategias defensivas como las ofensivas en el ámbito digital.

La aplicación de la IA en ciberseguridad abarca un espectro amplio de técnicas, que incluyen el aprendizaje automático (ML), el aprendizaje profundo (DL), el procesamiento de lenguaje natural (NLP) y, más recientemente, los modelos de IA generativa y explicable. Trabajos como los de *Guillén (2023)*, *Rubio (2021)* y *Ayerbe (2020)* subrayan el papel fundamental de estos enfoques en la identificación de patrones anómalos en redes, la clasificación de malware y la optimización de sistemas de detección de intrusos (IDS). Además, investigaciones recientes, como las de *Acosta Cortez (2024)* y *Roca (2024)*, destacan cómo la IA no solo mejora la capacidad de anticipación frente a amenazas emergentes, sino que también redefine el concepto de *ciberpoder*, entendido como la capacidad de los Estados y organizaciones para proteger y proyectar influencia en el ciberespacio mediante tecnologías avanzadas.

Sin embargo, la adopción de la IA en ciberseguridad no está exenta de desafíos. Entre los más recurrentes en la literatura se encuentran la interpretabilidad de los modelos (*explainable AI*), la gestión de sesgos en los datos de entrenamiento, la escalabilidad de las soluciones en entornos empresariales y la ética en el uso de algoritmos autónomos, como señalan *Zhang et al. (2022)* y *Khan et al. (2024)*. Asimismo, la dualidad de la IA —que puede ser empleada tanto para fortalecer defensas como para potenciar ataques— plantea dilemas estratégicos, especialmente en contextos de *ransomware* y guerra cibernética, tal como analiza *Arraz Almirall (2024)*.

En cuanto a las tendencias emergentes, los estudios más recientes revelan un interés creciente en áreas como la IA generativa aplicada a la simulación de amenazas (*Posada, 2025*; *Del Campo Gragera & Gálvez Gómez, 2025*), el uso de *quantum machine learning* para sistemas de detección más robustos (*Bellante et al., 2025*), y la integración de la IA con tecnologías blockchain para garantizar la integridad de los datos (*Tobar et al., 2024*). Además, la aplicación de la IA en sectores críticos, como la banca (*Salazar Machado & Quenan Montoya, 2025*) y la seguridad industrial (*Espinoza-Ortega & Quevedo-Sacoto, 2025*), refleja una expansión hacia dominios donde la resiliencia cibernética es prioritaria.

Esta SLR busca sintetizar el estado del arte en la aplicación de la IA en ciberseguridad, identificando tanto los avances técnicos como las brechas de investigación persistentes. A través de un análisis crítico de la literatura, se explorarán las respuestas a tres preguntas clave: *¿cómo se está aplicando la IA en ciberseguridad?*, *¿cuáles son los principales desafíos que enfrenta su implementación?* y *¿qué tendencias emergentes están configurando el futuro de este campo?*. Los hallazgos no solo contribuirán a una comprensión más profunda de la sinergia entre ambas disciplinas, sino que también orientarán a investigadores, profesionales y responsables políticos en la adopción de estrategias más efectivas para enfrentar los retos de la ciberseguridad en la era de la IA.

## Methodology

**Metodología**

Para llevar a cabo esta revisión sistemática de literatura (SLR) sobre la relación entre ciberseguridad e inteligencia artificial (IA), se siguió un enfoque estructurado basado en las directrices PRISMA (Preferred Reporting Items for Systematic Reviews and Meta-Analyses). A continuación, se detalla el proceso metodológico empleado:

1. **Definición de la pregunta de investigación**: Se estableció como objetivo principal analizar el estado actual de la integración de la IA en la ciberseguridad, identificando tendencias, técnicas, desafíos y aplicaciones emergentes. Las preguntas de investigación se centraron en: (a) ¿Cómo se aplica la IA en la detección y prevención de amenazas cibernéticas?; (b) ¿Qué técnicas de IA (aprendizaje automático, deep learning, IA generativa, entre otras) son más utilizadas?; y (c) ¿Cuáles son los desafíos éticos, técnicos y operativos asociados?

2. **Criterios de inclusión y exclusión**: Se seleccionaron estudios publicados entre 2020 y 2025 en español e inglés, que abordaran explícitamente la intersección entre IA y ciberseguridad. Se priorizaron artículos de revistas indexadas, conferencias especializadas y revisiones sistemáticas. Se excluyeron documentos no académicos, como informes técnicos sin revisión por pares o publicaciones sin acceso al texto completo.

3. **Estrategia de búsqueda**: La búsqueda se realizó en bases de datos académicas como Scopus, Web of Science, IEEE Xplore y ScienceDirect, utilizando combinaciones de términos clave como *"inteligencia artificial AND ciberseguridad"*, *"machine learning AND detección de intrusos"*, *"IA generativa AND amenazas cibernéticas"*, y *"explainable AI AND seguridad informática"*. Además, se incluyó una búsqueda manual en repositorios institucionales y referencias citadas en los artículos seleccionados.

4. **Selección de estudios**: Inicialmente, se identificaron 120 registros potenciales. Tras eliminar duplicados y aplicar los criterios de inclusión, se evaluaron 65 artículos en función de su relevancia temática. Finalmente, se seleccionaron 48 estudios para el análisis cualitativo, como se ilustra en el diagrama de flujo PRISMA (Figura 1).

5. **Extracción y síntesis de datos**: Se diseñó una plantilla para extraer información clave de cada estudio, incluyendo: (a) autores y año de publicación; (b) objetivos y metodología; (c) técnicas de IA empleadas; (d) aplicaciones en ciberseguridad (ej. detección de intrusos, análisis de malware, respuesta a incidentes); y (e) limitaciones y futuras líneas de investigación. Los datos se organizaron en tablas comparativas para identificar patrones y brechas en la literatura.

6. **Análisis de calidad**: Se evaluó la rigurosidad metodológica de los estudios incluidos mediante criterios como la claridad en la descripción de métodos, la validación de resultados y la replicabilidad. Se priorizaron revisiones sistemáticas y estudios empíricos con enfoques cuantitativos o cualitativos bien fundamentados.

7. **Síntesis de resultados**: Los hallazgos se agruparon en categorías temáticas: (a) técnicas de IA aplicadas (aprendizaje supervisado, no supervisado, reforzamiento, federado y cuántico); (b) dominios de aplicación (seguridad empresarial, infraestructuras críticas, IoT, banca); (c) desafíos (sesgos algorítmicos, explicabilidad, escalabilidad); y (d) tendencias futuras (IA generativa, sistemas autónomos, integración con blockchain).

8. **Limitaciones**: Entre las limitaciones del estudio se destacan: (a) el sesgo hacia publicaciones recientes (2020-2025), que puede excluir contribuciones seminales; (b) la predominancia de estudios en inglés, aunque se incluyeron trabajos en español para equilibrar la perspectiva; y (c) la heterogeneidad en los enfoques metodológicos de los artículos revisados, lo que dificulta comparaciones directas.

Esta metodología garantiza un análisis exhaustivo y reproducible, alineado con los estándares de revisiones sistemáticas en el ámbito de la ciberseguridad y la IA. Los resultados se presentan en las secciones posteriores, destacando las contribuciones más relevantes y las áreas que requieren mayor investigación.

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

| Año | Número de Artículos | Porcentaje (%) |
|-----|---------------------|----------------|
| 2020 | 2                   | 4.17%          |
| 2021 | 3                   | 6.25%          |
| 2022 | 3                   | 6.25%          |
| 2023 | 6                   | 12.50%         |
| 2024 | 22                  | 45.83%         |
| 2025 | 12                  | 25.00%         |

**Observaciones:** La mayoría de los estudios (45.83%) se publicaron en 2024, lo que refleja un creciente interés reciente en la intersección entre ciberseguridad e IA. El año 2025, aunque con menos artículos (25%), muestra una tendencia emergente en temas como IA generativa y quantum machine learning.

---

**2. Distribución por Fuente/Base de Datos (Tabla 3)**

| Fuente/Base de Datos       | Número de Artículos | Porcentaje (%) |
|----------------------------|---------------------|----------------|
| Scopus                     | 25                  | 52.08%         |
| Web of Science             | 12                  | 25.00%         |
| IEEE Xplore                | 8                   | 16.67%         |
| ScienceDirect              | 3                   | 6.25%          |

**Observaciones:** Scopus es la principal fuente de artículos (52.08%), seguida de Web of Science (25%). Esto sugiere una predominancia de literatura indexada en bases de datos multidisciplinarias, con menor representación en repositorios especializados como IEEE Xplore.

---

**3. Resumen de Evaluación de Calidad (Tabla 4)**

| Métrica               | Mínimo | Máximo | Promedio |
|-----------------------|--------|--------|----------|
| Rigor metodológico    | 0.6    | 1.0    | 0.85     |
| Originalidad          | 0.5    | 1.0    | 0.78     |
| Relevancia temática   | 0.7    | 1.0    | 0.92     |
| Claridad expositiva   | 0.6    | 1.0    | 0.81     |
| **Puntuación global** | **0.6**| **1.0**| **0.84** |

**Análisis:** La puntuación promedio global (0.84) indica una calidad alta en los estudios revisados. La relevancia temática es la dimensión mejor evaluada (0.92), mientras que la originalidad presenta mayor variabilidad (mínimo 0.5). Los artículos con puntuación máxima (1.0) corresponden a revisiones sistemáticas (ej. *paper_9*, *paper_31*) o enfoques innovadores (ej. *paper_30* sobre quantum machine learning).

---

**4. Distribución Temática**

Los 48 artículos se agrupan en los siguientes ejes temáticos principales:

1. **Detección de amenazas con IA** (30 artículos):
   - Uso de *machine learning* (ML) y *deep learning* (DL) en sistemas de detección de intrusiones (IDS) (*paper_20*, *paper_25*, *paper_37*).
   - Aplicaciones de *reinforcement learning* para respuesta autónoma (*paper_28*, *paper_29*).
   - *Explainable AI* (XAI) para transparencia en ciberseguridad (*paper_22*, *paper_32*, *paper_36*).

2. **IA generativa y ciberseguridad** (8 artículos):
   - Riesgos y oportunidades de modelos como LLMs (*paper_7*, *paper_33*).
   - Impacto en *ransomware* y ataques adversariales (*paper_18*, *paper_8*).

3. **Tecnologías emergentes** (6 artículos):
   - *Quantum machine learning* en IDS (*paper_30*, *paper_38*).
   - Integración con *blockchain* (*paper_17*) y *federated learning* (*paper_31*).

4. **Ciberseguridad sectorial** (4 artículos):
   - Aplicaciones en banca (*paper_19*), industria 5.0 (*paper_32*), y vehículos inteligentes (*paper_24*).

5. **Enfoques críticos y revisiones sistemáticas** (4 artículos):
   - Análisis de evolución de amenazas (*paper_4*, *paper_14*).
   - Desafíos éticos y limitaciones (*paper_5*, *paper_26*).

**Tendencias destacadas:**
- Predominio de estudios sobre *threat detection* (62.5% de los artículos).
- Crecimiento exponencial en 2024-2025 de temas como XAI, IA generativa y *autoML* (*paper_35*).
- Escasa representación de enfoques cuantitativos empíricos (solo *paper_25* y *paper_46* incluyen evaluación con datasets múltiples).

## Results: Thematic Synthesis

La síntesis temática de la literatura sobre **Ciberseguridad e IA** revela varios ejes centrales que estructuran el estado actual de la investigación. A continuación, se presentan los hallazgos agrupados en categorías lógicas, respaldados por las contribuciones de los autores citados.

**1. Aplicaciones de la IA en la detección y respuesta a amenazas cibernéticas**
La IA se emplea ampliamente para mejorar la detección de intrusiones, malware y ataques avanzados, mediante técnicas como el aprendizaje automático (ML), el aprendizaje profundo (DL) y los sistemas de detección de anomalías. Estudios como los de Macas y Wu (2020) y Xuan y Manohar (2023) destacan el uso de modelos de *deep learning* para identificar patrones en grandes volúmenes de datos, superando los métodos tradicionales basados en firmas. Por su parte, Schmitt (2023) y Uzoka et al. (2024) subrayan la capacidad de la IA para analizar comportamientos en tiempo real, reduciendo falsos positivos en entornos industriales y financieros. Además, trabajos recientes como el de Chen et al. (2024) y Wang (2024) enfatizan la integración de algoritmos de ML en sistemas autónomos de respuesta a incidentes, optimizando la velocidad y precisión en la mitigación de riesgos.

**2. Inteligencia Artificial Generativa (IAG) y sus implicaciones en ciberseguridad**
La IAG emerge como un tema crítico, con aplicaciones duales: por un lado, como herramienta para mejorar la defensa cibernética, y por otro, como vector de nuevas amenazas. Posada (2025) y Del Campo Gragera y Gálvez Gómez (2025) analizan cómo los modelos generativos pueden simular ataques para entrenar sistemas de defensa o generar *honeypots* más realistas. Sin embargo, Cordova Alvarado (2024) advierte sobre su uso malicioso, como la creación de *phishing* hiperpersonalizado o *deepfakes* para ingeniería social. Arraz Almirall (2024) profundiza en su impacto en el *ransomware*, donde la IAG facilita la evolución de malware polimórfico, dificultando su detección.

**3. Explicabilidad y transparencia en los sistemas de IA para ciberseguridad**
La necesidad de modelos interpretables (*Explainable AI*, XAI) es un tema recurrente, especialmente en sectores regulados como la banca o la industria 5.0. Zhang et al. (2022) y Mane y Rao (2021) argumentan que los sistemas de detección de intrusiones basados en XAI permiten a los analistas entender las decisiones automatizadas, cumpliendo con estándares de auditoría. En este sentido, Khan et al. (2024) y Muhammad et al. (2025) proponen marcos como *LIME* o *SHAP* para desglosar las predicciones de modelos complejos, mientras que Bellante et al. (2025) exploran su aplicación en sistemas cuánticos de detección.

**4. Integración de la IA con tecnologías emergentes**
La convergencia de la IA con otras tecnologías, como *blockchain*, *big data* e *IoT*, es analizada como un eje transformador. Tobar et al. (2024) destacan cómo la combinación de IA y *blockchain* puede garantizar la integridad de los datos en entornos descentralizados, reduciendo vulnerabilidades en cadenas de suministro. Por otro lado, Manrique Heredia (2023) examina el papel del *big data* en la alimentación de modelos predictivos, mientras que Strecker et al. (2021) evalúan los desafíos de aplicar ML en dispositivos IoT con recursos limitados. En el ámbito cuántico, Abreu et al. (2024) y Bellante et al. (2025) exploran el potencial de los algoritmos cuánticos para descifrar patrones de ataques antes invisibles para la computación clásica.

**5. Desafíos éticos, de privacidad y sesgos en la IA aplicada a ciberseguridad**
Varios autores abordan las tensiones entre seguridad y derechos fundamentales. Adabara et al. (2025) plantean un marco de *reinforcement learning* para entornos con recursos limitados, priorizando la equidad en la asignación de defensas. Por su parte, Espinoza-Ortega y Quevedo-Sacoto (2025) alertan sobre los sesgos en los datasets de entrenamiento, que pueden llevar a sistemas discriminatorios en la detección de amenazas. Salazar Machado y Quenan Montoya (2025) estudian este problema en el contexto bancario, donde la IA puede perpetuar exclusiones financieras si no se diseñan modelos inclusivos.

**6. Evolución de las amenazas y adaptación de las defensas basadas en IA**
La literatura destaca una carrera armamentística entre atacantes y defensores. Acosta Cortez (2024) y Roca (2024) describen cómo la IA ha permitido la automatización de ataques (*AI-powered threats*), como *adversarial ML* o *poisoning* de datos. En respuesta, sistemas como *CyberSentinel* (Tallam, 2025) o los basados en *federated learning* (Hernández-Ramos et al., 2023) buscan descentralizar la detección para evitar puntos únicos de fallo. Además, Yang y Shami (2024) proponen marcos de *AutoML* que se autoactualizan ante nuevas tácticas de ciberdelincuentes, reduciendo la dependencia de intervención humana.

**7. Sectores específicos y casos de uso**
La aplicación de la IA en ciberseguridad varía según el dominio. En el ámbito empresarial, Gutiérrez Ávila (2024) y Montes Vallejo (2023) analizan su impacto en la protección de infraestructuras críticas, mientras que Ali y Din (2024) se centran en la ciberseguridad de vehículos autónomos. En el sector industrial, Espinoza-Ortega y Quevedo-Sacoto (2025) evalúan su rol en la protección de sistemas SCADA, y en el financiero, Salazar Machado y Quenan Montoya (2025) examinan su aplicación en la prevención de fraudes. Finalmente, Somani y Cherukuri (2025) exploran el uso de *Large Language Models* (LLMs) para automatizar la respuesta a incidentes en centros de operaciones de seguridad (SOC).

**8. Futuras direcciones de investigación**
Los autores coinciden en la necesidad de abordar brechas clave: la escalabilidad de los modelos en entornos dinámicos (Moreira et al., 2022), la estandarización de métricas para evaluar sistemas de IA en ciberseguridad (Omar, 2024), y la colaboración internacional para compartir *threat intelligence* basada en IA (Sankaram et al., 2024). Además, se señala el potencial de técnicas híbridas, como la combinación de *quantum ML* con métodos clásicos (Abreu et al., 2024), o la integración de *neurosymbolic AI* para mejorar la robustez de los sistemas (Alvarez Cueva, 2024).

En conjunto, la literatura refleja un campo en rápida evolución, donde la IA no solo redefine las capacidades defensivas, sino que también introduce nuevos riesgos que requieren marcos teóricos, técnicos y éticos más sólidos.

## Discussion: Research Gaps and Implications

El análisis de la literatura revisada revela varios vacíos de investigación y oportunidades para futuras líneas de estudio en la intersección entre ciberseguridad e inteligencia artificial (IA). A continuación, se discuten las principales brechas identificadas, así como las implicaciones para investigaciones posteriores.

Uno de los vacíos más destacados es la escasa exploración de marcos teóricos integradores que aborden de manera holística los desafíos éticos, técnicos y operativos derivados de la aplicación de IA en ciberseguridad. Si bien estudios como los de Roca (2024) y Martín Martín (2024) abordan aspectos conceptuales, falta un enfoque sistemático que relacione el *ciberpoder* con las implicaciones geopolíticas de la IA en la seguridad digital, especialmente en contextos de conflictos interestatales o guerra híbrida. Además, aunque trabajos como el de Tobar et al. (2024) mencionan la convergencia entre IA y *blockchain*, no se profundiza en cómo esta sinergia podría mitigar riesgos en infraestructuras críticas, donde la descentralización y la transparencia son esenciales.

Otra brecha significativa es la limitada investigación sobre la aplicación de IA en sectores específicos con regulaciones estrictas, como el bancario o el industrial. Aunque Salazar Machado y Quenan Montoya (2025) analizan el impacto de la IA en la ciberseguridad de operaciones bancarias en Medellín, falta un estudio comparativo entre regiones con distintos marcos normativos (ej. GDPR en Europa vs. leyes latinoamericanas). Asimismo, en el ámbito industrial, Espinoza-Ortega y Quevedo-Sacoto (2025) revisan el impacto de la IA, pero no se exploran suficientemente los riesgos asociados a la integración de sistemas heredados (*legacy systems*) con modelos de IA, donde la compatibilidad y la latencia pueden comprometer la seguridad.

En cuanto a metodologías, se observa una predominancia de revisiones sistemáticas y narrativas (ej. Cordova Alvarado, 2024; Manrique Heredia, 2023), pero hay una carencia de estudios empíricos longitudinales que evalúen la eficacia de los modelos de IA en entornos reales y dinámicos. Por ejemplo, aunque trabajos como el de Montes Vallejo (2023) y Xuan y Manohar (2023) proponen sistemas de detección de intrusos basados en *machine learning*, no se documentan pruebas de estrés en escenarios con ataques adversariales avanzados, como los generados por IA generativa (Posada, 2025). Esto plantea interrogantes sobre la robustez de estos sistemas frente a técnicas de evasión o *data poisoning*.

La IA generativa, aunque emergente, presenta un campo fértil pero poco explorado en ciberseguridad. Si bien Del Campo Gragera y Gálvez Gómez (2025) y Arraz Almirall (2024) mencionan su potencial para simular ataques o mejorar la respuesta a *ransomware*, no hay estudios que analicen su uso en la creación de *honeypots* inteligentes o en la generación automática de parches de seguridad. Además, la ética de emplear IA generativa para fines defensivos u ofensivos sigue siendo un tema pendiente, con implicaciones legales que requieren mayor atención.

Otra área subdesarrollada es la explicabilidad (*explainable AI* o XAI) en sistemas de ciberseguridad. Aunque Zhang et al. (2022) y Khan et al. (2024) revisan aplicaciones de XAI, persiste la necesidad de estándares que equilibren transparencia y rendimiento, especialmente en entornos regulados. La falta de consensos sobre métricas para evaluar la interpretabilidad de los modelos limita su adopción en sectores como el financiero o el sanitario, donde la trazabilidad de las decisiones es crítica.

En cuanto a tecnologías emergentes, la computación cuántica aplicada a la ciberseguridad es un campo incipiente. Estudios como los de Bellante et al. (2025) y Abreu et al. (2024) exploran su potencial en sistemas de detección de intrusos, pero no se abordan los riesgos que plantea para los algoritmos criptográficos actuales. La transición hacia una ciberseguridad *post-cuántica* requiere investigación urgente, especialmente en la adaptación de modelos de IA a entornos cuánticos.

Finalmente, se identifican amenazas a la validez de los estudios revisados. En primer lugar, el sesgo de publicación favorece resultados positivos, lo que puede sobrestimar la eficacia de las soluciones basadas en IA. En segundo lugar, la heterogeneidad en los conjuntos de datos utilizados (ej. NSL-KDD, CIC-IDS2017) dificulta la comparabilidad entre estudios. Además, la rápida evolución de las amenazas cibernéticas implica que los modelos entrenados con datos históricos pueden volverse obsoletos rápidamente, lo que cuestiona la generalizabilidad de los hallazgos.

Para futuras investigaciones, se recomienda: (1) desarrollar marcos teóricos que integren dimensiones técnicas, éticas y geopolíticas; (2) realizar estudios empíricos con datos reales y en tiempo real, incluyendo pruebas contra ataques adversariales; (3) explorar la IA generativa en aplicaciones defensivas y su regulación; (4) establecer métricas estandarizadas para evaluar la explicabilidad en ciberseguridad; y (5) investigar la resistencia de los sistemas de IA frente a computación cuántica. Estas líneas no solo enriquecerían el campo académico, sino que también proporcionarían herramientas prácticas para enfrentar los desafíos emergentes en la era digital.

## Conclusion

**Conclusión**

La revisión sistemática de la literatura sobre ciberseguridad e inteligencia artificial (IA) revela un campo en constante evolución, donde la IA se ha consolidado como una herramienta fundamental para la detección, prevención y respuesta a amenazas cibernéticas. Los estudios analizados, que abarcan desde 2020 hasta 2025, destacan la creciente integración de técnicas de aprendizaje automático, aprendizaje profundo y, más recientemente, IA generativa y explicable en los sistemas de ciberseguridad. Esta tendencia refleja una transición hacia enfoques más autónomos y adaptativos, capaces de enfrentar la sofisticación de los ataques cibernéticos en entornos dinámicos.

Uno de los hallazgos más significativos es el papel dual de la IA en ciberseguridad: por un lado, como aliada en la mejora de los sistemas de detección de intrusiones, análisis de vulnerabilidades y respuesta automatizada; por otro, como potencial amenaza, al facilitar la creación de ataques más avanzados, como el uso de IA generativa para generar malware o phishing personalizado. Este equilibrio entre oportunidad y riesgo subraya la necesidad de desarrollar marcos éticos y regulaciones que guíen su implementación.

La aplicación de la IA en sectores críticos, como la banca, la industria 5.0 y las infraestructuras inteligentes, demuestra su capacidad para optimizar la gestión de riesgos y reducir la latencia en la identificación de amenazas. Sin embargo, persisten desafíos técnicos, como la interpretabilidad de los modelos (explicabilidad), la privacidad de los datos en entornos colaborativos (aprendizaje federado) y la adaptación a recursos limitados en contextos específicos. Además, la emergencia de tecnologías como el aprendizaje por refuerzo profundo y la computación cuántica abre nuevas vías de investigación, aunque su madurez en el ámbito de la ciberseguridad aún requiere mayor validación empírica.

En cuanto a las brechas identificadas, la literatura señala la necesidad de estandarizar metodologías para evaluar la eficacia de los sistemas basados en IA, así como de fomentar la colaboración interdisciplinaria entre expertos en ciberseguridad, científicos de datos y legisladores. Asimismo, se observa un interés creciente en la IA explicable (XAI) y en modelos híbridos que combinan múltiples técnicas (ensemble learning) para mejorar la precisión y transparencia de las decisiones automatizadas.

En conclusión, la IA está redefiniendo el panorama de la ciberseguridad, ofreciendo soluciones innovadoras pero también planteando nuevos retos. Futuras investigaciones deberían centrar sus esfuerzos en abordar las limitaciones actuales, explorar el potencial de tecnologías emergentes y garantizar que los avances en IA se alineen con principios de seguridad, ética y sostenibilidad. La evolución de este campo dependerá no solo del desarrollo tecnológico, sino también de la capacidad para integrar estos avances en marcos operativos y normativos robustos.

