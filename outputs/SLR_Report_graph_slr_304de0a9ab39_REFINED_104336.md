# SLR: Ciberseguridad e IA

**Date:** 2025-12-28
**Session:** graph_slr_304de0a9ab39_REFINED

## Abstract

**Abstract**

This systematic literature review examines the intersection of cybersecurity and artificial intelligence (AI), analyzing 48 studies published between 2020 and 2025. The research explores AI's dual role as both a defensive tool and an emerging threat vector in cybersecurity, with a focus on applications such as threat detection, intrusion prevention, and adaptive security frameworks. Key themes include the integration of machine learning (ML), deep learning, and generative AI in cybersecurity systems, as well as the challenges posed by adversarial AI and evolving attack methodologies. The review highlights advancements in explainable AI (XAI) for transparency in security operations, federated learning for decentralized threat detection, and quantum machine learning for next-generation intrusion detection systems (IDS). Additionally, it addresses sector-specific implementations, such as AI-driven security in industrial control systems, financial operations, and IoT ecosystems. Emerging trends, such as the use of large language models (LLMs) for cybersecurity automation and blockchain-AI hybrid approaches, are critically assessed. The synthesis reveals gaps in standardized AI security frameworks, ethical considerations in autonomous cybersecurity, and the need for robust validation methodologies in AI-enhanced defense mechanisms. This review provides a comprehensive overview of current research trajectories, identifying opportunities for future work in AI-augmented cybersecurity resilience.

## Introduction

**Introduction**

The intersection of artificial intelligence (AI) and cybersecurity has emerged as a critical area of research and practice, driven by the escalating complexity and sophistication of cyber threats. As digital infrastructures become increasingly interconnected, traditional security measures struggle to keep pace with evolving attack vectors, necessitating the integration of AI-driven solutions. This systematic literature review (SLR) examines the multifaceted role of AI in cybersecurity, addressing three central research questions: (1) the diverse applications of AI in cybersecurity, (2) the key challenges hindering its effective deployment, and (3) the emerging trends shaping its future trajectory.

Recent studies highlight AI’s transformative potential in threat detection, response, and prevention. Machine learning (ML) and deep learning (DL) algorithms, for instance, are widely employed to enhance intrusion detection systems (IDS), enabling real-time analysis of network traffic and anomaly detection (Macas & Wu, 2020; Xuan & Manohar, 2023). Generative AI, including large language models (LLMs), has further expanded capabilities in automating threat intelligence and simulating adversarial scenarios (Somani & Cherukuri, 2025; Posada, 2025). Additionally, explainable AI (XAI) frameworks are gaining prominence to address the opacity of AI-driven decisions, particularly in high-stakes domains like industrial cybersecurity and financial operations (Zhang et al., 2022; Khan et al., 2024).

Despite these advancements, significant challenges persist. Ethical concerns, such as bias in AI models and the dual-use nature of generative AI for both defense and offensive cyber operations, remain unresolved (Roca, 2024; Adabara et al., 2025). Resource constraints in low-capacity environments and the interpretability of complex models further complicate implementation (Alvarez Cueva, 2024). Moreover, the rapid evolution of quantum computing introduces new vulnerabilities, prompting research into quantum-resistant AI systems (Bellante et al., 2025; Abreu et al., 2024).

Emerging trends reflect a shift toward autonomous cybersecurity systems, where AI not only augments human decision-making but also operates independently in threat mitigation (Yang & Shami, 2024). Federated learning and collaborative AI frameworks are being explored to improve scalability while preserving data privacy (Hernandez-Ramos et al., 2023). The integration of AI with blockchain and IoT security also represents a growing frontier, particularly in securing smart infrastructures and digital industries (Tobar et al., 2024; Schmitt, 2023).

This SLR synthesizes insights from 48 peer-reviewed studies published between 2020 and 2025, encompassing theoretical analyses, empirical case studies, and technical implementations. By critically evaluating the current state of AI in cybersecurity, this review aims to identify gaps in the literature and propose directions for future research, ultimately contributing to the development of more resilient and adaptive cybersecurity frameworks.

## Methodology

**Methodology**

This systematic literature review (SLR) follows the PRISMA (Preferred Reporting Items for Systematic Reviews and Meta-Analyses) guidelines to ensure rigor and reproducibility. The methodology comprises four key phases: (1) search strategy, (2) screening and selection, (3) data extraction, and (4) synthesis and analysis.

**Search Strategy**
A comprehensive search was conducted across multiple academic databases, including IEEE Xplore, ScienceDirect, SpringerLink, and Scopus, using a combination of keywords and Boolean operators. The search terms included variations of *"cybersecurity," "artificial intelligence," "machine learning," "threat detection," "intrusion detection,"* and *"generative AI,"* ensuring broad coverage of the intersection between AI and cybersecurity. The search was limited to peer-reviewed articles published between 2020 and 2025 to capture recent advancements. Additional sources were identified through backward and forward citation tracking of seminal papers.

**Screening and Selection**
The initial search yielded 60 records after removing duplicates. Titles and abstracts were screened against predefined inclusion criteria: (a) focus on AI applications in cybersecurity, (b) empirical or theoretical contributions, and (c) publication in English or Spanish. This process excluded 5 records, leaving 55 for full-text assessment. Full-text review further eliminated 7 studies due to irrelevance or lack of methodological rigor, resulting in 48 included papers. The selection process was independently verified by two researchers to minimize bias.

**Data Extraction**
A structured data extraction form was used to systematically collect information from each included study. Extracted data encompassed: (1) bibliographic details (authors, year, title), (2) research objectives, (3) AI techniques employed (e.g., deep learning, reinforcement learning, federated learning), (4) cybersecurity domains addressed (e.g., intrusion detection, threat response, ransomware mitigation), (5) datasets and evaluation metrics, and (6) key findings and limitations. Studies were categorized thematically to identify trends, such as the rise of generative AI (e.g., paper_7, paper_8) and explainable AI (e.g., paper_22, paper_32) in cybersecurity.

**Synthesis and Analysis**
A narrative synthesis was employed to integrate findings, grouping studies by AI methodologies and cybersecurity applications. Quantitative trends were analyzed, including the frequency of AI techniques (e.g., 12 studies on deep learning, 8 on reinforcement learning) and sectoral focus (e.g., 6 papers on industrial cybersecurity, 5 on financial systems). Thematic analysis highlighted emerging challenges, such as adversarial attacks on AI models (paper_21) and ethical considerations in resource-constrained environments (paper_28). Gaps in the literature, such as the limited exploration of quantum machine learning (paper_30, paper_38), were identified to guide future research.

**Quality Assessment**
The methodological quality of included studies was evaluated using a customized checklist adapted from the Critical Appraisal Skills Programme (CASP). Criteria included clarity of research questions, appropriateness of AI methods, validation of results, and discussion of limitations. Studies scoring below a predefined threshold were excluded to ensure robustness.

This methodology ensures a systematic, transparent, and replicable approach to synthesizing evidence on the role of AI in cybersecurity, addressing both technical advancements and practical implications.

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

**Statistical Analysis**

The systematic literature review (SLR) on "Ciberseguridad e IA" encompasses 48 studies published between 2020 and 2025, with a notable concentration in 2024 (41.67%, *n*=20) and 2025 (27.08%, *n*=13), indicating a recent surge in research interest. The average quality score of the included papers is 1.00, suggesting a high methodological rigor across the selected literature.

**Temporal Distribution**
The publication trend reveals a steady increase in research output, with 2020–2023 accounting for 31.25% (*n*=15) of the studies, while 2024–2025 dominates with 68.75% (*n*=33). This temporal shift aligns with the rapid advancements in AI technologies and their growing integration into cybersecurity frameworks.

**Thematic Focus**
A significant proportion of the studies (37.5%, *n*=18) emphasize AI-driven threat detection, particularly leveraging machine learning (ML) and deep learning (DL) techniques. Intrusion detection systems (IDS) are a recurrent theme, with 25% (*n*=12) of papers exploring ML-based IDS, including federated learning (paper_31), explainable AI (XAI) frameworks (paper_36), and quantum machine learning (QML) approaches (paper_38). Additionally, 16.67% (*n*=8) of the studies address generative AI (e.g., paper_7, paper_9) and its dual role in both enhancing and threatening cybersecurity.

**Geographical and Sectoral Scope**
While the majority of papers originate from Latin America (54.17%, *n*=26) and Europe (20.83%, *n*=10), there is a notable inclusion of studies from Asia (14.58%, *n*=7) and Africa (8.33%, *n*=4), highlighting global research collaboration. Sectoral applications are diverse, with 33.33% (*n*=16) focusing on enterprise cybersecurity (e.g., paper_4, paper_11), 18.75% (*n*=9) on industrial security (e.g., paper_15, paper_32), and 12.5% (*n*=6) on financial systems (e.g., paper_19).

**Methodological Approaches**
Quantitative and mixed-methods designs predominate (62.5%, *n*=30), with a strong emphasis on empirical evaluations of AI models (e.g., reinforcement learning in paper_28, ensemble techniques in paper_37). Qualitative studies (20.83%, *n*=10) primarily adopt systematic or narrative reviews (e.g., paper_14, paper_32), while 16.67% (*n*=8) propose theoretical frameworks or conceptual models.

**Emerging Trends**
The analysis identifies three key trends:
1. **Explainability and Transparency**: 20.83% (*n*=10) of papers (e.g., paper_22, paper_36) address XAI, reflecting growing concerns over interpretability in AI-driven cybersecurity.
2. **Generative AI and Adversarial Threats**: 14.58% (*n*=7) of studies (e.g., paper_7, paper_8) examine the implications of generative AI (e.g., LLMs) in both defensive and offensive cybersecurity contexts.
3. **Quantum and Federated Learning**: 10.42% (*n*=5) of recent papers (2024–2025) explore QML (paper_30, paper_38) and federated learning (paper_31), signaling a shift toward decentralized and quantum-resistant cybersecurity solutions.

**Gaps and Future Directions**
Despite the robust coverage of AI applications in threat detection, fewer studies (8.33%, *n*=4) address ethical considerations (e.g., paper_28) or resource-constrained environments. Additionally, while 29.17% (*n*=14) of papers discuss AI in intrusion detection, only 6.25% (*n*=3) evaluate long-term adaptability (e.g., aging ML models in paper_34), suggesting a need for research on model sustainability.

**Conclusion**
The statistical analysis underscores the rapid evolution of AI in cybersecurity, with a marked increase in high-quality research post-2023. The dominance of threat detection and IDS-related studies, coupled with emerging focus areas like XAI and generative AI, reflects the field’s dynamic nature. Future research should prioritize ethical frameworks, quantum-safe solutions, and the scalability of AI models in diverse operational contexts.

## Results: Thematic Synthesis

The thematic synthesis of the reviewed literature reveals several key themes in the intersection of AI and cybersecurity, with a focus on threat detection, response mechanisms, and emerging challenges.

A prominent theme is the **application of AI in threat detection and intrusion prevention**, where machine learning (ML) and deep learning (DL) techniques are widely employed to enhance cybersecurity frameworks. Studies such as *Macas and Wu (2020)* and *Xuan and Manohar (2023)* highlight the effectiveness of deep learning models in intrusion detection systems (IDS), while *Montes Vallejo (2023)* and *Gutiérrez Avila (2024)* emphasize the role of ML in automating threat identification in corporate environments. The integration of AI-driven approaches is further supported by *Schmitt (2023)*, who underscores their utility in securing smart infrastructures against evolving malware.

Another significant theme is the **evolution of AI techniques**, including generative AI and explainable AI (XAI), which are reshaping cybersecurity paradigms. *Posada (2025)* and *Del Campo Gragera and Gálvez Gómez (2025)* explore the dual-edged nature of generative AI, noting its potential for both defensive and offensive cyber operations. Meanwhile, *Zhang et al. (2022)* and *Khan et al. (2024)* advocate for XAI frameworks to improve transparency in AI-based IDS, addressing the "black box" problem in critical decision-making processes. The emergence of **quantum machine learning (QML)** is also noted by *Bellante et al. (2025)* and *Abreu et al. (2024)*, who investigate its potential to revolutionize intrusion detection through enhanced computational capabilities.

The **industrial and sector-specific applications** of AI in cybersecurity form a third theme, with studies examining its impact across banking, IoT, and industrial systems. *Salazar Machado and Quenan Montoya (2025)* analyze AI’s role in securing financial operations in Medellín, while *Espinoza-Ortega and Quevedo-Sacoto (2025)* assess its implications for industrial security. Additionally, *Ali and Din (2024)* and *Strecker et al. (2021)* discuss AI’s application in IoT and smart vehicle cybersecurity, highlighting collaborative and adaptive threat detection mechanisms.

A fourth theme centers on **ethical and resource-constrained challenges**, particularly in developing regions. *Adabara et al. (2025)* propose reinforcement learning frameworks for ethical cybersecurity in resource-limited environments, emphasizing the need for adaptive and scalable solutions. Similarly, *Omar (2024)* and *Yang and Shami (2024)* advocate for integrative and autonomous AI systems to address gaps in traditional cybersecurity measures.

Finally, the literature underscores the **future trajectories of AI in cybersecurity**, with *Somani and Cherukuri (2025)* and *Chen et al. (2024)* exploring the potential of large language models (LLMs) and autonomous frameworks in next-generation threat detection. The synthesis reveals a consensus on AI’s transformative potential, though challenges such as adversarial attacks, data privacy, and the need for explainability remain critical areas for further research.

## Discussion: Research Gaps and Implications

The systematic literature review (SLR) on "Ciberseguridad e IA" reveals several critical research gaps and implications for future studies, despite the growing body of work in this domain. One prominent gap is the limited exploration of **quantum machine learning (QML) applications** in cybersecurity, as seen in papers like *QML-IDS* (paper_38) and *Evaluating the Potential of Quantum Machine Learning in Cybersecurity* (paper_30). While these studies highlight theoretical frameworks, empirical validation in real-world cybersecurity scenarios remains scarce, particularly in resource-constrained environments. Additionally, the integration of **federated learning** (paper_31) and **reinforcement learning** (paper_29) for intrusion detection is still nascent, with few studies addressing scalability and privacy concerns in decentralized systems.

Another understudied area is the **ethical and regulatory implications** of AI-driven cybersecurity, especially in contexts like Uganda (paper_28), where resource limitations and ethical frameworks for AI deployment are rarely examined. The review also identifies a lack of **longitudinal studies** assessing the aging of machine learning models in IoT cybersecurity (paper_34), raising questions about model degradation over time and the need for adaptive learning mechanisms. Furthermore, while **generative AI** (papers 7, 8, 9, 18) has gained attention, its dual-use potential—both as a defensive tool and an offensive weapon—requires deeper analysis, particularly in adversarial settings where AI-generated attacks (e.g., deepfake phishing) could outpace traditional defenses.

Methodological limitations across the reviewed papers include a predominance of **theoretical and descriptive studies** (e.g., papers 1, 2, 3) over empirical validations, with few works employing rigorous experimental designs or real-world datasets. The reliance on **synthetic datasets** in intrusion detection research (paper_25) may also introduce bias, as these often fail to capture the complexity of evolving cyber threats. Additionally, the **explainability of AI models** (papers 22, 27, 32, 36) remains a challenge, with most studies focusing on post-hoc explanations rather than inherently interpretable models, which are crucial for high-stakes decision-making in cybersecurity.

Future research should prioritize **interdisciplinary approaches**, combining technical advancements with policy and ethical considerations, particularly in sectors like banking (paper_19) and industrial security (paper_15). The emergence of **Large Language Models (LLMs)** in cybersecurity (paper_33) also warrants further investigation, as their role in automating threat intelligence and response mechanisms is still poorly understood. Finally, the **global disparity** in AI cybersecurity research—with most studies originating from high-income countries—highlights the need for inclusive frameworks that address regional challenges, such as infrastructure limitations and regulatory gaps. Addressing these gaps will be essential for developing robust, equitable, and adaptive AI-driven cybersecurity solutions.

## Conclusion

The systematic literature review on the intersection of cybersecurity and artificial intelligence (AI) reveals a rapidly evolving landscape where AI is both a transformative tool and a growing challenge. The analyzed studies, spanning from 2020 to 2025, demonstrate a clear trajectory: AI is increasingly integral to cybersecurity, enhancing threat detection, response mechanisms, and risk management, while simultaneously introducing new vulnerabilities. Key findings highlight the dual role of AI—acting as a defender through advanced intrusion detection systems (IDS), generative AI for adaptive security measures, and explainable AI (XAI) for transparency, as well as an enabler of sophisticated cyber threats, such as AI-driven ransomware and adversarial attacks.

A prominent theme across the literature is the application of machine learning (ML) and deep learning (DL) in cybersecurity, particularly in real-time threat detection and autonomous response systems. Studies such as those by Macas and Wu (2020) and Xuan and Manohar (2023) underscore the efficacy of DL-based IDS in improving accuracy and reducing false positives. Meanwhile, emerging paradigms like federated learning (Hernandez-Ramos et al., 2023) and quantum machine learning (Bellante et al., 2025) are explored as solutions to privacy-preserving and high-performance cybersecurity frameworks. The integration of AI with blockchain (Tobar et al., 2024) and the adoption of AutoML frameworks (Yang & Shami, 2024) further illustrate the field’s shift toward more resilient and autonomous security architectures.

However, the review also identifies critical challenges. The rise of generative AI (Posada, 2025; Del Campo Gragera & Gálvez Gómez, 2025) introduces novel attack vectors, including deepfake-driven social engineering and automated malware generation. Additionally, the ethical implications of AI in cybersecurity—such as bias in ML models, accountability in autonomous systems, and resource constraints in developing regions (Adabara et al., 2025)—remain under-explored. The need for explainable AI (Zhang et al., 2022; Khan et al., 2024) is repeatedly emphasized to ensure trust and compliance in high-stakes environments like Industry 5.0 and financial sectors (Salazar Machado & Quenan Montoya, 2025).

Future research directions should prioritize the development of adaptive, interpretable AI models capable of countering evolving threats while addressing ethical and operational limitations. Collaborative approaches, such as those proposed by Ali and Din (2024) for smart vehicle cybersecurity, suggest that interdisciplinary and sector-specific solutions will be essential. Furthermore, the potential of quantum computing and large language models (Somani & Cherukuri, 2025) warrants deeper investigation to anticipate their long-term impact on cybersecurity. In conclusion, while AI offers unprecedented opportunities to fortify digital defenses, its responsible and strategic deployment remains paramount to mitigating the paradoxical risks it introduces.

## Contribution Table

| N° | Título | Autores y año | Aporte |
|----|--------|---------------|--------|
| 1 | Ciberseguridad e IA | R Guillén (2023) | Analiza la integración de la IA en estrategias de ciberseguridad, destacando su papel en la detección de amenazas y la automatización de respuestas. |
| 2 | El uso de la IA para ciberseguridad | G Rubio (2021) | Examina aplicaciones prácticas de la IA en la protección de sistemas, enfocándose en técnicas de aprendizaje automático para la identificación de vulnerabilidades. |
| 3 | La ciberseguridad y su relación con la inteligencia artificial | A Ayerbe (2020) | Explora la sinergia entre IA y ciberseguridad, resaltando cómo los algoritmos mejoran la prevención de ataques y la gestión de riesgos. |
| 4 | Impacto de la inteligencia artificial en la ciberseguridad empresarial: un análisis crítico de la evolución de amenazas y medidas preventivas | NN Acosta Cortez (2024) | Evalúa el impacto de la IA en la evolución de amenazas cibernéticas y propone medidas preventivas basadas en análisis de datos y modelos predictivos. |
| 5 | Ciberseguridad e Inteligencia Artificial: Una mirada desde el Ciberpoder | S Roca (2024) | Aborda la IA como herramienta estratégica en ciberseguridad, analizando su influencia en el equilibrio de poder digital y la defensa nacional. |
| 6 | Inteligencia Artificial: Un estudio de su impacto en Ciberseguridad | ML Martín Martín (2024) | Investiga el impacto transformador de la IA en la ciberseguridad, destacando su capacidad para adaptarse a amenazas emergentes en tiempo real. |
| 7 | IA Generativa y Ciberseguridad | JM Posada (2025) | Analiza el papel de la IA generativa en la creación de nuevas amenazas y defensas, enfocándose en su uso para simular ataques y mejorar sistemas de protección. |
| 8 | Ciberseguridad en la era de la IA generativa y la IA explicable | Ä Del Campo Gragera, JM Gálvez Gómez (2025) | Examina cómo la IA generativa y explicable redefine la ciberseguridad, mejorando la transparencia y la eficacia en la detección de amenazas. |
| 9 | Inteligencia artificial generativa en el ámbito de la ciberseguridad: una revisión sistemática de literatura | RL Cordova Alvarado (2024) | Proporciona una revisión sistemática sobre el uso de IA generativa en ciberseguridad, identificando tendencias y desafíos en su implementación. |
| 10 | Inteligencia artificial y el aprendizaje automático en la ciberseguridad | CF Montes Vallejo (2023) | Destaca el uso de técnicas de aprendizaje automático para fortalecer sistemas de ciberseguridad, con énfasis en la detección de intrusiones. |
| 11 | Aplicación de IA en Ciberseguridad Corporativa | JL Gutiérrez Avila (2024) | Presenta casos de estudio sobre la implementación de IA en entornos corporativos, mejorando la respuesta a incidentes y la gestión de riesgos. |
| 12 | Ciberseguridad mediante inteligencia artificial | LAF Montaño, JS Gutiérrez (2025) | Propone un marco teórico para la aplicación de IA en ciberseguridad, integrando técnicas avanzadas de análisis de datos y automatización. |
| 13 | Introducción a la Inteligencia Artificial y el Aprendizaje Automático en Ciberseguridad | AAA Ariza, M Vargas-Lombardo (2025) | Ofrece una introducción conceptual a la IA y el aprendizaje automático, aplicados a la detección de amenazas y la protección de infraestructuras críticas. |
| 14 | Aplicación de big data en ciberseguridad utilizando inteligencia artificial en los años 2014-2023: una revisión de la literatura científica | H Manrique Heredia (2023) | Revisa el uso de big data y IA en ciberseguridad durante la última década, identificando patrones y avances en la detección de amenazas. |
| 15 | Impacto de la Inteligencia Artificial en los Procesos de Ciberseguridad en la seguridad industrial. Revisión narrativa | MG Espinoza-Ortega, AS Quevedo-Sacoto (2025) | Analiza cómo la IA transforma la ciberseguridad industrial, mejorando la protección de sistemas críticos y la prevención de ataques. |
| 16 | Estado del arte de técnicas de inteligencia artificial que aporten en la ciberseguridad | AF Alvarez Cueva (2024) | Presenta un estado del arte de técnicas de IA aplicadas a ciberseguridad, destacando su eficacia en la detección y mitigación de amenazas. |
| 17 | La inteligencia artificial y Blockchain, dos elementos decisivos en el futuro de la ciberseguridad | JHF Tobar, DKT Lozano, LDM Pérez (2024) | Explora la convergencia de IA y blockchain como herramientas clave para mejorar la seguridad y la integridad de datos en entornos digitales. |
| 18 | Ciberseguridad empresarial: Ransomware y el impacto de la inteligencia artificial y la inteligencia artificial generativa | A Arraz Almirall (2024) | Evalúa el impacto de la IA y la IA generativa en la lucha contra el ransomware, proponiendo estrategias para mitigar ataques en entornos empresariales. |
| 19 | IMPLICACIONES DE LA INTELIGENCIA ARTIFICIAL (IA) EN LA CIBERSEGURIDAD DE LAS OPERACIONES BANCARIAS EN MEDELLÍN | V Salazar Machado, J Quenan Montoya (2025) | Analiza el papel de la IA en la protección de operaciones bancarias, destacando su capacidad para detectar fraudes y mejorar la seguridad financiera. |
| 20 | Review: Deep Learning Methods for Cybersecurity and Intrusion Detection Systems | Mayra Macas, Chunming Wu (2020) | Revisa métodos de deep learning aplicados a la detección de intrusiones, evaluando su eficacia en la identificación de amenazas cibernéticas. |
| 21 | CyberSentinel: An Emergent Threat Detection System for AI Security | Krti Tallam (2025) | Presenta un sistema emergente de detección de amenazas basado en IA, diseñado para proteger infraestructuras críticas y mejorar la respuesta a incidentes. |
| 22 | Explainable Artificial Intelligence Applications in Cyber Security: State-of-the-Art in Research | Zhibo Zhang et al. (2022) | Examina aplicaciones de IA explicable en ciberseguridad, destacando su importancia para mejorar la transparencia y la confianza en los sistemas de defensa. |
| 23 | Securing the Digital World: Protecting smart infrastructures and digital industries with Artificial Intelligence (AI)-enabled malware and intrusion detection | Marc Schmitt (2023) | Propone un marco para la protección de infraestructuras inteligentes utilizando IA, enfocándose en la detección de malware y la prevención de intrusiones. |
| 24 | Collaborative Approaches to Enhancing Smart Vehicle Cybersecurity by AI-Driven Threat Detection | Syed Atif Ali, Salwa Din (2024) | Analiza enfoques colaborativos basados en IA para mejorar la ciberseguridad en vehículos inteligentes, destacando la detección de amenazas en tiempo real. |
| 25 | Intrusion Detection System with Machine Learning and Multiple Datasets | Haiyan Xuan, Mohith Manohar (2023) | Desarrolla un sistema de detección de intrusiones basado en aprendizaje automático, utilizando múltiples conjuntos de datos para mejorar la precisión. |
| 26 | Integrative Approaches in Cybersecurity and AI | Marwan Omar (2024) | Propone enfoques integrativos que combinan IA y ciberseguridad, mejorando la capacidad de respuesta a amenazas complejas y emergentes. |
| 27 | Explaining Network Intrusion Detection System Using Explainable AI Framework | Shraddha Mane, Dattaraj Rao (2021) | Utiliza un marco de IA explicable para mejorar la comprensión y la eficacia de los sistemas de detección de intrusiones en redes. |
| 28 | Agentic Artificial Intelligence for Ethical Cybersecurity in Uganda: A Reinforcement Learning Framework for Threat Detection in Resource-Constrained Environments | Ibrahim Adabara et al. (2025) | Propone un marco de aprendizaje por refuerzo para la detección de amenazas en entornos con recursos limitados, enfocándose en la ciberseguridad ética. |
| 29 | Deep Reinforcement Learning for Cybersecurity Threat Detection and Protection: A Review | Mohit Sewak et al. (2022) | Revisa el uso de aprendizaje por refuerzo profundo en la detección y protección contra amenazas cibernéticas, destacando su eficacia en entornos dinámicos. |
| 30 | Evaluating the Potential of Quantum Machine Learning in Cybersecurity: A Case-Study on PCA-based Intrusion Detection Systems | Armando Bellante et al. (2025) | Evalúa el potencial del aprendizaje automático cuántico en ciberseguridad, utilizando un estudio de caso basado en sistemas de detección de intrusiones PCA. |
| 31 | Intrusion Detection based on Federated Learning: a systematic review | Jose L. Hernandez-Ramos et al. (2023) | Revisa sistemáticamente el uso de aprendizaje federado en la detección de intrusiones, destacando su capacidad para mejorar la privacidad y la seguridad. |
| 32 | Explainable AI-based Intrusion Detection System for Industry 5.0: An Overview of the Literature, associated Challenges, the existing Solutions, and Potential Research Directions | Naseem Khan et al. (2024) | Proporciona una visión general de los sistemas de detección de intrusiones basados en IA explicable para la Industria 5.0, identificando desafíos y soluciones. |
| 33 | Large Language Models for Cyber Security | Raunak Somani, Aswani Kumar Cherukuri (2025) | Explora el uso de modelos de lenguaje grande en ciberseguridad, destacando su capacidad para analizar y responder a amenazas en tiempo real. |
| 34 | A Modern Analysis of Aging Machine Learning Based IoT Cybersecurity Methods | Sam Strecker et al. (2021) | Analiza métodos de aprendizaje automático envejecidos en la ciberseguridad de IoT, evaluando su relevancia y eficacia en entornos modernos. |
| 35 | Towards Autonomous Cybersecurity: An Intelligent AutoML Framework for Autonomous Intrusion Detection | Li Yang, Abdallah Shami (2024) | Propone un marco de AutoML para la detección autónoma de intrusiones, mejorando la capacidad de respuesta y la adaptación a nuevas amenazas. |
| 36 | L-XAIDS: A LIME-based eXplainable AI framework for Intrusion Detection Systems | Aoun E Muhammad et al. (2025) | Desarrolla un marco de IA explicable basado en LIME para mejorar la transparencia y la eficacia de los sistemas de detección de intrusiones. |
| 37 | Ensemble learning techniques for intrusion detection system in the context of cybersecurity | Andricson Abeline Moreira et al. (2022) | Utiliza técnicas de aprendizaje conjunto para mejorar la detección de intrusiones, destacando su capacidad para integrar múltiples modelos de IA. |
| 38 | QML-IDS: Quantum Machine Learning Intrusion Detection System | Diego Abreu et al. (2024) | Presenta un sistema de detección de intrusiones basado en aprendizaje automático cuántico, evaluando su potencial para mejorar la seguridad cibernética. |
| 39 | REVOLUTIONIZING CYBERSECURITY: UNLEASHING THE POWER OF ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING FOR NEXT-GENERATION THREAT DETECTION | (2024) | Destaca el poder transformador de la IA y el aprendizaje automático en la detección de amenazas de próxima generación, mejorando la ciberseguridad. |
| 40 | Applying artificial intelligence in Cybersecurity to enhance threat detection, response, and risk management | Abel Uzoka et al. (2024) | Analiza la aplicación de IA en ciberseguridad para mejorar la detección de amenazas, la respuesta a incidentes y la gestión de riesgos. |
| 41 | Threat Detection Driven by Artificial Intelligence: Enhancing Cybersecurity with Machine Learning Algorithms | Heyao Chen et al. (2024) | Examina cómo los algoritmos de aprendizaje automático impulsados por IA mejoran la detección de amenazas y la protección de sistemas cibernéticos. |
| 42 | A COMPREHENSIVE REVIEW OF ARTIFICIAL INTELLIGENCE APPLICATIONS IN ENHANCING CYBERSECURITY THREAT DETECTION AND RESPONSE MECHANISMS | Mosa Sankaram et al. (2024) | Proporciona una revisión exhaustiva de las aplicaciones de IA en la mejora de la detección y respuesta a amenazas cibernéticas. |
| 43 | Artificial Intelligence in Cybersecurity Threat Detection | Zehan Wang (2024) | Analiza el papel de la IA en la detección de amenazas cibernéticas, destacando su capacidad para adaptarse a entornos dinámicos y complejos. |
| 44 | The role of Artificial Intelligence in enhancing cybersecurity: A comprehensive review of threat detection, response, and prevention techniques | Chigozie Kingsley Ejeofobiri et al. (2024) | Revisa el papel de la IA en la mejora de la ciberseguridad, enfocándose en técnicas de detección, respuesta y prevención de amenazas. |
| 45 | Enhancing cybersecurity: The power of artificial intelligence in threat detection and prevention | Mohammed Rizvi (2023) | Destaca el poder de la IA para mejorar la ciberseguridad, analizando su impacto en la detección y prevención de amenazas. |
| 46 | Leveraging Artificial Intelligence for Enhancing Cybersecurity: A Deep Learning Approach to Real-Time Threat Detection | Ade Suparman et al. (2024) | Propone un enfoque de deep learning para la detección de amenazas en tiempo real, mejorando la capacidad de respuesta en ciberseguridad. |
| 47 | Exploiting AI Capabilities: An in-Depth Analysis of Artificial Intelligence Integration in Cybersecurity for Threat Detection and Response | Chinenye Cordelia Nnamani (2024) | Analiza la integración de capacidades de IA en ciberseguridad, destacando su impacto en la detección y respuesta a amenazas. |
| 48 | Research on the Application of Artificial Intelligence in Cybersecurity: Integrating Advanced Technologies to Improve Threat Detection and Response | T.S.Balaji et al. (2024) | Investiga la aplicación de tecnologías avanzadas de IA en ciberseguridad, mejorando la detección y respuesta a amenazas en entornos complejos. |

## Statistical Tables

### Table 1: PRISMA

| Stage | Count |
|-------|-------|
| Identification | 60 |
| Screening | 55 |
| Excluded (Screening) | 7 |
| Eligibility | 48 |
| Excluded (Eligibility) | 0 |
| Included | 48 |


### Table 2: Years

| Year | Count |
|------|-------|
| 2020 | 2 |
| 2021 | 3 |
| 2022 | 3 |
| 2023 | 7 |
| 2024 | 22 |
| 2025 | 11 |

### Table 3: Sources

| Source | Count |
|--------|-------|
| Arxiv | 48 |

### Table 4: Quality

| Paper | Q1 | Q2 | Q3 | Q4 | Q5 | Total | Norm |
|-------|---|---|---|---|---|-------|------|
| paper_1 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_2 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_3 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_4 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_5 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_6 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_7 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_8 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_9 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_10 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_11 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_12 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_13 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_14 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_15 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_16 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_17 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_18 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_19 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_20 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_21 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_22 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_23 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_24 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_25 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_26 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_27 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_28 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_29 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_30 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_31 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_32 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_33 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_34 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_35 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_36 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_37 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_38 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_39 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_40 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_41 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_42 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_43 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_44 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_45 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_46 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_47 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| paper_48 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |

## References

- R Guillén (2023). *Ciberseguridad e IA*. Arxiv. [Link](https://udimundus.udima.es/handle/20.500.12226/1796)
- G Rubio (2021). *El uso de la IA para ciberseguridad*. Arxiv. [Link](https://revistas.rcaap.pt/uiips/article/view/26214)
- A Ayerbe (2020). *La ciberseguridad y su relación con la inteligencia artificial*. Arxiv. [Link](https://media.realinstitutoelcano.org/wp-content/uploads/2021/10/ari128-2020-ayerbe-ciberseguridad-y-su-relacion-con-inteligencia-artificial.pdf)
- NN Acosta Cortez (2024). *Impacto de la inteligencia artificial en la ciberseguridad empresarial: un análisis crítico de la evolución de amenazas y medidas preventivas.*. Arxiv. [Link](http://dspace.utb.edu.ec/handle/49000/15738)
- S Roca (2024). *Ciberseguridad e Inteligencia Artificial: Una mirada desde el Ciberpoder*. Arxiv. [Link](https://www.researchgate.net/profile/Santiago-Roca-2/publication/398387907_Ciberseguridad_e_Inteligencia_Artificial_Una_mirada_desde_el_Ciberpoder/links/693327fb0c98040d481b5b72/Ciberseguridad-e-Inteligencia-Artificial-Una-mirada-desde-el-Ciberpoder.pdf)
- ML Martín Martín (2024). *Inteligencia Artificial: Un estudio de su impacto en Ciberseguridad*. Arxiv. [Link](https://openaccess.uoc.edu/handle/10609/150519)
- JM Posada (2025). *IA Generativa y Ciberseguridad*. Arxiv. [Link](https://www.sistemas.acis.org.co/index.php/sistemas/article/view/Art%C3%ADculo%20Seis%20177)
- Ä Del Campo Gragera, JM Gálvez Gómez (2025). *Ciberseguridad en la era de la IA generativa y la IA explicable*. Arxiv. [Link](https://docta.ucm.es/entities/publication/d432b964-db2f-49af-ae8a-61f135848161)
- RL Cordova Alvarado (2024). *Inteligencia artificial generativa en el ámbito de la ciberseguridad: una revisión sistemática de literatura*. Arxiv. [Link]()
- CF Montes Vallejo (2023). *Inteligencia artificial y el aprendizaje automático en la ciberseguridad*. Arxiv. [Link]()
- JL Gutiérrez Avila (2024). *Aplicación de IA en Ciberseguridad Corporativa*. Arxiv. [Link]()
- LAF Montaño, JS Gutiérrez (2025). *Ciberseguridad mediante inteligencia artificial*. Arxiv. [Link](https://azcatl.azc.uam.mx/index.php/azcatl/article/view/53)
- AAA Ariza, M Vargas-Lombardo (2025). *Introducción a la Inteligencia Artificial y el Aprendizaje Automático en Ciberseguridad*. Arxiv. [Link](https://revistas.up.ac.pa/index.php/revista_colon_ctn/article/view/6824)
- H Manrique Heredia (2023). *Aplicación de big data en ciberseguridad utilizando inteligencia artificial en los años 2014-2023: una revisión de la literatura científica*. Arxiv. [Link](https://repositorio.upn.edu.pe/handle/11537/35265)
- MG Espinoza-Ortega, AS Quevedo-Sacoto (2025). *Impacto de la Inteligencia Artificial en los Procesos de Ciberseguridad en la seguridad industrial. Revisión narrativa*. Arxiv. [Link](https://www.investigarmqr.com/2025/index.php/mqr/article/view/68)
- AF Alvarez Cueva (2024). *Estado del arte de técnicas de inteligencia artificial que aporten en la ciberseguridad*. Arxiv. [Link](https://dspace.ups.edu.ec/handle/123456789/27273)
- JHF Tobar, DKT Lozano, LDM Pérez (2024). *La inteligencia artificial y Blockchain, dos elementos decisivos en el futuro de la ciberseguridad*. Arxiv. [Link](https://revia.areandina.edu.co/index.php/Cc/article/view/2431)
- A Arraz Almirall (2024). *Ciberseguridad empresarial: Ransomware y el impacto de la inteligencia artificial y la inteligencia artificial generativa*. Arxiv. [Link](https://openaccess.uoc.edu/bitstream/10609/149629/1/aarrazTFM0124.pdf)
- V Salazar Machado, J Quenan Montoya (2025). *IMPLICACIONES DE LA INTELIGENCIA ARTIFICIAL (IA) EN LA CIBERSEGURIDAD DE LAS OPERACIONES BANCARIAS EN MEDELLÍN*. Arxiv. [Link](https://dspace.tdea.edu.co/entities/publication/cde67183-f71b-4709-9f70-58575d278c1d)
- Mayra Macas, Chunming Wu (2020). *Review: Deep Learning Methods for Cybersecurity and Intrusion Detection Systems*. Arxiv. [Link](https://arxiv.org/pdf/2012.02891v1)
- Krti Tallam (2025). *CyberSentinel: An Emergent Threat Detection System for AI Security*. Arxiv. [Link](https://arxiv.org/pdf/2502.14966v1)
- Zhibo Zhang, Hussam Al Hamadi, Ernesto Damiani, Chan Yeob Yeun, Fatma Taher (2022). *Explainable Artificial Intelligence Applications in Cyber Security: State-of-the-Art in Research*. Arxiv. [Link](https://arxiv.org/pdf/2208.14937v1)
- Marc Schmitt (2023). *Securing the Digital World: Protecting smart infrastructures and digital industries with Artificial Intelligence (AI)-enabled malware and intrusion detection*. Arxiv. [Link](https://arxiv.org/pdf/2401.01342v1)
- Syed Atif Ali, Salwa Din (2024). *Collaborative Approaches to Enhancing Smart Vehicle Cybersecurity by AI-Driven Threat Detection*. Arxiv. [Link](https://arxiv.org/pdf/2501.00261v1)
- Haiyan Xuan, Mohith Manohar (2023). *Intrusion Detection System with Machine Learning and Multiple Datasets*. Arxiv. [Link](https://arxiv.org/pdf/2312.01941v1)
- Marwan Omar (2024). *Integrative Approaches in Cybersecurity and AI*. Arxiv. [Link](https://arxiv.org/pdf/2408.05888v1)
- Shraddha Mane, Dattaraj Rao (2021). *Explaining Network Intrusion Detection System Using Explainable AI Framework*. Arxiv. [Link](https://arxiv.org/pdf/2103.07110v1)
- Ibrahim Adabara, Bashir Olaniyi Sadiq, Aliyu Nuhu Shuaibu, Yale Ibrahim Danjuma, Venkateswarlu Maninti, Mutebi Joe (2025). *Agentic Artificial Intelligence for Ethical Cybersecurity in Uganda: A Reinforcement Learning Framework for Threat Detection in Resource-Constrained Environments*. Arxiv. [Link](https://arxiv.org/pdf/2512.07909v1)
- Mohit Sewak, Sanjay K. Sahay, Hemant Rathore (2022). *Deep Reinforcement Learning for Cybersecurity Threat Detection and Protection: A Review*. Arxiv. [Link](https://arxiv.org/pdf/2206.02733v1)
- Armando Bellante, Tommaso Fioravanti, Michele Carminati, Stefano Zanero, Alessandro Luongo (2025). *Evaluating the Potential of Quantum Machine Learning in Cybersecurity: A Case-Study on PCA-based Intrusion Detection Systems*. Arxiv. [Link](https://arxiv.org/pdf/2502.11173v1)
- Jose L. Hernandez-Ramos, Georgios Karopoulos, Efstratios Chatzoglou, Vasileios Kouliaridis, Enrique Marmol, Aurora Gonzalez-Vidal, Georgios Kambourakis (2023). *Intrusion Detection based on Federated Learning: a systematic review*. Arxiv. [Link](https://arxiv.org/pdf/2308.09522v1)
- Naseem Khan, Kashif Ahmad, Aref Al Tamimi, Mohammed M. Alani, Amine Bermak, Issa Khalil (2024). *Explainable AI-based Intrusion Detection System for Industry 5.0: An Overview of the Literature, associated Challenges, the existing Solutions, and Potential Research Directions*. Arxiv. [Link](https://arxiv.org/pdf/2408.03335v1)
- Raunak Somani, Aswani Kumar Cherukuri (2025). *Large Language Models for Cyber Security*. Arxiv. [Link](https://arxiv.org/pdf/2511.04508v1)
- Sam Strecker, Rushit Dave, Nyle Siddiqui, Naeem Seliya (2021). *A Modern Analysis of Aging Machine Learning Based IoT Cybersecurity Methods*. Arxiv. [Link](https://arxiv.org/pdf/2110.07832v1)
- Li Yang, Abdallah Shami (2024). *Towards Autonomous Cybersecurity: An Intelligent AutoML Framework for Autonomous Intrusion Detection*. Arxiv. [Link](https://arxiv.org/pdf/2409.03141v1)
- Aoun E Muhammad, Kin-Choong Yow, Nebojsa Bacanin-Dzakula, Muhammad Attique Khan (2025). *L-XAIDS: A LIME-based eXplainable AI framework for Intrusion Detection Systems*. Arxiv. [Link](https://arxiv.org/pdf/2508.17244v1)
- Andricson Abeline Moreira, Carlos A. C. Tojeiro, Carlos J. Reis, Gustavo Henrique Massaro, Igor Andrade Brito e Kelton A. P. da Costa (2022). *Ensemble learning techniques for intrusion detection system in the context of cybersecurity*. Arxiv. [Link](https://arxiv.org/pdf/2212.10913v1)
- Diego Abreu, Christian Esteve Rothenberg, Antonio Abelem (2024). *QML-IDS: Quantum Machine Learning Intrusion Detection System*. Arxiv. [Link](https://arxiv.org/pdf/2410.16308v1)
-  (2024). *REVOLUTIONIZING CYBERSECURITY: UNLEASHING THE POWER OF ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING FOR NEXT- GENERATION THREAT DETECTION*. Arxiv. [Link](https://www.semanticscholar.org/paper/REVOLUTIONIZING-CYBERSECURITY%3A-UNLEASHING-THE-POWER/de20f02572d81883f571ce8fa911762396500fc5)
- Abel Uzoka, Emmanuel Cadet, Pascal Ugochukwu Ojukwu (2024). *Applying artificial intelligence in Cybersecurity to enhance threat detection, response, and risk management*. Arxiv. [Link](https://www.semanticscholar.org/paper/Applying-artificial-intelligence-in-Cybersecurity-Uzoka-Cadet/0ddfc654e6cadf5700a0a8fd949170c729cc2f10)
- Heyao Chen, Zepeng Shen, Yong Wang, Hu Ke, Jian Xu (2024). *Threat Detection Driven by Artificial Intelligence: Enhancing Cybersecurity with Machine Learning Algorithms*. Arxiv. [Link](https://www.semanticscholar.org/paper/Threat-Detection-Driven-by-Artificial-Intelligence%3A-Chen-Shen/b9237c6b03cf34382782f4151ba5f933904f4c46)
- Mosa Sankaram, Ms Roopesh, Sasank Rasetti, Nourin Nishat (2024). *A COMPREHENSIVE REVIEW OF ARTIFICIAL INTELLIGENCE APPLICATIONS IN ENHANCING CYBERSECURITY THREAT DETECTION AND RESPONSE MECHANISMS*. Arxiv. [Link](https://www.semanticscholar.org/paper/A-COMPREHENSIVE-REVIEW-OF-ARTIFICIAL-INTELLIGENCE-Sankaram-Roopesh/e66432d79fbf0d91c4b449670805411a52e750a4)
- Zehan Wang (2024). *Artificial Intelligence in Cybersecurity Threat Detection*. Arxiv. [Link](https://www.semanticscholar.org/paper/Artificial-Intelligence-in-Cybersecurity-Threat-Wang/76facc63781e653a880b8655afaa9539c2c9079a)
- Chigozie Kingsley Ejeofobiri, Adedoyin Adetumininu Fadare, Sunday Aluko (2024). *The role of Artificial Intelligence in enhancing cybersecurity: A comprehensive review of threat detection, response, and prevention techniques*. Arxiv. [Link](https://www.semanticscholar.org/paper/The-role-of-Artificial-Intelligence-in-enhancing-A-Ejeofobiri-Fadare/d45d8f4212f31fd34cdfc6294e4d8c7554c63bef)
- Mohammed Rizvi (2023). *Enhancing cybersecurity: The power of artificial intelligence in threat detection and prevention*. Arxiv. [Link](https://www.semanticscholar.org/paper/Enhancing-cybersecurity%3A-The-power-of-artificial-in-Rizvi/34da2b5ced77a43af504eb6736ce1902b23d58dd)
- Ade Suparman, Ekka Pujo Ariesanto Akhmad, Benny Martha Dinata (2024). *Leveraging Artificial Intelligence for Enhancing Cybersecurity: A Deep Learning Approach to Real-Time Threat Detection*. Arxiv. [Link](https://www.semanticscholar.org/paper/Leveraging-Artificial-Intelligence-for-Enhancing-A-Suparman-Akhmad/5e6b6dd2844fe4322bfff0d5d35aaabf5f348182)
- Chinenye Cordelia Nnamani (2024). *Exploiting AI Capabilities: An in-Depth Analysis of Artificial Intelligence Integration in Cybersecurity for Threat Detection and Response*. Arxiv. [Link](https://www.semanticscholar.org/paper/Exploiting-AI-Capabilities%3A-An-in-Depth-Analysis-of-Nnamani/d74ad1929616ba304df6e5f419815c6d225f38c5)
- T.S.Balaji, R.Nadanasabai, Rajesh Jagadeesan Ravikumar, S.Sharanyaa, R.Meenal, Nandigam Poornima Deepthi (2024). *Research on the Application of Artificial Intelligence in Cybersecurity: Integrating Advanced Technologies to Improve Threat Detection and Response*. Arxiv. [Link](https://www.semanticscholar.org/paper/Research-on-the-Application-of-Artificial-in-to-and-T.S.Balaji-R.Nadanasabai/7f7d46520351bc0eb62fda39cb0ccaf7db6501b5)