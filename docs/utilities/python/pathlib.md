# pathlib

**ID:** `python/pathlib`  
**Revisión TTQA:** 0.3.3-wp02  
**Estado:** `functional_transitive`

## Identificación

Versión observada: 3.13.5. Alcance: WP02, censo del código.

## Propósito y aplicación

Identidad de rutas y localizadores de evidencia.

## Ubicación y procedencia

`Python standard library`. Identidad del entorno en `evidence/engineering/code_inventory/environment.json`.

## Dependencias

Intérprete Python y sistema local; Clang requiere los encabezados de la
plataforma para analizar fuentes que los incluyen.

## Interfaces, configuración y uso

`Path, PurePosixPath, relative_to, is_relative_to, read_bytes`.

## Integración

`tools/inspection/code_inventory.py`, `census_reporting.py`,
`inventory_runner.py` o `publication.py`, según la responsabilidad.

## Ejemplo de reproducción

Desde la raíz, `python -m unittest discover -s tests/inspection -v`.
Para el censo real, `python -m tools.inspection.inventory_runner PARENT.zip OUTPUT`.

## Contratos

Conservar identidad de entrada, resultados localizados y diagnósticos.
La cualificación se limita al comportamiento utilizado en WP02.

## Pruebas funcionales

Consultar `evidence/engineering/code_inventory/original_inventory.json` y `evidence/engineering/tdd/refactor_regression.log`.
`functional_transitive` indica uso integrado, no una batería individual.

## Restricciones y limitaciones

Separar rutas físicas de localizadores de archivo anidado.

## Licenciamiento

Se registra la procedencia de la herramienta local; no se redistribuye su
binario. La revisión legal de futuras distribuciones queda pendiente.

## Evidencia y recuperación

- `evidence/engineering/code_inventory/original_inventory.json`
- `evidence/engineering/code_inventory/environment.json`
- `evidence/engineering/tdd/manifest.json`

## Disposición

Reutilizar únicamente las capacidades verificadas; revisar nuevos requisitos
antes de promoverlas a una implementación general.

## TTQA — 0.3.3-wp04

- Estado observado: `located_not_retested`.
- Versión: `3.13.5`.
- Ubicación: `/usr/lib/python3.13/pathlib/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- Sin nueva prueba funcional individual en WP04.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.
