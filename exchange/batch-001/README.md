# Intercambio batch-001

Contratos 0.2.0 y 0.3.0 preservados. `input_manifest.json` vincula nombres de intercambio a rutas canónicas. Ejecutar `python tools/export_exchange.py 0.3.0 /ruta/nueva.zip`. El ZIP exportado contiene exactamente los bytes de los miembros originales, no necesariamente los mismos metadatos ZIP. No incorporar diagnósticos del productor.

## WP05-06

El exportador histórico utiliza las anclas de WP05-05. La recepción requiere
`--anchor` con la huella autorizada del manifiesto, no una huella calculada
sobre la entrada recibida. Use `python -B tools/test_receive.py /ruta/nueva.json`
para reproducir los 14 controles sin sobrescribir resultados anteriores.
`tools/complete.py` corresponde a la reorganización histórica 0.3.3; no
utilizarlo como procedimiento activo de recepción.
