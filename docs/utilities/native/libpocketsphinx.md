# libpocketsphinx

Revisión 0.11.7 — prueba funcional básica de integración.

libpocketsphinx.so.3, paquete Debian libpocketsphinx3 0.8+5prealpha+1-15+b4. ps_args(void) devuelve puntero a definiciones; ps_init(cmd_ln_t*) devuelve decoder o NULL; ps_lookup_word(ps_decoder_t*,const char*) devuelve char* o NULL; copiar y liberar con allocator sphinxbase; ps_free(ps_decoder_t*) libera decoder. Prueba con modelo en /usr/share/pocketsphinx/model/en-us; computer devuelve K AH M P Y UW T ER; palabra artificial sin entrada. No se verificó reconocimiento de audio ni manejo exhaustivo de errores.

Evidencia: `iteration-0.11.7/pocketsphinx_probe.py`, `iteration-0.11.7/pocketsphinx.json`. Verificar licencia y ABI antes de distribución.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `native/libpocketsphinx`.
- Versión actual observada: libpocketsphinx.so.3.
- Estado TTQA: `located_not_retested`. Estado histórico: `functional_basic`.

### Propósito

Conservar como recurso de referencia; no hay prueba específica TTQA en esta revisión.

### Ubicación

libpocketsphinx.so.3

### Dependencias

native: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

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
- Versión: `0.8+5prealpha+1-15+b4`.
- Ubicación: `/usr/lib/x86_64-linux-gnu/libpocketsphinx.so.3.0.0`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- Sin nueva prueba funcional individual en WP04.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP06-01 — Recuperación e inventario

Se verificó la procedencia dentro del inventario de WP06-01. Esta revisión no implica una nueva cualificación funcional. Se conservan los estados de las pruebas históricas.

Evidencia: `evidence/engineering/wp06_01/inventory/`. La decisión de reutilización o adaptación se documentará en el hito correspondiente.


## WP06-06 — PocketSphinx

Modelo copiado y controles experimentales. Consulte `docs/engineering/wp06_06_pocketsphinx.md`.


## WP06-06-R01

Modelo instalado verificado, sin copia activa. Véase `docs/engineering/wp06_06_r01_dependencies.md`.


### WP06-07 — checkpoint-0004

Sin promoción. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.
