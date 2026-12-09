# GM-01 — Revisión de suficiencia documental

Versión 0.1.0. Se revisaron GM01–GM07 y los contratos de 1.0.5. Se conservaron modelos y verificador histórico; no se afirma que la población histórica siga siendo la actual.

| Responsabilidad | Evaluación | Evidencia o límite |
|---|---|---|
| GM01 | Modelo útil para alcance inicial | ID estable, índice derivado, ruta canónica, recuperación selectiva; no valida semántica automáticamente |
| GM02 | Modelo de ciclo cerrado y aplicación por revisión | LL y LA distintos, efectividad limitada; referencias NASA específicas y PMBOK no verificadas íntegramente en esta sesión |
| GM03/GM04 | Registros y relaciones estructurales verificados | Corrección de DEC-0002, LL-0007 y LA-0004; ampliación en GM-03 |
| GM05 | Modelo multidimensional suficiente como propuesta | No migra estados históricos ni aprueba criterios nuevos |
| GM06 | Verificación inicial histórica preservada; validación evolutiva añadida | `tools/inspection/management_records.py` y pruebas específicas; controles de interpretación, autoridad y efectividad requieren evidencia narrativa |
| GM07 | Recuperación CP9+diferencial verificada | Manifiesto raíz recibido estaba desactualizado; preservar antes de regenerar |

Formato: recomendar JSON estricto en Front Matter delimitado por líneas `---`, UTF-8, validación Draft 2020-12 con comprobación de formatos y rechazo de claves duplicadas. Funciona con las dependencias ya declaradas; no se aprueba en nombre del usuario. El contrato no admite YAML arbitrario, ni depende de PyYAML. El verificador detecta tipos por esquemas activos, rechaza inconsistencias de índices y referencias; no evalúa verdad de las narraciones. Una revisión histórica con la misma versión y bytes distintos queda ambigua y no debe usarse para resolver una referencia histórica sin identidad adicional.

DOC01–09 y DOC13–14: controles estructurales de la población vigente, con cobertura y límites registrados en informes de ejecución. DOC10–11: revisión documental de distinción propuesta/autorización y ejecución/efectividad; no automatizar aprobación por palabras. DOC12: preservación exacta de revisiones en historial y verificación de recuperación; no afirmar historial completo de archivos externos no disponibles. El resultado histórico 14/14 no se reutiliza como resultado de la población ampliada. No se incorpora código a `src/` ni una plataforma de gestión. La decisión final sobre formato y modelo queda abierta; la corrección de metadatos e índices sí está implementada.
