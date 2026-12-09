# WP02 — Censo estructural y clasificación del código

## Alcance y resultados

Se analizaron 468 archivos directos del expediente WP01 y 1,039 miembros
regulares internos (13 contenedores comprimidos, sin incidencias). Se
identificaron 68 ocurrencias de código fuente y 37 de configuración técnica;
105 ocurrencias corresponden a 82 contenidos distintos.

Python: 49 ocurrencias (41 contenidos), 207 funciones, 25 métodos, 3 clases,
397 importaciones y 4,057 llamadas sintácticas; las 49 fuentes se analizaron
sin errores AST. No se declara resolución dinámica. 98 literales de ruta y
145 relacionados con el proyecto son candidatos heurísticos, no dependencias
confirmadas. El censo de C recuperó 7 definiciones en 7 ocurrencias; 6
análisis C17 y 1 GNU89. `extraer.c` requiere revisión por la declaración
faltante de `strncmp`; no se modificó código de terceros.

## Disposición y dependencias

13 grupos de contenido idéntico (23 copias adicionales) y 44 grupos AST de
símbolos iguales; nueve abarcan archivos de contenido diferente. Los
símbolos `digest`, `sha`, `sha256`, lectura/escritura JSON y `require` son
candidatos a caracterización, no equivalencia funcional acreditada.
Se identificaron seis archivos candidatos a reutilización: `tools/verify.py`,
`tools/hunspell_native.py`, `tools/export_exchange.py`, `tools/receive.py`,
`recovered/p24_work_intake_and_evidence/intake/receive_evaluation.py` y
`recovered/ttqa_140_evidence/experiments/resume_pilot.py`. La auditoría
ortográfica, extracción e inventario se investigarán como responsabilidades
extraíbles de los experimentos. No se promovió código durante WP02.

## Evidencia

Los 105 registros tienen disposición; 81 cuentan con referencias históricas
existentes, 24 se sustentan únicamente por identidad e inspección estática.
Las referencias son asociaciones de alcance, no pruebas nuevas. Se identifican
770 llamadas locales candidatas, 64 por importación y 3,223 no resueltas.
Las 24 pruebas de inspección/publicación pasan. Los 23 informes del censo se
reprodujeron byte por byte después del refactor.

## Límites

No se importaron ni ejecutaron los módulos históricos. Las fuentes no
Python/C y los archivos de configuración se inventariaron; su análisis
semántico completo no es parte de este resultado. No se inspeccionaron
fragmentos de código en Markdown ni ZIP externos de versiones antiguas.
La clasificación de símbolos hereda inicialmente el análisis del archivo;
requiere caracterización individual en WP05. La prueba C es sintáctica,
no prueba de enlace, ejecución ni seguridad de memoria. No se afirma
certificación integral PEP 8/257 ni evaluación independiente.

## Continuidad

WP03 formalizará E10, TDD y desarrollo C; WP05 seleccionará y caracterizará
mecanismos antes de promoverlos. PC03 y la memoria aceptada permanecen sin
modificación. Este expediente es acumulativo y no anida el ZIP de WP01.
