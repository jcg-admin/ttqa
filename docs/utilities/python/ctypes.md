# ctypes

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** biblioteca estándar  
**Estado:** functional  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Acceso a ABI C

## Interfaces, configuración y uso

CDLL, argtypes, restype, punteros y búferes; native_probe.py

## Restricciones y condiciones de reutilización

Gestionar propiedad y duración de memoria, firmas, códigos de error y estado global.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `python_versions.json` (ruta del expediente)

## Ampliación 0.11.6 — Contrato morfológico

Se declararon argtypes/restype de funciones Hunspell. Puntero triple mediante POINTER(POINTER(c_char_p)); byref para recibir lista. Copiar cadenas antes de liberar mediante Hunspell_free_list; destruir handle en finally.

Evidencia: `iteration-0.11.6/analyze.py`, `iteration-0.11.6/controls.json`.

## Ampliación 0.11.7 — Callbacks y memoria

CFUNCTYPE conserva callback vivo durante síntesis; copiar muestras durante llamada. Para ps_lookup_word usar c_void_p, copiar con string_at y liberar con allocator de sphinxbase. ABI heredado; validar versión antes de reutilizar.

Evidencia: `iteration-0.11.7/native.py`, `iteration-0.11.7/pocketsphinx_probe.py`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/ctypes`.
- Versión actual observada: Python 3.13.5.
- Estado TTQA: `functional`. Estado histórico: `functional`.

### Propósito

Acceso directo a Hunspell.

### Ubicación

Biblioteca estándar / intérprete actual

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

CDLL, argtypes, restype, POINTER

### Integración

Acceso directo a Hunspell. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
python tools/qualify.py
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `functional`. Evidencia: `evidence/hunspell.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: alta o media según actividad; alcance limitado a la prueba. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.

### Evidencia

- `evidence/hunspell.json`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `3.13.5`.
- Ubicación: `/usr/lib/python3.13/ctypes/__init__.py`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `hunspell_controls`: Reconocimiento, sugerencias, análisis y raíces; generación solo observada — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.
