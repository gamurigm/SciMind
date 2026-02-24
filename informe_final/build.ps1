# Script de compilación LaTeX para artículo SciMind
# Ejecutar desde el directorio articulo_scimind

# Compilar el documento principal
pdflatex -interaction=nonstopmode main.tex

# Generar bibliografía
bibtex main

# Recompilar para resolver referencias
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex

Write-Host "Compilación completada. PDF generado: main.pdf" -ForegroundColor Green
