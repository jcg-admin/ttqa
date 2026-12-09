# Propuesta del primer commit de TTQA

Mensaje propuesto: `Import verified TTQA checkpoint 0014 and Cloud qualification`.
Rama propuesta: `main`. El remoto `jcg-admin/ttqa` es público y no tiene refs.
La propuesta conserva la versión de producto observada en CP14 y su objetivo
0.3.4. El informe EXEC-04 y la sección correspondiente de checkpoint.json
prevalecen al interpretar el README histórico. WP06-07 sigue abierto.
No se aprueban D01–D05, CR-0001, plan 1.1.0 ni autoridad sustitutiva.

## Árbol y distribución

`disposition.csv` clasifica los 3,122 archivos por ruta, tamaño, SHA-256,
naturaleza, formato, tamaño >= 1 MiB y destino. La lista candidata contiene
fuentes, pruebas Python, herramientas, documentación, autoridades .agents y
metadatos de configuración. Requiere revisión de divulgación por archivo,
incluidos ejemplos, citas, fixtures y artefactos de terceros dentro de código
y documentación. El candidato está en el checkout local, sin preparar en
el índice. `proposed-files.sha256` identifica ese árbol propuesto.

El expediente autenticado conserva las fuentes sujetas a derechos, derivados,
traducciones, candidatos, memoria, fixtures, intercambio, revisiones históricas,
evidencias, inventarios y recursos externos. El TAR.XZ original, con el SHA-256
del encargo, es la unidad de recuperación integral. Conservarlo en custodia
privada con acceso autorizado, junto con este inventario. Antes de comprometer
Git, revisar la lista exacta, acordar la custodia duradera y la identidad del
autor. Los recursos estándar excluidos por R01 se recuperan por identidad.
El commit público propuesto requiere un CP14 privado para la regresión íntegra.

## Reproducción

Sobre Debian 13 amd64, desde un estado privado fuera de Git, ejecutar
`/workspace/ttqa/tools/cloud/setup.sh /workspace/scratch/ttqa-codex-03`.
Usa Python 3.13.5, uv, el lock de los 29 paquetes observados y los paquetes
Debian fijados por versión, arquitectura y hash. Los hashes de los DEB
proceden del InRelease autenticado de trixie y su Packages.xz. Esos metadatos
y las entradas consultadas se conservan en `../debian/`. Ningún DEB se instala
globalmente. El modelo de PocketSphinx se extrae a un único destino local.
`resolve_model` valida sus once identidades ancladas en CP14.

Ejecutar `tools/cloud/verify.sh RUTA_CP14 DIRECTORIO_DE_ESTADO`.
La ruta CP14 corresponde al árbol completo verificado fuera de Git.
Usar el Clang 19.1.7 distribuido por Debian trixie para los dos casos que
requieren Clang. La evidencia anterior registra Swift Clang 17.0.0; la
compatibilidad de la alternativa se comprueba con las mismas pruebas.
PRoot presenta la ruta canónica del modelo únicamente a las ocho pruebas
que la exigen. La ejecución monolítica bajo PRoot produjo un fallo de
segmentación; el ejecutor separa conjuntos disjuntos y conserva sus contratos.

Desde el árbol CP14, ejecutar también
`DIRECTORIO_DE_ESTADO/venv/bin/python -B -m tools.qualification.replay_wp05_03 RUTA_NUEVA`
para comprobar la igualdad estructurada de la auditoría y cualificación.

## Evidencia y estado

`../pytest-native.log` y `../pytest-pocketsphinx.log` registran 398 + 8
pruebas y seis subtests, sin fallos ni omisiones, con una advertencia esperada.
`../replay/summary.json` registra igualdad estructurada de ambas salidas y
78 alertas. CP14 conserva nueve PC03 abiertos y memoria aceptada vacía.
`../cc12/verification.log` registra la prueba de las nueve interfaces.
La matriz del candidato aplica la evidencia únicamente a CC12.
