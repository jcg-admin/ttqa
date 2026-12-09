# libicuuc

**Revisión documental:** 0.11.4  
**Versión del recurso registrada:** 76.1  
**Estado:** functional  
**Procedencia:** GI05, evidencia preservada hasta 0.11.3. No se repitieron pruebas en esta revisión documental.

## Propósito y aplicación

Normalización Unicode NFC.

## Interfaces, configuración y uso

`libicuuc.so.76`; `unorm2_getNFCInstance_76`, `unorm2_normalize_76`. Control: e + U+0301 → é. Usar UTF-16, longitudes en unidades de código y UErrorCode.

## Restricciones y condiciones de reutilización

No liberar instancia compartida. Gestionar capacidad y desbordamiento; sufijo ABI no universal.

Verificar disponibilidad, versión, licencias y resultados en el entorno de destino antes de incorporar el recurso a producción. Conservar el original y documentar cambios en nuevas revisiones.

## Evidencia y recuperación

- `native_probe.py` (ruta del expediente)
- `native_functional_controls.json` (ruta del expediente)
- `native_packages.tsv` (ruta del expediente)
- `resource_hashes.json` (ruta del expediente)

## Ampliación 0.11.6 — UnicodeSet y Script

`USet *uset_openPattern(const UChar *, int32_t, UErrorCode *)`; `UBool uset_contains(const USet *, UChar32)`; `void uset_close(USet *)`. `UScriptCode uscript_getScript(UChar32, UErrorCode *)`; `const char *uscript_getName(UScriptCode)` (cadena prestada, no liberar). Probar U_SUCCESS, punteros y límites de punto de código. UTF-16 para patrones. Pruebas: ñ latino; А cirílico. BreakIterator también se declara en ubrk.h; el enlace usa ICU completo.

Evidencia: `iteration-0.11.6/native_icu.c`, `iteration-0.11.6/icu_controls.log`.

## Ampliación 0.11.7 — Locale

uloc_forLanguageTag(const char*,char*,int32_t,int32_t*,UErrorCode*) y uloc_getLanguage(const char*,char*,int32_t,UErrorCode*) devuelven longitud int32_t. Control es-MX → es_MX → es. Validar longitud consumida para entradas arbitrarias, gestionar UErrorCode y capacidad.

Evidencia: `iteration-0.11.7/icu.c`, `iteration-0.11.7/icu.log`.

---

## TTQA — revisión 0.1.0

### Identificación

- ID: `native/libicuuc`.
- Versión actual observada: libicuuc.so.76.
- Estado TTQA: `functional`. Estado histórico: `functional`.

### Propósito

Normalización y locale mediante ICU; prueba C original repetida.

### Ubicación

libicuuc.so.76

### Dependencias

native: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.

### Interfaces

uloc_forLanguageTag, uloc_getLanguage; unorm2 para normalización (no repetido nativamente en esta revisión).

### Integración

Normalización y locale mediante ICU; prueba C original repetida. La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.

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
- Versión: `76.1-4`.
- Ubicación: `/usr/lib/x86_64-linux-gnu/libicuuc.so.76.1`.
- Evidencia: `evidence/engineering/wp04/tool_status.json`.
- Controles: `functional_controls.json` y `supplement/functional_controls.json` bajo WP04.
- `icu_historical`: Control C histórico, sin modificar fuentes — PASS.
- No se sustituye la cualificación histórica. La localización no implica funcionamiento general.


## TTQA — WP05-02

Cualificación de cuatro formas Unicode sobre 11,340 bloques y 132 casos controlados. Python Unicode 15.1.0; ICU 76.1 / Unicode 16.0 mediante `uconv`. Coincidencia del corpus; dos discrepancias de compatibilidad en U+1CCF0. Estado: `functional_transitive`. Evidencia: `evidence/engineering/wp05_02/unicode_population.json`. No se declara cualificación general de todas las interfaces nativas ni equivalencia entre versiones.


## WP06-01 — Recuperación e inventario

Se verificó la procedencia dentro del inventario de WP06-01. Esta revisión no implica una nueva cualificación funcional. Se conservan los estados de las pruebas históricas.

Evidencia: `evidence/engineering/wp06_01/inventory/`. La decisión de reutilización o adaptación se documentará en el hito correspondiente.


## WP06-04 — ICU y coordenadas textuales

Cualificación acotada de interfaces y comparación Unicode 15.1/16.0. Consulte `docs/engineering/wp06_04_icu.md`. No sustituye la normalización productiva de Python.


### WP06-07 — checkpoint-0004

Script integrado; UnicodeSet caracterizado; ICU Unicode 16.0.0. Véase `evidence/engineering/wp06_07/cp4/capability_dispositions.json`.


## TTQA-EXEC-02 — integración funcional focalizada

Observación opcional de escrituras primarias; no inferencia de idioma ni Script_Extensions. Categorías Python satisfacen fronteras examinadas. Sin equivalencia universal ni necesidad funcional adicional demostrada.

Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02`. No constituye cierre de WP06 ni autorización de distribución.

## TTQA-EXEC-03

Contrato consumido, no promoción general; Hunspell header exacto pendiente; tesauro y morfología auxiliares. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_03/`. Integración en inventario, A19 y recepción local según necesidad; no se modifica disposición anterior fuera del contrato.

## TTQA-EXEC-04 — checkpoint-0014

Caracterización focalizada BreakIterator sobre abreviaturas y texto bilingüe en es_MX/en_US; no reemplazo del tokenizer ni promoción adicional.
