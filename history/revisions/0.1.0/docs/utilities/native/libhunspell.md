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
