dede# Implementation Plan - Writing Agent Improvement

The goal is to enhance the `writer_agent.py` to generate a comprehensive, academic-grade Systematic Literature Review (SLR) report that follows the structure often found in high-quality research papers (e.g., SLR-v2.pdf).

## Enhanced Report Structure
1.  **Title Page**: Topic, Title, Session IDs, and Date.
2.  **Abstract**: A concise summary of the entire review.
3.  **1. Introduction**: Topic background, importance, and scope.
4.  **2. Research Methodology**:
    *   2.1 Research Questions (from state.sub_questions or state.protocol).
    *   2.2 Search Strategy (Sources used: Scopus, ArXiv, etc.).
    *   2.3 Selection Criteria (Inclusion/Exclusion criteria from state.protocol).
5.  **3. Results and Synthesized Review**: The main body, integrating findings from approved papers.
6.  **4. Discussion**: Answering the RQs and identifying research gaps.
7.  **5. Conclusion**: Final remarks and future work.
8.  **6. References**: List of all used papers in APA-like format.

## Technical Changes
-   **Context Preparation**: Extract rich data from `state.protocol` (Criteria, Questions, objectives).
-   **Multi-Section Generation**: Update the `write_section` logic to handle the new section list.
-   **Prompt Engineering**: Refine prompts for each section to ensure they use the context correctly (e.g., the methodology section should describe the RQs and criteria).
-   **State Access**: Robustly handle both dict and Pydantic modes of `ResearchState`.
-   **Report Formatting**: Improve the Markdown combination logic for a professional look.
-   **File Naming**: Use the session ID and topic for the output filename.

## Validation
-   Run a test or simulate a state to verify the report generation.
-   Ensure the references are correctly formatted.
