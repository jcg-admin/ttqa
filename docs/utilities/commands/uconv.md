# uconv

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 2.1 / ICU 76.1  
**Estado:** functional  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Transliteración

## Interfaces, configuración y uso

`uconv -x 'Any-Latin; Latin-ASCII; Lower()'`

## Restricciones y condiciones de reutilización

Transformación con pérdida; preservar entrada.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `native_packages.tsv` (ruta del expediente)

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `commands/uconv`.
- Versión actual observada: /usr/bin/uconv.
- Estado TTQA: `located_not_retested`. Estado histórico: `functional`.

### Propósito

Conservar como recurso de referencia; no hay prueba específica TTQA en esta revisión.

### Ubicación

/usr/bin/uconv

### Dependencias

commands: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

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

Prioridad: por determinar mediante prueba y requisito concreto. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.

### Evidencia

- `evidence/environment.json`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `located_not_retested`.
- Versión: `uconv v2.1  ICU 76.1`.
- Ubicación: `/usr/bin/uconv`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- Sin nueva prueba funcional individual en WP04.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## TTQA — WP05-02

Cualificación de cuatro formas Unicode sobre 11,340 bloques y 132 casos controlados. Python Unicode 15.1.0; ICU 76.1 / Unicode 16.0 mediante `uconv`. Coincidencia del corpus; dos discrepancias de compatibilidad en U+1CCF0. Estado: `qualified_limited`. Evidencia: `evidence/engineering/wp05_02/unicode_population.json`. No se declara cualificación general de todas las interfaces nativas ni equivalencia entre versiones.


## WP06-04 — ICU y coordenadas textuales

Cualificación acotada de interfaces y comparación Unicode 15.1/16.0. Consulte `docs/engineering/wp06_04_icu.md`. No sustituye la normalización productiva de Python.
