# hunspell-en-us

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** consultar recurso y versión del paquete  
**Estado:** historical  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Diccionario y reglas morfológicas

## Interfaces, configuración y uso

/usr/share/hunspell/en_US.dic y en_US.aff

## Restricciones y condiciones de reutilización

Cobertura inglesa.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `resource_hashes.json` (ruta del expediente)

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `linguistic-resources/hunspell-en-us`.
- Versión actual observada: /usr/share/hunspell/en_US.aff y en_US.dic.
- Estado TTQA: `qualified_limited`. Estado histórico: `historical`.

### Propósito

Diccionario inglés con controles positivos y negativos.

### Ubicación

/usr/share/hunspell/en_US.aff y en_US.dic

### Dependencias

linguistic-resources: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

Archivos .aff y .dic; huellas registradas

### Integración

Diccionario inglés con controles positivos y negativos. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
python tools/qualify.py
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `qualified_limited`. Evidencia: `evidence/hunspell.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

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

- Estado observado: `located_not_retested`.
- Versión: `not_determined`.
- Ubicación: `['/usr/share/hunspell/en_US.aff', '/usr/share/hunspell/en_US.dic']`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- Sin nueva prueba funcional individual en WP04.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP06-01 — Recuperación e inventario

Se verificó la procedencia dentro del inventario de WP06-01. Esta revisión no implica una nueva cualificación funcional. Se conservan los estados de las pruebas históricas.

Evidencia: `evidence/engineering/wp06_01/inventory/`. La decisión de reutilización o adaptación se documentará en el hito correspondiente.
