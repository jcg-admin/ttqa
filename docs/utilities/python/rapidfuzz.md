# rapidfuzz

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 3.14.3  
**Estado:** functional  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Distancias y recuperación de vecinos

## Interfaces, configuración y uso

rapidfuzz.distance.Levenshtein; verificar distancia exacta de vecinos recuperados por índice de borrados

## Restricciones y condiciones de reutilización

Distancia de cadenas IPA no equivale a distancia articulatoria.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `python_versions.json` (ruta del expediente)
- `run.py` (ruta del expediente)

## Ampliación 0.11.5

Se verificó Levenshtein.distance("sutentar", "sustentar") == 1. No es una medida perceptiva.

Evidencia: `iteration-0.11.5/priority_screening.csv`, `iteration-0.11.5/execute.py` y `iteration-0.11.5/pyproject.toml`.

## Ampliación 0.11.6 — Distancia por teléfono

process.extract(query, choices, scorer=Levenshtein.distance, limit=3) devuelve cadena, distancia e índice. Codificación inyectiva de teléfonos ARPAbet; costo unitario por inserción, supresión o sustitución. 346 consultas. Empates pueden ocultar otros vecinos; alertas no equivalen a exclusiones.

Evidencia: `iteration-0.11.6/analyze.py`, `iteration-0.11.6/priority_phonetics.csv`.

## Ampliación 0.11.7 — Sensibilidad fonética

process.extract con Levenshtein.distance sobre codificación de fonemas: 341 candidatos contra el diccionario; 70 redujeron distancia al colapsar AH/IH y T/D. No supone mayor precisión ni descarte.

Evidencia: `iteration-0.11.7/select.py`, `iteration-0.11.7/priority_screening.csv`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/rapidfuzz`.
- Versión actual observada: 3.14.3.
- Estado TTQA: `qualified_limited`. Estado histórico: `functional`.

### Propósito

Recuperación de candidatos PT05; no aceptación de términos.

### Ubicación

Distribución del intérprete actual; consultar importlib.metadata

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

process.extract, fuzz.WRatio

### Integración

Recuperación de candidatos PT05; no aceptación de términos. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
process.extract(query, choices, scorer=fuzz.WRatio)
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `qualified_limited`. Evidencia: `evidence/terminology_retrieval.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: alta o media según actividad; alcance limitado a la prueba. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.


Metadatos locales de licencia disponibles en `evidence/python_license_metadata.json` para esta distribución. No constituyen revisión jurídica ni autorización de redistribución.

### Evidencia

- `evidence/terminology_retrieval.json`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.


## Ampliación 0.2.0

Recuperación experimental de sugerencias para batch-002 mediante WRatio; las sugerencias no son memoria aceptada. Evidencia: production/batch-002/batch_plan.json.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `3.14.3`.
- Ubicación: `/opt/pyvenv/lib/python3.13/site-packages/rapidfuzz/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `rapidfuzz_rank`: Primer candidato léxico esperado — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP05-05

Paridad léxica histórica; no equivalencia semántica. Consultar `evidence/engineering/wp05_05/replay_final/`.
