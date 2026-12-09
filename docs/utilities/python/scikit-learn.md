# scikit-learn

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 1.8.0  
**Estado:** historical  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Normalización, PCA y agrupación

## Interfaces, configuración y uso

StandardScaler, PCA, MiniBatchKMeans

## Restricciones y condiciones de reutilización

Varianza y clústeres no equivalen a calidad perceptiva.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `python_versions.json` (ruta del expediente)

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/scikit-learn`.
- Versión actual observada: 1.8.0.
- Estado TTQA: `qualified_limited`. Estado histórico: `historical`.

### Propósito

TF-IDF de nueve unidades; A19 explícito prevalece sobre ranking.

### Ubicación

Distribución del intérprete actual; consultar importlib.metadata

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

TfidfVectorizer, cosine_similarity

### Integración

TF-IDF de nueve unidades; A19 explícito prevalece sobre ranking. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
TfidfVectorizer(ngram_range=(1, 2)).fit_transform(corpus)
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `qualified_limited`. Evidencia: `evidence/context_retrieval.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: alta o media según actividad; alcance limitado a la prueba. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.


Metadatos locales de licencia disponibles en `evidence/python_license_metadata.json` para esta distribución. No constituyen revisión jurídica ni autorización de redistribución.

### Evidencia

- `evidence/context_retrieval.json`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `1.8.0`.
- Ubicación: `/opt/pyvenv/lib/python3.13/site-packages/sklearn/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `tfidf_rank`: Recuperación léxica, no equivalencia semántica — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP05-05

Paridad léxica histórica; no equivalencia semántica. Consultar `evidence/engineering/wp05_05/replay_final/`.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.
