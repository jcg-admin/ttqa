# numpy

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 2.3.5  
**Estado:** historical  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Matrices y dominancia de Pareto

## Interfaces, configuración y uso

Arreglos numéricos y comparaciones vectorizadas

## Restricciones y condiciones de reutilización

Indicadores heurísticos; no probar calidad de marca.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `python_versions.json` (ruta del expediente)

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/numpy`.
- Versión actual observada: 2.3.5.
- Estado TTQA: `functional_transitive`. Estado histórico: `historical`.

### Propósito

Operaciones numéricas en la recuperación léxica.

### Ubicación

Distribución del intérprete actual; consultar importlib.metadata

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

Integración mediante scikit-learn; sin control aislado

### Integración

Operaciones numéricas en la recuperación léxica. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
python tools/qualify.py
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `functional_transitive`. Evidencia: `evidence/context_retrieval.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: por determinar mediante prueba y requisito concreto. No demuestra equivalencia semántica ni aceptación del documento.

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
- Versión: `2.3.5`.
- Ubicación: `/opt/pyvenv/lib/python3.13/site-packages/numpy/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `tfidf_rank`: Recuperación léxica, no equivalencia semántica — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.
