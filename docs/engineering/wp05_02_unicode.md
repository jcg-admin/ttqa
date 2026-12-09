# WP05-02 — Normalización Unicode y localizadores

## Autoridad y alcance

E10 y `test_driven_development.md`; proceso integral 0.1.0. Línea base
`ttqa-production-0.3.3-wp05-01.zip`. La extracción física, los originales, las
traducciones y las decisiones metodológicas son autoridades preservadas; esta
actividad genera representaciones derivadas, no decisiones semánticas.

Referencia externa consultada: Unicode Standard Annex #15, Unicode
Normalization Forms, <https://www.unicode.org/reports/tr15/>. Las formas C y D
usan equivalencia canónica; las formas KC y KD incorporan equivalencias de
compatibilidad. La composición no equivale a eliminar diacríticos ni a traducir.

## Recuperación y disposición

`evidence/engineering/wp05_02/source_recovery.json` localiza nueve ocurrencias
candidatas entre 97 fuentes Python, C y shell inspeccionadas, incluidas las
contenidas en archivos de evidencia. Es una búsqueda léxica de candidatos, no
un análisis dinámico exhaustivo. No hubo incidencias de lectura.

| Fuente | Contrato observado | Disposición |
|---|---|---|
| `tools/hunspell_native.py::_encode` | NFC antes de codificar la consulta | Delegar a `normalize_text`; conservar adaptador histórico y controles de NUL y cierre. |
| `tools/verify_structures.py::normalize` | Colapsar espacios para comparar extracción | Delegar a `collapse_whitespace`, no aplicar NFC implícitamente. |
| `recovered/ttqa_140_evidence/experiments/gp05_pilot.py::normalized` | Unir palabras separadas por espacios | Preservar como antecedente, no modificar experimento recuperado. |
| `tools/qualify.py` y `tools/qualification/qualify_wp04.py` | Controles directos con `unicodedata` | Preservar como oráculos históricos y pruebas de herramienta. |
| GI05 `native_probe.py` y `run.py` | ICU NFC nativo y transliteración | Preservar código original; cualificación nueva vía `uconv`. La transliteración no es NFC. |
| `history/revisions/0.1.0/tools/finalize.py` | Metadatos históricos | Preservar. |

Las ocurrencias repetidas de GP05 en los archivos primarios permanecen con su
identidad. Las dos revisiones activas modificadas se conservan en
`history/revisions/0.3.3-wp05-01/tools/`.

## Contratos reutilizables

`src/normalization/unicode.py` depende de la biblioteca estándar. No lee ni
escribe documentos, no conoce identificadores del BABOK y no impone una forma
sobre datos de entrada. `normalize_text(text, form='NFC')` recibe `str`, rechaza
otros tipos y formas inválidas, y devuelve el resultado de `unicodedata.normalize`.

`normalize_with_spans(text, form='NFC')` devuelve un `NormalizedText` inmutable
con `original`, `text`, `form`, `spans` y `coarse_mapping`. Se conserva la entrada
original. `spans` contiene un intervalo de origen por cada punto de código del
resultado; los extremos son índices Python, desde cero, con final exclusivo.
No son offsets UTF-8, UTF-16, grafemas ni coordenadas de PDF. `source_span(a,b)`
devuelve la envolvente conservadora de un intervalo no vacío del resultado;
rechaza índices inválidos y booleanos. Las composiciones, expansiones y marcas
reordenadas pueden compartir intervalos. No se promete una biyección carácter
a carácter. El consumidor debe conservar también la identidad documental,
el identificador de bloque y su revisión.

```python
from src.normalization.unicode import normalize_with_spans

result = normalize_with_spans('Me\u0301xico')
assert result.text == 'México'
assert result.source_span(1, 2) == (1, 3)
assert result.original == 'Me\u0301xico'
```

El algoritmo forma fragmentos por límites candidatos de composición, comprueba
la concatenación contra la normalización de la cadena completa, y si no coincide
utiliza un intervalo conservador de toda la entrada, marcando `coarse_mapping`.
Este mecanismo de reserva no se activó en las poblaciones cualificadas y no se
considera cualificado como localizador fino. El constructor de `NormalizedText`
se utiliza mediante la función de fábrica; no es un validador de datos externos.

`collapse_whitespace(text)` conserva el contrato histórico de `split` y unión
por un espacio. No modifica acentos o composición Unicode y no proporciona
localizadores. Las comparaciones de espacios son derivadas y no autorizan a
reemplazar la geometría, las tablas o el texto original.

NFC es el valor predeterminado de estas interfaces, no una transformación
obligatoria de todos los documentos. NFD sirve para inspección; NFKC y NFKD
requieren una elección explícita. Ejemplos controlados: `ﬁ → fi`, `² → 2`,
`① → 1`, `㎏ → kg`, `™ → TM`. Estas formas pueden perder distinciones que sean
relevantes para la lectura. No se aplican casefold, transliteración, eliminación
de diacríticos, sustitución de confusables ni autocorrección.

## Población y verificación

- Inventario original: `inventory/blocks.json`; 11,340 bloques y 1,027,422 puntos
  de código, verificación de SHA-256 de cada texto.
- Motor Python: Unicode 15.1.0; ICU 76.1 mediante `uconv` (Unicode 16.0 observado
  con `icuinfo`). El oráculo nativo es independiente de la función Python, no una
  evaluación semántica independiente. Se invoca una vez por forma, separando
  entradas con NUL; se comprueba ausencia de NUL en entradas y número de salidas.
- NFC 0 bloques cambiados; NFD 4; NFKC 27; NFKD 31. Coincidencia con ICU en las
  45,360 comparaciones del corpus y verificación de cobertura, orden y contenido
  de todos los intervalos conservadores. Sin mapeos de reserva en el corpus.
- 132 casos sintéticos, cuatro formas: 526/528 coincidencias entre motores.
  U+1CCF0 se conserva en Python 15.1 y se transforma en `0` con ICU 16.0 en NFKC
  y NFKD. No se fuerza la equivalencia entre versiones de Unicode.
- `unicode_population.json` conserva identidades, longitudes, decisión por
  forma, intervalos cambiados y resultados de casos sintéticos. La población
  original permanece en su ubicación canónica. El informe se regeneró byte por
  byte después del refactor.
- Los controles del corpus comprueban un inventario físico ya extraído. No
  constituyen nuevas pruebas del orden de lectura, segmentación semántica ni
  reconstrucción visual del PDF. No se ejecutó el conjunto normativo completo
  `NormalizationTest.txt`.

## TDD y regresión

Tres pruebas de caracterización ejecutadas antes de modificar consumidores.
RED: 13 fallas esperadas y una prueba de vacío satisfactoria. GREEN: 14/14.
REFACTOR: extracción del generador de fragmentos, dos consumidores actualizados,
dos pruebas de paridad añadidas; 81 pruebas acumuladas satisfactorias. Se
preservó el primer intento de recolección de pytest, que falló por nombres
repetidos de módulos de prueba; el nuevo nombre es descriptivo y no colisiona.

Reproducción histórica aislada: 10 pruebas de Hunspell, auditoría exacta
2,897/547/78, 32 controles estructurales y cinco negativos; ambos informes
coinciden con la evidencia anterior. El primer intento de preflight rechazó
una huella histórica transcrita incorrectamente. Se corrigió contra
`history/releases.json` y se preservó su diagnóstico. El expediente histórico
0.3.0, identidad `8dac3eec749f300cfa77758b9be9e2722337ffa00c07d59e070070a493be42d7`,
es una dependencia explícita de esta regresión, no se anida en el ZIP.

## Reproducción

Desde la raíz extraída y con las dependencias WP04 disponibles:

```bash
python -B -m pytest -q -p no:cacheprovider tests/inspection tests/qualification tests/persistence tests/normalization
python -B -m tools.qualification.qualify_unicode_wp05 inventory/blocks.json /ruta/nueva/unicode_population.json
python -B -m tools.qualification.replay_wp05_02 . /ruta/ttqa-production-0.3.0.zip /ruta/nueva/historical_regressions.json
python -B -m tools.inspection.recover_unicode_sources /ruta/ttqa-production-0.3.3-wp05-01.zip /ruta/nueva/source_recovery.json
```

Los scripts de coordinación de cualificación y publicación se verifican por
sus ejecuciones integradas; no se atribuye TDD exhaustivo a cada auxiliar.
No se modifica el constructor histórico `tools/complete.py` ni se declara su
portabilidad: los nuevos mecanismos de reproducción son los puntos de entrada
vigentes para este hito. No se desarrolla una biblioteca C propia, porque el
motor estándar y la interfaz ICU disponible satisfacen el contrato probado.
Promoción a `src/` provisional, `qualified_limited`, hasta WP11. Siguiente hito:
WP05-03 (Hunspell y auditoría ortográfica). PC03 permanece abierto; memoria
aceptada vacía.
