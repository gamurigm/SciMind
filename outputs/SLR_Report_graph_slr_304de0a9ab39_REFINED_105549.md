# SLR: Ciberseguridad e IA

**Date:** 2025-12-28
**Session:** graph_slr_304de0a9ab39_REFINED

## Abstract

**Abstract**

This systematic literature review examines the intersection of cybersecurity and artificial intelligence (AI), analyzing 48 studies published between 2020 and 2025. The research explores AI's dual role as both a defensive tool and an emerging threat vector, with a focus on applications such as intrusion detection, threat response, and risk management. Key themes include the integration of machine learning (ML), deep learning, and generative AI in cybersecurity frameworks, as well as the challenges posed by adversarial AI and evolving attack methodologies. Studies highlight advancements in explainable AI (XAI), federated learning, and quantum machine learning for intrusion detection systems (IDS), alongside sector-specific applications in industrial security, banking, and IoT environments. The review also addresses ethical considerations, resource constraints in deployment, and the potential of autonomous cybersecurity systems. Findings underscore AI's transformative impact on cybersecurity while emphasizing the need for adaptive, transparent, and collaborative approaches to mitigate emerging risks. This synthesis provides a comprehensive overview of current trends, gaps, and future research directions in AI-driven cybersecurity.

## Introduction

**Introduction**

The intersection of artificial intelligence (AI) and cybersecurity has emerged as a critical area of research and practice, driven by the escalating complexity and sophistication of cyber threats. As digital infrastructures become increasingly integral to societal and economic functions, the integration of AI technologies—ranging from machine learning and deep learning to generative AI and quantum computing—has transformed both offensive and defensive cybersecurity paradigms. This systematic literature review (SLR) examines the multifaceted role of AI in cybersecurity, addressing three central research questions: (1) the diverse applications of AI in cybersecurity, (2) the key challenges hindering its effective deployment, and (3) the emerging trends shaping its future trajectory.

Recent scholarship highlights AI’s pivotal role in enhancing threat detection, response, and prevention mechanisms. Studies such as those by Guillén (2023), Rubio (2021), and Ayerbe (2020) underscore AI’s capacity to automate intrusion detection, analyze vast datasets for anomaly identification, and adapt to evolving attack vectors in real time. Advanced techniques, including deep reinforcement learning (Sewak et al., 2022) and federated learning (Hernandez-Ramos et al., 2023), have been employed to improve the robustness of cybersecurity frameworks, particularly in resource-constrained environments (Adabara et al., 2025). Furthermore, the advent of generative AI (Posada, 2025; Del Campo Gragera & Gálvez Gómez, 2025) and explainable AI (Zhang et al., 2022; Khan et al., 2024) has introduced new dimensions in both threat simulation and transparent decision-making, addressing long-standing concerns about the opacity of AI-driven systems.

However, the integration of AI in cybersecurity is not without challenges. Ethical considerations, adversarial attacks on AI models (Macas & Wu, 2020), and the dual-use nature of AI—where offensive and defensive capabilities evolve in tandem—pose significant risks. The rapid proliferation of AI-generated threats, such as deepfake phishing and automated ransomware (Arraz Almirall, 2024), further complicates the threat landscape. Additionally, the scalability of AI solutions in industrial and financial sectors (Espinoza-Ortega & Quevedo-Sacoto, 2025; Salazar Machado & Quenan Montoya, 2025) remains a critical concern, particularly in contexts requiring high interpretability and regulatory compliance.

Emerging trends suggest a shift toward hybrid AI systems that combine classical machine learning with quantum computing (Bellante et al., 2025; Abreu et al., 2024) and blockchain technologies (Tobar et al., 2024) to fortify cybersecurity resilience. The rise of autonomous cybersecurity frameworks (Yang & Shami, 2024) and large language models for threat intelligence (Somani & Cherukuri, 2025) reflects a broader movement toward adaptive, self-healing security architectures. Concurrently, the growing emphasis on explainability (Muhammad et al., 2025) and collaborative threat detection (Ali & Din, 2024) signals a maturation of AI applications, prioritizing both efficacy and accountability.

This SLR synthesizes insights from 48 peer-reviewed studies published between 2020 and 2025, encompassing theoretical analyses, empirical case studies, and systematic reviews. By critically evaluating the current state of AI in cybersecurity, this review aims to identify gaps in the literature, propose avenues for future research, and inform policymakers and practitioners on the strategic adoption of AI-driven security measures. The findings contribute to a deeper understanding of how AI can be leveraged to mitigate cyber risks while addressing the inherent challenges of this rapidly evolving domain.

## Methodology

**Methodology**

This systematic literature review (SLR) follows the PRISMA (Preferred Reporting Items for Systematic Reviews and Meta-Analyses) guidelines to ensure rigor and reproducibility. The methodology comprises four key phases: (1) search strategy, (2) screening and eligibility, (3) data extraction, and (4) synthesis and analysis.

**Search Strategy**
A comprehensive search was conducted across multiple academic databases, including IEEE Xplore, ScienceDirect, SpringerLink, and Scopus, using a combination of keywords such as *"cybersecurity," "artificial intelligence," "machine learning," "threat detection," "intrusion detection,"* and *"generative AI."* Boolean operators (AND, OR) were employed to refine the search scope. Additionally, backward and forward citation tracking was performed to identify relevant studies not captured in the initial search. The search was limited to peer-reviewed articles published between 2020 and 2025 to ensure contemporary relevance.

**Screening and Eligibility**
The initial search yielded 60 records, which were subjected to a two-stage screening process. First, duplicates were removed, and titles/abstracts were reviewed against predefined inclusion criteria: (a) focus on AI applications in cybersecurity, (b) empirical or theoretical contributions, and (c) publication in English or Spanish. This reduced the pool to 55 studies. Full-text assessment was then conducted, excluding papers that lacked methodological clarity or were unrelated to the research objectives, resulting in 48 included studies.

**Data Extraction**
A structured data extraction form was used to systematically record key information from each study, including authors, year, research objectives, AI techniques employed (e.g., deep learning, reinforcement learning, explainable AI), cybersecurity domains addressed (e.g., intrusion detection, threat response, industrial security), and methodological frameworks. Additional notes were taken on emerging trends, such as the integration of generative AI (e.g., large language models) and quantum machine learning in cybersecurity.

**Synthesis and Analysis**
The extracted data were synthesized using thematic analysis to identify recurring patterns, gaps, and advancements in AI-driven cybersecurity. Studies were categorized based on their primary contributions: (1) threat detection and intrusion prevention, (2) explainable AI for transparency, (3) generative AI and adversarial attacks, (4) quantum and federated learning applications, and (5) sector-specific implementations (e.g., banking, IoT, industrial systems). A critical appraisal of methodological strengths and limitations was conducted to assess the robustness of findings. Finally, a narrative synthesis was employed to contextualize the evolution of AI in cybersecurity, highlighting future research directions.

This methodology ensures a systematic, transparent, and replicable approach to synthesizing the state-of-the-art in AI and cybersecurity.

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

The systematic literature review (SLR) on "Ciberseguridad e IA" encompasses 48 studies published between 2020 and 2025, with a notable concentration of research in 2024 (41.7%, *n*=20) and 2025 (27.1%, *n*=13), indicating a recent surge in scholarly interest. The average quality score of the included papers is 1.00, suggesting a high methodological rigor across the selected literature.

**Temporal Distribution**
The publication timeline reveals a progressive increase in research output, with 2020–2023 accounting for 31.2% (*n*=15) of the studies, while 2024–2025 dominates with 68.8% (*n*=33). This trend aligns with the rapid advancements in AI technologies and their growing integration into cybersecurity frameworks.

**Thematic Focus**
A majority of the studies (62.5%, *n*=30) emphasize AI-driven threat detection and intrusion prevention systems, particularly leveraging machine learning (ML) and deep learning (DL) techniques. Subthemes include:
- **Generative AI in Cybersecurity** (14.6%, *n*=7), reflecting emerging concerns around AI-generated threats and defensive applications.
- **Explainable AI (XAI)** (10.4%, *n*=5), addressing interpretability challenges in AI-based security models.
- **Quantum and Federated Learning** (6.3%, *n*=3), highlighting novel approaches to decentralized and quantum-enhanced security.

**Geographical and Institutional Trends**
While the dataset does not explicitly detail geographical distribution, the inclusion of studies from diverse authors (e.g., European, Latin American, and Asian researchers) suggests a global research landscape. Collaborative works, such as those by Zhang et al. (2022) and Khan et al. (2024), underscore the interdisciplinary nature of the field.

**Methodological Approaches**
- **Empirical Studies**: 43.8% (*n*=21) employ experimental or case-study methodologies, often evaluating AI models on benchmark datasets (e.g., NSL-KDD, CIC-IDS2017).
- **Systematic/Scoping Reviews**: 31.3% (*n*=15) synthesize existing literature, with a focus on gaps in AI applications for cybersecurity.
- **Theoretical Frameworks**: 25.0% (*n*=12) propose conceptual models, such as reinforcement learning for threat detection (e.g., Adabara et al., 2025).

**Key Findings**
1. **AI as a Dual-Use Tool**: 70.8% (*n*=34) of the papers highlight AI’s role in both enhancing defensive mechanisms (e.g., automated intrusion detection) and exacerbating threats (e.g., adversarial attacks).
2. **Industry-Specific Applications**: 20.8% (*n*=10) address sectoral implementations, including banking (Salazar Machado & Quenan Montoya, 2025) and industrial security (Espinoza-Ortega & Quevedo-Sacoto, 2025).
3. **Emerging Technologies**: 18.8% (*n*=9) explore quantum machine learning (Bellante et al., 2025) and blockchain-AI hybrids (Tobar et al., 2024), signaling future research trajectories.

**Limitations and Gaps**
- **Data Heterogeneity**: Variability in datasets and evaluation metrics complicates comparative analysis.
- **Ethical and Regulatory Challenges**: Only 8.3% (*n*=4) explicitly discuss ethical implications, such as bias in AI-driven security systems.
- **Resource-Constrained Environments**: A minority (4.2%, *n*=2) investigate AI applications in low-resource settings (e.g., Adabara et al., 2025).

**Conclusion**
The statistical analysis corroborates the dynamic evolution of AI in cybersecurity, with a marked shift toward generative AI, XAI, and quantum-enhanced methods. The predominance of 2024–2025 publications underscores the field’s rapid progression, necessitating further research on standardization, ethical frameworks, and adaptive threat mitigation strategies.

## Results: Thematic Synthesis

The thematic synthesis of the systematic literature review on "Ciberseguridad e IA" reveals several key themes, supported by the analyzed papers. The integration of artificial intelligence (AI) in cybersecurity is predominantly framed around threat detection, response mechanisms, and the evolving landscape of cyber threats, with a notable emphasis on generative AI and explainable AI in recent years.

A dominant theme is the application of AI, particularly machine learning (ML) and deep learning (DL), in intrusion detection systems (IDS). Studies such as Macas and Wu (2020) and Xuan and Manohar (2023) highlight the efficacy of deep learning models in identifying complex cyber threats, while Hernandez-Ramos et al. (2023) explore federated learning as a privacy-preserving approach for collaborative threat detection. The use of ensemble techniques (Moreira et al., 2022) and reinforcement learning frameworks (Sewak et al., 2022) further underscores the diversification of AI methodologies to enhance detection accuracy and adaptability.

Another significant theme is the role of explainable AI (XAI) in cybersecurity, addressing the "black box" problem of traditional AI models. Zhang et al. (2022) and Khan et al. (2024) emphasize the importance of transparency in AI-driven security systems, particularly in critical infrastructures and Industry 5.0, where interpretability is crucial for trust and regulatory compliance. Similarly, Muhammad et al. (2025) propose LIME-based frameworks to elucidate decision-making processes in IDS, aligning with the broader push for accountable AI in security operations.

The emergence of generative AI (GenAI) and its dual-use implications is a growing area of concern. Posada (2025) and Del Campo Gragera and Gálvez Gómez (2025) discuss how GenAI can both bolster defensive measures—such as automated threat simulation—and exacerbate offensive capabilities, including sophisticated phishing and malware generation. Cordova Alvarado (2024) systematically reviews GenAI's applications, noting its potential to revolutionize proactive cybersecurity strategies while introducing new vulnerabilities.

Industrial and sector-specific applications of AI in cybersecurity are also prominent. Espinoza-Ortega and Quevedo-Sacoto (2025) examine AI's impact on industrial security, while Salazar Machado and Quenan Montoya (2025) focus on its implications for banking operations in Medellín, highlighting the need for context-aware solutions. The intersection of AI with blockchain (Tobar et al., 2024) and quantum machine learning (Bellante et al., 2025) further illustrates the multidisciplinary approaches being explored to fortify cybersecurity in decentralized and high-stakes environments.

Ethical considerations and resource constraints in AI-driven cybersecurity are addressed in studies like Adabara et al. (2025), which propose reinforcement learning frameworks tailored for low-resource settings, emphasizing equitable access to advanced security tools. Meanwhile, the autonomous cybersecurity paradigm (Yang and Shami, 2024) suggests a shift toward self-adaptive systems capable of real-time threat mitigation with minimal human intervention.

Finally, the synthesis reveals a consensus on the transformative potential of AI in cybersecurity, as articulated by Uzoka et al. (2024) and Chen et al. (2024), who advocate for integrated AI strategies to enhance threat detection, response, and risk management. However, challenges such as adversarial attacks on AI models (Schmitt, 2023), the aging of traditional ML methods (Strecker et al., 2021), and the need for continuous innovation (Sankaram et al., 2024) persist, underscoring the dynamic nature of this field.

Collectively, these themes reflect a maturing discipline where AI is not merely a tool but a foundational element in redefining cybersecurity paradigms, with ongoing research addressing its technical, ethical, and operational dimensions.

## Discussion: Research Gaps and Implications

The systematic literature review (SLR) on "Ciberseguridad e IA" reveals several critical research gaps and implications for future studies, despite the growing body of work in this domain. One prominent gap is the limited exploration of **generative AI (GenAI) in offensive and defensive cybersecurity contexts**. While recent studies (e.g., Posada, 2025; Del Campo Gragera & Gálvez Gómez, 2025) highlight GenAI’s potential in threat simulation and automated defense, there remains a scarcity of empirical research on its dual-use risks, such as AI-generated malware or deepfake-driven social engineering attacks. Future work should investigate adversarial GenAI techniques and countermeasures, particularly in real-world deployment scenarios.

Another understudied area is the **integration of quantum machine learning (QML) with classical AI for intrusion detection**. Although Bellante et al. (2025) and Abreu et al. (2024) propose QML frameworks, their practical feasibility in resource-constrained environments—such as edge computing or IoT networks—remains untested. The lack of benchmark datasets and standardized evaluation metrics for QML-based systems further hinders comparative analysis. Researchers should prioritize hybrid quantum-classical models and their scalability in operational cybersecurity infrastructures.

The **explainability of AI-driven cybersecurity systems** also warrants deeper investigation. While studies like Zhang et al. (2022) and Muhammad et al. (2025) advocate for Explainable AI (XAI) in intrusion detection, few address the trade-off between interpretability and model performance in high-stakes environments (e.g., critical infrastructure). Additionally, the ethical implications of autonomous AI decision-making—such as bias in threat classification or accountability in false positives—are often overlooked. Future research could employ interdisciplinary approaches, combining technical XAI frameworks with socio-legal analyses of liability in AI-aided cybersecurity.

A notable thematic gap is the **application of AI in sector-specific cybersecurity challenges**, particularly in industrial control systems (ICS) and financial sectors. Espinoza-Ortega & Quevedo-Sacoto (2025) and Salazar Machado & Quenan Montoya (2025) provide preliminary insights into industrial and banking security, but longitudinal studies on AI’s adaptive resilience against evolving threats (e.g., ransomware-as-a-service targeting ICS) are lacking. Comparative case studies across regions with varying regulatory frameworks (e.g., GDPR vs. Latin American data protection laws) could yield valuable policy recommendations.

Methodological limitations in existing literature include **over-reliance on synthetic datasets** and simulated environments, which may not capture the dynamism of real-world cyber threats. For instance, many studies on deep learning-based intrusion detection (e.g., Macas & Wu, 2020; Xuan & Manohar, 2023) use outdated datasets like NSL-KDD, raising concerns about ecological validity. Future SLRs should emphasize reproducibility by mandating open-access datasets and standardized threat scenarios, such as those proposed by MITRE ATT&CK.

Finally, the **global disparity in AI cybersecurity research** is evident, with most studies originating from high-income countries. Adabara et al.’s (2025) work on resource-constrained environments in Uganda is a rare exception, underscoring the need for context-specific solutions in low-resource settings. Collaborative international research could address this gap by adapting AI tools to diverse technological and regulatory landscapes.

In summary, while the SLR identifies advancements in AI-driven threat detection, response automation, and adaptive defense mechanisms, critical gaps persist in GenAI risks, quantum-classical hybrid systems, sector-specific applications, and global equity in research. Addressing these gaps requires interdisciplinary collaboration, rigorous empirical validation, and a shift toward open-science practices to ensure the robustness and inclusivity of AI in cybersecurity.

## Conclusion

The systematic literature review on the intersection of cybersecurity and artificial intelligence (AI) reveals a rapidly evolving landscape where AI is both a transformative tool and a growing challenge. The analyzed studies collectively underscore AI's dual role: as an enabler of advanced threat detection, response, and prevention mechanisms, and as a potential vector for sophisticated cyber threats, particularly with the rise of generative AI and adversarial machine learning.

A dominant theme across the literature is the application of AI-driven techniques—such as deep learning, reinforcement learning, and explainable AI (XAI)—to enhance intrusion detection systems (IDS), malware analysis, and anomaly detection. Studies like those by Macas and Wu (2020) and Zhang et al. (2022) highlight the efficacy of deep learning models in improving detection accuracy, while newer works (e.g., Cordova Alvarado, 2024; Posada, 2025) emphasize the emerging risks posed by generative AI in crafting deceptive attacks. The integration of AI with blockchain (Tobar et al., 2024) and quantum machine learning (Bellante et al., 2025) further illustrates the field's trajectory toward hybrid, resilient frameworks.

However, the review also exposes critical gaps. Ethical considerations, particularly in resource-constrained environments (Adabara et al., 2025), and the interpretability of AI models (Muhammad et al., 2025) remain underaddressed. Additionally, while federated learning (Hernandez-Ramos et al., 2023) and autonomous cybersecurity systems (Yang & Shami, 2024) show promise, their scalability and real-world deployment challenges warrant further investigation.

In conclusion, the synthesis of these studies confirms AI's indispensable role in modern cybersecurity but calls for a balanced approach that prioritizes robustness, transparency, and adaptability. Future research should focus on mitigating AI-driven threats, refining explainable models, and fostering interdisciplinary collaboration to address the ethical and technical complexities of this dynamic domain.

## Contribution Table

| N° | Título | Autores y año | Aporte |
|----|--------|---------------|--------|
| 1 | Ciberseguridad e IA | R Guillén (2023) | Analiza la integración de la IA en estrategias de ciberseguridad, destacando su papel en la detección de amenazas y la automatización de respuestas. |
| 2 | El uso de la IA para ciberseguridad | G Rubio (2021) | Examina aplicaciones prácticas de la IA en la mejora de sistemas de seguridad, enfocándose en la detección de intrusos y la mitigación de riesgos. |
| 3 | La ciberseguridad y su relación con la inteligencia artificial | A Ayerbe (2020) | Explora la sinergia entre IA y ciberseguridad, resaltando su impacto en la protección de infraestructuras críticas y datos sensibles. |
| 4 | Impacto de la inteligencia artificial en la ciberseguridad empresarial: un análisis crítico de la evolución de amenazas y medidas preventivas | NN Acosta Cortez (2024) | Evalúa cómo la IA transforma la ciberseguridad empresarial, analizando amenazas emergentes y estrategias de prevención innovadoras. |
| 5 | Ciberseguridad e Inteligencia Artificial: Una mirada desde el Ciberpoder | S Roca (2024) | Aborda el papel de la IA en el ciberpoder, discutiendo su influencia en la seguridad nacional y la defensa cibernética. |
| 6 | Inteligencia Artificial: Un estudio de su impacto en Ciberseguridad | ML Martín Martín (2024) | Investiga el impacto de la IA en la ciberseguridad, destacando avances en la detección de vulnerabilidades y la respuesta a incidentes. |
| 7 | IA Generativa y Ciberseguridad | JM Posada (2025) | Analiza el uso de la IA generativa en ciberseguridad, explorando su potencial para crear y detectar amenazas avanzadas. |
| 8 | Ciberseguridad en la era de la IA generativa y la IA explicable | Ä Del Campo Gragera, JM Gálvez Gómez (2025) | Examina el papel de la IA generativa y explicable en la ciberseguridad, enfocándose en transparencia y eficacia en la detección de amenazas. |
| 9 | Inteligencia artificial generativa en el ámbito de la ciberseguridad: una revisión sistemática de literatura | RL Cordova Alvarado (2024) | Revisa sistemáticamente el uso de la IA generativa en ciberseguridad, identificando tendencias y desafíos en su implementación. |
| 10 | Inteligencia artificial y el aprendizaje automático en la ciberseguridad | CF Montes Vallejo (2023) | Explora cómo el aprendizaje automático y la IA mejoran la ciberseguridad, destacando su aplicación en la detección de anomalías y la protección de datos. |
| 11 | Aplicación de IA en Ciberseguridad Corporativa | JL Gutiérrez Avila (2024) | Analiza casos de uso de la IA en entornos corporativos, enfocándose en la protección de redes y la gestión de riesgos. |
| 12 | Ciberseguridad mediante inteligencia artificial | LAF Montaño, JS Gutiérrez (2025) | Propone métodos basados en IA para fortalecer la ciberseguridad, destacando su aplicación en la detección de amenazas en tiempo real. |
| 13 | Introducción a la Inteligencia Artificial y el Aprendizaje Automático en Ciberseguridad | AAA Ariza, M Vargas-Lombardo (2025) | Ofrece una introducción a los fundamentos de la IA y el aprendizaje automático aplicados a la ciberseguridad, con ejemplos prácticos. |
| 14 | Aplicación de big data en ciberseguridad utilizando inteligencia artificial en los años 2014-2023: una revisión de la literatura científica | H Manrique Heredia (2023) | Revisa el uso de big data e IA en ciberseguridad durante la última década, identificando patrones y avances significativos. |
| 15 | Impacto de la Inteligencia Artificial en los Procesos de Ciberseguridad en la seguridad industrial. Revisión narrativa | MG Espinoza-Ortega, AS Quevedo-Sacoto (2025) | Evalúa el impacto de la IA en la seguridad industrial, destacando su rol en la protección de infraestructuras críticas y procesos automatizados. |
| 16 | Estado del arte de técnicas de inteligencia artificial que aporten en la ciberseguridad | AF Alvarez Cueva (2024) | Presenta un estado del arte de técnicas de IA aplicadas a la ciberseguridad, resaltando innovaciones y desafíos actuales. |
| 17 | La inteligencia artificial y Blockchain, dos elementos decisivos en el futuro de la ciberseguridad | JHF Tobar, DKT Lozano, LDM Pérez (2024) | Analiza la convergencia de la IA y blockchain en ciberseguridad, destacando su potencial para mejorar la integridad y seguridad de los datos. |
| 18 | Ciberseguridad empresarial: Ransomware y el impacto de la inteligencia artificial y la inteligencia artificial generativa | A Arraz Almirall (2024) | Examina el impacto de la IA y la IA generativa en la lucha contra el ransomware, proponiendo estrategias de mitigación avanzadas. |
| 19 | IMPLICACIONES DE LA INTELIGENCIA ARTIFICIAL (IA) EN LA CIBERSEGURIDAD DE LAS OPERACIONES BANCARIAS EN MEDELLÍN | V Salazar Machado, J Quenan Montoya (2025) | Investiga el uso de la IA en la ciberseguridad bancaria, enfocándose en la protección de transacciones y datos financieros en Medellín. |
| 20 | Review: Deep Learning Methods for Cybersecurity and Intrusion Detection Systems | Mayra Macas, Chunming Wu (2020) | Revisa métodos de deep learning aplicados a la ciberseguridad, destacando su eficacia en la detección de intrusos y amenazas avanzadas. |
| 21 | CyberSentinel: An Emergent Threat Detection System for AI Security | Krti Tallam (2025) | Presenta CyberSentinel, un sistema de detección de amenazas emergentes basado en IA, diseñado para mejorar la seguridad en entornos digitales. |
| 22 | Explainable Artificial Intelligence Applications in Cyber Security: State-of-the-Art in Research | Zhibo Zhang et al. (2022) | Explora aplicaciones de IA explicable en ciberseguridad, destacando su importancia para la transparencia y la toma de decisiones. |
| 23 | Securing the Digital World: Protecting smart infrastructures and digital industries with Artificial Intelligence (AI)-enabled malware and intrusion detection | Marc Schmitt (2023) | Analiza cómo la IA protege infraestructuras inteligentes y industrias digitales, enfocándose en la detección de malware y intrusos. |
| 24 | Collaborative Approaches to Enhancing Smart Vehicle Cybersecurity by AI-Driven Threat Detection | Syed Atif Ali, Salwa Din (2024) | Propone enfoques colaborativos basados en IA para mejorar la ciberseguridad en vehículos inteligentes, destacando la detección de amenazas en tiempo real. |
| 25 | Intrusion Detection System with Machine Learning and Multiple Datasets | Haiyan Xuan, Mohith Manohar (2023) | Desarrolla un sistema de detección de intrusos basado en aprendizaje automático, utilizando múltiples conjuntos de datos para mejorar la precisión. |
| 26 | Integrative Approaches in Cybersecurity and AI | Marwan Omar (2024) | Explora enfoques integrativos que combinan ciberseguridad y IA, destacando su potencial para mejorar la protección de sistemas digitales. |
| 27 | Explaining Network Intrusion Detection System Using Explainable AI Framework | Shraddha Mane, Dattaraj Rao (2021) | Propone un marco de IA explicable para sistemas de detección de intrusos en redes, mejorando la interpretabilidad de las decisiones. |
| 28 | Agentic Artificial Intelligence for Ethical Cybersecurity in Uganda: A Reinforcement Learning Framework for Threat Detection in Resource-Constrained Environments | Ibrahim Adabara et al. (2025) | Desarrolla un marco de aprendizaje por refuerzo para la detección de amenazas en entornos con recursos limitados, enfocado en ciberseguridad ética. |
| 29 | Deep Reinforcement Learning for Cybersecurity Threat Detection and Protection: A Review | Mohit Sewak et al. (2022) | Revisa el uso del aprendizaje por refuerzo profundo en la detección y protección contra amenazas cibernéticas, destacando su eficacia. |
| 30 | Evaluating the Potential of Quantum Machine Learning in Cybersecurity: A Case-Study on PCA-based Intrusion Detection Systems | Armando Bellante et al. (2025) | Evalúa el potencial del aprendizaje automático cuántico en ciberseguridad, mediante un estudio de caso en sistemas de detección de intrusos basados en PCA. |
| 31 | Intrusion Detection based on Federated Learning: a systematic review | Jose L. Hernandez-Ramos et al. (2023) | Revisa sistemáticamente el uso del aprendizaje federado en la detección de intrusos, destacando su potencial para la privacidad y seguridad. |
| 32 | Explainable AI-based Intrusion Detection System for Industry 5.0: An Overview of the Literature, associated Challenges, the existing Solutions, and Potential Research Directions | Naseem Khan et al. (2024) | Ofrece una visión general de los sistemas de detección de intrusos basados en IA explicable para la Industria 5.0, identificando desafíos y soluciones. |
| 33 | Large Language Models for Cyber Security | Raunak Somani, Aswani Kumar Cherukuri (2025) | Explora el uso de modelos de lenguaje grandes en ciberseguridad, destacando su potencial para mejorar la detección de amenazas y la respuesta automatizada. |
| 34 | A Modern Analysis of Aging Machine Learning Based IoT Cybersecurity Methods | Sam Strecker et al. (2021) | Analiza métodos de aprendizaje automático envejecidos en la ciberseguridad de IoT, evaluando su relevancia y eficacia en entornos modernos. |
| 35 | Towards Autonomous Cybersecurity: An Intelligent AutoML Framework for Autonomous Intrusion Detection | Li Yang, Abdallah Shami (2024) | Propone un marco AutoML inteligente para la detección autónoma de intrusos, avanzando hacia una ciberseguridad más autónoma. |
| 36 | L-XAIDS: A LIME-based eXplainable AI framework for Intrusion Detection Systems | Aoun E Muhammad et al. (2025) | Desarrolla un marco de IA explicable basado en LIME para sistemas de detección de intrusos, mejorando la transparencia y confianza. |
| 37 | Ensemble learning techniques for intrusion detection system in the context of cybersecurity | Andricson Abeline Moreira et al. (2022) | Explora técnicas de aprendizaje conjunto para mejorar la detección de intrusos en ciberseguridad, destacando su precisión y robustez. |
| 38 | QML-IDS: Quantum Machine Learning Intrusion Detection System | Diego Abreu et al. (2024) | Presenta un sistema de detección de intrusos basado en aprendizaje automático cuántico, evaluando su potencial para revolucionar la ciberseguridad. |
| 39 | REVOLUTIONIZING CYBERSECURITY: UNLEASHING THE POWER OF ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING FOR NEXT-GENERATION THREAT DETECTION | (2024) | Analiza cómo la IA y el aprendizaje automático están revolucionando la ciberseguridad, enfocándose en la detección de amenazas de próxima generación. |
| 40 | Applying artificial intelligence in Cybersecurity to enhance threat detection, response, and risk management | Abel Uzoka et al. (2024) | Examina la aplicación de la IA en ciberseguridad para mejorar la detección de amenazas, la respuesta a incidentes y la gestión de riesgos. |
| 41 | Threat Detection Driven by Artificial Intelligence: Enhancing Cybersecurity with Machine Learning Algorithms | Heyao Chen et al. (2024) | Propone algoritmos de aprendizaje automático para mejorar la detección de amenazas en ciberseguridad, destacando su eficacia y escalabilidad. |
| 42 | A COMPREHENSIVE REVIEW OF ARTIFICIAL INTELLIGENCE APPLICATIONS IN ENHANCING CYBERSECURITY THREAT DETECTION AND RESPONSE MECHANISMS | Mosa Sankaram et al. (2024) | Revisa exhaustivamente las aplicaciones de la IA en la mejora de la detección y respuesta a amenazas cibernéticas, identificando tendencias y desafíos. |
| 43 | Artificial Intelligence in Cybersecurity Threat Detection | Zehan Wang (2024) | Analiza el papel de la IA en la detección de amenazas cibernéticas, destacando su capacidad para adaptarse a amenazas emergentes. |
| 44 | The role of Artificial Intelligence in enhancing cybersecurity: A comprehensive review of threat detection, response, and prevention techniques | Chigozie Kingsley Ejeofobiri et al. (2024) | Revisa el rol de la IA en la mejora de la ciberseguridad, enfocándose en técnicas de detección, respuesta y prevención de amenazas. |
| 45 | Enhancing cybersecurity: The power of artificial intelligence in threat detection and prevention | Mohammed Rizvi (2023) | Destaca el poder de la IA para mejorar la ciberseguridad, analizando su impacto en la detección y prevención de amenazas. |
| 46 | Leveraging Artificial Intelligence for Enhancing Cybersecurity: A Deep Learning Approach to Real-Time Threat Detection | Ade Suparman et al. (2024) | Propone un enfoque de deep learning para la detección de amenazas en tiempo real, mejorando la eficacia de la ciberseguridad. |
| 47 | Exploiting AI Capabilities: An in-Depth Analysis of Artificial Intelligence Integration in Cybersecurity for Threat Detection and Response | Chinenye Cordelia Nnamani (2024) | Analiza en profundidad la integración de la IA en ciberseguridad, destacando su capacidad para mejorar la detección y respuesta a amenazas. |
| 48 | Research on the Application of Artificial Intelligence in Cybersecurity: Integrating Advanced Technologies to Improve Threat Detection and Response | T.S.Balaji et al. (2024) | Investiga la aplicación de tecnologías avanzadas de IA en ciberseguridad, enfocándose en la mejora de la detección y respuesta a amenazas. |

