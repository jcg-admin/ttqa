# GCC

**Revisión:** 0.11.6

Compilador C. `gcc -Wall -Wextra -Werror native_icu.c -o /tmp/gi05-icu-0116 $(pkg-config --cflags --libs icu-i18n)`. Requiere encabezados ICU, enlazador y biblioteca compartida. Código de salida distinto de cero implica fallo. Prueba compilada y ejecutada.

Evidencia: `iteration-0.11.6/native_icu.c`, `iteration-0.11.6/icu_controls.log`, `iteration-0.11.6/native_dependencies.txt`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `commands/gcc`.
- Versión actual observada: /usr/bin/gcc.
- Estado TTQA: `functional`. Estado histórico: `functional`.

### Propósito

Compilación del control C de ICU.

### Ubicación

/usr/bin/gcc

### Dependencias

commands: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

gcc, salida ejecutable

### Integración

Compilación del control C de ICU. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
gcc tools/icu.c -o /tmp/ttqa_icu $(pkg-config --cflags --libs icu-uc icu-i18n)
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
- Versión: `gcc (Debian 14.2.0-19) 14.2.0`.
- Ubicación: `/usr/bin/gcc`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `icu_historical`: Control C histórico, sin modificar fuentes — PASS.
- `icu_sanitizer`: ASan/UBSan sobre el control histórico únicamente — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP06-02 — Caracterización RLA-ES

Consulte `docs/engineering/wp06_02_rla.md` y `evidence/engineering/wp06_02/`. Se preserva la calificación previa; no se promueve un conversor C ni se sustituye el diccionario activo.
