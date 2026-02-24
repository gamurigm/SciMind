# SciMind Color Palette 🎨

Esta es la paleta de colores oficial utilizada en el proyecto SciMind, sincronizada con los estilos globales actuales (`ui/app/globals.css`).

## Colores Base (Sistema)

| Muestra | Nombre | Hex/Variable | Uso |
| :--- | :--- | :--- | :--- |
| <span style="background-color: #020617; color: #020617; border: 1px solid #444; padding: 2px 10px; border-radius: 4px;">████</span> | **Deep Dark Indigo** | `#020617` | `--background` - Fondo base de la aplicación |
| <span style="background-color: #f8fafc; color: #f8fafc; border: 1px solid #ccc; padding: 2px 10px; border-radius: 4px;">████</span> | **Ghost White** | `#f8fafc` | `--foreground` - Texto principal y elementos claros |

## Paleta de Identidad (Brand)

### Azules y Cianes (Primarios)
| Muestra | Nombre | Tailwind | Hex | Uso |
| :--- | :--- | :--- | :--- | :--- |
| <span style="background-color: #3b82f6; color: #3b82f6; border: 1px solid #222; padding: 2px 10px; border-radius: 4px;">████</span> | **Blue 500** | `blue-500` | `#3b82f6` | Acento principal, bordes de cristal, efectos de pulso |
| <span style="background-color: #06b6d4; color: #06b6d4; border: 1px solid #222; padding: 2px 10px; border-radius: 4px;">████</span> | **Cyan 500** | `cyan-500` | `#06b6d4` | Brillo Neon en focos de input (`rgba(6, 182, 212, 0.8)`) |
| <span style="background-color: #1e40af; color: #1e40af; border: 1px solid #222; padding: 2px 10px; border-radius: 4px;">████</span> | **Blue 800** | `blue-800` | `#1e40af` | Parte del gradiente animado |
| <span style="background-color: #1e3a8a; color: #1e3a8a; border: 1px solid #222; padding: 2px 10px; border-radius: 4px;">████</span> | **Blue 900** | `blue-900` | `#1e3a8a` | Parte del gradiente animado |
| <span style="background-color: #0f172a; color: #0f172a; border: 1px solid #222; padding: 2px 10px; border-radius: 4px;">████</span> | **Slate 900** | `slate-900` | `#0f172a` | Parte del gradiente animado y fondos secundarios |

## Fondo Animado (Signature Background)

El fondo de SciMind es un gradiente lineal a -45 grados que fluye suavemente:

| Paso | Muestra | Color | Hex |
| :--- | :--- | :--- | :--- |
| 1 & 6 | <span style="background-color: #020617; color: #020617; border: 1px solid #444; padding: 2px 10px; border-radius: 4px;">████</span> | Deep Dark Indigo | `#020617` |
| 2 & 5 | <span style="background-color: #0f172a; color: #0f172a; border: 1px solid #444; padding: 2px 10px; border-radius: 4px;">████</span> | Slate 900 | `#0f172a` |
| 3 | <span style="background-color: #1e3a8a; color: #1e3a8a; border: 1px solid #444; padding: 2px 10px; border-radius: 4px;">████</span> | Blue 900 | `#1e3a8a` |
| 4 | <span style="background-color: #1e40af; color: #1e40af; border: 1px solid #444; padding: 2px 10px; border-radius: 4px;">████</span> | Blue 800 | `#1e40af` |

*Animación: `gradient-move` de 60 segundos con `background-size: 400% 400%`.*

## Colores de Estado (Standard)

| Muestra | Estado | Tailwind | Hex |
| :--- | :--- | :--- | :--- |
| <span style="background-color: #10b981; color: #10b981; border: 1px solid #222; padding: 2px 10px; border-radius: 4px;">████</span> | **Success** | `emerald-500` | `#10b981` |
| <span style="background-color: #f43f5e; color: #f43f5e; border: 1px solid #222; padding: 2px 10px; border-radius: 4px;">████</span> | **Error** | `rose-500` | `#f43f5e` |
| <span style="background-color: #eab308; color: #eab308; border: 1px solid #222; padding: 2px 10px; border-radius: 4px;">████</span> | **Warning** | `amber-500` | `#eab308` |

## Efectos Especiales

### Glassmorphism (`.glass`)
| Propiedad | Valor |
| :--- | :--- |
| **Fondo** | `rgba(255, 255, 255, 0.03)` <span style="background-color: rgba(255, 255, 255, 0.03); border: 1px solid #444; padding: 0 5px;">   </span> |
| **Borde** | `1px solid rgba(59, 130, 246, 0.2)` <span style="background-color: rgba(59, 130, 246, 0.2); border: 1px solid #444; padding: 0 5px;">   </span> |
| **Blur** | `12px` (Backdrop filter) |

### Neon Focus (Inputs)
| Propiedad | Valor |
| :--- | :--- |
| **Borde Focus** | `rgba(6, 182, 212, 0.8)` <span style="background-color: rgba(6, 182, 212, 0.8); border: 1px solid #444; padding: 0 5px;">   </span> |
| **Sombra Glow** | `0 0 20px rgba(6, 182, 212, 0.4)` <span style="background-color: rgba(6, 182, 212, 0.4); border: 1px solid #444; padding: 0 5px;">   </span> |
