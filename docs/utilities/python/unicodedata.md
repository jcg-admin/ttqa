# unicodedata

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** biblioteca estándar  
**Estado:** historical  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Normalización y propiedades Unicode

## Interfaces, configuración y uso

normalize, category, combining

## Restricciones y condiciones de reutilización

Conservar original; eliminación de diacríticos puede perder distinciones.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `python_versions.json` (ruta del expediente)

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `python/unicodedata`.
- Versión actual observada: Python 3.13.5.
- Estado TTQA: `qualified_limited`. Estado histórico: `historical`.

### Propósito

NFC y NFKC derivadas; original inalterado.

### Ubicación

Biblioteca estándar / intérprete actual

### Dependencias

python: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

normalize

### Integración

NFC y NFKC derivadas; original inalterado. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
unicodedata.normalize("NFC", text)
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `qualified_limited`. Evidencia: `evidence/unicode.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: alta o media según actividad; alcance limitado a la prueba. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.

### Evidencia

- `evidence/unicode.json`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `3.13.5`.
- Ubicación: `built-in`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `unicode_nfc`: NFC preserva diferencias de acento — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## TTQA — WP05-02

Cualificación de cuatro formas Unicode sobre 11,340 bloques y 132 casos controlados. Python Unicode 15.1.0; ICU 76.1 / Unicode 16.0 mediante `uconv`. Coincidencia del corpus; dos discrepancias de compatibilidad en U+1CCF0. Estado: `qualified_limited`. Evidencia: `evidence/engineering/wp05_02/unicode_population.json`. No se declara cualificación general de todas las interfaces nativas ni equivalencia entre versiones.


## WP06-04 — ICU y coordenadas textuales

Cualificación acotada de interfaces y comparación Unicode 15.1/16.0. Consulte `docs/engineering/wp06_04_icu.md`. No sustituye la normalización productiva de Python.


### WP06-07 — checkpoint-0004

Unicode 15.1.0; clasificación conservada. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.
