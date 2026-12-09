# pdftotext

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `commands/pdftotext`.
- Versión actual observada: /usr/bin/pdftotext.
- Estado TTQA: `located`. Estado histórico: `new_candidate`.

### Propósito

Extractor alternativo localizado.

### Ubicación

/usr/bin/pdftotext

### Dependencias

commands: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

pdftotext (no probado)

### Integración

Extractor alternativo localizado. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
pdftotext input.pdf output.txt
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `located`. Evidencia: `evidence/environment.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: por determinar mediante prueba y requisito concreto. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.

### Evidencia

- `evidence/environment.json`
- Nueva ficha TTQA.

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `located_not_retested`.
- Versión: `pdftotext version 25.06.0`.
- Ubicación: `/usr/bin/pdftotext`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- Sin nueva prueba funcional individual en WP04.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP05-04

Contraste completo de 514 páginas; alcance físico. Ver `evidence/engineering/wp05_04/replay_final/`.
