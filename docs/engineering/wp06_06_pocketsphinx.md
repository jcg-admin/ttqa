# WP06-06 — PocketSphinx

Se conserva íntegramente el modelo instalado bajo `tools/pocketsphinx/en-us/`,
con el aviso de licencia del paquete. Los 11 archivos y los dos binarios
nativos coinciden con WP06-01. Los archivos del modelo se verificaron contra
los originales; no se copian las bibliotecas ejecutables. El modelo es de
US English (README), no es un modelo es-MX. `feat.params` declara PTM,
25 filtros y frecuencias de 130 a 6800 Hz. El modelo de lenguaje general y
el modelo fonético binario se conservan sin decodificarlos ni reentrenarlos.

Se recuperaron cinco fuentes y evidencias GI05 sin alterar el ZIP original.
Las 346 conversiones históricas IPA–ARPABET coinciden; no se recalculó la
búsqueda de vecinos sobre toda la población. La aproximación descarta marcas
de acentuación y duración y conserva los símbolos desconocidos. No resuelve
significado ni constituye una conversión universal. La nueva puerta de
comparación rechaza idiomas distintos de en y en-US, resultados vacíos o
símbolos desconocidos. Permanece en tools/research, no en src.

Se consultaron 15 entradas por ABI nativo. Se copia el puntero de lookup
antes de liberarlo con ckd_free; el resultado de ps_get_hyp se copia sin
liberarlo individualmente. ps_free libera el decoder. El primer intento
falló por seleccionar un símbolo ausente (__ckd_free__); se preserva su
fuente y registro. No se localizaron encabezados de desarrollo en las rutas
inspeccionadas; no se verificaron firmas contra la fuente exacta ni fugas,
concurrencia o gestión exhaustiva de errores. Las declaraciones ctypes
son experimentales y están restringidas al ABI instalado.

Se generaron seis fixtures WAV con eSpeak (incluido un silencio sintético),
mono PCM de 16 bits, 22050 Hz, y se remuestrearon a 16000 Hz mediante SciPy
resample_poly con razón 320/441, redondeo y saturación int16. Se persistieron
los WAV y PCM. Ninguna de las tres expresiones inglesas coincidió exactamente
con su hipótesis; el silencio no produjo hipótesis. La salida sobre español
y pseudopalabras confirma que la hipótesis no prueba validez léxica. No se
califica precisión poblacional, ni se promueve el reconocimiento a TTQA.

Se ejecutó TDD de la puerta IPA (4 fallas RED, 9 pruebas GREEN y REFACTOR).
Los controles auxiliares se caracterizaron por ejecución, no mediante TDD
exhaustivo. Los registros de regresión interrumpidos se conservan; no se
considera confirmada una ejecución que no incluya su resumen final.
Los 16 módulos funcionales, traducciones, PT05, PC03 y memoria aceptada
permanecen sin modificación. La revisión de redistribución sigue limitada
al aviso de licencia incluido en el paquete y el README original.


## Disposición posterior R01

La copia fue experimental y se conserva en WP06-06, no en el árbol activo R01. Véase `wp06_06_r01_dependencies.md`.
