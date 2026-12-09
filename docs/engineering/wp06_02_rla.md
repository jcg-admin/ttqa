# WP06-02 — RLA-ES y compatibilidad C17

Autoridad: WP06-L02 y WP06-L03 de `linguistic_capabilities_plan.md`.
La fuente es `resources/rla-es-master.zip`, anclada en el manifiesto de
WP06-01 y conciliada con la copia externa. La configuración histórica declara
CORRECTOR 2.9, SEPARACION 5.0 y SINONIMOS 24/02/2013; no acredita un commit o
una etiqueta upstream concreta. Los originales no se modificaron.

## Contratos recuperados y decisiones

| Recurso | Entrada y salida | Dependencias, errores y disposición |
|---|---|---|
| `convertir.c` | stdin, palabras por línea; stdout, diccionario personal versión 6, encabezado de 11 bytes y registros de longitud de dos bytes | stdio, stdlib, string; tamaño fijo, suposición LF, representación nativa de int. Reporta algunas fallas de escritura, no todas. Diferir: no es formato Hunspell. |
| `convertir2.c` | stdin texto; stdout `OOoUserDict1`, `lang`, `type`, `---` y palabras | stdio, stdlib, string; tamaño fijo y suposición LF; encabezado y escritura de LF sin comprobar. Diferir. |
| `extraer.c` | stdin diccionario personal 6/7, stdout líneas | stdio, stdlib; `strncmp` sin string.h; lectura parcial, identificación débil del encabezado, duplicación por feof, seek sobre stdin; errores reportados de encabezado corto y ausencia de registros. Diferir. |
| `separar.c` | stdin texto, stdout fragmentos | stdio, stdlib, string; delimitadores en bytes, no Unicode, líneas limitadas. Reutilizar el tokenizador Unicode de TTQA, no este programa. |
| `make_dict.sh` | fuentes comunes RAE/noRAE, topónimos, variantes, afijos, configuración; genera .aff/.dic y paquetes | Bash, locale, sort, wc, cut, cat, grep, find, sed, mktemp y herramientas de empaquetado; opciones interactivas, operaciones git y publicación. Reutilizar el conocimiento de su etapa léxica; diferir el publicador completo. |
| `remover_comentarios.sh` | stdin con comentarios, stdout sin comentarios y con espacios reducidos | Bash y sed; una línea con # sin espacio puede desaparecer completa. Reutilización acotada a fuentes de RLA verificadas. |
| `merge_dic.sh` | varios diccionarios personales; salida personal versión 7 o 6 | Bash, GCC, expr, mktemp, sort, conversores y extractor; rutas sin comillas, no comprueba todos los estados de procesos; deduplicación puede ocultar el defecto de EOF. Diferir. |
| `autogen.sh` | generador Aspell y recursos históricos | /bin/sh con pushd/popd, Perl, make, unzip, rutas y artefactos históricos; no ejecutado. Diferir. |
| `build_hyph_dic.sh` | patrones TeX remotos, conversión a Hyphen y pruebas | wget, Perl, sed, tr, Python; descarga desde master, mutación de archivos. No se ejecutó. Reutilizar datos recuperados y probar el consumidor local. |
| `hyphenate.py` | `hyph_es_test.dic` en cwd; separación de palabras | Python, re, patrones procesados; siete ejemplos originales satisfactorios, no califica todo es-MX. Candidato para reconstrucción documental. |
| `checkThesaurus.php` | archivos .dat/.idx, produce .new | PHP, codificación ISO-8859-1 declarada; nombres por defecto no coinciden con los recursos recuperados, no ejecutado. Diferir hasta necesidad demostrada. |

## Compilación y caracterización

- 32 compilaciones (4 fuentes, 2 compiladores, 2 estándares, 2 políticas).
  26 terminaciones cero, seis errores de `extraer.c`. GNU89 ordinario permite
  su compilación con advertencias; GNU89 estricto no. `-include string.h`
  bajo C17 confirma la causa de la declaración ausente sin modificar fuente.
  No elimina advertencias restantes ni los defectos de comportamiento.
- 43 ejecuciones con datos acotados: 41 terminaciones cero y dos no cero.
  El código de salida cero no implica corrección: pérdida de caracteres,
  fragmentación, repetición EOF, encabezado inválido aceptado, lectura parcial
  y UTF-8 inválido se observaron. No se ejecutó una búsqueda exhaustiva de
  errores de memoria ni un análisis de seguridad general de los programas.
- Compilación adicional con GCC `-fanalyzer -c`: cuatro objetos temporales;
  diagnósticos preservados. No constituye garantía de seguridad.
- Formato binario observado en host little endian e int de cuatro bytes.
  No se calificaron otros ABI, sistemas ni entrada arbitraria.
- 5 scripts Bash pasaron `bash -n`; no equivale a ejecutar sus flujos.

## Etapa léxica regional

`replay_rla_generator.py` reproduce el segmento de `make_dict.sh` que limpia
los afijos regionales, concatena seis grupos de fuentes, filtra comentarios,
ordena y escribe el número de registros. El limpiador original se verifica
contra el archivo anclado. El reproductor se limita a la población recuperada
es_MX; rechaza grupos ausentes en vez de usar el fallback de todas las regiones.
El archivo de entrada debe estar previamente verificado por identidad externa;
no es una interfaz para ejecutar scripts de archivos ZIP arbitrarios.

El entorno solo ofrece C, C.utf8 y POSIX. Se usa C.utf8 de forma explícita.
Se recuperan 69 fuentes, 62,241 líneas después del limpiador y 59,411 líneas
únicas (2,830 ocurrencias eliminadas). `.aff` y `.dic` se conservan como
experimento, sin cambiar las tres variantes activas. El adaptador Hunspell
existente carga el par y reconoce tres de cinco consultas; `interoperabilidad`
y `zzqzxq` no se reconocen. Esto no cualifica morfología, calidad semántica ni
reproducibilidad de una publicación upstream con otro locale.

Se comprobó la reproducción exacta de los tres artefactos generados. Las
comparaciones con las otras variantes conservan poblaciones originales y
ambas diferencias de conjuntos. No se interpreta igualdad de líneas como
igualdad de lemas ni adecuación lingüística.

El código de investigación nuevo permanece en `tools/research/`. La selección
regional y el rechazo de un limpiador sustituido se verificaron por TDD.
No existe una necesidad actual de corregir o portar los conversores C; por ello
no se incorpora ninguna adaptación C ni se modifica `src/`.

## Licencias y datos

El proyecto declara licencias disjuntas GPL 3+, LGPL 3+ o MPL 1.1+ y tesauro
LGPL 2.1. Las cabeceras de `convertir.c`, `convertir2.c`, `separar.c` declaran
GPLv3; `extraer.c`, `merge_dic.sh` y el limpiador declaran GNU GPL sin versión
en sus comentarios. No se infiere una licencia distinta para dichas fuentes.
El código de `hyphenate.py` declara dominio público en su docstring y los
patrones incluyen avisos propios. Los datos derivados conservan procedencia;
la revisión legal de distribución queda abierta. El ZIP original contiene
las declaraciones y textos completos de licencia.

El censo identifica 642 miembros regulares. 614 admiten decodificación UTF-8
estricta; los otros 28 son 25 PNG y tres archivos del tesauro/herramienta. La
prueba de decodificación no es un detector universal de codificación. El PHP
y los recursos del tesauro declaran ISO-8859-1; se preservan sus bytes.

## Evidencias y continuidad

`evidence/engineering/wp06_02/`: censo, fuentes, anclas, compilaciones,
fixtures, logs, comparación léxica, matriz de decisiones y aceptación,
auditoría E10, regresión y preservación. El original y las variantes activas
no se modificaron. El siguiente subpaquete es WP06-03 (WP06-L04).
PC03 permanece abierto y no se acepta ninguna traducción.
