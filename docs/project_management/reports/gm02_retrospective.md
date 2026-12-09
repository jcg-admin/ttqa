# GM-02 — Evaluación del desempeño y retrospectiva WP01–WP06

Versión 0.1.0. Informe de gestión, no aceptación del producto. Base: plan 0.3.4 preservado en `../plans/implementation_0.3.4_baseline.md`, proceso 0.1.0 en `sources/` y fuentes inventariadas en `evidence/management/ttqa_gm_01/continuation/retrospective_sources.json`. Se inspeccionaron los resultados históricos; sus pruebas no se consideran reejecutadas en esta sesión.

## Objetivos y alcance

El plan vigente busca recuperar, generalizar y cualificar mecanismos para n proyectos de traducción sin sustituir el proceso A01–A36/PT01–PT18. La implementación debe conservar originales, decisiones, revisiones, pruebas y evidencia, demostrar independencia entre libros y preservar PC03. WP01–WP05 se reportan con cualificación limitada; WP06-07 permanece abierto. La aceptación metodológica de una traducción es independiente de las pruebas de ingeniería.

## Desempeño observado por paquete

| Paquete | Resultado recuperado | Desviación o límite | Disposición propuesta |
|---|---|---|---|
| WP01 | Línea base verificada, `baseline/baseline_status.json` | No se recuperó implementación interrumpida previa 0.3.4; pruebas históricas inicialmente inventariadas | Conservar procedencia; no reconstruir resultados ausentes como hechos |
| WP02 | 1,507 ocurrencias de archivos, 105 ocurrencias de código/configuración, 82 contenidos distintos; 49 Python analizados, `code_inventory/summary.json` | Literales de proyecto y rutas son candidatos de acoplamiento, no defectos confirmados por conteo | Reutilizar censo para disposición y contratos de migración; no repetir por rutina |
| WP03 | 31 pruebas y evidencia mecánica TDD, `wp03/closure.json` | No acredita conformidad E10 completa ni implementación lingüística | Mantener E10 y distinguir caracterización histórica de RED auténtico |
| WP04 | 97 fichas, 25/25 controles de investigación; 36 qualified_limited, 51 located_not_retested, 8 not_located, 2 functional_transitive | Disponibilidad no prueba uso ni valor; no justificar incorporación por cantidad | Priorizar necesidad y consumidor antes de investigación adicional |
| WP05 | 16 módulos promovidos provisionalmente, 31 comparaciones de reproducción, 25 ciclos TDD, 235 pruebas y 6 subpruebas reportadas | Promoción definitiva WP11; E10 parcial; identidades P111/P503 sin conciliar | Conservar componentes, medir contratos de flujo e independencia |
| WP06-01–06/R01 | Inventario y cualificación limitada ICU/Hunspell/RLA-ES/eSpeak/PocketSphinx; 289 pruebas reportadas tras R01 | ABI, encabezados/licencias, generación y reconocimiento acústico limitados; no integrar todo | Resolver solo necesidades demostradas; conservar R01 y evidencia |
| WP06-07 | 311 pruebas históricas; 16 de separación tipográfica y 24 de tesauro posteriores; 351 proyectadas | No hay regresión acumulada final ni conciliación definitiva de 26 actividades/23 CC | Completar brechas obligatorias, verificar regresión y preparar L11 bajo autoridad vigente |

## Valor funcional y brechas

WP05-04 preservó 514 páginas, 11,340 bloques no vacíos, 626 marcadores y 2,488 enlaces. Las secuencias de extracción difieren: Poppler en 7/514 páginas coincide en secuencia con la referencia, aunque su modalidad layout coincide en multiconjunto en 514. Recuperar estructura no es resolver traducción/reconstrucción. WP05-05 recuperó nueve paquetes contextuales y comparó variantes declaradas; las 10 evaluaciones históricas recuperadas no fueron reevaluadas semánticamente. WP05-06 verificó contratos de recepción, no evaluación independiente real. WP05-03 conservó las 78 alertas y la auditoría estructurada; no las resolvió. La memoria aceptada sigue vacía, PC03 abierto en nueve pilotos. No se acredita traducción íntegra de BABOK ni un segundo proyecto aislado.

ICU Script y SpoofChecker aportan controles opcionales; normalización Python conserva localizadores dentro de sus contratos. BreakIterator, UnicodeSet, StringSearch, Pyphen y tesauro tienen evidencia experimental; no constituyen equivalencia semántica ni justifican corrección automática. El análisis/raíces de Hunspell puede generar propuestas ambiguas; nueve casos históricos de generación no produjeron formas. R01 evita duplicar modelos estándar instalados y conserva recuperación por identidad externa. La ausencia de consumidor no prueba falta de necesidad: puede revelar una brecha en el flujo funcional.

## Continuidad y productividad

El informe 1.0.2 documenta continuación de CP7 a CP8. La transferencia recibida registra correcciones posteriores a CP9 y pendientes de GM-01–GM-06. La reconstrucción de esta sesión verificó 2,684 archivos. El registro de continuidad repetitiva justifica ISS-0001 y LL-0007; la transferencia comprobada justifica LL-0008/LA-0005. No se atribuye causa a terminaciones de sesiones. No hay datos completos de esfuerzo ni costo; no se calcula productividad temporal ni ahorro causal. Métricas futuras: contratos completos por autorización, intervenciones de coordinación, operaciones repetidas, incremento verificado, proporción de capacidades con consumidor y pruebas de flujo, tiempo/memoria por volumen documentado y recuperación exacta. Ningún indicador reemplaza aceptación semántica.

## Recomendación

Conservar WP01–WP12, sus IDs y resultados; pasar de listas horizontales de herramientas a cortes funcionales verificables. Limitar investigación mediante una pregunta, un consumidor, alternativa simple, fixtures, criterio de término y decisión. Completar WP06-07 según sus obligaciones o tramitar formalmente cualquier transferencia; no declarar cerrada una brecha obligatoria por reclasificación. CR-0001 y plan propuesto 1.1.0 quedan pendientes de decisión del usuario. Mantener separación entre gestión del producto, ingeniería y ejecución metodológica de cada libro. No ampliar el sistema documental salvo necesidades demostradas.
