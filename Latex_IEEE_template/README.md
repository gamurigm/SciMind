# IEEE LaTeX Template - READ ONLY

⚠️ **IMPORTANTE: Este directorio es SOLO para almacenar la plantilla base.**

## Archivos Esenciales

- `IEEEtran.cls` - Clase de documento IEEE
- `IEEEtran.bst` - Estilo de bibliografía IEEE
- `IEEEabrv.bib` - Abreviaturas IEEE estándar
- `MTT_IEEE_Final.tex` - Plantilla principal con placeholders

## ⛔ NO Compilar Aquí

**NUNCA** ejecute `pdflatex`, `bibtex` o cualquier herramienta de compilación en este directorio.

Todas las compilaciones ocurren automáticamente en:
```
outputs/session_{session_id}/builds/build_{timestamp}/
```

## Flujo de Trabajo

1. `latex_service.py` **copia** estos archivos al directorio de build temporal
2. Agrega contenido dinámico (`SLR_Content.tex`, `Bibliography.bib`)
3. Compila en el directorio temporal
4. Copia el PDF final a `outputs/session_{id}/final_report.pdf`
5. Limpia archivos temporales

## Mantenimiento

Para actualizar la plantilla IEEE:
1. Reemplazar los archivos `.cls`, `.bst`, o `.bib` con versiones actualizadas
2. Modificar `MTT_IEEE_Final.tex` si es necesario
3. **NO** agregar ningún otro archivo aquí
