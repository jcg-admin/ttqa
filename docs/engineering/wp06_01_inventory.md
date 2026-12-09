# WP06-01 — Recuperación de recursos e interfaces

Autoridad: WP06-L01 de `linguistic_capabilities_plan.md`.

Se recuperó el expediente WP05 y se verificó su identidad externa y manifiesto.
Los archivos de entrada del inventario se anclan al manifiesto del padre.
No se volvió a ejecutar el proceso de generación de nombres GI05.

## Poblaciones observadas

- GI05 0.11.7: 128 miembros, 127 entradas verificadas en el manifiesto de
  mapa histórico; 11 fuentes Python/C, seis seleccionadas por su relación
  directa con interfaces nativas. Se registraron 22 referencias históricas a
  recursos, todas coincidentes; algunas son ocurrencias repetidas de una ruta.
- TTQA: 18 fuentes y herramientas de interés; 47 insumos anclados. Se reutilizan
  los censos de WP02 y WP04. La revisión inicial y la final del inventario
  quedan preservadas; no se modifican los mecanismos de `src/`.
- Siete bibliotecas nativas: mismas huellas de binario, versiones de paquete
  y salida de símbolos exportados respecto de WP04. Esto no acredita ABI
  completa ni contratos de memoria.
- RLA-ES: 642 miembros regulares directos; paquete ampliado es-MX: 100;
  paquete npm 2.0.0: 7. Los seis archivos .aff/.dic utilizados por TTQA
  coinciden con miembros de sus archivos originales. No se ejecutaron los
  generadores ni se extrajo contenido desconocido.
- Diccionarios: 66,663, 59,093 y 58,263 entradas declaradas y observadas,
  respectivamente; no equivalen a cantidad de lemas ni de formas válidas.
- 275 archivos de `espeak-data` y 11 del modelo inglés de PocketSphinx:
  coinciden con WP04. No se instaló un modelo español.
- 203 encabezados registrados por el paquete instalado `libicu-dev`.
  No se localizaron `hunspell.h`, `hunspell.hxx`, `speak_lib.h`,
  `pocketsphinx.h` ni `cmd_ln.h` en las raíces inspeccionadas. Las bibliotecas
  de ejecución sí se localizaron. Los compiladores GCC y Clang, y los comandos
  pkg-config, pkgconf, readelf, nm, file, uconv y espeak se localizaron y
  contestaron a las consultas de versión.
- Se preservaron 14 documentos copyright de paquetes instalados; las licencias
  de archivos de recursos originales permanecen dentro de sus contenedores.
  RLA-ES y el ampliado declaran GPL 3+, LGPL 3+ o MPL 1.1+, con una licencia
  particular del diccionario de sinónimos; npm declara GPL-3.0 OR LGPL-3.0 OR
  MPL-1.1. La revisión de condiciones de redistribución no se da por concluida.

## Reproducción y pruebas

`tools/research/gi05_archive.py` valida el manifiesto de mapa sin cambiar el
contenedor histórico. El ancla debe provenir de una identidad autorizada. Se
aplicó TDD a este contrato. La primera formulación de RED sobre-especificaba
mensajes de diagnóstico para dos negativos ya rechazados; se preservó y se
ajustó antes de implementar. La segunda formulación registró tres fallas
reales y cuatro controles satisfactorios; GREEN y REFACTOR pasaron las siete
pruebas. La herramienta es de investigación, no un módulo promovido en `src/`.

```bash
python -B -m tools.research.inventory_wp06_01 \
  --anchors evidence/engineering/wp06_01/anchor_registry.json \
  --output /ruta/nueva/inventory
```

La ruta de la ficha de catálogo original se concilió con su copia histórica
cuando se agregó el suplemento WP06-01. Las 97 fichas permanecen; 17 recibieron
un registro adicional de inventario sin sustituir sus estados anteriores.
La evidencia distingue paquete Debian, paquete fuente registrado, binario,
encabezado, recurso, código histórico, fuente original disponible y licencia.
La ausencia de adquisición de código fuente upstream no se interpreta como
prueba de inexistencia. Los recursos auxiliares Python se localizaron, pero
sus directorios no se inventariaron exhaustivamente en este hito.

## Límites y transición

No se introdujo C nuevo ni binding nuevo; tampoco se reejecutaron las
interfaces nativas históricas específicamente en este inventario. Se conservan
las pruebas históricas y se ejecuta la regresión acumulada. El siguiente hito
es WP06-02, investigación de RLA-ES y reproducción de los diagnósticos C17,
antes de decidir si conviene adaptar alguna herramienta. Los estados
metodológicos siguen intactos.
