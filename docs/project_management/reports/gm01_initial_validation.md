# GM06 — Validación documental inicial

TTQA-GM-01, versión 0.1.0. Control focalizado de los diez registros activos; no equivale a aprobación integral del modelo.

| Control | Resultado | Evidencia |
|---|---|---|
| DOC01 | PASS | 10 IDs únicos en tres registros activos |
| DOC02 | PASS | ID, nombre de archivo y título coinciden |
| DOC03 | PASS | JSON estricto y tres esquemas Draft 2020-12 válidos |
| DOC04 | PASS | Campos obligatorios presentes; rechazo de título ausente |
| DOC05 | PASS | Dimensiones válidas; rechazo de estado técnico como documental |
| DOC06 | PASS | 3 relaciones y revisiones resueltas |
| DOC07 | PASS | Tres índices coinciden exactamente con archivos canónicos |
| DOC08 | PASS | Recuperación exacta de los diez identificadores |
| DOC09 | PASS | LL-0001 recupera LA-0001 y LA-0002 por relación |
| DOC10 | PASS | Seis recomendaciones propuestas; DEC-0001 autorizada; formato no aprobado |
| DOC11 | PASS | Ejecución y efectividad diferenciadas; efectividad limitada a recuperación CP7 |
| DOC12 | PASS | 2639 miembros del padre recuperables |
| DOC13 | PASS | Huellas de índices, evidencia, decisión y revisiones verificadas; manifiesto final se verifica en publicación |
| DOC14 | PASS | 30 referencias de origen estructuradas recuperables, más autorización DEC-0001; no se verifica automáticamente la interpretación narrativa |

## Ejecución y límites

Código de salida 0. Evidencia: `evidence/management/ttqa_gm_01/records/doc_validation.json`, `doc_validation.exit` y `validate_documentation.py`. Se utiliza Python con las comprobaciones `assert` habilitadas y jsonschema instalado; no es un nuevo validador productivo.

- Validación focalizada del conjunto inicial, no validación universal del modelo.
- Fuentes NASA/PMBOK no consultadas directamente; se usan fundamentos de la instrucción.
- Acontecimiento de recuperación GM-01 y recuperación de pytest: reportados, no observados nuevamente.
- Validación de formato no equivale a autorización del usuario.
- Regresión lingüística y cierre WP06-07 pendientes.
- No se evalúa automáticamente la adecuación semántica de los localizadores narrativos.

No se cambian los estados históricos, ni el plan vigente, ni PT05, candidatos, PC03 o memoria aceptada. Los controles de archivo y manifiesto se complementan mediante publicación y extracción independiente, con informe externo separado.
