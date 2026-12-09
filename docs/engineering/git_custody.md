# Git y custodia de recursos TTQA

Git conserva código, fixtures sintéticos, autoridades, registros, evidencia
TDD y revisiones. El PDF BABOK, sus extractos, sus traducciones, intercambios
con contenido fuente y los diccionarios de terceros quedan en custodia.
Los índices firmados Debian se recuperan de su fuente. Las identidades
publicadas de los paquetes están en `tools/cloud/debian-amd64.tsv`.

El manifiesto raíz identifica el árbol operativo, incluidas las rutas
privadas. `evidence/engineering/resume/custody.json` identifica los archivos
externos al árbol Git. Para restaurarlos, use la copia privada verificada
TTQA-CODEX-05, coteje tamaño y SHA-256 y reponga cada archivo en su ruta,
sin sobrescribir un archivo con huella distinta. Compruebe los contratos del
fixture y del recurso al ejecutar las pruebas. El repositorio por sí solo
carece de varios insumos necesarios para la regresión íntegra.

TTQA-CODEX-05 se conserva como ancla de recuperación privada. Las
modificaciones propias posteriores se conservan en Git. Antes de sincronizar
con el remoto, compruebe que sea privado y que el contenido que se vaya a
almacenar esté autorizado.
