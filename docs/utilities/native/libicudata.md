# libicudata

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 76.1  
**Estado:** located  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Datos Unicode e internacionalización de ICU.

## Interfaces, configuración y uso

`libicudata.so.76`; carga registrada; uso indirecto desde ICU.

## Restricciones y condiciones de reutilización

No se cualificó API autónoma; mantener compatibilidad entre componentes ICU.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `native_probe.py` (ruta del expediente)
- `native_functional_controls.json` (ruta del expediente)
- `native_packages.tsv` (ruta del expediente)
- `resource_hashes.json` (ruta del expediente)

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `native/libicudata`.
- Versión actual observada: libicudata.so.76.
- Estado TTQA: `located`. Estado histórico: `located`.

### Propósito

Datos de ICU usados transitivamente.

### Ubicación

libicudata.so.76

### Dependencias

native: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

ABI 76; sin prueba aislada

### Integración

Datos de ICU usados transitivamente. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
ctypes.util.find_library("icudata")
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
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `functional_transitive`.
- Versión: `76.1-4`.
- Ubicación: `/usr/lib/x86_64-linux-gnu/libicudata.so.76.1`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `icu_historical`: Control C histórico, sin modificar fuentes — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP06-01 — Recuperación e inventario

Se verificó la procedencia dentro del inventario de WP06-01. Esta revisión no implica una nueva cualificación funcional. Se conservan los estados de las pruebas históricas.

Evidencia: `evidence/engineering/wp06_01/inventory/`. La decisión de reutilización o adaptación se documentará en el hito correspondiente.


## WP06-04 — ICU y coordenadas textuales

Cualificación acotada de interfaces y comparación Unicode 15.1/16.0. Consulte `docs/engineering/wp06_04_icu.md`. No sustituye la normalización productiva de Python.


### WP06-07 — checkpoint-0004

Datos ICU usados por controles nativos. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.


## TTQA-EXEC-02 — integración funcional focalizada

Identidades ICU verificadas por el consumidor opcional.

Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02`. No constituye cierre de WP06 ni autorización de distribución.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.
