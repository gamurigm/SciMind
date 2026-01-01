# Guía de Pruebas para la UI - SciMind

## Pasos para Iniciar el Entorno de Pruebas

### 1. Iniciar el Backend (FastAPI)
```bash
# Desde la raíz del proyecto
python server.py
```
El servidor debería iniciar en `http://localhost:8000`

### 2. Iniciar el Frontend (Next.js)
```bash
# Desde el directorio ui/
cd ui
npm run dev
```
El frontend debería iniciar en `http://localhost:3000`

## Funcionalidades a Probar

### ✅ 1. Títulos Mejorados con IA
**Qué probar:**
- Crear un nuevo protocolo de investigación
- Completar el flujo hasta generar un documento
- Verificar que el título del PDF sea único y descriptivo (no genérico)
- Generar un segundo documento y verificar que tenga un título diferente

**Dónde verificar:**
- En el PDF generado: el título debe ser específico al tema y preguntas de investigación
- En los metadatos del documento en la UI

### ✅ 2. Autosave Mejorado
**Qué probar:**
- Ir a `/document/[session_id]` (editor de documentos)
- Editar un artifact/sección
- Esperar 3 segundos sin guardar manualmente
- Verificar que aparezca el indicador "Guardando..." y luego "Guardado"

**Indicadores visuales:**
- "Cambios sin guardar" (ámbar, pulsante) cuando hay cambios
- "Guardando..." (azul) durante el autosave
- "Guardado" (verde) después del autosave exitoso

### ✅ 3. Diálogos de Confirmación
**Qué probar:**
- Intentar compilar cuando hay cambios sin guardar
- Intentar sincronizar desde síntesis cuando hay cambios sin guardar
- Verificar que aparezca un diálogo modal elegante (no el `confirm()` nativo)

**Características:**
- Diálogo con fondo oscuro y blur
- Botones claros: "Confirmar" y "Cancelar"
- Variantes de color según el tipo (warning, danger, info)

### ✅ 4. Manejo de Conflictos Concurrentes
**Qué probar:**
- Abrir el mismo documento en dos pestañas diferentes
- Editar el mismo artifact en ambas pestañas
- Guardar en una pestaña
- Intentar guardar en la otra pestaña
- Verificar que aparezca el diálogo de conflicto

**Opciones del diálogo:**
- "Sobrescribir": Usa tu versión actual (puede perder cambios del servidor)
- "Cargar Versión del Servidor": Descarta tus cambios y carga la versión más reciente

### ✅ 5. Toast Notifications
**Qué probar:**
- Guardar un artifact exitosamente → Toast verde "Artifact guardado y aprobado exitosamente"
- Compilar exitosamente → Toast verde "¡Compilación exitosa! Abriendo PDF..."
- Errores → Toast rojo con mensaje de error
- Autosave fallido → Toast amarillo de advertencia

**Características:**
- Aparecen en la esquina superior derecha
- Se auto-desvanecen después de 3 segundos
- Se pueden cerrar manualmente con el botón X

## Checklist de Pruebas

- [ ] Backend iniciado en puerto 8000
- [ ] Frontend iniciado en puerto 3000
- [ ] Crear un protocolo nuevo
- [ ] Generar búsquedas y papers
- [ ] Generar documento final
- [ ] Verificar título único en el PDF
- [ ] Abrir editor de documentos
- [ ] Probar autosave (editar y esperar 3 seg)
- [ ] Probar diálogo de confirmación (compilar con cambios)
- [ ] Probar toast notifications (guardar, compilar)
- [ ] Probar manejo de conflictos (dos pestañas)

## Notas de Debugging

Si algo no funciona:
1. Verificar la consola del navegador (F12) para errores JavaScript
2. Verificar la consola del servidor para errores del backend
3. Verificar que las variables de entorno estén configuradas (.env)
4. Verificar que Neo4j esté corriendo (si se usa GraphRAG)

## URLs Importantes

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Editor de Documentos: http://localhost:3000/document/[session_id]


