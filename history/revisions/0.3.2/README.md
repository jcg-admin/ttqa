# TTQA 0.3.2 — Consolidación de expedientes

Corrección exclusivamente documental y de empaquetado. No ejecuta una nueva
traducción ni modifica los resultados semánticos, ortográficos o estructurales.
No requiere GitHub, Codex ni Work.

## Recuperación

1. Verificar el ZIP con `python tools/consolidate_archives.py verify RUTA_ZIP`.
2. Consultar `checkpoint.json` y `docs/packaging_policy.md`.
3. Consultar `production/`, `inventory/`, `exchange_030/`, `resources/` y
   `workspace/` directamente desde la raíz. No se necesita extraer un ZIP
   histórico para acceder a estas rutas.
4. Consultar `evidence/consolidation_provenance.json` para conocer la revisión
   y huella exacta de cada archivo original.

Se conservan 514 páginas inventariadas, 11,340 bloques físicos, nueve unidades
piloto provisionales, el candidato de diez páginas del capítulo 1 y la
cualificación ortográfica es-MX de 0.3.1. PC03 sigue abierto para las nueve
unidades; la memoria aceptada sigue vacía. Las 78 alertas ortográficas requieren
revisión contextual. El estado semántico no cambia.

Los archivos de intercambio están separados de la evidencia del productor.
Para una evaluación separada, entregar exclusivamente el expediente de
intercambio pertinente, no este paquete acumulativo.

Los expedientes originales se mantienen byte por byte en `history/`. Las
versiones desplazadas de archivos con la misma ruta quedan directamente
accesibles en `history/revisions/`. Los manifiestos y puntos de recuperación
anteriores también se conservan allí. Los scripts históricos se preservan,
pero no se vuelven a ejecutar sobre el estado vigente sin revisar sus rutas,
responsabilidades y salidas. Algunos usan rutas o versiones anteriores.

## Reproducción de esta consolidación

```sh
python tools/consolidate_archives.py build --source-dir history --output ../ttqa-production-0.3.2.zip
python tools/consolidate_archives.py verify ../ttqa-production-0.3.2.zip
```

Ejecutar desde el directorio extraído. Los cuatro ZIP históricos y el código
fuente necesario para esta corrección están incluidos. No se requiere red.
