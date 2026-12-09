# libhunspell

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 1.7.2  
**Estado:** functional  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Validación léxica y sugerencias.

## Interfaces, configuración y uso

`libhunspell-1.7.so.0`; `Hunspell_create(aff,dic)`, `Hunspell_spell`, `Hunspell_suggest`, `Hunspell_free_list`, `Hunspell_destroy`. Control: computer reconocido; zzzxqvvv no; computr devuelve compute, computer, computing.

## Restricciones y condiciones de reutilización

Liberar lista con la misma biblioteca; verificar codificación; sugerencias no son equivalencias semánticas.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `native_probe.py` (ruta del expediente)
- `native_functional_controls.json` (ruta del expediente)
- `native_packages.tsv` (ruta del expediente)
- `resource_hashes.json` (ruta del expediente)

## Ampliación 0.11.6 — Morfología

`int Hunspell_analyze(Hunhandle *,char ***,const char *)`; `int Hunspell_stem(Hunhandle *,char ***,const char *)`; `int Hunspell_generate(Hunhandle *,char ***,const char *,const char *)`; `void Hunspell_free_list(Hunhandle *,char ***,int)`; `void Hunspell_destroy(Hunhandle *)`. Usar ctypes con puntero opaco, puntero a lista y retorno int; liberar listas en finally, no con free del proceso. Diccionario UTF-8. computers→st:computer fl:S; stem→computer; generación book/computers vacía (no cualificada positivamente). 14,011 candidatos, cero análisis. Encabezado Hunspell no instalado: firmas comprobadas operacionalmente, no compiladas contra header.

Evidencia: `iteration-0.11.6/analyze.py`, `iteration-0.11.6/controls.json`, `iteration-0.11.6/morphology.csv`.

## Ampliación 0.11.7 — Morfología

Repetición de cuatro controles Hunspell_generate: cero resultados. Hunspell_analyze reconoce computers y books. No se demuestra la causa del fallo; conservar listas y liberar mediante Hunspell_free_list. Firmas y gestión en native.py.

Evidencia: `iteration-0.11.7/native.py`, `iteration-0.11.7/hunspell.json`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `native/libhunspell`.
- Versión actual observada: libhunspell-1.7.so.0.
- Estado TTQA: `qualified_limited`. Estado histórico: `functional_partial_generation`.

### Propósito

Ortografía y análisis morfológico en inglés; español de México no localizado.

### Ubicación

libhunspell-1.7.so.0

### Dependencias

native: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

Hunspell_create, spell, analyze, free_list, destroy

### Integración

Ortografía y análisis morfológico en inglés; español de México no localizado. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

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


## Actualización TTQA 0.3.1

- Identificación: es_MX ampliado, 66,663 entradas; ABI Hunspell 1.7. Los originales adjuntos permanecen en `resources/`.
- Propósito: control ortográfico auxiliar, no evaluación semántica.
- Ubicación: `resources/expanded/es_MX.aff` y `es_MX.dic`; variantes comparativas `rla_base` y `npm_2_0_0`.
- Dependencias: Python estándar, ctypes y biblioteca compartida Hunspell 1.7.
- Interfaces e integración: `tools/hunspell_native.py` declara las firmas C y libera manejadores/listas; incluye spell, suggest, analyze, stem y generate.
- Ejemplo: `python tools/qualify_es_mx.py`.
- Contratos: no modificar originales, normalizar consulta a NFC, conservar localizadores, no autocorregir. Una exclusión terminológica no prueba aceptación.
- Pruebas: 28/28 ampliado, 27/28 base y npm; 10 regresiones del adaptador. Evidencia en `evidence/qualification.json` y `evidence/regressions.log`.
- Limitaciones: generación devuelve listas vacías en tres casos por variante; no se acredita precisión general ni detección de spanglish. La segmentación por regex no cubre toda la gramática ni locuciones.
- Licenciamiento: la distribución ampliada declara GPL v3+, LGPL v3+ o MPL 1.1+; conservar archivos originales de licencia dentro de los paquetes; revisión de redistribución pendiente.
- Evidencia: `evidence/resource_inventory.json`, `evidence/orthographic_audit.json`, `workspace/unit_ledger.json`.
- Historial: se supera el impedimento de adquisición de 0.3.0, sin alterar las conclusiones históricas.

## TTQA — 0.3.3-wp04

- Estado observado: `qualified_limited`.
- Versión: `1.7.2+really1.7.2-10+b4`.
- Ubicación: `/usr/lib/x86_64-linux-gnu/libhunspell-1.7.so.0.0.1`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `hunspell_controls`: Reconocimiento, sugerencias, análisis y raíces; generación solo observada — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.

## WP05-03 — Integración reutilizable

Reconocimiento, sugerencias, análisis y raíces reproducidos. Generación: 0 de 9 casos con formas. Consultar `docs/engineering/wp05_03_linguistics.md` y `evidence/engineering/wp05_03/`.


## WP06-01 — Recuperación e inventario

Se verificó la procedencia dentro del inventario de WP06-01. Esta revisión no implica una nueva cualificación funcional. Se conservan los estados de las pruebas históricas.

Evidencia: `evidence/engineering/wp06_01/inventory/`. La decisión de reutilización o adaptación se documentará en el hito correspondiente.


## WP06-03 — Cualificación morfológica

Cuatro variantes, 37 consultas por variante y 24 generaciones vacías. Fixture etiquetado positivo. Consulte `docs/engineering/wp06_03_hunspell.md`. No se cambia el diccionario activo.


### WP06-07 — checkpoint-0004

Integración y liberación probadas; 78 alertas idénticas. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.


## TTQA-EXEC-02 — integración funcional focalizada

Reconocimiento/sugerencias existentes; análisis y raíces por proyecto en evaluación y recuperación; 12 candidatos vs 7 literales; 0/24 generación histórica; no lema ni generación productiva.

Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02`. No constituye cierre de WP06 ni autorización de distribución.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.

## TTQA-EXEC-04 — checkpoint-0014

Paquete de desarrollo exacto no recuperado; ABI estática de nueve interfaces pendiente, evidencia de ejecución CP13 conservada.
