# Clasificación y disposición del código

WP02 es la línea base; consulte `evidence/engineering/code_inventory/disposition.json` y `symbol_disposition.json`. Sus clasificaciones son propuestas estáticas, no equivalencia funcional. Los registros mantienen la ocurrencia, huella, procedencia, evidencia y consumidores candidatos.

- `src/`: mecanismos propios reutilizables con contratos probados.
- `tools/`: investigación, inspección, cualificación y mantenimiento; no duplicar lógica promovida.
- `scripts/`: coordinación y puntos de entrada, con diagnóstico en inglés y estado no cero ante falla.
- `tests/`: pruebas y fixtures con procedencia, contratos y evidencia.
- `projects/`: datos y productos de cada documento; no duplicar código común.
- `history/` y `recovered/`: evidencia y revisiones históricas con disposición; no promover terceros sin revisión.

Estados de madurez: recovered, experimental, functional, qualified_limited, reference_implementation, reusable, deprecated, historical. Distinguir madurez de tipo de archivo. Para cada traslado preserve ruta anterior, SHA-256, consumidores, destino y prueba de correspondencia. La igualdad de AST es un indicio, no una prueba de equivalencia.
