# wave

**Revisión:** 0.11.6

Biblioteca estándar. wave.open(path) como context manager; getnchannels, getframerate, getnframes, getsampwidth y readframes. Verifica estructura PCM y datos no vacíos; no prueba calidad acústica.

Evidencia: `iteration-0.11.6/analyze.py`, `iteration-0.11.6/controls.json`.

## Ampliación 0.11.7 — Audio nativo

wave.open en modo wb; setparams y writeframes para PCM mono de 16 bits, 22050 Hz; muestra original en array h, plataforma little-endian.

Evidencia: `iteration-0.11.7/native.py`, `iteration-0.11.7/native-espeak.wav`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/wave`.
- Versión actual observada: Python 3.13.5.
- Estado TTQA: `located_not_retested`. Estado histórico: `functional`.

### Propósito

Conservar como recurso de referencia; no hay prueba específica TTQA en esta revisión.

### Ubicación

Biblioteca estándar / intérprete actual

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

Véase ficha histórica; no se verificó interfaz adicional.

### Integración

Conservar como recurso de referencia; no hay prueba específica TTQA en esta revisión. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
No ejecutado en esta revisión.
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `located_not_retested`. Evidencia: `evidence/environment.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: diferida: audio/fonética, fuera del objetivo inmediato de PDF escrito. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.

### Evidencia

- `evidence/environment.json`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `located_not_retested`.
- Versión: `3.13.5`.
- Ubicación: `/usr/lib/python3.13/wave.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- Sin nueva prueba funcional individual en WP04.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.
