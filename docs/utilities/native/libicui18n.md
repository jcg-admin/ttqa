# libicui18n

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 76.1  
**Estado:** functional  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Transliteración y comparación regional.

## Interfaces, configuración y uso

`libicui18n.so.76`; `utrans_openU_76`, `utrans_transUChars_76`, `utrans_close_76`, `ucol_open_76`, `ucol_setStrength_76`, `ucol_strcollUTF8_76`, `ucol_close_76`. Transformación Any-Latin; Latin-ASCII; Lower(). Controles García→garcia, Łódź→lodz, Москва→moskva, Αθήνα→athena. Collator es_MX: n y ñ distintos.

## Restricciones y condiciones de reutilización

Cerrar objetos propios; tratar UErrorCode, capacidad y UTF-16. Transliteración con pérdida; conservar original. Comparación primaria no equivale a identidad comercial.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `native_probe.py` (ruta del expediente)
- `native_functional_controls.json` (ruta del expediente)
- `native_packages.tsv` (ruta del expediente)
- `resource_hashes.json` (ruta del expediente)
- `controls.json` (ruta del expediente)

## Ampliación 0.11.6 — BreakIterator y StringSearch

`UBreakIterator *ubrk_open(UBreakIteratorType,const char *,const UChar *,int32_t,UErrorCode *)`; `int32_t ubrk_first(UBreakIterator *)`, `ubrk_next`, `ubrk_getRuleStatus`; `void ubrk_close(UBreakIterator *)`. UBRK_DONE marca final; texto debe permanecer válido. `UStringSearch *usearch_openFromCollator(const UChar *,int32_t,const UChar *,int32_t,const UCollator *,UBreakIterator *,UErrorCode *)`; `int32_t usearch_first(UStringSearch *,UErrorCode *)`, `usearch_getMatchedLength(const UStringSearch *)`; `void usearch_close(UStringSearch *)`. USEARCH_DONE indica ausencia; cerrar búsqueda antes del comparador y mantener buffers vivos. Índices UTF-16. UErrorCode debe inicializarse; U_FAILURE es error, advertencias no son fallos. Controles 4 palabras, 2 oraciones, canción posición 4 longitud 7.

Evidencia: `iteration-0.11.6/native_icu.c`, `iteration-0.11.6/icu_controls.log`.

## Ampliación 0.11.7 — SpoofChecker

uspoof_open(UErrorCode*) devuelve USpoofChecker*; uspoof_areConfusableUTF8(const USpoofChecker*,const char*,int32_t,const char*,int32_t,UErrorCode*) devuelve máscara int32_t; uspoof_getSkeletonUTF8(const USpoofChecker*,uint32_t,const char*,int32_t,char*,int32_t,UErrorCode*) devuelve longitud requerida; uspoof_close(USpoofChecker*). Control paypal frente a pаypal: máscara 2; esqueleto paypal. Comprobar U_FAILURE y capacidad del buffer; cerrar objeto.

Evidencia: `iteration-0.11.7/icu.c`, `iteration-0.11.7/icu.log`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `native/libicui18n`.
- Versión actual observada: libicui18n.so.76.
- Estado TTQA: `functional`. Estado histórico: `functional`.

### Propósito

Detección de caracteres confundibles.

### Ubicación

libicui18n.so.76

### Dependencias

native: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

uspoof_open, uspoof_areConfusableUTF8, uspoof_getSkeletonUTF8, uspoof_close

### Integración

Detección de caracteres confundibles. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

### Ejemplos

```text
/tmp/ttqa_icu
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
- Versión: `76.1-4`.
- Ubicación: `/usr/lib/x86_64-linux-gnu/libicui18n.so.76.1`.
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

SpoofChecker integrado; BreakIterator y StringSearch experimentales. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.


## TTQA-EXEC-02 — integración funcional focalizada

Comparación visual opcional con separadores variables y localizadores; bibliotecas por identidad, no exclusión de confusable. Tokenizer existente conserva las fronteras necesarias para contratos nuevos. No se demuestra necesidad adicional de segmentación nativa; no equivale a UAX completo. NFC + ventanas con separadores controlados satisfacen el contrato específico sin colación permisiva; no se promueve búsqueda semántica.

Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02`. No constituye cierre de WP06 ni autorización de distribución.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.

## TTQA-EXEC-04 — checkpoint-0014

Caracterización focalizada BreakIterator sobre abreviaturas y texto bilingüe en es_MX/en_US; no reemplazo del tokenizer ni promoción adicional.
