# Ampliación del plan de implementación 0.3.4 — capacidades lingüísticas

## Autoridad y punto de partida

Ampliación solicitada por el usuario tras WP02. No constituye una nueva actividad metodológica A01–A36 ni modifica PC02, PC03, PT05 o los candidatos. WP02 inspeccionó siete ocurrencias de C, seis contenidos distintos y siete definiciones `main`, sin ejecutar los programas. Fuente: `evidence/engineering/code_inventory/native_analysis.json` y `docs/reports/code_inventory_wp02.md`.

En RLA-ES, `extraer.c` falló bajo C17 por una llamada a `strncmp` sin declaración y pudo analizarse con GNU89 con advertencias. No se ha demostrado que compilar o ejecutar correctamente bajo GNU89 resuelva la compatibilidad o que el programa sea adecuado para TTQA. Preserve la fuente original. Evalúe primero su propósito, contrato, licencia y dependencias; si se necesita portarlo, desarrolle una adaptación separada con pruebas de caracterización y TDD, incluyendo el encabezado correcto solo cuando se confirme la causa mediante fuentes y compilador. No silencie advertencias para declarar cierre.

## Paquete WP06: actividades adicionales

| ID | Actividad | Evidencia y criterio |
|---|---|---|
| WP06-L01 | Recuperar inventario de recursos e interfaces lingüísticas de GI05 y TTQA | Identidad de archivos, versiones, licencias, evidencia y alcance previo |
| WP06-L02 | Investigar RLA-ES (convertir, convertir2, extraer y scripts de generación realmente localizados) | Contrato observado desde fuente; entradas, salidas, errores y relaciones con .aff/.dic; ninguna ejecución no justificada |
| WP06-L03 | Reproducir y caracterizar las incompatibilidades de C17 | Diagnósticos exactos, estándar, advertencias, fuente y herramientas; original inalterado |
| WP06-L04 | Cualificar Hunspell en es-MX | Reconocimiento, sugerencias, análisis, raíces y generación; diferenciar interfaz disponible de resultado útil; casos positivos, negativos y ambiguos |
| WP06-L05 | Cualificar ICU | NFC/NFD, locales es-MX, equivalencias y confusables con controles; no confundir normalización con equivalencia semántica |
| WP06-L06 | Investigar eSpeak y `espeak-data` | Inventario de reglas, voces y datos; API/ABI, encabezados y símbolos, pronunciación y variantes con fixtures; prioridad condicionada a necesidades escritas |
| WP06-L07 | Investigar PocketSphinx cuando contribuya a una necesidad fonética | Diccionario y representación fonética, compatibilidad de idiomas y límites; reconocimiento de audio no es requisito de traducción escrita |
| WP06-L08 | Identificar brechas lingüísticas concretas | Matriz capacidad/interfaz/limitación/necesidad/alternativas; decidir reutilizar, adaptar, implementar o diferir |
| WP06-L09 | Implementar las capacidades faltantes justificadas | TDD y caracterización; Python o C; preservar fuentes, encabezados, bindings, compilación, pruebas y licencias |
| WP06-L10 | Integrar y probar capacidades promovidas | Mismo contrato en proyectos independientes, casos es-MX, terminología técnica en inglés, localizadores y revisiones |
| WP06-L11 | Actualizar fichas, catálogo y evidencia | Separar observado, inferido, cualificado y pendiente; actualizar checkpoint y publicar WP06 antes de continuar |

## Capacidades y límites

- Ortografía: detección de candidatos a error; jamás reemplazo automático sin evaluación contextual.
- Morfología: análisis, variantes, raíces y generación; controlar irregularidades y ambigüedad, y no declarar generación funcional mientras no existan resultados útiles.
- Léxico: recuperar reglas de afijos, fuentes regionales y especializadas; no confundir número de entradas con lemas o formas reconocidas.
- Unicode: normalización derivada, equivalencia de representación y detección de caracteres confusables; conservar la fuente y sus localizadores.
- Fonética: investigar representación de pronunciaciones y variantes cuando aporte una capacidad pertinente. No usar similitud fonética como evidencia semántica ni introducir audio como dependencia obligatoria del PDF escrito.

## Dependencias y cierre

WP04 inventaría herramientas y versiones; WP05 promueve mecanismos ya caracterizados; WP06 investiga y cualifica brechas lingüísticas. Si hay necesidad demostrada, implementa por TDD, preferentemente usando interfaces existentes; C nuevo es condicional. WP07 ejecuta regresiones, WP09 organiza recursos compartidos y WP11 demuestra aislamiento. El cierre exige disposición por capacidad, evidencia de pruebas y limitaciones, no un número mínimo de módulos. Una brecha no necesaria se difiere con motivo. Una brecha necesaria no satisfecha conserva estado abierto y no impide actividades independientes. El objetivo inmediato sigue siendo el BABOK, no construir un motor lingüístico universal.
