# reportlab

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/reportlab`.
- Versión actual observada: 4.4.9.
- Estado TTQA: `functional`. Estado histórico: `new_candidate`.

### Propósito

Composición sintética con fuente Unicode y enlace.

### Ubicación

Distribución del intérprete actual; consultar importlib.metadata

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

Canvas, TTFont, drawString, linkURL

### Integración

Composición sintética con fuente Unicode y enlace. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
canvas.Canvas(path)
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
- Nueva ficha TTQA.

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.


## Actualización TTQA 0.3.0

Reconstrucción candidata de capítulo 1, 10 páginas; figura 1.1.1 redibujada, figura 1.4.1 recorte rasterizado. Límites y foliación verificados; integración de enlaces externos al capítulo pendiente.

## TTQA — 0.3.3-wp04

- Estado observado: `located_not_retested`.
- Versión: `4.4.9`.
- Ubicación: `/opt/pyvenv/lib/python3.13/site-packages/reportlab/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- Sin nueva prueba funcional individual en WP04.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.
