# WP06-04 — Cualificación acotada de ICU y coordenadas UTF-16

## Autoridad y alcance

`linguistic_capabilities_plan.md`, WP06-L05 y el desglose aprobado de 25
actividades. Padre: `0.3.3-wp06-03`. El documento original, las decisiones
PT05, PC03 y la memoria aceptada permanecen intactos. Las capacidades
nativas se cualifican como mecanismos auxiliares, no como evaluadores
semánticos. No se agrega una dependencia ICU obligatoria a `src/`.

## Fuentes, ABI y propiedad

El inventario nativo registra las huellas de las tres bibliotecas ICU 76.1,
`readelf`, `nm -D`, 203 encabezados y compiladores. Se conservan 15
encabezados pertinentes del paquete de desarrollo instalado y su documento
de licencia, no los binarios del sistema ni el árbol fuente upstream
completo. `urename.h` vincula nombres de interfaz con símbolos versionados;
la compilación C17 y C++17 enlazada a los binarios instalados comprueba
la compatibilidad de los contratos utilizados, no de todo el ABI.

- `unorm2_get*Instance`: instancia compartida; no liberar. `unorm2_normalize`
  escribe en un búfer del consumidor. Dimensionamiento previo mediante
  `U_BUFFER_OVERFLOW_ERROR`; restablecer el estado antes de reintentar.
- `ubrk_open` conserva el texto mientras lo utiliza; `ubrk_close` libera
  el iterador. `uset_openPattern` requiere `uset_close`.
- `uspoof_open` requiere `uspoof_close`; `utrans_openU` requiere
  `utrans_close`. Los búferes de transliteración son del consumidor.
- `usearch_openFromCollator` conserva referencias al texto, patrón y
  comparador; cerrar la búsqueda antes del comparador. El consumidor
  conserva la propiedad del comparador proporcionado.
- `U_SUCCESS` acepta estados negativos (advertencias) y cero; los estados
  positivos son errores. Un error previo puede impedir una operación.

Las declaraciones se contrastaron en los encabezados preservados. No se
certifican fugas, concurrencia ni todas las ramas de error de ICU.

## Reproducción histórica y controles

Se recuperaron dos fuentes C GI05 originales y sus salidas esperadas. Ambas
compilaron con C17, `-Wall -Wextra -Werror`, y reprodujeron sus salidas.
`tools/icu.c` de TTQA se compara por identidad con el antecedente GI05.
El prefijo ICU de `native_probe.py` se ejecuta aisladamente; se añade solo
una instrucción de presentación de sus resultados, sin ejecutar Hunspell
ni eSpeak. Se conserva el original completo como texto y el derivado.

`tools/research/icu_controls.c` es un control experimental compilado contra
los encabezados instalados, no una biblioteca de producción. Cubre cuatro
normalizaciones, dimensionamiento del búfer, segmentación, conjuntos,
sistemas de escritura, locales, confusables, búsqueda, transliteración y
estado de error preexistente. El pequeño control C++17 usa `UnicodeString`
para distinguir longitud UTF-16 (4) de puntos de código (3). Los programas
son fixtures de alcance acotado, no adaptadores para entrada arbitraria.

`tools/research/qualify_icu.py` ejecuta los controles, convierte unidades
UTF-16, contrasta normalizaciones, conserva intervalos y genera informes.
El inventario y los informes se reproducen en una ubicación nueva.

## Diferencias entre representación y significado

La comparación histórica de los 11,340 bloques físicos no vacíos reproduce
45,360 normalizaciones sin discrepancias. Python usa Unicode 15.1, ICU 16.0.
U+1CCF0 permanece igual en Python pero pasa a `0` en ICU NFKC y NFKD. El
motor, versión y forma son parte de la identidad derivada. No reemplazar
el normalizador Python ni modificar el documento original.

BreakIterator reconstruye el texto controlado y conserva desplazamientos
UTF-16. En ese ejemplo, sus cuatro segmentos de palabra con estado 200
coinciden con las cuatro palabras del tokenizador Python; también devuelve
espacios y signos. No son tokenizadores equivalentes en general. Para las
tres modalidades se solicitó `es_MX` y se resolvió locale válido `es` con
`U_USING_DEFAULT_WARNING`. No equivale a cualificación dialectal integral.

UnicodeSet Latin reconoce ñ y excluye а cirílica y el emoji; Script devuelve
Latin, Cyrillic y Common. Un sistema de escritura no determina idioma.
SpoofChecker distingue `paypal`/`pаypal` (2) de `casa`/`perro` (0); una
coincidencia es una alerta, no evidencia de equivalencia conceptual.
Transliterar `México, niño, café` produce `Mexico, nino, cafe`; es una
transformación potencialmente destructiva, nunca una autocorrección.
StringSearch con colación primaria localiza `canción` buscando `cancion`:
UTF-16 [7,14), Python [6,13) sobre `😀 Una canción mexicana`.
No se acredita equivalencia semántica ni búsqueda exacta bajo colación
primaria. Los controles no cubren todos los idiomas, reglas o confusables.

## Implementación justificada y TDD

`src/normalization/unicode.py::utf16_span(text, start, end)` devuelve
intervalos semiabiertos en puntos de código Python sobre el mismo texto
original. Acepta intervalos vacíos y NUL, rechaza índices no enteros exactos
(incluido bool), límites invertidos o fuera de rango, cortes de pares
sustitutos y puntos de código sustitutos aislados. No normaliza el texto,
no traduce coordenadas de otra representación y no autoriza una revisión.
La función crea un mapa temporal lineal; no se cualifica rendimiento de
consultas repetidas sobre libros completos. El consumidor experimental
comprueba reconstrucción íntegra por modalidad y el fragmento de búsqueda.
El contrato TDD conserva 10 fallas de comportamiento RED, 13 pruebas GREEN
y REFACTOR y huellas previas a cada ejecución. Los controles C y C++ son
instrumentos de caracterización; no se promueven a `src/`.

## Disposición

| Capacidad | Decisión |
|---|---|
| Normalización Python | Conservar como motor productivo actual. |
| Normalizer2 | Reutilizar para contraste; diferir binding productivo. |
| UTF-16 a puntos de código | Mejorar módulo existente con TDD. |
| BreakIterator | Candidato para límites; no sustituir tokenizador. |
| UnicodeSet, Script | Candidatos para alertas de escritura. |
| Locales | Registrar solicitud, resolución y advertencias. |
| SpoofChecker | Candidato para detección, no sustitución. |
| StringSearch | Candidato para recuperación auxiliar, no significado. |
| Transliteración | Diferir como transformación productiva. |
| UnicodeString | Control de representación, sin nuevo binding. |

La decisión de diferir bindings evita duplicidad hasta demostrar una
necesidad productiva específica. La cualificación es limitada y provisional;
WP06-07 y WP11 deben revisar la integración e independencia. Se mantienen
las limitaciones heredadas de Hunspell y de los intentos históricos P111/P503.
