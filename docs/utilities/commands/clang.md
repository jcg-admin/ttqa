# clang

**ID:** `commands/clang`  
**Revisión TTQA:** 0.3.3-wp02  
**Estado:** `qualified_limited`

## Identificación

Versión observada: 17.0.0. Alcance: WP02, censo del código.

## Propósito y aplicación

Análisis sintáctico de declaraciones C mediante AST.

## Ubicación y procedencia

`/usr/local/swift/usr/bin/clang`. Identidad del entorno en `evidence/engineering/code_inventory/environment.json`.

## Dependencias

Intérprete Python y sistema local; Clang requiere los encabezados de la
plataforma para analizar fuentes que los incluyen.

## Interfaces, configuración y uso

`-std=c17, -std=gnu89, -fsyntax-only, -Xclang -ast-dump=json`.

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

Consultar `evidence/engineering/code_inventory/native_analysis.json` y `evidence/engineering/tdd/refactor_regression.log`.
`functional_transitive` indica uso integrado, no una batería individual.

## Restricciones y limitaciones

No enlaza ni ejecuta. GNU89 se usó por una incompatibilidad C17.

## Licenciamiento

Se registra la procedencia de la herramienta local; no se redistribuye su
binario. La revisión legal de futuras distribuciones queda pendiente.

## Evidencia y recuperación

- `evidence/engineering/code_inventory/native_analysis.json`
- `evidence/engineering/code_inventory/environment.json`
- `evidence/engineering/tdd/manifest.json`

## Disposición

Reutilizar únicamente las capacidades verificadas; revisar nuevos requisitos
antes de promoverlas a una implementación general.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `clang version 17.0.0 (https://github.com/swiftlang/llvm-project.git 10999b6d034fe318f3d56c83bddb6572593a8bb0)`.
- Ubicación: `/usr/local/swift/usr/bin/clang`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `clang_icu`: Analiza C17 histórico — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP06-02 — Caracterización RLA-ES

Consulte `docs/engineering/wp06_02_rla.md` y `evidence/engineering/wp06_02/`. Se preserva la calificación previa; no se promueve un conversor C ni se sustituye el diccionario activo.
