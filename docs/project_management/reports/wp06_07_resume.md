# Reanudación de WP06-07 y continuidad de 0.3.4

La [línea base 0.3.4](../plans/implementation_0.3.4_baseline.md)
sigue vigente. El [checkpoint](../../../checkpoint.json) registra WP01–WP05
con cualificación limitada y WP06-07 en curso. Se conservan las nueve
unidades PC03 abiertas y la memoria aceptada vacía.
[Verificación CODEX-05](../../../evidence/engineering/ttqa_codex_05/reconstruction-tests.log)

## Decisiones reservadas

| Decisión | Evidencia disponible y alcance de la decisión |
|---|---|
| D01 · Autoridad operativa | La propuesta cruza 26 filas, B01–B07 y CC01–CC23. La lista operativa original carece de recuperación acreditada. El usuario decide si autoriza la sustitución controlada, la ajusta o mantiene abierta la recuperación. CC02 queda abierto y CC03/CC23 requieren reevaluación. [Propuesta y cruce](../plans/wp06_operational_authority_substitute_proposal.md) |
| D02 · Evidencia histórica | El usuario decide si exige recuperar registros originales o autoriza una disposición excepcional delimitada por comportamiento. T01–T05 y T17 conservan seis ciclos completos. T07, T09, T12 y T14 conservan RED/GREEN conductual con metadatos parciales. T06, T08, T10, T11, T15 y T16 documentan ausencia de interfaz. T13 conserva GREEN específico. CLOUD01 aporta RED conductual posterior. CLOUD02 caracteriza precedencia y compatibilidad, CLOUD03 registra ausencia de interfaz y caracterización, y CLOUD04 documenta regresión. [Matriz TDD](../plans/wp06_tdd_behavior_matrix.csv) |
| D03 · Alcance funcional | La vista A12 reconstruye bloques de forma reversible con decisiones explícitas y localizadores. La evaluación de generación registró 0/24 en el conjunto histórico y un positivo sintético. La consulta de tesauro es auxiliar y su contraste dio 3 TP, 6 FP y 5 FN. El aislamiento es focalizado en dos contextos. La ratificación debe preservar los límites de composición visual, utilidad contextual, generación y demostración multiproyecto. [Revisión funcional](../../engineering/wp06_07_functional_review.md) · [Matriz de brechas](../plans/wp06_gap_matrix.csv) |
| D04 · Gestión del cambio | CR-0001, el plan 1.1.0 y la transición requieren decisiones separadas. Cada cambio de alcance necesita aceptación explícita y evidencia para los criterios afectados. [Solicitud de cambio](../registers/changes/CR-0001.md) · [Plan propuesto](../plans/implementation_0.3.4_revision_1.1.0.md) · [Transición](../plans/wp06_transition_proposal.md) |
| D05 · Secuencia de cierre | T01/CC12 dispone del contraste exacto y revalidado de nueve interfaces. T02/CC06 conserva la brecha histórica. T03 depende de la resolución de CC02 y de reevaluar exhaustividad. T04 queda reservado. El usuario puede autorizar la secuencia cuando se resuelvan esas condiciones. La aceptación de WP06-07 y L11 siguen siendo hitos distintos. [ABI CODEX-05](../../../evidence/engineering/ttqa_codex_05/reconstruction-cc12.log) · [Decisiones de cierre](../plans/wp06_closure_decisions.md) |

La validación estructural de los ciclos T01–T05 y T17 ejecutó
`tools.inspection.engineering_policy.validate_cycle` sobre los seis JSON
originales y obtuvo cero errores. Verifica hashes, etapas y códigos de salida.
La [matriz](../plans/wp06_tdd_behavior_matrix.csv) conserva el juicio
conductual separado de ese resultado mecánico.

## Fronteras del plan

| Paquete | Continuidad |
|---|---|
| WP01 · Recuperación | Usar la línea base cualificada y conservar identidades al modificar artefactos. |
| WP02 · Censo | Actualizar consumidores y dependencias de los componentes efectivamente modificados. |
| WP03 · Ingeniería | Aplicar E10 y preservar los artefactos RED/GREEN de cada defecto nuevo. |
| WP04 · Cualificación | Verificar herramientas cuando cambien una dependencia o un contrato pertinente. |
| WP05 · Generalización | Reutilizar el código recuperado y comprobar regresiones pertinentes al corregir consumidores. |
| WP06 · Integración | Corregir defectos demostrados de consumidores, localizadores o contratos. Mantener CC12 satisfecho en su alcance técnico. |
| WP07 · Pruebas | Conservar la regresión por incremento de WP06. La reorganización general sigue pendiente de la secuencia autorizada. |
| WP08 · Proyectos | Reutilizar el inventario para identificar población y preparar el descriptor. La migración de rutas requiere conciliar consumidores, identidades y manifiestos. |
| WP09 · Documentación y recursos | Conciliar procedencia, licencias y separación entre recursos comunes y particulares. Preservar autoridades y distribuciones originales mientras se verifica su disposición. |
| WP10 · Coordinación | Aplicar la autorización vigente de agentes nativos a asignaciones independientes, conservar la frontera recuperable y mantener PC03 separado de la coordinación técnica. |
| WP11 · Reutilización | Preparar la especificación de un caso sintético. La demostración integral combina BABOK y el caso sintético con contratos promovidos e insumos cualificados. |
| WP12 · Auditoría | Ejecutar verificaciones pertinentes por incremento y conservar sus resultados. La auditoría final y la publicación de 0.3.4 dependen de los paquetes anteriores. |

## Caso sintético para WP11 · especificación preliminar

Documento propio de seis páginas con texto determinista. Página 1:
encabezados y enlace interno a la tabla de la página 4. Página 2: término
técnico con ID sintético, dos formas Unicode canónicamente equivalentes y
una errata deliberada. Página 3: página vacía. Página 4: tabla de dos filas
más encabezado y dos columnas con IDs propios. Página 5: figura con texto
alternativo y pie identificable. Página 6: definición a distancia del
término de la página 2 y enlace de regreso. Identificar el PDF por SHA-256
y anclar política, candidatos y checkpoint al ID sintético.

La extracción debe conservar seis páginas, la vacía y el destino del
enlace. La normalización debe reconocer las dos formas equivalentes
manteniendo localizadores de origen. El diagnóstico selecciona únicamente
la errata en el fragmento controlado. El contexto distante y las celdas
deben conservar sus IDs y localizadores. Un intercambio con identidad de
BABOK o revisión obsoleta debe rechazarse. Tras interrupción y recuperación,
el proyecto sintético conserva sus artefactos verificados y los hashes de
fuente, política y memoria de BABOK permanecen iguales. Este diseño es un
insumo para WP11. Su ejecución y evaluación integral quedan pendientes.
