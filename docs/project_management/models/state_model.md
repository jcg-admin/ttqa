# Modelo multidimensional de estados — TTQA

Versión 0.1.0 — GM05. Propuesta documental; no modifica autoridades anteriores.

| Dimensión | Valores admitidos | Evidencia requerida |
|---|---|---|
| Ejecución | pending, in_progress, completed, completed_limited, blocked, deferred, not_applicable, failed | Operación no iniciada, iniciada, criterios cumplidos, alcance limitado explícito, impedimento observado, disposición autorizada, inaplicabilidad justificada, fallo observado, respectivamente. |
| Cualificación | not_evaluated, identified, characterized, qualified_limited, qualified, qualification_failed | Ninguna prueba, identidad, comportamiento observado, contrato limitado demostrado, contrato completo demostrado, fallo de cualificación. |
| Disposición | reuse, adapt, implement, experimental, not_required, deferred | Necesidad, alternativas, consumidor y decisión; experimental no autoriza promoción. |
| Integración | not_integrated, component_integrated, workflow_integrated, project_verified, multi_project_verified | Sin conexión, componente ejecutado, flujo efectivo, proyecto con identidad y criterios, varios proyectos aislados verificados. |
| Registro | draft, proposed, reviewed, approved, superseded, rejected | Borrador, propuesta, revisión registrada, autoridad aprobatoria, sustitución trazable, rechazo motivado. |
| Aplicabilidad | not_assessed, applicable, partially_applicable, not_applicable | Evaluación del alcance y restricciones; no acredita ejecución. |
| Efectividad | not_verified, partially_effective, effective, ineffective, inconclusive | Sin control, cumplimiento parcial, criterio observado satisfecho, criterio incumplido, evidencia insuficiente o ambigua. |

La autorización de alcance, aceptación de ingeniería y aceptación metodológica son independientes. Una decisión aprobada no acredita implementación. Una actividad completada no acredita efectividad general. PC03 y la memoria aceptada no cambian por autorización de gestión.

## Correspondencias propuestas, no migraciones

- `verified_limited` en A13: evidencia de cualificación `qualified_limited`; disposición `experimental`; integración productiva `not_integrated` para el lector de prueba. La ejecución de caracterización puede interpretarse como `completed_limited` si su autoridad lo acepta. Conservar el valor histórico; no inferir cierre A13 ni WP06-07.
- `verified`: interpretar según control y alcance concreto; no convertir automáticamente en `completed`.
- `implemented`: evidencia de comportamiento de componente; no implica integración de flujo, aceptación ni cierre.
- `in_progress`: estado de ejecución; no determina cualificación o efectividad.
- `qualified_limited`: cualificación técnica; puede coexistir con ejecución pendiente y disposición experimental.
- `reuse`, `experimental`, `deferred`: disposición de implementación; `deferred` también puede ser estado de ejecución cuando la autoridad lo establece explícitamente.

Los registros de aplicaciones usan `execution_status` y `effectiveness` por separado. Una aplicación histórica reportada puede ser `completed_limited` e `inconclusive`. Un criterio de recuperación comprobado puede ser `effective` únicamente dentro de ese alcance. Las LL iniciales son propuestas; su documentación no las aprueba.
