# espeak

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 1.48.15  
**Estado:** historical  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Conversión fonética

## Interfaces, configuración y uso

`espeak -q -v es-la --ipa computadora`

## Restricciones y condiciones de reutilización

Mismo motor que libespeak; no validación independiente.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `native_packages.tsv` (ruta del expediente)

## Ampliación 0.11.6 — Síntesis WAV

`espeak -v es-la -w control-es-la.wav computadora`; inglés `-v en-us`. subprocess.run(check=True), comprobar WAV con wave, retorno no cero es error. Dos archivos PCM mono 22050 Hz 16 bit, no se realizó escucha ni evaluación de inteligibilidad. No se cualificó espeak_Synth vía C.

Evidencia: `iteration-0.11.6/analyze.py`, `iteration-0.11.6/controls.json`, `iteration-0.11.6/control-es-la.wav`, `iteration-0.11.6/control-en-us.wav`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `commands/espeak`.
- Versión actual observada: /usr/bin/espeak.
- Estado TTQA: `located_not_retested`. Estado histórico: `functional`.

### Propósito

Conservar como recurso de referencia; no hay prueba específica TTQA en esta revisión.

### Ubicación

/usr/bin/espeak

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

Prioridad: diferida: audio/fonética, fuera del objetivo inmediato de PDF escrito. No demuestra equivalencia semántica ni aceptación del documento.

### Licenciamiento

Pendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.

### Evidencia

- `evidence/environment.json`
- Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).

### Historial

- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `eSpeak text-to-speech: 1.48.15  16.Apr.15  Data at: /usr/lib/x86_64-linux-gnu/espeak-data`.
- Ubicación: `/usr/bin/espeak`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `espeak_phonemes`: Salida fonética no vacía; no valida pronunciación es-MX — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## WP06-05 — eSpeak

Controles acotados. Consulte `docs/engineering/wp06_05_espeak.md`. No se promueve una dependencia productiva.
