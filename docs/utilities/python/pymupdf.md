# pymupdf

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/pymupdf`.
- Versión actual observada: 1.26.7.
- Estado TTQA: `qualified_limited`. Estado histórico: `new_candidate`.

### Propósito

Censo 514 páginas; reproducción de tabla e índice.

### Ubicación

Distribución del intérprete actual; consultar importlib.metadata

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

fitz.open, Page.get_text, Page.get_links, get_pixmap

### Integración

Censo 514 páginas; reproducción de tabla e índice. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
fitz.open(path)
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `qualified_limited`. Evidencia: `evidence/destination_replay/pilot_results.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: alta o media según actividad; alcance limitado a la prueba. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.


Metadatos locales de licencia disponibles en `evidence/python_license_metadata.json` para esta distribución. No constituyen revisión jurídica ni autorización de redistribución.

### Evidencia

- `evidence/destination_replay/pilot_results.json`
- Nueva ficha TTQA.

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.


## Actualización TTQA 0.3.0

Censo 514 páginas, 11,340 bloques, 626 marcadores, 2,488 enlaces; cotejo directo de 14 celdas y 104 anclas. Evidencia: inventory/, evidence/structural_source_checks.json. Segmentación semántica y orden lógico no cualificados globalmente.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `1.26.7`.
- Ubicación: `/opt/pyvenv/lib/python3.13/site-packages/pymupdf/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `pdf_counts`: Censo físico, sin inferencia sobre orden o calidad — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP05-04

Contraste completo de 514 páginas; alcance físico. Ver `evidence/engineering/wp05_04/replay_final/`.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.
