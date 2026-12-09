# WP05-03 — Generalización de Hunspell y auditoría ortográfica

## Contratos y fuentes

`src/linguistics/hunspell.py` deriva de `tools/hunspell_native.py` (revisión
WP05-02 preservada). La interfaz C utiliza nueve símbolos comprobados de
libhunspell-1.7.so.0, mediante ctypes. Los argumentos de creación son rutas
codificadas para el sistema de archivos; el manejador es opaco; las consultas
se codifican según `Hunspell_get_dic_encoding`. Las listas de cadenas se
copian a Python y se liberan por `Hunspell_free_list` en finally. El manejador
se destruye al cerrar o cuando falla la inicialización posterior a la creación.
El contexto no admite reingreso tras cierre. No se garantiza acceso concurrente,
reentrada concurrente ni seguridad universal ante recursos nativos corruptos.
No se compilaron firmas contra un encabezado de desarrollo. El inventario de
símbolos y las pruebas de operación no equivalen a verificar el ABI completo.

`tokenization.py` recupera el comportamiento histórico y corrige la separación
incorrecta de marcas combinantes: categorías Unicode L y M. Las palabras
conservan sus límites originales, la representación NFC y los intervalos
conservadores de WP05-02. Los límites son puntos de código, no bytes, grafemas
ni coordenadas. No constituye segmentación lingüística universal.

`orthography.py` produce registros históricos (palabra, inicio, fin, estado),
exclusiones literales completas y una cola de sugerencias. No modifica texto,
no aprueba términos ni significado. Las políticas son explícitas. Las rutas se
confinan al árbol y los archivos se verifican por SHA-256; los localizadores
JSON escapan `/` y `~`. La coincidencia de términos es sensible a mayúsculas y
literal, no equivalencia semántica ni normalización de toda la política.

`production/orthography_policy.json` conserva los términos experimentales y los
diez archivos exactos de la auditoría histórica. Es particular del BABOK y se
trasladará a su proyecto en WP08. No selecciona silenciosamente revisiones
nuevas. El consumidor `tools/qualify_es_mx.py` utiliza esa política explícita;
`tools/hunspell_native.py` reexporta el adaptador canónico. Los originales de
ambos consumidores se preservan en `history/revisions/0.3.3-wp05-02/`.
El punto de entrada activo es `tools.qualification.replay_wp05_03`, que crea
un directorio nuevo y no depende de la publicación 0.3.0. La prueba histórica
`test_parent` sí verifica ese ZIP externo; no es dependencia activa.

## Evidencia y TDD

- 81 pruebas de línea base antes de modificar código; se recuperaron la
  caracterización y el RED interrumpido (10 fallas, 2 satisfactorias).
- GREEN: 12 pruebas. Ciclo adicional de política: RED 2 fallas (términos
  inválidos y escape de punteros JSON), 2 satisfechas; GREEN 4 satisfechas.
- La extracción de `audit_files` y su control inicial de identidad se
  comprobaron por paridad histórica antes de añadir pruebas explícitas de
  identidad y confinamiento; no se atribuye RED anterior a esas dos pruebas.
- Regresión inicial 1 falla por referencia AST al adaptador anterior; se
  preservó el diagnóstico y se ajustó la prueba al módulo canónico.
- Regresión acumulada 98/98; diez pruebas históricas aparte, 10/10.
- Auditoría íntegra idéntica: 2897 reconocidas, 547 exclusiones, 78 alertas,
  41 formas distintas; 10 archivos, 3522 ocurrencias. Se preserva el informe.
- Tres diccionarios: 82/84 controles esperados; 28, 27 y 27 satisfechos.
  Dos diferencias históricas (interoperabilidad) se mantienen. Nueve casos
  de generación morfológica con listas vacías; no cualificada.
- Pruebas de liberación ante error de decodificación mediante biblioteca
  simulada, cierre repetido y cierre ante excepción con biblioteca real.
  No se midieron fugas exhaustivamente ni se ejecutaron sanitizadores nuevos.
- Las fuentes de coordinación se verifican por ejecución integrada, no TDD
  exhaustivo. Promoción provisional hasta WP11. PC03 y memoria sin cambios.

## WP06: continuidad lingüística

Investigar los campos morfológicos y reglas de afijos antes de afirmar la
causa de la generación vacía. Diferenciar raíces propuestas, análisis de
formas, flexión y semántica. Caracterizar las herramientas RLA-ES y la
incompatibilidad C17 de extraer.c; preservar las distribuciones originales.
Cualquier capacidad faltante justificada, en Python o C, requiere TDD.
Conservar procedencia y restricciones de licencias; no aprobar redistribución.

## Reproducción

Desde una extracción nueva, con dependencias y libhunspell 1.7 disponibles:

```bash
python -B -m pytest -q -p no:cacheprovider tests
python -B -m tools.qualification.replay_wp05_03 /ruta/nueva/resultados
```

Los resultados se comparan con `evidence/orthographic_audit.json` y
`evidence/qualification.json`. No es necesario el ZIP 0.3.0 para reproducirlos.
