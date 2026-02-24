# Sistema de Páginas de Error - SciMind

Este documento describe el sistema de manejo de errores y páginas personalizadas en SciMind.

## Páginas de Error Personalizadas

### 1. **404 Global** (`ui/app/not-found.tsx`)
- **Cuándo se muestra:** Cuando se accede a una ruta que no existe en la aplicación
- **Características:**
  - Diseño con gradiente oscuro (slate-900 → purple-900)
  - Animación de círculos orbitales con efecto ping/pulse
  - Botón de retorno al inicio
  - Partículas animadas con efecto bounce

### 2. **404 de Documento** (`ui/app/document/[id]/not-found.tsx`)
- **Cuándo se muestra:** Cuando se intenta acceder a una sesión de SLR que no existe
- **Características:**
  - Icono de documento roto con marca X animada
  - Partículas orbitales alrededor del icono
  - Lista de posibles razones del error
  - Dos botones de acción: "Ir al Dashboard" y "Explorar Sesiones"

### 3. **Página de "Sistema Ocupado"** (`ui/components/WorkingAnimation.tsx`)
- **Cuándo se muestra:** Cuando SciMind está procesando otra revisión sistemática (lock activo)
- **Características:**
  - Animación de anillos rotatorios con efecto DNA helix
  - Icono de escudo/protección en el centro con efecto pulse
  - Partículas flotantes animadas (8 partículas con delays variables)
  - Barra de progreso infinita con gradiente cyan → blue → indigo
  - Mensaje indicando las tareas en progreso:
    - 🔬 Analizando papers académicos
    - 🤖 Extrayendo información clave
    - 📊 Sintetizando hallazgos
    - 📝 Redactando reporte
  - 5 puntos animados con efecto bounce

## Detección de Estados

### Backend (FastAPI)

#### Estado de Lock (Sistema Ocupado)
```python
# app/api/endpoints/editor.py
from app.api.endpoints.protocol import review_service

if review_service.lock.locked():
    raise HTTPException(status_code=409, detail="Sistema ocupado")
```

- **Status Code:** `409 Conflict`
- **Mensaje:** "SciMind está generando una revisión sistemática. Por favor espera e intenta nuevamente."

#### Estado de Error en Sesión
```python
# app/api/endpoints/editor.py
session = session_repo.get_by_id(session_id)
if session and session.get("step") == "error":
    # Retorna markdown con mensaje de error
    return {"markdown": "# Error en la Generación\n\n..."}
```

#### Sesión No Encontrada
```python
if not draft_path.exists():
    raise HTTPException(status_code=404, detail="Draft not found")
```

### Frontend (Next.js)

#### En `page.tsx`
```typescript
// State para controlar la animación de ocupado
const [systemBusy, setSystemBusy] = useState(false);

// En fetchDraft()
if (resp.status === 404) {
    router.push('/not-found');  // Redirige a 404 específico
    return;
}

// En handleCompile()
if (resp.status === 409 || resp.status === 423) {
    setSystemBusy(true);  // Activa animación de ocupado
    showToast("El sistema está procesando otra revisión...", "info");
    return;
}

// Renderizado condicional
if (systemBusy) {
    return <WorkingAnimation />;
}
```

## Flujo de Usuario

### Escenario 1: Sesión Inexistente
```
Usuario → /document/abc123 
→ Backend: 404 Not Found 
→ Frontend: router.push('/not-found')
→ Muestra: DocumentNotFound component
```

### Escenario 2: Sistema Ocupado
```
Usuario → Click "Compilar PDF"
→ Backend: 409 Conflict (lock.locked())
→ Frontend: setSystemBusy(true)
→ Muestra: WorkingAnimation component
```

### Escenario 3: Error en Generación
```
Usuario → /document/abc123
→ Backend: 200 OK pero session.step === "error"
→ Frontend: Muestra markdown con mensaje de error en el editor
→ Usuario puede ver logs y último error
```

## Animaciones CSS

### Anillos Rotatorios (WorkingAnimation)
```css
@keyframes spin-slow {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}
/* Duración: 3s linear infinite */

@keyframes spin-reverse {
    from { transform: rotate(360deg); }
    to { transform: rotate(0deg); }
}
/* Duración: 4s linear infinite */
```

### Partículas Flotantes
```css
@keyframes float {
    0%, 100% { 
        transform: translateY(0) translateX(0);
        opacity: 0;
    }
    50% { opacity: 0.8; }
    100% {
        transform: translateY(-100px) translateX(20px);
        opacity: 0;
    }
}
/* Duración: 4s ease-in-out infinite */
```

### Barra de Progreso
```css
@keyframes progress {
    0% { width: 0%; }
    50% { width: 70%; }
    100% { width: 100%; }
}
/* Duración: 3s ease-in-out infinite */
```

### Partículas Orbitales (DocumentNotFound)
```css
@keyframes orbit {
    0% {
        transform: translate(-50%, -50%) rotate(0deg) 
                   translateX(80px) rotate(0deg);
        opacity: 0;
    }
    50% { opacity: 1; }
    100% {
        transform: translate(-50%, -50%) rotate(360deg) 
                   translateX(80px) rotate(-360deg);
        opacity: 0;
    }
}
/* Duración: 2s ease-in-out infinite */
```

## Paleta de Colores

### 404 Global
- Background: `from-slate-900 via-purple-900 to-slate-900`
- Primary: `from-purple-600 to-blue-600`
- Accents: `purple-500`, `blue-500`

### 404 Documento
- Background: `from-slate-900 via-purple-900 to-slate-900`
- Icon: `purple-500/50`, `red-400/20`
- Primary Button: `from-purple-600 to-blue-600`
- Secondary Button: `bg-white/10 border-white/20`

### Working Animation
- Background: `from-slate-900 via-indigo-900 to-slate-900`
- Rings: `cyan-500/30`, `blue-500/40`, `indigo-500/50`
- Particles: `from-cyan-400 to-blue-500`
- Progress Bar: `from-cyan-500 via-blue-500 to-indigo-500`
- Text Gradient: `from-cyan-400 via-blue-500 to-indigo-600`

## Mejoras Futuras

1. **Retry Automático:** Agregar un botón "Reintentar" en WorkingAnimation que verifique si el lock se liberó
2. **Estimación de Tiempo:** Mostrar tiempo estimado basado en el número de papers
3. **WebSocket:** Conectar con backend para recibir updates en tiempo real del progreso
4. **Modo Claro:** Crear versiones de las páginas para tema claro
5. **Sonidos:** Agregar feedback auditivo opcional (éxito, error, ocupado)
6. **Analytics:** Trackear cuántas veces los usuarios ven cada tipo de error

## Mantenimiento

### Actualizar Mensajes
- Editar directamente los JSX en los componentes correspondientes
- Los mensajes están en español por default

### Añadir Nuevas Animaciones
1. Definir `@keyframes` en el bloque `<style jsx>` del componente
2. Aplicar con clase `animate-[nombre]`
3. Ajustar `animationDelay` y `animationDuration` según necesidad

### Testing
```bash
# Test 404 global
curl http://localhost:3000/ruta-inexistente

# Test 404 documento
curl http://localhost:3000/document/sesion-falsa

# Test sistema ocupado (simular)
# 1. Iniciar una generación de SLR larga
# 2. Mientras está en progreso, intentar compilar otro documento
```

## Soporte
Para reportar problemas con las páginas de error, incluir:
- URL donde ocurrió el error
- Screenshot de la página
- Console logs del navegador
- Status code del backend (visible en Network tab)
