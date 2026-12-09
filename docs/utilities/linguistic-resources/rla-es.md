# rla-es

**ID:** `linguistic-resources/rla-es`

## Propósito y aplicación

Fuentes y herramientas de diccionario.

## TTQA — 0.3.3-wp04

- Estado observado: `located_not_retested`.
- Versión: `not_determined`.
- Ubicación: `['/mnt/data/ttqa_wp04_checkpoint/resources/rla-es-master.zip']`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- Sin nueva prueba funcional individual en WP04.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP06-01 — Recuperación e inventario

Se verificó la procedencia dentro del inventario de WP06-01. Esta revisión no implica una nueva cualificación funcional. Se conservan los estados de las pruebas históricas.

Evidencia: `evidence/engineering/wp06_01/inventory/`. La decisión de reutilización o adaptación se documentará en el hito correspondiente.


## WP06-02 — Caracterización RLA-ES

Consulte `docs/engineering/wp06_02_rla.md` y `evidence/engineering/wp06_02/`. Se preserva la calificación previa; no se promueve un conversor C ni se sustituye el diccionario activo.


### WP06-07 — checkpoint-0004

Separación silábica y tesauro pendientes. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.


### WP06-07 — A12

Evidencia auxiliar experimental de división tipográfica: 16 pruebas; patrones españoles admiten inglés y no distinguen guion legítimo de salto de línea. No se promueve eliminación automática.

## WP06-07 — A13

Caracterización auxiliar: 24 pruebas satisfactorias; evidence/engineering/wp06_07/thesaurus/summary.json. No autoriza equivalencia semántica.


## TTQA-EXEC-02 — integración funcional focalizada

Patrones originales + Pyphen: cortes candidatos y vista derivada con elección explícita, mapa de origen; no composición visual integral. Consulta exacta con datos/índice por huella y agrupaciones; no expansión semántica automática; sin evidencia de mejora de relevancia.

Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02`. No constituye cierre de WP06 ni autorización de distribución.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.
