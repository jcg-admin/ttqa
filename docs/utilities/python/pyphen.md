# pyphen

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 0.17.2  
**Estado:** historical  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Separación ortográfica multilingüe

## Interfaces, configuración y uso

Pyphen(lang="es").inserted(word)

## Restricciones y condiciones de reutilización

No constituye silabificación fonética.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `python_versions.json` (ruta del expediente)

## Ampliación 0.11.5

Se aplicó Pyphen(lang="es") y Pyphen(lang="en_US").inserted a los 352 candidatos prioritarios; control computadora → com-pu-ta-do-ra. Segmentación ortográfica, no fonética.

Evidencia: `iteration-0.11.5/priority_screening.csv`, `iteration-0.11.5/execute.py` y `iteration-0.11.5/pyproject.toml`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/pyphen`.
- Versión actual observada: 0.17.2.
- Estado TTQA: `functional`. Estado histórico: `historical`.

### Propósito

Separación silábica es; no se demostró variante es-MX.

### Ubicación

Distribución del intérprete actual; consultar importlib.metadata

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

Pyphen(lang="es").inserted

### Integración

Separación silábica es; no se demostró variante es-MX. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
pyphen.Pyphen(lang="es").inserted("documentación")
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `functional`. Evidencia: `evidence/composition.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: alta o media según actividad; alcance limitado a la prueba. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.


Metadatos locales de licencia disponibles en `evidence/python_license_metadata.json` para esta distribución. No constituyen revisión jurídica ni autorización de redistribución.

### Evidencia

- `evidence/composition.json`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.


## Ampliación 0.2.0

Prueba con es_MX: fallback es, separación silábica de cuatro palabras; no valida ortografía regional. Evidencia: evidence/orthography.json.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `0.17.2`.
- Ubicación: `/opt/pyvenv/lib/python3.13/site-packages/pyphen/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `pyphen_locale`: Separación silábica genérica es — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


### WP06-07 — A12

Evidencia auxiliar experimental de división tipográfica: 16 pruebas; patrones españoles admiten inglés y no distinguen guion legítimo de salto de línea. No se promueve eliminación automática.


## TTQA-EXEC-02 — integración funcional focalizada

Patrones originales + Pyphen: cortes candidatos y vista derivada con elección explícita, mapa de origen; no composición visual integral.

Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02`. No constituye cierre de WP06 ni autorización de distribución.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.

## TTQA-EXEC-04 — checkpoint-0014

Cortes estructurales no se interpretan como división tipográfica; evidencia RED/GREEN conservada.
