# WP06 — Plan de ejecución por subpaquetes

Autoridad: `linguistic_capabilities_plan.md`, WP06-L01–L11. Este desglose
organiza la ejecución y no modifica las actividades metodológicas A01–A36.
La estructura de `src/` no se amplía sin una responsabilidad demostrada.

| Hito | Actividad de autoridad | Producto y criterio de aceptación |
|---|---|---|
| WP06-01 | L01 | Inventario de fuentes, recursos, interfaces, versiones, huellas y licencias; reconciliación de GI05/TTQA; regresión y ZIP. |
| WP06-02 | L02, L03 | Censo de fuentes y generadores RLA-ES; contratos desde fuentes; diagnóstico exacto C17 y comparación GNU89; decisión documentada sobre adaptación. |
| WP06-03 | L04 | Hunspell es-MX: reconocimiento, sugerencias, análisis, raíces, afijos y generación; controles positivos, negativos y ambiguos; ABI y memoria. |
| WP06-04 | L05 | ICU: NFC/NFD y formas de compatibilidad, locales, límites y confusables según necesidad; encabezados, ABI, casos de error y preservación de localizadores. |
| WP06-05 | L06 | eSpeak: censo de reglas, diccionarios, voces, formatos, símbolos, encabezados y contratos de pronunciación; variantes es-MX/es-la observadas. |
| WP06-06 | L07 | PocketSphinx: pertinencia fonética, modelos, diccionario, representación y límites de idioma; audio condicionado a una necesidad demostrada. |
| WP06-07 | L08–L10 | Matriz de brechas y disposiciones; implementación por TDD de capacidades justificadas; pruebas de integración, aislamiento y preservación de fuentes. |
| WP06 | L11 | Consolidación de los siete hitos, catálogo, evidencia, criterios, regresiones y ZIP final. |

## Reglas transversales

- Identidad externa, conservación de originales, diagnóstico en inglés,
  comentarios y documentación en español de México, E10, PEP 8/257 para Python.
- No ejecutar binarios o scripts históricos sin revisión del contrato y de su
  pertinencia. No adquirir dependencias nuevas sin registrar procedencia,
  versión, licencia e impacto. No redistribuir bibliotecas del sistema.
- Una biblioteca localizada, un símbolo exportado o una licencia declarada
  no acreditan una interfaz cualificada ni resuelven la revisión de licencias.
- Para C: fuente y encabezados, estándar, advertencias, tamaños, propiedad y
  liberación de memoria, errores y sanitizadores según pertinencia.
- TDD antes de comportamiento funcional nuevo o corrección. Para mecanismos
  históricos, caracterización antes de cambiar. Mantener pruebas RED reales,
  GREEN, REFACTOR, regresiones y sus fuentes y huellas.
- Guardar un ZIP acumulativo por hito y verificarlo desde una extracción nueva
  antes de pasar al siguiente. No anidar publicaciones acumulativas anteriores.
- Mantener PC03, los candidatos y la memoria aceptada sin cambios. Promoción
  definitiva condicionada a WP11. Los hallazgos E10 de herramientas antiguas
  y los intentos P111/P503 sin identidad conciliada conservan su disposición.

## Alcance de WP06-01

La recuperación de identidad se considera satisfecha cuando los insumos
anclados y los manifiestos históricos concilian. Las ausencias de encabezados,
fuentes y pruebas funcionales se registran como limitaciones de cualificación,
no como resultados satisfactorios inventados. Las actividades de investigación
posteriores podrán continuar independientemente cuando una interfaz específica
no se pueda cualificar.


## Corrección WP06-06-R01

Antes de WP06-07, resolver y verificar el modelo instalado; retirar la copia redundante y conservar WP06-06 como ancla histórica externa. Véase `wp06_06_r01_dependencies.md`.
