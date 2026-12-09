# jsonschema

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/jsonschema`.
- Versión actual observada: 4.26.0.
- Estado TTQA: `qualified_limited`. Estado histórico: `new_candidate`.

### Propósito

Recepción original y diez pruebas de intercambio.

### Ubicación

Distribución del intérprete actual; consultar importlib.metadata

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

Draft202012Validator.validate

### Integración

Recepción original y diez pruebas de intercambio. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
python recovered/p24_work_intake_and_evidence/tests/check_exchange.py ROOT OUTPUT
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `qualified_limited`. Evidencia: `evidence/exchange_replay/test_results.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: alta o media según actividad; alcance limitado a la prueba. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.


Metadatos locales de licencia disponibles en `evidence/python_license_metadata.json` para esta distribución. No constituyen revisión jurídica ni autorización de redistribución.

### Evidencia

- `evidence/exchange_replay/test_results.json`
- Nueva ficha TTQA.

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.


## Actualización TTQA 0.3.0

Contrato 0.3.0 y receptor; 14/14 pruebas sintéticas de aceptación/rechazo. No acredita fidelidad ni independencia.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `4.26.0`.
- Ubicación: `/opt/pyvenv/lib/python3.13/site-packages/jsonschema/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `jsonschema_negative`: Acepta entrada válida y rechaza incompleta — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP05-06

24 controles históricos reproducidos; no adjudicación semántica.
