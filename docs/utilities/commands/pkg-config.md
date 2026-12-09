# pkg-config

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** no registrada por separado  
**Estado:** functional  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Metadatos de desarrollo ICU

## Interfaces, configuración y uso

`pkg-config --modversion icu-uc icu-i18n`

## Restricciones y condiciones de reutilización

Puede faltar configuración de desarrollo aunque exista biblioteca.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `native_packages.tsv` (ruta del expediente)

## Ampliación 0.11.6 — Compilación ICU

pkg-config --cflags --libs icu-i18n aporta opciones de compilación/enlace. GCC compila con -Wall -Wextra -Werror.

Evidencia: `iteration-0.11.6/native_icu.c`, `iteration-0.11.6/icu_controls.log`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `commands/pkg-config`.
- Versión actual observada: /usr/bin/pkg-config.
- Estado TTQA: `functional`. Estado histórico: `functional`.

### Propósito

Resolución de interfaces ICU.

### Ubicación

/usr/bin/pkg-config

### Dependencias

commands: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

--cflags --libs

### Integración

Resolución de interfaces ICU. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
pkg-config --modversion icu-uc icu-i18n
```

### Contratos

Entradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.

### Pruebas funcionales

Estado `functional`. Evidencia: `evidence/icu.log`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

### Limitaciones

Prioridad: alta o media según actividad; alcance limitado a la prueba. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.

### Evidencia

- `evidence/icu.log`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `1.8.1`.
- Ubicación: `/usr/bin/pkg-config`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `icu_historical`: Control C histórico, sin modificar fuentes — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.
