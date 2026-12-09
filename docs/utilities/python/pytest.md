# pytest

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/pytest`.
- Versión actual observada: 9.0.2.
- Estado TTQA: `located`. Estado histórico: `new_candidate`.

### Propósito

Framework de pruebas candidato; no se utilizó para estos controles.

### Ubicación

Distribución del intérprete actual; consultar importlib.metadata

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

pytest (no probado)

### Integración

Framework de pruebas candidato; no se utilizó para estos controles. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
python -m pytest --version
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `located`. Evidencia: `evidence/environment.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: por determinar mediante prueba y requisito concreto. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.


Metadatos locales de licencia disponibles en `evidence/python_license_metadata.json` para esta distribución. No constituyen revisión jurídica ni autorización de redistribución.

### Evidencia

- `evidence/environment.json`
- Nueva ficha TTQA.

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `9.0.2`.
- Ubicación: `/opt/pyvenv/lib/python3.13/site-packages/pytest/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `pytest_regression`: Regresiones de inspección y WP04 — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.
