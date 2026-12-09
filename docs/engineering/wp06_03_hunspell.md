# WP06-03 — Hunspell y morfología es-MX

Estado: cualificación limitada. Autoridad: `linguistic_capabilities_plan.md`, WP06-L04. El objetivo es reutilizar Hunspell para controles auxiliares de texto, no construir un lematizador universal ni resolver significado mediante afijos.

## Evidencia y reproducción

- `evidence/engineering/wp06_03/native/`: binario, símbolos, ELF, paquete, licencia, fuentes GI05 recuperadas y seis resultados ingleses reproducidos. La lista de símbolos no acredita por sí sola ABI. No se localizaron los encabezados de desarrollo en las rutas inspeccionadas. Las consultas a la revisión upstream 1.7.2 y a la fuente Debian exacta no permitieron recuperar sus archivos. El manual y código de master se consultaron como antecedentes, no como prueba de identidad de la versión instalada.
- `morphology/` y `morphology_final/`: 37 consultas por variante, cuatro operaciones, seis ejemplos de generación por variante. Las cuatro parejas de diccionario se preservan sin cambios. Se comparan líneas completas (no lemas), se cuentan grupos y reglas PFX/SFX y se registran campos morfológicos mediante una heurística de campos separados por espacios; no se implementó un parser completo de `.aff/.dic`.
- `factorial.json`: cuatro combinaciones de `po:noun` e `is:plural`, con resultados y archivos de entrada persistidos. Solo la combinación con ambas etiquetas produjo `casas` en este fixture. No es una condición universal de toda generación.
- `orthography_final/`: reproducción exacta de la cualificación y 78 alertas. Las variantes no sustituyen el diccionario ampliado vigente. Las exclusiones de términos técnicos no acreditan corrección semántica.
- `tdd/wp06_hunspell_response` y `tdd/wp06_hunspell_warning` bajo `evidence/engineering/`: dos ciclos. El primero contiene una restricción excesiva al código 2 y fue corregido por el segundo; no eliminar esa evidencia. Los mocks acreditan tratamiento defensivo, no anomalías observadas en Hunspell real. No se añaden símbolos ABI. La lista no nula se libera incluso cuando un elemento es nulo. Un conteo negativo con puntero no nulo no tiene contrato de propiedad comprobado; no liberar arbitrariamente. Sin pruebas exhaustivas de fugas, concurrencia ni corrupción de punteros.

```bash
python -B -m tools.research.inspect_hunspell_wp06 NEW_NATIVE_DIRECTORY
python -B -m tools.research.qualify_morphology NEW_MORPHOLOGY_DIRECTORY
python -B -m tools.qualification.replay_wp05_03 NEW_ORTHOGRAPHY_DIRECTORY
python -B -m pytest -q -p no:cacheprovider tests
```

## Contratos y disposición

| Capacidad | Disposición |
|---|---|
| Reconocimiento y sugerencia | Reutilizar, sin reemplazos automáticos. Código 2 se conserva como reconocido; no se añade un indicador de advertencia público. |
| Análisis y raíces | Reutilizar con alcance limitado: ambigüedad `luces`, formas `fui` y `hizo` no resueltas a sus lemas. |
| Generación | Disponible en fixture etiquetado, 0/24 en cuatro diccionarios reales; diferir generación en producción hasta identificar necesidad y recurso adecuado. |
| `stem2`, `generate2`, `suffix_suggest` | Diferir: no se ha demostrado necesidad, ni cualificado contrato exacto. |
| Mutación de diccionarios y `create_key` | Diferir: no requerida para auditoría de texto; preservar identidades. |
| Diccionario RLA generado | Experimental; no sustituir las variantes anteriores. |
| Regionalismos | Consultas exploratorias, no corpus representativo ni evaluación humana. |

## Fuentes externas consultadas

- https://github.com/hunspell/hunspell/blob/master/man/hunspell.3 (manual upstream actual: campos morfológicos y reconocimiento WARN).
- https://github.com/hunspell/hunspell/blob/master/src/hunspell/hunspell.h y https://github.com/hunspell/hunspell/blob/master/src/hunspell/hunspell.cxx (firmas y propiedad de listas, rama master, no exacta).
- https://sources.debian.org/src/hunspell/ (identifica 1.7.2+really1.7.2-10; archivos exactos inaccesibles durante la consulta).

La validación de ABI con encabezados exactos, revisión legal de redistribución, perfiles regionales amplios y cualificación de generación real permanecen limitaciones. No se desarrolla código C nuevo ni se cambia PC03. Las herramientas auxiliares de investigación se verifican por reproducción de informes, no por TDD exhaustivo de cada rama.
