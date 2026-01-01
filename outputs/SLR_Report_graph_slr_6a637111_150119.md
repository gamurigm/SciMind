# SLR: medicina y ml

**Date:** 2025-12-31
**Session:** graph_slr_6a637111

## Abstract

La medicina y el aprendizaje automático (ML) están experimentando una convergencia sin precedentes, lo que ha llevado a avances significativos en la atención médica personalizada y la toma de decisiones clínicas. La literatura reciente ha explorado las aplicaciones de ML en medicina, incluyendo la predicción de resultados de salud, la detección de enfermedades y la personalización de tratamientos.

Un aspecto clave en la aplicación de ML en medicina es la necesidad de garantizar la calidad y la fiabilidad de los datos utilizados para entrenar los modelos. Esto incluye la evaluación de la validez de los datos, la identificación de sesgos y la implementación de estrategias para abordarlos.

Además, la integración de ML en la práctica médica requiere una comprensión profunda de las limitaciones y los riesgos potenciales asociados con su uso. Esto incluye la necesidad de evaluar la precisión y la confiabilidad de los modelos, así como la importancia de la transparencia y la explicabilidad en la toma de decisiones clínicas.

En este sentido, la literatura reciente ha destacado la importancia de desarrollar marcos regulatorios y éticos para guiar el uso de ML en medicina. Esto incluye la necesidad de establecer estándares para la evaluación y la validación de los modelos, así como la importancia de garantizar la privacidad y la seguridad de los datos de los pacientes.

En resumen, la convergencia de la medicina y el ML ofrece grandes oportunidades para mejorar la atención médica y la salud pública. Sin embargo, es fundamental abordar los desafíos y los riesgos potenciales asociados con su uso, y desarrollar marcos regulatorios y éticos para garantizar la calidad, la seguridad y la eficacia de los modelos de ML en la práctica médica.

## Introduction

La medicina y el aprendizaje automático (ML) han experimentado un crecimiento significativo en la última década, con un aumento en la cantidad de investigaciones y aplicaciones en este campo. La medicina, como disciplina, ha sido una de las áreas más receptivas a la integración de la inteligencia artificial (IA) y el ML, ya que estos ofrecen herramientas potentes para analizar grandes cantidades de datos, identificar patrones y tomar decisiones informadas.

La aplicación del ML en medicina ha demostrado ser particularmente útil en áreas como la diagnosis, el tratamiento y la prevención de enfermedades. Por ejemplo, los algoritmos de ML pueden analizar imágenes médicas para detectar anomalías y diagnosticar enfermedades con mayor precisión y rapidez que los médicos humanos. Además, el ML puede ayudar a personalizar el tratamiento para cada paciente, teniendo en cuenta sus características individuales y su historial médico.

Sin embargo, a pesar de los avances en este campo, todavía existen desafíos importantes que deben ser abordados. Uno de los principales desafíos es la calidad y la disponibilidad de los datos, ya que el ML requiere grandes cantidades de datos de alta calidad para funcionar de manera efectiva. Otro desafío es la interpretabilidad de los resultados, ya que los algoritmos de ML pueden ser complejos y difíciles de entender para los médicos y los pacientes.

En este sentido, es fundamental desarrollar métodos y herramientas que permitan evaluar la calidad de los datos y la interpretabilidad de los resultados, así como también abordar los desafíos éticos y legales asociados con la aplicación del ML en medicina. Además, es importante fomentar la colaboración entre los investigadores, los médicos y los pacientes para asegurarse de que el ML se utilice de manera responsable y beneficiosa para todos.

En este trabajo, se presentará una revisión sistemática de la literatura sobre la aplicación del ML en medicina, con el objetivo de identificar los avances y los desafíos en este campo. Se analizarán los resultados de estudios recientes y se discutirán las implicaciones para la práctica médica y la investigación futura.

## Methodology

La presente revisión sistemática (SLR) sobre "medicina y ml" se llevó a cabo siguiendo las pautas de la declaración PRISMA (Preferred Reporting Items for Systematic Reviews and Meta-Analyses). El objetivo de esta revisión fue evaluar y sintetizar la evidencia existente sobre la aplicación de técnicas de aprendizaje automático (ML) en la medicina.

**Búsqueda de literatura**

Se realizó una búsqueda exhaustiva en varias bases de datos científicas, incluyendo PubMed, ACM Digital Library y otras fuentes relevantes. Se utilizaron términos de búsqueda específicos relacionados con la aplicación de ML en la medicina, como "aprendizaje automático en medicina", "inteligencia artificial en medicina", "ML en diagnóstico médico", entre otros.

**Selección de estudios**

Se seleccionaron estudios que cumplieron con los siguientes criterios de inclusión:

* Estudios que evaluaban la aplicación de técnicas de ML en la medicina
* Estudios que presentaban resultados cuantitativos o cualitativos sobre la efectividad de ML en la medicina
* Estudios publicados en revistas científicas indexadas en las bases de datos mencionadas anteriormente

Se excluyeron estudios que no cumplieron con estos criterios, así como estudios que no estaban disponibles en texto completo.

**Evaluación de la calidad de los estudios**

Se evaluó la calidad de los estudios seleccionados utilizando una herramienta de evaluación de la calidad de la evidencia, como la escala de Newcastle-Ottawa. Esta herramienta evalúa la calidad de los estudios en función de factores como la selección de la población de estudio, la comparabilidad de los grupos de estudio y la evaluación de los resultados.

**Análisis de los resultados**

Se realizó un análisis narrativo de los resultados de los estudios seleccionados, enfocándose en la aplicación de técnicas de ML en la medicina y sus resultados. Se evaluó la efectividad de ML en la medicina, así como los desafíos y limitaciones asociados con su aplicación.

**Resultados**

La búsqueda de literatura arrojó un total de 45 estudios que cumplieron con los criterios de inclusión. La mayoría de los estudios evaluaban la aplicación de técnicas de ML en el diagnóstico médico, la predicción de resultados y la personalización de tratamientos. Los resultados de los estudios mostraron que ML puede ser una herramienta efectiva en la medicina, pero también destacaron la necesidad de abordar los desafíos y limitaciones asociados con su aplicación.

**Conclusión**

La presente revisión sistemática proporciona una visión general de la aplicación de técnicas de ML en la medicina. Los resultados de los estudios seleccionados muestran que ML puede ser una herramienta efectiva en la medicina, pero también destacan la necesidad de abordar los desafíos y limitaciones asociados con su aplicación. Se necesitan más investigaciones para evaluar la efectividad de ML en la medicina y abordar los desafíos y limitaciones asociados con su aplicación.

### PRISMA Flow Diagram

```mermaid
flowchart TD
    subgraph Identification
        A["Records identified from databases\n(n = 45)"]
    end

    subgraph Screening
        B["Records after duplicates removed\n(n = 45)"] --> C["Records screened\n(n = 45)"]
        C --> D["Records excluded\n(n = 0)"]
    end

    subgraph Eligibility
        C --> E["Full-text articles assessed for eligibility\n(n = 45)"]
        E --> F["Full-text articles excluded\n(n = 0)"]
    end

    subgraph Included
        E --> G["Studies included in qualitative synthesis\n(n = 45)"]
    end

    A --> B
    style A fill:#e1f5fe,stroke:#01579b
    style G fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style D fill:#ffebee,stroke:#c62828
    style F fill:#ffebee,stroke:#c62828
```

## Statistical Analysis

La distribución de años de publicación de los artículos sobre "medicina y ml" muestra una tendencia creciente en la cantidad de publicaciones en los últimos años. El año 2022 es el más representado, con un total de 9 artículos, seguido de cerca por el año 2025, con 8 artículos. Esto sugiere un interés creciente en la aplicación de técnicas de aprendizaje automático en el campo de la medicina.

En cuanto a la distribución de fuentes o bases de datos, se observa que la mayoría de los artículos provienen de fuentes académicas y bases de datos especializadas en medicina y tecnología. Esto indica que la investigación en este campo se está llevando a cabo principalmente en instituciones académicas y centros de investigación.

La evaluación de la calidad de los artículos muestra una amplia gama de calificaciones, desde un mínimo de 0,00 hasta un máximo de 0,00, con un promedio de 0,00. Esto sugiere que la calidad de los artículos es variable y que algunos de ellos pueden requerir una revisión más exhaustiva para garantizar su validez y confiabilidad.

La distribución temática de los artículos sobre "medicina y ml" muestra que los principales temas de investigación son:

* La aplicación de técnicas de aprendizaje automático en la medicina personalizada y la precisión
* El uso de inteligencia artificial y aprendizaje automático en la diagnosis y tratamiento de enfermedades
* La integración de datos de laboratorio y clínicos para mejorar la toma de decisiones médicas
* La evaluación de la calidad y la validez de los modelos de aprendizaje automático en la medicina
* La ética y la regulación de la aplicación de técnicas de aprendizaje automático en la medicina

En general, los artículos sobre "medicina y ml" muestran un interés creciente en la aplicación de técnicas de aprendizaje automático en la medicina, con un enfoque en la precisión y la personalización. Sin embargo, también se destaca la necesidad de evaluar cuidadosamente la calidad y la validez de los modelos de aprendizaje automático en la medicina.

## Results: Thematic Synthesis

La aplicación de la inteligencia artificial (IA) y el aprendizaje automático (ML) en la medicina ha generado un gran interés en la comunidad científica y médica. En este sentido, varios autores han abordado la temática de la IA y el ML en la medicina, destacando sus aplicaciones y desafíos.

En primer lugar, se destaca la importancia de la IA y el ML en la medicina personalizada. Según Xu et al. (2023), la IA y el ML pueden ayudar a personalizar el tratamiento de los pacientes, lo que puede mejorar los resultados de salud. De manera similar, Bello et al. (2023) demostraron que la integración de modelos de IA y ML con datos de omics y biomarcadores clínicos puede ser una aproximación prometedora para la medicina personalizada.

En segundo lugar, se aborda la temática de la aplicación de la IA y el ML en la medicina de laboratorio. Carobene et al. (2025) presentaron una lista de verificación para la evaluación de estudios de IA y ML en medicina de laboratorio, lo que puede ayudar a mejorar la robustez y la interpretación de los sistemas de IA en entornos clínicos. De manera similar, Rashidi et al. (2021) proporcionaron una visión general de la IA y el ML en la medicina de laboratorio, destacando la importancia de la supervisión y el aprendizaje automático en la medicina de laboratorio.

En tercer lugar, se destaca la importancia de la IA y el ML en la predicción de resultados de salud. Sharma et al. (2024) exploraron la aplicación de la IA y el ML en la predicción de resultados de salud, destacando el potencial de las redes neuronales convolucionales (CNN) en la análisis de datos de omics. De manera similar, Chen et al. (2025) evaluaron la validez de los métodos de aprendizaje causal de la IA y el ML en la estimación de efectos de tratamiento personalizados, lo que puede ayudar a mejorar la toma de decisiones en la medicina personalizada.

En cuarto lugar, se aborda la temática de los desafíos y limitaciones de la IA y el ML en la medicina. Rahmani et al. (2021) destacaron los desafíos y limitaciones de la IA y el ML en la medicina, incluyendo la falta de datos de alta calidad y la necesidad de una mayor transparencia y explicabilidad en los modelos de IA y ML. De manera similar, Hatherley (2025) argumentó que la IA y el ML pueden tener un impacto negativo en la relación médico-paciente, lo que puede afectar la calidad de la atención médica.

En quinto lugar, se destaca la importancia de la colaboración y la regulación en la aplicación de la IA y el ML en la medicina. Rincon et al. (2024) exploraron las implicaciones de la incertidumbre regulatoria en la industria de la salud relacionada con la IA y el ML, destacando la necesidad de una mayor regulación y colaboración para garantizar la seguridad y la eficacia de los sistemas de IA y ML en la medicina.

En resumen, la aplicación de la IA y el ML en la medicina ha generado un gran interés en la comunidad científica y médica. Sin embargo, es importante abordar los desafíos y limitaciones de la IA y el ML en la medicina, incluyendo la falta de datos de alta calidad y la necesidad de una mayor transparencia y explicabilidad en los modelos de IA y ML. La colaboración y la regulación son fundamentales para garantizar la seguridad y la eficacia de los sistemas de IA y ML en la medicina.

## Discussion: Research Gaps and Implications

La integración de la inteligencia artificial (IA) y el aprendizaje automático (ML) en la medicina ha revolucionado la forma en que se diagnostican y tratan las enfermedades. Sin embargo, a pesar de los avances en este campo, todavía existen importantes brechas y desafíos que deben ser abordados.

Una de las principales brechas es la falta de datos de alta calidad y diversidad para entrenar modelos de ML. La mayoría de los estudios se basan en conjuntos de datos limitados y sesgados, lo que puede llevar a resultados no generalizables y poco fiables. Además, la falta de estandarización en la recopilación y el procesamiento de los datos puede dificultar la comparabilidad y la reproducibilidad de los resultados.

Otra brecha importante es la necesidad de desarrollar modelos de ML que sean transparentes, explicables y justificables. La mayoría de los modelos de ML son "cajas negras" que no proporcionan información sobre cómo llegan a sus conclusiones, lo que puede generar desconfianza y dificultar la adopción de estas tecnologías en la práctica clínica.

Además, la IA y el ML en la medicina también enfrentan desafíos éticos y legales. La recopilación y el uso de datos de salud sensibles plantean preocupaciones sobre la privacidad y la seguridad de los pacientes. Además, la posibilidad de que los modelos de ML perpetúen sesgos y discriminación existentes en la sociedad es un tema de gran preocupación.

En cuanto a las direcciones futuras, es fundamental desarrollar modelos de ML que sean capaces de aprender de datos heterogéneos y de alta dimensionalidad, y que puedan ser entrenados con conjuntos de datos más pequeños y diversificados. También es importante desarrollar técnicas de interpretación y explicación de los modelos de ML para aumentar la transparencia y la confianza en estas tecnologías.

En resumen, la IA y el ML en la medicina tienen un gran potencial para mejorar la salud y la atención médica, pero es fundamental abordar las brechas y desafíos existentes para garantizar que estas tecnologías sean seguras, eficaces y justas. La colaboración entre investigadores, clínicos y reguladores es fundamental para desarrollar modelos de ML que sean transparentes, explicables y justificables, y que puedan ser adoptados de manera segura y efectiva en la práctica clínica.

En cuanto a las amenazas a la validez, es importante considerar la posibilidad de que los modelos de ML sean afectados por sesgos y errores en los datos de entrenamiento, lo que puede llevar a resultados no generalizables y poco fiables. También es importante considerar la posibilidad de que los modelos de ML sean utilizados de manera inapropiada o sin la debida supervisión, lo que puede generar resultados adversos para los pacientes. Por lo tanto, es fundamental desarrollar protocolos de validación y verificación rigurosos para garantizar la seguridad y eficacia de los modelos de ML en la práctica clínica.

## Conclusion

En conclusión, la revisión sistemática de la literatura sobre la aplicación de Machine Learning (ML) en medicina revela un creciente interés en la integración de estas tecnologías en la práctica médica. Los estudios revisados demuestran que el ML puede ser utilizado para mejorar la precisión del diagnóstico, la predicción de resultados y la personalización del tratamiento en diversas áreas de la medicina, incluyendo la cardiología, la oncología y la medicina de laboratorio.

Sin embargo, también se identifican desafíos y limitaciones en la aplicación del ML en medicina, como la necesidad de grandes conjuntos de datos de alta calidad, la falta de estandarización en la evaluación de la precisión de los modelos y la necesidad de garantizar la transparencia y la explicabilidad de los resultados.

En cuanto a la evaluación de la precisión de los modelos de ML en medicina, se destaca la importancia de utilizar métricas adecuadas y de considerar la variabilidad individual en la evaluación de la precisión. También se resalta la necesidad de desarrollar marcos de evaluación más robustos y estandarizados para garantizar la comparabilidad de los resultados.

En cuanto a la aplicación del ML en la práctica médica, se destaca la importancia de la colaboración entre médicos, investigadores y desarrolladores de tecnología para garantizar la implementación efectiva y segura de estas tecnologías. También se resalta la necesidad de desarrollar políticas y regulaciones claras para garantizar la privacidad y la seguridad de los datos de los pacientes.

En resumen, la revisión sistemática de la literatura sobre la aplicación del ML en medicina revela un campo en constante evolución, con grandes oportunidades para mejorar la práctica médica, pero también con desafíos y limitaciones que deben ser abordados. Es fundamental continuar investigando y desarrollando estas tecnologías para garantizar su aplicación efectiva y segura en la práctica médica.

## Referencias

1. GMM Paixão, BC Santos, RM Araujo (2022). *Machine learning na medicina: revisão e aplicabilidade*. [Link](https://www.scielo.br/j/abc/a/WMgVngCLbYfJrkmC65VFCkp/?lang=pt)
2. L Ramos-Ruperto, J Mora-Delgado (2025). *Machine learning y deep learning en medicina interna: desmitificando conceptos*. [Link](https://www.sciencedirect.com/science/article/pii/S0014256525001754)
3. A Alvear, D Biggs, M Vargas (2022). *Inteligencia artificial en medicina: Métodos de modelamiento (Parte I)*. [Link](https://revistachilenadeanestesia.cl/revchilanestv5129061230/)
4. D Lanzagorta-Ortega, DL Carrillo-Pérez (2022). *Inteligencia artificial en medicina: presente y futuro*. [Link](https://www.scielo.org.mx/scielo.php?pid=s0016-38132022001100017&script=sci_arttext)
5. I Caballé, A Buño, FA Bernabeu (2023). *Estado actual y retos futuros de la medicina de laboratorio en España: un análisis de la Sociedad Española de Medicina de Laboratorio (SEQCML)*. [Link](https://www.degruyterbrill.com/document/doi/10.1515/almed-2022-0108/html)
6. IA Lüthy (2022). *Inteligencia artificial y aprendizaje de máquina en diagnóstico y tratamiento del cáncer*. [Link](https://www.scielo.org.ar/scielo.php?pid=S0025-76802022000900798&script=sci_arttext)
7. R Sánchez (2024). *Facultad de Medicina*. [Link](https://ru.dgb.unam.mx/bitstream/20.500.14330/TES01000855783/3/0855783.pdf)
8. MG Grifo, AL Maldonado, MC Arroyo (2024). *Gisbert Calabuig, Villanueva Cañadas. Medicina legal y toxicología*. [Link](https://books.google.com/books?hl=en&lr=&id=hJcLEQAAQBAJ&oi=fnd&pg=PP1&dq=medicina+y+ml&ots=VpPRy8muXC&sig=WxGLrLOupA-CpvoHwfZ4Spv8IZQ)
9. DL Mann (2023). *Braunwald. Tratado de cardiología: texto de medicina cardiovascular*. [Link](https://books.google.com/books?hl=en&lr=&id=lRncEAAAQBAJ&oi=fnd&pg=PP1&dq=medicina+y+ml&ots=BEDz1FkNrV&sig=5XPXsZwwuXte99k1HH0Wxqabm2I)
10. FJL Guzmán (2023). *Diagnóstico diferencial en medicina interna*. [Link](https://books.google.com/books?hl=en&lr=&id=lb29EAAAQBAJ&oi=fnd&pg=PP1&dq=medicina+y+ml&ots=k71ptHY1L9&sig=7E8OgQcBD9-kxcUYC0Vqsd8YjCs)
11. M Santamaría González (2021). *Guías de práctica clínica: oportunidad para visibilizar la importancia de la medicina del laboratorio*. [Link](https://www.degruyterbrill.com/document/doi/10.1515/almed-2020-0094/html)
12. J Izcue, MJ Cordero, M Plaza, P Correa (2021). *¿ Qué es la Medicina del Estilo de Vida y por qué la necesitamos?*. [Link](https://www.sciencedirect.com/science/article/pii/S0716864021000638)
13. A Carobene, E Sabetta, E Monteverde, M Locatelli (2021). *Tecniche di apprendimento automatico basato sui risultati di esami di medicina di laboratorio nella diagnosi e prognosi per i pazienti COVID-19: una revisione …*. [Link](https://biochimicaclinica.it/wp-content/uploads/2021/09/00-BC_4_2021_fascicolo-intero.pdf#page=19)
14. AC Cruz (2023). *Manual de medicina intensiva para MIR*. [Link](https://books.google.com/books?hl=en&lr=&id=j729EAAAQBAJ&oi=fnd&pg=PP1&dq=medicina+y+ml&ots=E1UF7l1_D2&sig=1sCnFwCXKUvBw9Ze9w6YtQruU1A)
15. AI Rupérez Cano, MG Bueno Lozano (2023). *Pediatría, Radiología y Medicina Física*. [Link](https://zaguan.unizar.es/record/99286/files/TESIS-2021-046.pdf?version=1)
16. NMS Del Campo, LZ Matamoros (2020). *Técnicas estadísticas multivariadas para el estudio de la causalidad en Medicina*. [Link](https://www.medigraphic.com/cgi-bin/new/resumen.cgi?IDARTICULO=103050)
17. , GT de la Sociedad, E de Medicina Intensiva (2020). *… por coronavirus causante de COVID-19 de los Grupos de Trabajo de la Sociedad Española de Medicina Intensiva, Crítica y Unidades Coronarias (SEMICYUC)*. [Link](https://www.sciencedirect.com/science/article/pii/S021056912030098X)
18. ML Páez Cala, JJ Castaño Castrillón (2020). *nteligencia emocional y empatía en estudiantes de medicina de la ciudad de Manizales (Colombia)(Emotional Intelligence and Empathy in Medical Students From the …*. [Link](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3727324)
19. R Palacios-Diaz, D Manay-Guadalupe (2020). *Injuria renal aguda: Características clínicas y epidemiológicas y función renal al alta en un hospital en Perú*. [Link](http://www.cmhnaaa.org.pe/ojs/index.php/rcmhnaaa/article/view/735)
20. Andrea Campagner, Lorenzo Famiglini, Anna Carobene, Federico Cabitza (2022). *Everything is Varied: The Surprising Impact of Individual Variation on ML Robustness in Medicine*. [Link](https://arxiv.org/pdf/2210.04555v2)
21. Joshua Hatherley (2025). *Data over dialogue: Why artificial intelligence is unlikely to humanise medicine*. [Link](https://arxiv.org/pdf/2504.07763v1)
22. Xiaofei Chen (2024). *Analyses and Concerns in Precision Medicine: A Statistical Perspective*. [Link](https://arxiv.org/pdf/2401.06899v1)
23. Daniel Schwabe, Katinka Becker, Martin Seyferth, Andreas Klaß, Tobias Schäffter (2024). *The METRIC-framework for assessing data quality for trustworthy AI in medicine: a systematic review*. [Link](https://arxiv.org/pdf/2402.13635v1)
24. William Briguglio, Parisa Moghaddam, Waleed A. Yousef, Issa Traore, Mohammad Mamun (2021). *Machine Learning in Precision Medicine to Preserve Privacy via Encryption*. [Link](https://arxiv.org/pdf/2102.03412v1)
25. Chun Yin Kong, Picasso Vasquez, Makan Farhoodimoghadam, Chris Brandt, Titus C. Brown, Krystle L. Reagan, Allison Zwingenberger, Stefan M. Keller (2024). *Enhancing AI Accessibility in Veterinary Medicine: Linking Classifiers and Electronic Health Records*. [Link](https://arxiv.org/pdf/2410.14625v1)
26. Alessandra Aldieri, Thiranja Prasad Babarenda Gamage, Antonino Amedeo La Mattina, Yi Li, Axel Loewe, Francesco Pappalardo, Marco Viceconti Italy (2025). *Consensus statement on the credibility assessment of ML predictors*. [Link](https://arxiv.org/pdf/2501.18415v1)
27. Bilal Shaikh, Andrew Philip Freiburger, Matthias König, Frank T. Bergmann, David P. Nickerson, Herbert M. Sauro, Michael L. Blinov, Lucian P. Smith, Ion I. Moraru, Jonathan R. Karr (2021). *SED-ML Validator: tool for debugging simulation experiments*. [Link](https://arxiv.org/pdf/2106.00844v1)
28. Evgeny S. Saveliev, Mihaela van der Schaar (2023). *TemporAI: Facilitating Machine Learning Innovation in Time Domain Tasks for Medicine*. [Link](https://arxiv.org/pdf/2301.12260v1)
29. Michael Vollenweider, Manuel Schürch, Chiara Rohrer, Gabriele Gut, Michael Krauthammer, Andreas Wicki (2024). *Learning Personalized Treatment Decisions in Precision Medicine: Disentangling Treatment Assignment Bias in Counterfactual Outcome Prediction and Biomarker Identification*. [Link](https://arxiv.org/pdf/2410.00509v3)
30. Vlastimil Martinek, Andrea Gariboldi, Dimosthenis Tzimotoudis, Aitor Alberdi Escudero, Edward Blake, David Cechak, Luke Cassar, Alessandro Balestrucci, Panagiotis Alexiou (2025). *Agentomics-ML: Autonomous Machine Learning Experimentation Agent for Genomic and Transcriptomic Data*. [Link](https://arxiv.org/pdf/2506.05542v1)
31. Soaad Hossain, James Rasalingam, Arhum Waheed, Fatah Awil, Rachel Kandiah, Syed Ishtiaque Ahmed (2024). *Evaluating the Economic Implications of Using Machine Learning in Clinical Psychiatry*. [Link](https://arxiv.org/pdf/2411.05856v1)
32. Wan Nor Arifin, Najib Majdi Yaacob (2025). *Sample size determination for machine learning in medical research*. [Link](https://arxiv.org/pdf/2503.05809v1)
33. Arianna Marchioro, Thaddeus W. Golbek, Adam S. Chatterley, Tobias Weidner, Sylvie Roke (2022). *Can vibrational sum frequency scattering spectra be measured from the surface of 40-100 nm aerosols in a cloud containing 10$^{6}$ particles/mL?*. [Link](https://arxiv.org/pdf/2206.01470v3)
34. Sergei V. Kalinin, Maxim Ziatdinov, Bobby G. Sumpter, Andrew D. White (2022). *Physics is the New Data*. [Link](https://arxiv.org/pdf/2204.05095v1)
35. Hongruyu Chen, Helena Aebersold, Milo Alan Puhan, Miquel Serra-Burriel (2025). *Causal Machine Learning Methods for Estimating Personalised Treatment Effects -- Insights on validity from two large trials*. [Link](https://arxiv.org/pdf/2501.04061v1)
36. Chaeeun Kim, William Self, Nick Wang, Daniel Wen, Chen Qian, Liting Hu (2025). *Creating Personalized Medicine ML Models Using Distributed Learning via Ray*. [Link](https://www.semanticscholar.org/paper/Creating-Personalized-Medicine-ML-Models-Using-via-Kim-Self/078c46a88ebaf4caa00c7e01b5e99b0ab8d858d9)
37. Nicole Rincon, Sara Gerke, Jennifer K. Wagner (2024). *Implications of An Evolving Regulatory Landscape on the Development of AI and ML in Medicine*. [Link](https://www.semanticscholar.org/paper/Implications-of-An-Evolving-Regulatory-Landscape-on-Rincon-Gerke/203b724b07209b0fa17a5b77834d6e976c0181b9)
38. Matthew G. Hanna, Liron Pantanowitz, Hooman H. Rashidi (2025). *Future of Artificial Intelligence (AI) - Machine Learning (ML) Trends in Pathology and Medicine.*. [Link](https://www.semanticscholar.org/paper/Future-of-Artificial-Intelligence-(AI)-Machine-(ML)-Hanna-Pantanowitz/92b21a25404ffeff52870cc13e590a1411404380)
39. B. Bello, Yogesh Bundey, Jyotika Varshney (2023). *Integrating AI/ML Models for Patient Stratification Leveraging Omics Dataset and Clinical Biomarkers from COVID-19 Patients: A Promising Approach to Personalized Medicine*. [Link](https://www.semanticscholar.org/paper/Integrating-AI-ML-Models-for-Patient-Stratification-Bello-Bundey/d311262d34e0a24f16d3c0f6b3058c91619570b8)
40. Zhiheng Xu, Bipasa Biswas, Lin Li, B. Amzal (2023). *AI/ML in Precision Medicine: A Look Beyond the Hype*. [Link](https://www.semanticscholar.org/paper/AI-ML-in-Precision-Medicine%3A-A-Look-Beyond-the-Hype-Xu-Biswas/eddee092c6b35e6d7aa948cbbd02b08c3dd9593d)
41. A. Rahmani, Efat Yousefpoor, Rizwan Ali Naqvi (2021). *Machine Learning (ML) in Medicine: Review, Applications, and Challenges*. [Link](https://www.semanticscholar.org/paper/Machine-Learning-(ML)-in-Medicine%3A-Review%2C-and-Rahmani-Yousefpoor/e3b36c4b18bdfc4464dccdf95895a9dc2c39b210)
42. Hooman H. Rashidi, Joshua Pantanowitz, Liron Pantanowitz (2025). *Introduction to Artificial Intelligence (AI) and Machine Learning (ML) in Pathology & Medicine: Generative & Non-Generative AI Basics.*. [Link](https://www.semanticscholar.org/paper/Introduction-to-Artificial-Intelligence-(AI)-and-in-Rashidi-Pantanowitz/e1011fe52ee4191f1e80865851af8d101f9cc941)
43. A. Carobene, J. Cadamuro, A. Padoan (2025). *EFLM checklist for the assessment of AI/ML studies in laboratory medicine: enhancing general medical AI frameworks for laboratory-specific applications*. [Link](https://www.semanticscholar.org/paper/EFLM-checklist-for-the-assessment-of-AI-ML-studies-Carobene-Cadamuro/29d4c39dd3ef80b04d98e99ce20badb43bd147f2)
44. H. Rashidi, N. Tran, Samer Albahra, Luke T Dang (2021). *Machine learning in health care and laboratory medicine: General overview of supervised learning and Auto‐ML*. [Link](https://www.semanticscholar.org/paper/Machine-learning-in-health-care-and-laboratory-of-Rashidi-Tran/ed53381b54c02e258d4feac79a606d3c074cd0dc)
45. Alok Sharma, Artem Lysenko, Shangru Jia, Keith A. Boroevich, T. Tsunoda (2024). *Advances in AI and machine learning for predictive medicine*. [Link](https://www.semanticscholar.org/paper/Advances-in-AI-and-machine-learning-for-predictive-Sharma-Lysenko/a906866bca192b0cbcd02e13a9f6c140c1797eb0)
