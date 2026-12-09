# WP05-01 — Integridad y persistencia reutilizables

## Contratos

- `src.persistence.integrity.digest(data)`: SHA-256 de bytes exactos; se conserva el contrato histórico. `file_digest(path, chunk_size=1048576)`: archivo regular esperado, lectura por bloques, tamaño entero positivo, errores de E/S propagados.
- `src.persistence.json_io.read_json(path)`: UTF-8, rechaza claves duplicadas y constantes no finitas. `write_json(path, value, overwrite=False)`: UTF-8, dos espacios, caracteres no ASCII conservados, salto final; no crea directorios; no sobrescribe de manera predeterminada. Serializa antes de abrir el destino. No garantiza atomicidad ni durabilidad ante una falla de E/S, ni sincronización concurrente; las revisiones autorizadas deben preservarse antes de usar `overwrite=True`.
- `src.persistence.manifest.manifest_records(root)`: inventario de archivos regulares, excluye únicamente el manifiesto raíz. `verify_manifest(source)`: acepta directorio, ruta ZIP o bytes ZIP, retorna `verified`, `members`, `status`; rechaza cobertura, rutas, duplicados, enlaces simbólicos y huellas incompatibles. Conserva manifiestos históricos sin campo `algorithm` mediante SHA-256 implícito. Las excepciones de E/S y ZIP inválido pueden propagarse. El contrato acepta ZIP acumulativos sin entradas explícitas de directorio. El verificador no es un extractor ni un analizador de archivos arbitrarios no confiables con límites de descompresión; tampoco garantiza una instantánea atómica si otro proceso modifica archivos durante la inspección.

## Consumidores

- `tools/verify.py`: mantiene CLI directa y forma del resultado; errores explícitos en lugar de `assert`.
- `tools/inspection/code_inventory.py`: importa `digest`; `verify_manifest(data)` conserva retorno entero mediante adaptador. El reconocimiento de directorios de archivos comprimidos permanece separado por tener un contrato diferente.
- `tools/inspection/publication.py`: importa inventario canónico, usa JSON canónico y conserva interfaz de publicación. La operación de preservación histórica no se rediseñó en este hito.
- `tools/qualification/review_wp04_publication.py`: conserva contrato de reemplazo explícito para revisión WP04 y delega lectura/escritura a `src`.

El código histórico de cada consumidor está preservado en `history/revisions/0.3.3-wp04/`. Las demás funciones repetidas permanecen pendientes de migración individual; no se considera completada la eliminación de duplicaciones.

## Verificación

Tres pruebas de caracterización ejecutadas sobre los consumidores anteriores, 13 pruebas RED por comportamiento ausente, 13 GREEN, 62 regresiones después de conectar consumidores, 13 controles bajo Python optimizado. La evidencia de las etapas y sus huellas se conserva en `evidence/engineering/tdd/wp05_persistence/`; las huellas de la caracterización se vinculan a los originales conservados. La comprobación de estilo local tiene alcance parcial. No se declara cualificación de todos los casos adversos ni conformidad integral con PEP 8/257.

Promoción provisional de tres módulos a `src/`, pendiente de WP11. No cambia PC03 ni la memoria aceptada. La validación con proyectos completos, generalización de las demás responsabilidades y migración global de datos siguen pendientes.

## Secuencia restante de WP05

WP05-02 normalización Unicode; WP05-03 Hunspell y auditoría; WP05-04 extracción e inventario; WP05-05 terminología, contexto y validación; WP05-06 evaluación e intercambio; WP05-07 continuidad; WP05 cierre integrado. Publicar cada hito antes de continuar.
