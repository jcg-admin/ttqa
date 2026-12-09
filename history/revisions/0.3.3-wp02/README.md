# TTQA — punto de recuperación 0.3.3-wp02

Objetivo de la implementación: 0.3.4. WP01 recuperó la línea base y WP02
realizó el censo estructural. El próximo paquete es WP03 — E10 y TDD.
No existe aún una promoción de código a `src/` en este expediente.

## Recuperación

1. Verificar `manifest.json` con la utilidad de publicación o `tools/verify.py`.
2. Leer `checkpoint.json` y `.agents/README.md`.
3. Consultar `.agents/workspace/code-inventory/` y
   `docs/reports/code_inventory_wp02.md`.
4. Revisar `evidence/engineering/code_inventory/summary.json`, `disposition.json`
   y `symbol_disposition.json` antes de elegir mecanismos para WP05.
5. No modificar traducciones, veredictos, PT05, PC03 ni memoria aceptada por la
   reorganización. WP03 es la siguiente frontera, no un cierre metodológico.

## Reproducción

Desde la raíz, `python -m unittest discover -s tests/inspection -v`.
Para reproducir el censo congelado, usar el ZIP WP01 publicado como entrada:
`python -m tools.inspection.inventory_runner PARENT.zip NEW_OUTPUT_DIR`.
El directorio de salida debe ser nuevo. El ZIP padre no se vuelve a anidar.

Los 23 resultados del censo se reprodujeron byte por byte después del refactor.
Los registros históricos se conservan; sus pruebas funcionales no se
reejecutaron durante WP02. Las copias externas de publicaciones anteriores
mantienen sus identidades en `history/releases.json`.
