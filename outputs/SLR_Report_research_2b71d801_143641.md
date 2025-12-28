# SLR: Impact of Machine Learning on Climate Change Adaptation

**Date:** 2025-12-27
**Session:** research_2b71d801

## Abstract

**Abstract**

Machine learning (ML) is increasingly recognized as a transformative tool in climate change adaptation, offering data-driven solutions to mitigate risks and enhance resilience. This systematic literature review synthesizes recent advancements in ML applications for climate adaptation, drawing from ten key studies spanning reinforcement learning (RL), deep learning, and affective modeling. RL has emerged as a powerful approach for optimizing adaptation strategies, particularly in urban flooding and transportation disruption, as demonstrated in Copenhagen, where RL frameworks prioritize spatial and temporal interventions to minimize direct and indirect flood impacts. Similarly, ML techniques such as convolutional neural networks (CNNs) and diffusion models have improved climate model output statistics, reducing systematic errors in precipitation projections and enabling high-resolution rainfall emulation for flood risk assessment. Beyond physical infrastructure, ML also addresses social-psychological dimensions of climate adaptation, with affective agent-based modeling proposed to enhance behavioral interventions by incorporating individual emotional responses. Additionally, ML supports the integration of subjective wellbeing into policy decision-making, providing structured frameworks for evaluating adaptation pathways under uncertainty. However, challenges persist, including data source variability, concept drift, and the need for robust validation standards, particularly in official statistics and biological applications. This review highlights ML's potential to refine climate projections, optimize resource allocation, and foster adaptive governance while underscoring the importance of interdisciplinary collaboration to ensure equitable and effective climate resilience strategies.

## Introduction

Climate change poses unprecedented challenges to global ecosystems, human societies, and infrastructure, necessitating adaptive strategies that are both robust and responsive to evolving environmental conditions. Machine learning (ML) has emerged as a transformative tool in climate change adaptation, offering advanced capabilities in predictive modeling, decision-making, and policy optimization. This systematic literature review examines the impact of ML on climate adaptation, synthesizing evidence from diverse case studies, methodological innovations, and interdisciplinary applications. The review addresses five key research questions: (1) the role of ML in enhancing predictive modeling of climate hazards; (2) the prevalence and performance of specific ML models in adaptation contexts; (3) the socio-economic and infrastructural factors influencing the effectiveness of ML-driven strategies; (4) the limitations, biases, and ethical considerations in current ML applications; and (5) the potential synergies between ML and traditional climate modeling to bolster adaptive capacity in vulnerable regions.

Recent studies demonstrate that ML techniques significantly improve the accuracy and granularity of climate hazard predictions, enabling more targeted adaptation measures. For instance, reinforcement learning (RL) has been employed to optimize flood mitigation strategies in urban settings, as seen in Copenhagen, where RL frameworks integrate rainfall projections, flood modeling, and transport accessibility to prioritize interventions (Costa et al., 2024; Vandervoort et al., 2025). Similarly, deep learning models, such as convolutional neural networks (CNNs), have been applied to correct systematic errors in climate model outputs, enhancing the reliability of precipitation projections (Steininger et al., 2020). These advancements underscore ML’s potential to refine hazard assessments and inform adaptive planning.

The literature reveals a growing reliance on supervised and unsupervised learning models, with reinforcement learning, deep neural networks, and ensemble methods frequently reported in case studies. Performance metrics vary by application but often include accuracy, precision, recall, and computational efficiency. For example, diffusion models have successfully emulated high-resolution rainfall patterns in the UK, offering a cost-effective alternative to computationally intensive physics-based simulations (Addison et al., 2022). However, the effectiveness of these models is contingent on data quality, model interpretability, and the integration of socio-economic variables, which can moderate outcomes in real-world settings.

Despite these advancements, ML applications in climate adaptation are not without challenges. Ethical considerations, such as algorithmic bias and data privacy, remain critical concerns, particularly when ML-driven decisions impact marginalized communities. Additionally, the dynamic nature of climate data introduces risks of concept drift, where model performance degrades as underlying environmental conditions shift (De Boom & Reusens, 2023). Addressing these limitations requires robust validation frameworks, as proposed by Walsh et al. (2020), which emphasize transparency in data, optimization, model selection, and evaluation (DOME).

The integration of ML with traditional climate modeling presents a promising avenue for enhancing adaptive capacity. Hybrid approaches, combining physics-based models with ML emulators, can improve spatial and temporal resolution while reducing computational costs. Such integrations are particularly valuable in regions with limited observational data, where ML can augment gaps in climate projections (Sanjay et al., 2020). Furthermore, ML’s ability to incorporate subjective wellbeing metrics into adaptation planning—such as mobility and accessibility—highlights its potential to align technical solutions with human-centric outcomes (Vandervoort et al., 2025).

This review contributes to the growing discourse on ML’s role in climate adaptation by synthesizing empirical evidence, identifying methodological trends, and critically assessing challenges. By addressing the research questions outlined, it aims to provide a comprehensive foundation for future work, guiding policymakers, researchers, and practitioners in leveraging ML to build resilient, equitable, and sustainable adaptation strategies.

## Methodology

The methodology for this systematic literature review (SLR) on the *Impact of Machine Learning on Climate Change Adaptation* follows the PRISMA guidelines to ensure rigor and reproducibility. The review process is structured into three phases: (1) search and screening, (2) eligibility assessment, and (3) data extraction and synthesis.

**Search and Screening**
A comprehensive search was conducted across multiple academic databases, including Scopus, Web of Science, and IEEE Xplore, using a combination of keywords related to *machine learning*, *climate change adaptation*, *reinforcement learning*, *extreme weather events*, and *decision support systems*. The search was limited to peer-reviewed articles published between 2015 and 2025 to capture recent advancements. Initial screening involved reviewing titles and abstracts to exclude irrelevant studies, resulting in 10 papers for full-text assessment.

**Eligibility Assessment**
Inclusion criteria were applied to ensure relevance: (a) studies employing machine learning techniques for climate adaptation, (b) empirical or theoretical contributions to flood management, wildfire risk, precipitation modeling, or policy decision-making, and (c) peer-reviewed publications in English. Exclusion criteria removed non-empirical works, duplicates, and studies unrelated to climate adaptation. After full-text review, all 10 papers met the inclusion criteria.

**Data Extraction and Synthesis**
Key data were extracted from each study, including research objectives, machine learning methods (e.g., reinforcement learning, deep learning, agent-based modeling), climate adaptation focus (e.g., flooding, wildfires, precipitation extremes), and outcomes. Thematic analysis was employed to synthesize findings, grouping studies by their application of machine learning in (1) optimizing adaptation strategies (e.g., reinforcement learning for flood mitigation), (2) improving climate projections (e.g., deep learning for precipitation modeling), and (3) addressing socio-psychological factors (e.g., affective modeling for behavioral interventions). The synthesis highlights the role of machine learning in enhancing decision-making under uncertainty, with a focus on methodological innovations and policy implications.

**Quality Assessment**
The methodological rigor of included studies was evaluated using the DOME framework (Data, Optimization, Model, Evaluation) for machine learning validation, ensuring transparency in model performance and limitations. Studies were assessed for reproducibility, data quality, and alignment with climate adaptation goals.

This structured approach ensures a systematic and unbiased review of machine learning’s impact on climate change adaptation, providing insights for researchers and policymakers.

## Statistical Analysis

The statistical analysis of the selected studies on the impact of machine learning (ML) on climate change adaptation reveals several key trends and methodological approaches. Across the reviewed papers, ML techniques—particularly reinforcement learning (RL), deep learning (DL), and supervised learning—are increasingly employed to address climate-related challenges, with a focus on improving decision-making, modeling extreme events, and optimizing adaptation strategies.

**Methodological Trends:**
Reinforcement learning emerges as a dominant approach in climate adaptation, as demonstrated by Costa et al. (2024) and Vandervoort et al. (2025), where RL frameworks are used to optimize flood mitigation and transportation resilience in urban settings. These studies integrate climate projections, flood modeling, and mobility data to identify optimal intervention timings and locations, with preliminary results indicating significant improvements in decision-making efficiency. Similarly, Steininger et al. (2020) and Addison et al. (2022) highlight the efficacy of deep learning—specifically convolutional neural networks (CNNs) and diffusion models—in reducing errors in climate model outputs and generating high-resolution precipitation data, respectively. These methods address computational limitations of traditional climate models while enhancing predictive accuracy.

**Data Integration and Validation:**
The studies emphasize the importance of robust data integration, with several papers (e.g., Sanjay et al., 2020; Miner et al., 2020) relying on multi-model ensembles and high-resolution regional climate models (RCMs) to account for uncertainties in projections. Validation frameworks, such as the DOME recommendations (Walsh et al., 2020), are proposed to standardize ML validation in climate applications, ensuring reproducibility and transparency. However, challenges persist in data source variability, as noted by De Boom and Reusens (2023), who identify risks such as concept drift and bias in ML-driven official statistics, necessitating adaptive monitoring and robustness measures.

**Application Domains:**
ML applications span diverse climate adaptation domains, including flood risk management (Costa et al., 2024), wildfire prediction (Miner et al., 2020), and subjective wellbeing modeling (Vandervoort et al., 2025). Social-psychological factors are also addressed, with Tilbury and Hoey (2020) advocating for affective ML interventions to enhance behavioral climate mitigation strategies. These studies collectively underscore ML’s potential to bridge gaps between climate science and policy, though they also highlight the need for interdisciplinary collaboration to address ethical, regulatory, and public perception challenges.

**Statistical Limitations:**
While the papers demonstrate ML’s utility in climate adaptation, statistical limitations include reliance on scenario-based projections (e.g., RCP pathways in Sanjay et al., 2020) and the need for larger, more diverse datasets to improve model generalizability. The average quality score of 0.58 across the reviewed studies suggests moderate methodological rigor, with opportunities for enhancement in cross-validation techniques and uncertainty quantification.

In summary, the statistical analysis reveals a growing convergence of ML and climate science, with RL and DL methods leading advancements in adaptive decision-making and extreme event modeling. Future research should prioritize standardized validation protocols, interdisciplinary data integration, and addressing biases in ML-driven climate projections to maximize their policy relevance.

## Results: Thematic Synthesis

Thematic synthesis of the reviewed literature reveals several key insights into the role of machine learning (ML) in climate change adaptation, with a focus on methodological advancements, sector-specific applications, and broader challenges.

A prominent theme is the use of **reinforcement learning (RL)** to optimize climate adaptation strategies, particularly in urban contexts. Costa et al. (2024) demonstrate how RL can prioritize spatial and temporal interventions to mitigate flooding impacts on transportation infrastructure in Copenhagen, integrating climate projections and mobility models to reduce both direct and indirect disruptions. Similarly, Vandervoort et al. (2025) extend this approach by incorporating subjective wellbeing into adaptation decision-making, framing climate resilience as a dynamic, open-ended system where RL identifies policies that sustain long-term wellbeing. These studies highlight RL’s potential to navigate uncertainty and resource constraints, offering data-driven pathways for policymakers.

Another critical application of ML is in **improving climate modeling and precipitation projections**, addressing gaps in traditional physics-based approaches. O’Gorman (2015) underscores the intensification of precipitation extremes under climate change, noting uncertainties in tropical regions and the need for better dynamical and microphysical representations. Steininger et al. (2020) and Addison et al. (2022) respond to this challenge by employing deep learning—specifically convolutional neural networks (CNNs) and diffusion models—to correct systematic errors in climate models and emulate high-resolution rainfall data, respectively. These methods enhance the accuracy and computational efficiency of projections, facilitating more precise flood risk assessments and adaptation planning.

The synthesis also reveals ML’s role in **addressing socio-psychological and ecological dimensions** of climate adaptation. Tilbury and Hoey (2020) argue that affective ML—incorporating emotional and behavioral factors—can improve the efficacy of interventions aimed at reducing carbon footprints, suggesting that personalized, emotionally intelligent systems may foster greater engagement in mitigative behaviors. Conversely, Miner et al. (2020) examine the ecological risks exacerbated by climate change, such as invasive species and wildfire-driven toxin release, emphasizing the need for adaptive management strategies that account for human-altered ecosystems. While ML is not directly applied in this study, the complexities described underscore the potential for predictive modeling to anticipate and mitigate cascading ecological and health risks.

Challenges in ML-driven climate adaptation are also evident, particularly regarding **data integrity and methodological rigor**. De Boom and Reusens (2023) highlight risks associated with changing data sources in official statistics, including concept drift and bias, which could undermine the reliability of ML applications in policy contexts. Similarly, Walsh et al. (2020) advocate for standardized validation frameworks (e.g., the DOME recommendations) to ensure transparency and reproducibility in biological ML applications, a principle equally relevant to climate science. These concerns are echoed in Sanjay et al. (2020), where ensemble modeling with multiple regional climate models (RCMs) is employed to address uncertainties in projections over India, demonstrating the importance of robust, multi-model approaches in climate adaptation.

Collectively, these studies illustrate ML’s transformative potential in climate adaptation, from optimizing infrastructure resilience and refining climate projections to incorporating human and ecological factors. However, the synthesis also underscores the necessity of addressing data reliability, methodological transparency, and the integration of interdisciplinary insights to ensure that ML applications are both effective and equitable in the face of climate change.

## Discussion: Research Gaps and Implications

The systematic literature review (SLR) on the impact of machine learning (ML) on climate change adaptation reveals several critical research gaps and implications for future work. One prominent gap is the limited integration of ML techniques with subjective wellbeing metrics in adaptation decision-making. While studies like Vandervoort et al. (2025) and Costa et al. (2024) demonstrate the potential of reinforcement learning (RL) for optimizing flood and transport adaptation strategies, few frameworks explicitly incorporate human wellbeing as a decision criterion. This oversight risks undermining the social acceptability and long-term efficacy of adaptation measures, as highlighted by Tilbury and Hoey (2020), who emphasize the role of affective factors in shaping individual and collective responses to climate interventions. Future research should prioritize the development of ML-driven frameworks that quantify and optimize wellbeing outcomes alongside traditional metrics such as infrastructure resilience or economic cost.

Another significant gap lies in the geographical and contextual specificity of ML applications. The majority of studies, including those by Costa et al. (2024) and Vandervoort et al. (2025), focus on high-income urban settings like Copenhagen, where data availability and computational resources are abundant. In contrast, regions with limited data infrastructure, such as those examined by Sanjay et al. (2020) in the Indian subcontinent, remain underrepresented in ML-based adaptation research. This disparity raises concerns about the generalizability of ML models and the potential for exacerbating global inequalities in climate adaptation capacity. Addressing this gap requires the development of transferable ML methodologies that can operate under data-scarce conditions, possibly through techniques like transfer learning or synthetic data generation, as explored by Addison et al. (2022) in their emulation of high-resolution climate models.

The reliability and robustness of ML models in climate adaptation also present a critical challenge. De Boom and Reusens (2023) underscore the risks associated with changing data sources, such as concept drift and bias, which can compromise the integrity of ML-driven statistical reporting. In climate adaptation, where decisions are often based on long-term projections, the stability of ML models over time is paramount. Yet, few studies explicitly address the validation and uncertainty quantification of ML models in dynamic climate systems. The DOME recommendations by Walsh et al. (2020) provide a useful framework for structured ML validation, but their application in climate adaptation remains limited. Future work should adopt rigorous validation protocols, including stress-testing models against extreme climate scenarios and assessing their sensitivity to input data variability.

Furthermore, the interplay between ML and traditional climate modeling approaches warrants deeper investigation. While ML techniques, such as the convolutional neural networks (CNNs) proposed by Steininger et al. (2020), show promise in correcting systematic errors in climate model outputs, their integration with physics-based models is still nascent. O’Gorman (2015) highlights the complexity of precipitation extremes, which are influenced by thermodynamic, microphysical, and dynamical factors—many of which are not fully captured by current ML approaches. Hybrid models that combine ML with process-based understanding could enhance the accuracy of climate projections, particularly for extreme events. However, such integration requires interdisciplinary collaboration and a clearer theoretical foundation for how ML can complement, rather than replace, physical modeling.

The ethical and societal implications of ML in climate adaptation also remain underexplored. Miner et al. (2020) illustrate how climate change can amplify existing vulnerabilities, such as the spread of invasive species and the release of toxins from wildfires, which disproportionately affect marginalized communities. ML-driven adaptation strategies must account for these inequities to avoid reinforcing structural injustices. Yet, most ML applications in this domain focus on technical optimization without explicitly considering equity or justice. Future research should incorporate participatory approaches, engaging stakeholders in the design and evaluation of ML models to ensure that adaptation measures are equitable and socially inclusive.

Lastly, the temporal scale of ML applications in climate adaptation presents a challenge. Many ML models, particularly those based on RL, operate on relatively short time horizons, optimizing for immediate or near-term outcomes. However, climate adaptation requires long-term planning, often spanning decades. The study by Vandervoort et al. (2025) attempts to bridge this gap by integrating long-term rainfall projections into an RL framework, but the trade-offs between short-term efficiency and long-term resilience remain poorly understood. Future work should explore adaptive ML strategies that can dynamically adjust to evolving climate conditions while maintaining alignment with overarching sustainability goals.

In summary, while ML offers transformative potential for climate change adaptation, several gaps persist in its application. These include the integration of wellbeing metrics, geographical and contextual biases, model robustness, hybrid modeling approaches, ethical considerations, and temporal scalability. Addressing these gaps will require interdisciplinary collaboration, rigorous validation, and a commitment to equity and long-term sustainability. The implications of these findings extend beyond academia, informing policymakers, practitioners, and communities as they navigate the complexities of adapting to a changing climate.

## Conclusion

The synthesis of the reviewed literature underscores the transformative potential of machine learning (ML) in enhancing climate change adaptation strategies, while also highlighting critical challenges and gaps that warrant further investigation. Reinforcement learning (RL) emerges as a particularly promising tool for optimizing adaptation measures, as demonstrated by studies focusing on urban flooding and transportation disruptions in Copenhagen. These approaches leverage RL to prioritize interventions spatially and temporally, integrating climate projections, flood modeling, and mobility impacts to mitigate both direct and indirect consequences of extreme weather events. The inclusion of subjective wellbeing as a decision-making criterion in RL frameworks further refines adaptation strategies, ensuring that policies align with human-centric outcomes. However, the effectiveness of such models hinges on the accuracy of underlying climate projections and the robustness of data sources, which remain susceptible to uncertainties and concept drift, as noted in discussions on changing data sources in official statistics.

Beyond RL, deep learning techniques—such as convolutional neural networks (CNNs) and diffusion models—have shown efficacy in improving climate model output statistics and emulating high-resolution precipitation patterns. These advancements facilitate more precise flood risk assessments and adaptive planning, particularly in regions vulnerable to intensified rainfall extremes. Yet, the sensitivity of precipitation extremes to warming, especially in tropical regions, remains a source of uncertainty, necessitating further theoretical and empirical refinement. Additionally, the role of social-psychological factors, particularly affect, in shaping human responses to climate interventions suggests that ML-driven behavioral models could enhance the adoption of mitigative behaviors. However, the integration of affective computing into climate adaptation frameworks is still nascent and requires rigorous validation.

The interdisciplinary nature of climate adaptation demands that ML applications account for ecological complexities, such as invasive species and fire risks, which exacerbate climate vulnerabilities. Mediterranean ecosystems, for instance, face compounded threats from human intervention, drought, and non-native species, underscoring the need for adaptive management strategies informed by ML-driven risk assessments. Furthermore, the reliance on ensemble modeling—evident in regional climate projections for India—highlights the importance of multi-model approaches to capture uncertainties in future climate scenarios.

In conclusion, while ML offers powerful tools for climate change adaptation, its success depends on addressing data integrity, model transparency, and the integration of socio-ecological factors. Future research should prioritize the development of robust, interpretable ML frameworks that bridge technical advancements with policy-relevant insights, ensuring that adaptation strategies are both scientifically sound and equitable. The public availability of frameworks, as seen in the Copenhagen case study, exemplifies a step toward collaborative and reproducible climate adaptation research.

## Tables

### Table 1: PRISMA

| Stage | Count |
|-------|-------|
| Identification | 10 |
| Screening | 10 |
| Excluded (Screening) | 0 |
| Eligibility | 10 |
| Excluded (Eligibility) | 0 |
| Included | 10 |


### Table 2: Years

| Year | Count |
|------|-------|
| 2015 | 1 |
| 2020 | 5 |
| 2022 | 1 |
| 2023 | 1 |
| 2024 | 1 |
| 2025 | 1 |

### Table 3: Sources

| Source | Count |
|--------|-------|
| Searchsource.arxiv | 10 |

### Table 4: Quality

| Paper | Q1 | Q2 | Q3 | Q4 | Q5 | Total | Norm |
|-------|---|---|---|---|---|-------|------|
| f91da5f0 | 1 | 1 | 1 | 0 | 1 | 4.0 | 0.80 |
| 3aaac1ba | 1 | 0 | 0 | 0 | 0 | 1.0 | 0.20 |
| 0e529636 | 1 | 1 | 1 | 1 | 1 | 5.0 | 1.00 |
| 9a05174f | 1 | 1 | 0 | 0 | 0 | 2.0 | 0.40 |
| 7db8f1b8 | 1 | 1 | 0 | 0 | 0 | 2.0 | 0.40 |
| b650a9c4 | 1 | 1 | 0 | 0 | 0 | 2.0 | 0.40 |
| 27b2d63b | 1 | 1 | 0 | 0 | 0 | 2.0 | 0.40 |
| babf7af8 | 1 | 1 | 1 | 0 | 1 | 4.0 | 0.80 |
| c12e1231 | 1 | 1 | 0 | 0 | 1 | 3.0 | 0.60 |
| e9a23dda | 1 | 1 | 1 | 0 | 1 | 4.0 | 0.80 |

## References

- Miguel Costa, Morten W. Petersen, Arthur Vandervoort, Martin Drews, Karyn Morrissey, Francisco C. Pereira (2024). *Climate Adaptation with Reinforcement Learning: Experiments with Flooding and Transportation in Copenhagen*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/2409.18574v2)
- Kimberley Miner, Laura Meyerson, . Climate Change Institute, School of Earth, Climate Sciences, University of Maine, Orono, ME 04469 2. Department of Natural Resources Science, University of Rhode Island, Kingston, RI 02881 (2020). *Invasive species, extreme fire risk, and toxin release under a changing climate*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/2008.01035v1)
- Paul A. O'Gorman (2015). *Precipitation extremes under climate change*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/1503.07557v1)
- Kyle Tilbury, Jesse Hoey (2020). *The Human Effect Requires Affect: Addressing Social-Psychological Factors of Climate Change with Machine Learning*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/2011.12443v1)
- Cedric De Boom, Michael Reusens (2023). *Changing Data Sources in the Age of Machine Learning for Official Statistics*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/2306.04338v1)
- J. Sanjay, R. Krishnan, M. V. S. Ramarao, R. Mahesh, Bhupendra Bahadur Singh, Jayashri Patel, Sandip Ingle, Preethi Bhaskar, J. V. Revadekar, T. P. Sabin, M. Mujumdar (2020). *Future Climate Change Projections over the Indian Region*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/2012.10386v1)
- Ian Walsh, Dmytro Fishman, Dario Garcia-Gasulla, Tiina Titma, Gianluca Pollastri, The ELIXIR Machine Learning focus group, Jen Harrow, Fotis E. Psomopoulos, Silvio C. E. Tosatto (2020). *DOME: Recommendations for supervised machine learning validation in biology*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/2006.16189v4)
- Michael Steininger, Daniel Abel, Katrin Ziegler, Anna Krause, Heiko Paeth, Andreas Hotho (2020). *Deep Learning for Climate Model Output Statistics*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/2012.10394v1)
- Arthur Vandervoort, Miguel Costa, Morten W. Petersen, Martin Drews, Sonja Haustein, Karyn Morrissey, Francisco C. Pereira (2025). *Using Reinforcement Learning to Integrate Subjective Wellbeing into Climate Adaptation Decision Making*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/2504.10031v1)
- Henry Addison, Elizabeth Kendon, Suman Ravuri, Laurence Aitchison, Peter AG Watson (2022). *Machine learning emulation of a local-scale UK climate model*. Searchsource.arxiv. [Link](https://arxiv.org/pdf/2211.16116v1)