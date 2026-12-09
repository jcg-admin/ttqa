# WP06-05 — Cualificación acotada de eSpeak

## Autoridad y alcance

WP06-L06, sin modificar PC03 ni las traducciones. Se conserva el motor
histórico eSpeak 1.48.15, no eSpeak NG. Los controles se ejecutan en un
proceso dedicado; no se incorpora una dependencia fonética productiva.

## Fuente y contratos

Paquete fuente Debian 1.48.15+dfsg-3, binario +b2. Consulta documental:
- https://sources.debian.org/src/espeak/1.48.15%2Bdfsg-3/src/speak_lib.h
- https://sources.debian.org/src/espeak/1.48.15%2Bdfsg-3/src/speak_lib.cpp
- https://sources.debian.org/src/espeak/1.48.15%2Bdfsg-3/src/dictionary.cpp
- https://sources.debian.org/src/espeak/1.48.15%2Bdfsg-3/docs/phontab.html

API revisión 10. TextToPhonemes recibe un puntero mutable al cursor del
texto y devuelve una cláusula; copiar el resultado antes de otra llamada.
ListVoices devuelve una lista de punteros terminada en NULL, propiedad
del motor. No liberar individualmente ni retener los punteros. La síntesis
síncrona copia muestras durante el callback; eventos opacos no utilizados.
Initialize devuelve frecuencia; SetVoiceByName, Synth, Synchronize y
Terminate devuelven códigos de estado. No se garantiza concurrencia ni
reinicialización repetida en un mismo proceso. No se recuperó el encabezado
como archivo: ausencia local y fallo de resolución DNS al descargarlo.
Las firmas ejercitadas se contrastaron documentalmente, no mediante un
programa compilado contra el encabezado instalado.

## Recursos y resultados

275 archivos coinciden con WP06-01. Se inventarían las directivas de voces,
variantes y MBROLA. Los 71 archivos *_dict tienen cabecera consistente
con 1024 cubetas y desplazamiento de reglas dentro del archivo. El código
de LoadDictionary interpreta el primer entero como número de cubetas y
el segundo como desplazamiento, aunque su comentario local invierte ambos.
No se implementa un parser de reglas binarias. Las tablas phontab,
phonindex, phondata, intonations y phondata-manifest son datos compilados;
este último identifica segmentos espectrales, ondas y envolventes. No se
reconstruyen las fuentes de reglas ni los datos fonéticos originales.
Se conservan trazas -X para observar reglas aplicadas por el propio motor.
Los archivos de voces es-la y mb-mx1/2 no prueban disponibilidad acústica
mexicana. es-la declara es-mx con prioridad 6. MBROLA no está instalado.
El CLI acepta es-mx, pero SetVoiceByName devuelve -1 para ese nombre.
No se atribuye identidad exacta a la voz seleccionada por el CLI.

60 consultas por pares ASCII/IPA (20 textos por 3 voces satisfactorias),
selecciones negativas es-mx y zz-invalid. Los resultados no son una
validación lingüística independiente. Se reproducen 75 voces, la IPA
histórica de computadora y tres WAV exactos. La comparación entre es y
es-la, y entre español e inglés, demuestra dependencia de la voz.

## Decisión y TDD

Reutilizar interfaces existentes como controles experimentales. La llamada
histórica única pierde cláusulas. collect_phonemes verifica progreso y
límites del cursor, copia resultados, rechaza NUL y resultados nulos.
Ocho pruebas, siete fallas RED, ocho GREEN y ocho REFACTOR. El consumidor
real procesa tres cláusulas. No se promueve un binding productivo ni C nuevo.
Diferir similitud fonética y audio hasta demostrar una necesidad de TTQA.
WP06-06 podrá contrastar representación IPA con diccionario PocketSphinx,
sin asumir equivalencia fonética ni semántica.

## Límites

Sin árbol fuente completo, recompilación de diccionarios, sanitizadores,
pruebas exhaustivas de memoria o validación humana de pronunciación.
No se redistribuyen los 275 archivos instalados; se conservan identidades,
directivas y metadatos de licencia ya recuperados. E10 está limitado al
inspector estático disponible. Los originales GI05 permanecen intactos.
