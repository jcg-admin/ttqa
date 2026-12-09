# TTQA — 0.3.3-wp05-01

Punto de recuperación para 0.3.4. WP01–WP04 publicados; primer hito WP05 completado con alcance limitado. Los mecanismos de persistencia en `src/` tienen promoción provisional; el siguiente hito es WP05-02, normalización Unicode.

- `docs/engineering/wp05_01_persistence.md`: contratos, consumidores y limitaciones.
- `evidence/engineering/wp05_01/`: caracterización, auditoría y disposición.
- `evidence/engineering/tdd/wp05_persistence/`: evidencia RED/GREEN/REFACTOR.
- `checkpoint.json`: continuidad; PC03 abierto; memoria aceptada vacía.
- `docs/utilities/catalog.json`: 97 fichas recuperadas sin cambios.

Reproducción desde la raíz en una extracción nueva:

```bash
python -B -m pytest -q -p no:cacheprovider tests/inspection tests/qualification tests/persistence
python -B -O -m unittest discover -s tests/persistence -p test_persistence.py
python -B tools/verify.py /path/to/release.zip
```

No se incluyen publicaciones acumulativas anteriores. Los datos del BABOK y las autoridades metodológicas se preservan.
