# pyphen-dictionaries

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** consultar recurso y versión del paquete  
**Estado:** historical  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Patrones de separación ortográfica

## Interfaces, configuración y uso

pyphen/dictionaries

## Restricciones y condiciones de reutilización

No son pronunciaciones.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `resource_hashes.json` (ruta del expediente)

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `linguistic-resources/pyphen-dictionaries`.
- Versión actual observada: /opt/pyvenv/lib/python3.13/site-packages/pyphen/dictionaries/hyph_es.dic.
- Estado TTQA: `functional`. Estado histórico: `historical`.

### Propósito

Patrones genéricos es; no diccionario ortográfico.

### Ubicación

/opt/pyvenv/lib/python3.13/site-packages/pyphen/dictionaries/hyph_es.dic

### Dependencias

linguistic-resources: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

hyph_es.dic

### Integración

Patrones genéricos es; no diccionario ortográfico. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
pyphen.Pyphen(lang="es")
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `functional`. Evidencia: `evidence/composition.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: alta o media según actividad; alcance limitado a la prueba. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.

### Evidencia

- `evidence/composition.json`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `not_determined`.
- Ubicación: `['/opt/pyvenv/lib/python3.13/site-packages/pyphen/dictionaries']`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `pyphen_locale`: Separación silábica genérica es — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP06-01 — Recuperación e inventario

Se verificó la procedencia dentro del inventario de WP06-01. Esta revisión no implica una nueva cualificación funcional. Se conservan los estados de las pruebas históricas.

Evidencia: `evidence/engineering/wp06_01/inventory/`. La decisión de reutilización o adaptación se documentará en el hito correspondiente.


## TTQA-EXEC-02 — integración funcional focalizada

Patrones originales + Pyphen: cortes candidatos y vista derivada con elección explícita, mapa de origen; no composición visual integral.

Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02`. No constituye cierre de WP06 ni autorización de distribución.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.
