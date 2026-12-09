# TTQA — 0.3.3-wp04

Punto de recuperación de la implementación 0.3.4. WP01–WP04 publicados.
Siguiente paquete WP05: generalización incremental de código con TDD.

- `checkpoint.json`: estado recuperable; PC03 permanece abierto.
- `docs/utilities/catalog.json`: 97 fichas; campo `wp04` para estados actuales.
- `evidence/engineering/wp04/`: censo, 25 controles y resultados.
- `docs/engineering/wp06_preparation.md`: preparación lingüística WP06.
- `tools/qualification/`: código utilizado; `tests/qualification/`: pruebas.

Reproducción desde raíz, en directorios nuevos:

```bash
python -B -m tools.qualification.qualify_wp04 /tmp/ttqa-wp04-new
python -B -m tools.qualification.supplement_wp04 /tmp/ttqa-wp04-supplement-new
python -B -m pytest -q -p no:cacheprovider tests/inspection tests/qualification
```

No se promovió código a src ni se alteraron candidatos de traducción.
No se incluye un ZIP acumulativo anterior dentro de esta publicación.
