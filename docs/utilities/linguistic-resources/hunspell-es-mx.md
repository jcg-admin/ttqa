# hunspell-es-mx

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `linguistic-resources/hunspell-es-mx`.
- Versión actual observada: no verificada en esta revisión.
- Estado TTQA: `not_located`. Estado histórico: `new_candidate`.

### Propósito

No se encontró .aff/.dic es_MX en rutas inspeccionadas.

### Ubicación

Ruta actual específica no confirmada; consultar censo y ficha histórica.

### Dependencias

linguistic-resources: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

Contrato Hunspell pendiente

### Integración

No se encontró .aff/.dic es_MX en rutas inspeccionadas. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
No ejecutar sin diccionario validado
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `not_located`. Evidencia: `evidence/hunspell.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: por determinar mediante prueba y requisito concreto. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.

### Evidencia

- `evidence/hunspell.json`
- Nueva ficha TTQA.

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.


## Ampliación 0.2.0

Censo local repetido, sin pareja .aff/.dic es_MX; permanece no localizado. Evidencia: evidence/orthography.json.


## Actualización TTQA 0.3.0

RLA-ES México (OpenOffice 2.6) y dictionary-es-mx identificados; descarga falló por DNS/acceso, sin prueba funcional nueva. Licencias reportadas pendientes de cotejo con archivos.


## Actualización TTQA 0.3.1

- Identificación: es_MX ampliado, 66,663 entradas; ABI Hunspell 1.7. Los originales adjuntos permanecen en `resources/`.
- Propósito: control ortográfico auxiliar, no evaluación semántica.
- Ubicación: `resources/expanded/es_MX.aff` y `es_MX.dic`; variantes comparativas `rla_base` y `npm_2_0_0`.
- Dependencias: Python estándar, ctypes y biblioteca compartida Hunspell 1.7.
- Interfaces e integración: `tools/hunspell_native.py` declara las firmas C y libera manejadores/listas; incluye spell, suggest, analyze, stem y generate.
- Ejemplo: `python tools/qualify_es_mx.py`.
- Contratos: no modificar originales, normalizar consulta a NFC, conservar localizadores, no autocorregir. Una exclusión terminológica no prueba aceptación.
- Pruebas: 28/28 ampliado, 27/28 base y npm; 10 regresiones del adaptador. Evidencia en `evidence/qualification.json` y `evidence/regressions.log`.
- Limitaciones: generación devuelve listas vacías en tres casos por variante; no se acredita precisión general ni detección de spanglish. La segmentación por regex no cubre toda la gramática ni locuciones.
- Licenciamiento: la distribución ampliada declara GPL v3+, LGPL v3+ o MPL 1.1+; conservar archivos originales de licencia dentro de los paquetes; revisión de redistribución pendiente.
- Evidencia: `evidence/resource_inventory.json`, `evidence/orthographic_audit.json`, `workspace/unit_ledger.json`.
- Historial: se supera el impedimento de adquisición de 0.3.0, sin alterar las conclusiones históricas.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `not_determined`.
- Ubicación: `['/mnt/data/ttqa_wp04_checkpoint/resources/expanded/es_MX.aff', '/mnt/data/ttqa_wp04_checkpoint/resources/expanded/es_MX.dic', '/mnt/data/ttqa_wp04_checkpoint/resources/rla_base/es_MX.aff', '/mnt/data/ttqa_wp04_checkpoint/resources/rla_base/es_MX.dic', '/mnt/data/ttqa_wp04_checkpoint/resources/npm_2_0_0/es_MX.aff', '/mnt/data/ttqa_wp04_checkpoint/resources/npm_2_0_0/es_MX.dic']`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `hunspell_controls`: Reconocimiento, sugerencias, análisis y raíces; generación solo observada — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.

## WP05-03 — Integración reutilizable

Reconocimiento, sugerencias, análisis y raíces reproducidos. Generación: 0 de 9 casos con formas. Consultar `docs/engineering/wp05_03_linguistics.md` y `evidence/engineering/wp05_03/`.


## WP06-01 — Recuperación e inventario

Se verificó la procedencia dentro del inventario de WP06-01. Esta revisión no implica una nueva cualificación funcional. Se conservan los estados de las pruebas históricas.

Evidencia: `evidence/engineering/wp06_01/inventory/`. La decisión de reutilización o adaptación se documentará en el hito correspondiente.


## WP06-02 — Caracterización RLA-ES

Consulte `docs/engineering/wp06_02_rla.md` y `evidence/engineering/wp06_02/`. Se preserva la calificación previa; no se promueve un conversor C ni se sustituye el diccionario activo.


## WP06-03 — Cualificación morfológica

Cuatro variantes, 37 consultas por variante y 24 generaciones vacías. Fixture etiquetado positivo. Consulte `docs/engineering/wp06_03_hunspell.md`. No se cambia el diccionario activo.


### WP06-07 — checkpoint-0004

Reproducción histórica íntegra. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.

## WP06-07 — A13

Caracterización auxiliar: 24 pruebas satisfactorias; evidence/engineering/wp06_07/thesaurus/summary.json. No autoriza equivalencia semántica.


## TTQA-EXEC-02 — integración funcional focalizada

Reconocimiento/sugerencias existentes; análisis y raíces por proyecto en evaluación y recuperación; 12 candidatos vs 7 literales; 0/24 generación histórica; no lema ni generación productiva.

Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02`. No constituye cierre de WP06 ni autorización de distribución.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.
