# TTQA 0.3.1 — Integración ortográfica es-MX

Punto de entrada: verificar `manifest.json`, recuperar `history/ttqa-production-0.3.0.zip`, leer `docs/instruction_130_crosswalk.md`, `workspace/assignment.json` y `checkpoint.json`.

Recursos de entrada: tres archivos adjuntos originales en `resources/`; tres parejas .aff/.dic extraídas de miembros explícitos. No se ejecutó código incluido en los adjuntos ni se reconstruyó RLA-ES. La distribución ampliada se selecciona provisionalmente por la prueba focalizada de 28 casos; no se acredita superioridad estadística general.

## Reproducción

Requiere Python 3 y `libhunspell-1.7.so.0` resoluble mediante ctypes. No requiere acceso a red, npm ni LibreOffice.

```sh
python tools/qualify_es_mx.py
python -m unittest discover -s tools -p 'test_*.py' -v
python tools/update_records.py
python tools/finalize.py
```

El auditor conserva las posiciones y huellas de cada campo candidato. Examina las revisiones vigentes de nueve unidades y los diez textos de destino del capítulo 1; existe solapamiento, por tanto las ocurrencias no representan palabras únicas del libro. Se omite el campo redundante integrated_target del índice; las partes target se inspeccionan. Las coincidencias de nombres formales se excluyen solo como regla experimental; pueden requerir revisión contextual. Los candidatos no se corrigen automáticamente. El conjunto de alertas no equivale a errores comprobados. No se acepta ninguna traducción nueva ni se cierra PC03.

Las 56 fichas técnicas se mantienen. Los archivos históricos y recursos originales se conservan en los ZIP/TAR correspondientes. Los archivos de licencia permanecen en los originales; revisión completa de redistribución pendiente.
