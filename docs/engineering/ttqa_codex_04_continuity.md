# TTQA-CODEX-04 · Operación local

El checkout es el único árbol de desarrollo. La extracción CP14 de
referencia y su TAR.XZ autenticado se conservan como antecedentes.
Las exclusiones de Git preservan los archivos en el área de trabajo privada.
El manifiesto CP14 sigue identificando la entrega histórica. Use el manifiesto
de recuperación CODEX-04 para identificar el estado consolidado.

## Instalación y verificación

Desde el checkout, use un directorio de estado separado, previamente creado:

```sh
tools/cloud/setup.sh "$ttqa_state"
tools/cloud/verify.sh "$ttqa_state"
tools/cloud/verify-cc12.sh "$ttqa_state"
"$ttqa_state/venv/bin/python" -B -m tools.qualification.replay_wp05_03 "$ttqa_output"
```

El último comando exige un directorio de salida nuevo. Los controles de
ejecución no usan GitHub. La instalación obtiene distribuciones de PyPI
verificadas por el lock y DEB de Debian verificados por el inventario firmado
en CODEX-03. Python 3.13.5, pytest 9.2.0 y Clang 19.1.7 son las versiones
verificadas en Cloud. La evidencia recuperada de CP14 identifica Swift
Clang 17.0.0, pero no establece un pin histórico para pytest. El lock
conserva las versiones ya cualificadas en CODEX-03.

El proveedor PocketSphinx admite una opción explícita del consumidor,
seguida de `TTQA_POCKETSPHINX_MODEL` y la ruta Debian histórica.
Las once identidades R01 se comprueban en todos los casos. Una ubicación
configurada e inválida produce error, sin recurrir a otra. El entorno
extrae una sola copia del paquete Debian y no requiere PRoot para ejecución.
El registro CODEX-03 preserva los fallos de segmentación que ocurrieron
bajo PRoot. No se estableció una causa más específica.

## Recuperación y Git

Verifique el SHA-256 del punto privado y extraiga en un directorio nuevo.
Coteje el manifiesto del punto antes de usar los archivos. El árbol recuperado
incluye incluso los insumos que Git excluye. Use el expediente CP14 original
para cotejar revisiones y recuperar los bytes históricos de los archivos
actualizados. Custodie ambos expedientes en privado.

Use la propuesta de mensaje y la lista por hash de rutas candidatas.
La revisión de contenido de la migración es un inventario técnico por archivo,
no una autorización de divulgación. El índice Git queda vacío hasta la
autorización del primer commit. D01–D05, CR-0001, plan 1.1.0 y autoridad
sustitutiva quedan pendientes. WP06-07 sigue abierto y WP07 queda pendiente.
