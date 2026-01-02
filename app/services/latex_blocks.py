"""
This module contains functions that generate LaTeX blocks for the report.
"""

def get_quality_methodology_block() -> str:
    """Returns the LaTeX block for the quality appraisal methodology."""
    return r"""
\subsection{Evaluación de calidad (enfoque cualitativo)}\label{sec:quality}
Dado que la evidencia revisada es mayoritariamente cualitativa, se aplicó una evaluación de calidad metodológica ligera (adaptación operacional basada en guías tipo CASP/JBI) utilizando una lista de verificación de cinco criterios aplicada sobre el resumen (abstract):
\begin{itemize}
  \item Q1: Pregunta/objetivo claramente declarado.
  \item Q2: Diseño/metodología cualitativa apropiada y descrita.
  \item Q3: Recolección de datos y muestreo/contexto descritos adecuadamente.
  \item Q4: Procedimiento de análisis descrito y con señales de rigor (p.ej., codificación/triangulación).
  \item Q5: Hallazgos/interpretación respaldados por los datos y consideraciones de credibilidad/validez cualitativa.
\end{itemize}
Cada criterio se puntuó en $\{0,1\}$. La puntuación total es $\sum Q_i$ (0--5) y la puntuación normalizada se calcula como $\text{Score}_n = \frac{\sum Q_i}{5}$ (0--1). Para el reporte se consideró umbral de calidad $\text{Score}_n \ge 0.50$.
"""

def get_quality_table_block(quality_rows: str) -> str:
    """Returns the LaTeX block for the quality summary table."""
    return f"""
\\begin{{table*}}[h]
\\centering
\\caption{{Resumen de relevancia y calidad por estudio (si aplica).}}
\\label{{tab:quality}}
\\small
\\begin{{tabular}}{{|c|c|p{{6.2cm}}|c|c|c|}}
\\hline
\\textbf{{N°}} & \\textbf{{Año}} & \\textbf{{Título}} & \\textbf{{Relevancia}} & \\textbf{{Calidad}} & \\textbf{{Pasa Umbral}} \\\\
\\hline
{quality_rows}
\\end{{tabular}}
\\end{{table*}}
"""
