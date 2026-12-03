# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

Versión 1.0.0 integrada en `main` y publicada en https://plataforma-ludica.onrender.com.
El Taller 9 incluye entrada del niño, juego con registros de intentos, mecánica Niveles,
acceso protegido del docente y reporte de progreso. La suite completa pasa y Ruff no reporta errores.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-05 | Desplegar la aplicación con el Blueprint de Render | Usar render.yaml para crear el servicio web gratuito |
| 2026-11-09 | Trabajar GET /api/version en la rama tarea/version | Revisar el cambio mediante un pull request antes de integrarlo |
| 2026-11-25 | Crear `taller-8/actividades` desde `tarea/version` y fusionar `origin/main` | Conservar `/api/version` y los anexos completos del encargo sin regresiones |
| 2026-11-25 | Guardar en `stash@{0}` los cambios previos sin confirmar | Evitar mezclar el trabajo pendiente del Taller 6 con el Taller 8 |
| 2026-11-25 | Copiar solo `respuestas-cliente-niveles.md` como `specs/respuestas-cliente.md` | La guía y LEEME.md indican copiar únicamente la mecánica asignada |
| 2026-11-25 | Autorizar al agente a hacer commit y push en este taller | El desarrollador lo confirmó al resolver el conflicto con AGENTS.md |
| 2026-11-25 | No instalar `gh` ni nuevas dependencias | Las evidencias de GitHub y Render las captura el desarrollador |
| 2026-12-03 | Publicar el MVP como versión 1.0.0 | Completar las seis historias y el recorrido de aceptación del Taller 9 |

## Siguiente paso

Verificar el despliegue de la versión 1.0.0, publicar la etiqueta `v1.0`, capturar las evidencias
de las seis historias y entregar el PDF final del Taller 9.
