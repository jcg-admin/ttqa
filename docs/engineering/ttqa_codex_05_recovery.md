# Recuperación y primer commit · TTQA-CODEX-05

La autoridad operativa es el checkout vigente. El manifiesto raíz identifica
el árbol integral de recuperación sin metadatos Git. La revisión
`history/revisions/wp06_07_cp14/` conserva las siete versiones CP14
modificadas durante la migración y sus manifiestos y checkpoint de origen.
La revisión `history/revisions/ttqa_codex_04/` conserva el estado previo a
los cambios de CODEX-05. El checkpoint raíz enlaza las evidencias vigentes.

## Recuperación

Verifique el SHA-256 del TAR.XZ privado y extraiga en un directorio nuevo.
Desde allí, ejecute `/usr/bin/python3.13 -B -c 'from pathlib import Path;
from src.persistence.manifest import verify_manifest;
print(verify_manifest(Path.cwd()))'` para verificar cobertura e identidad.

Para reconstruir desde Git, materialice las rutas privadas del manifiesto
que no estén en el candidato. Verifique tamaños y SHA-256 antes de combinar
los conjuntos y compruebe de nuevo el manifiesto raíz. El expediente íntegro
contiene fixtures, fuentes, inventarios, recursos, historial y evidencias.
Custódielo en privado.

Use `tools/cloud/setup.sh ESTADO` para recuperar las versiones y hashes
exactos del lock Python y del inventario Debian. Se comprobó también la
instalación sin red con caché de uv y DEB previamente autenticados.
El modelo R01 se valida contra `evidence/engineering/wp06_06/model_inventory.json`.
En Debian amd64 se requiere la biblioteca Hunspell indicada por
`tools/cloud/verify-cc12.sh` y las bibliotecas de la plataforma. Consulte
el inventario de recursos de CODEX-05 para rutas, versiones y hashes.
Ejecute los verificadores documentados en el checkout reconstruido.

## Versionamiento

Active los hooks locales según [las convenciones](commit_conventions.md).
En un repositorio desechable se comprobó un commit aceptado, el rechazo de
identidades y mensajes inválidos y la lectura posterior de los campos
efectivos. Una configuración de Git que complete datos de autor puede
ocultar que faltó una variable en la invocación original. Por eso se
requiere exportación explícita, control previo y verificación posterior.

La lista por SHA-256 es la propuesta técnica del primer commit. La revisión
por archivo identifica procedencia, contenido, referencias y alertas. Git
por sí solo no permite la regresión completa: requiere los insumos privados
y externos identificados. La propuesta no concede permisos de divulgación.
