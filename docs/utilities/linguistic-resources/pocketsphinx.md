# pocketsphinx

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** consultar recurso y versión del paquete  
**Estado:** historical  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Diccionario ARPABET y modelos locales

## Interfaces, configuración y uso

/usr/share/pocketsphinx/model/en-us/; cmudict-en-us.dict

## Restricciones y condiciones de reutilización

Solo se utilizó léxico; modelos acústicos y de lenguaje no cualificados.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `utility_catalog.md` (ruta del expediente)
- `resource_hashes.json` (ruta del expediente)

## Ampliación 0.11.6 — Comparación de pronunciaciones

Se leyeron 134,723 entradas del diccionario cmudict-en-us.dict, variantes incluidas. Aproximación IPA→ARPAbet explicitada en código; codificar cada teléfono como un carácter y aplicar Levenshtein. 346 candidatos cubiertos; no se ejecutó reconocimiento acústico ni modelo de lenguaje. La conversión pierde acento, duración y alofonía; no constituye PanPhon.

Evidencia: `iteration-0.11.6/analyze.py`, `iteration-0.11.6/priority_phonetics.csv`, `iteration-0.11.6/controls.json`.

## Ampliación 0.11.7 — Consulta nativa y sensibilidad

ps_lookup_word validó computer y ausencia de zzzxqvvv. Diccionario y modelo acústico y de lenguaje usados para inicializar; no se probó reconocimiento. Comparación de 341 candidatos con reducción experimental de AH/IH y T/D; no equivale a PanPhon.

Evidencia: `iteration-0.11.7/pocketsphinx_probe.py`, `iteration-0.11.7/pocketsphinx.json`, `iteration-0.11.7/select.py`, `iteration-0.11.7/priority_screening.csv`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `linguistic-resources/pocketsphinx`.
- Versión actual observada: no verificada en esta revisión.
- Estado TTQA: `historical_not_retested`. Estado histórico: `functional`.

### Propósito

Conservar como recurso de referencia; no hay prueba específica TTQA en esta revisión.

### Ubicación

Ruta actual específica no confirmada; consultar censo y ficha histórica.

### Dependencias

linguistic-resources: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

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

Estado `historical_not_retested`. Evidencia: `evidence/environment.json`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.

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
- Versión: `not_determined`.
- Ubicación: `['/usr/share/pocketsphinx/model/en-us']`.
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

Recursos externos conforme a R01. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.
