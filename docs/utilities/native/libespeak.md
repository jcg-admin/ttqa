# libespeak

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 1.48.15  
**Estado:** functional  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Conversión IPA y enumeración de voces.

## Interfaces, configuración y uso

`libespeak.so.1`; `ctypes.CDLL`; `espeak_Initialize`, `espeak_SetVoiceByName`, `espeak_TextToPhonemes`, `espeak_ListVoices`, `espeak_Terminate`. Declarar firmas C; inicializar, seleccionar voz, copiar resultado y terminar. Control: computadora, 75 voces.

## Restricciones y condiciones de reutilización

Estado global: serializar acceso; no retener punteros internos. Conversión por cláusula; no se ha cualificado audio ni concurrencia.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `native_probe.py` (ruta del expediente)
- `native_functional_controls.json` (ruta del expediente)
- `native_packages.tsv` (ruta del expediente)
- `resource_hashes.json` (ruta del expediente)

## Ampliación 0.11.7 — Síntesis nativa

espeak_Initialize(2,0,NULL,0); callback int(short*,int,void*) con evento opaco no utilizado; espeak_SetSynthCallback, espeak_Synth(const void*,size_t,unsigned,int,unsigned,unsigned,unsigned*,void*), espeak_Synchronize(), espeak_Terminate(). Copiar muestras antes de retorno, conservar callback vivo, comprobar códigos; 22050 Hz, 18969 muestras, 15483 no cero. Prueba Linux little-endian; sin evaluación auditiva.

Evidencia: `iteration-0.11.7/native.py`, `iteration-0.11.7/espeak.json`, `iteration-0.11.7/native-espeak.wav`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `native/libespeak`.
- Versión actual observada: libespeak.so.1.
- Estado TTQA: `located_not_retested`. Estado histórico: `functional`.

### Propósito

Conservar como recurso de referencia; no hay prueba específica TTQA en esta revisión.

### Ubicación

libespeak.so.1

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

- Estado observado: `functional_transitive`.
- Versión: `1.48.15+dfsg-3+b2`.
- Ubicación: `/usr/lib/x86_64-linux-gnu/libespeak.so.1.1.48`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `espeak_phonemes`: Salida fonética no vacía; no valida pronunciación es-MX — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP06-01 — Recuperación e inventario

Se verificó la procedencia dentro del inventario de WP06-01. Esta revisión no implica una nueva cualificación funcional. Se conservan los estados de las pruebas históricas.

Evidencia: `evidence/engineering/wp06_01/inventory/`. La decisión de reutilización o adaptación se documentará en el hito correspondiente.


## WP06-05 — eSpeak

Controles acotados. Consulte `docs/engineering/wp06_05_espeak.md`. No se promueve una dependencia productiva.


### WP06-07 — checkpoint-0004

Sin promoción. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.
