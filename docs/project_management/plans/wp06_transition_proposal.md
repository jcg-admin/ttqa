# GM-06 — Propuesta de transición y cierre de WP06

Versión 0.1.0. No autoriza cierre ni transferencia. Autoridades: plan base §13.4, `docs/engineering/linguistic_capabilities_plan.md`, `wp06_execution_plan.md`, instrucción WP06-07 §24 preservada y matriz `evidence/engineering/wp06_07/thesaurus/activity_matrix.json`. La matriz de 26 IDs operativos es una reconstrucción desde contexto y su propia nota niega conciliación definitiva; no equivale a los 15 A + 11 L originales.

## Secuencia propuesta

1. Conciliar cada población de IDs con sus autoridades, criterios, evidencia y disposición. Recuperar fuente original de la lista operativa de 26 si existe; de lo contrario informar brecha CC02 y solicitar decisión específica, sin inventar equivalencias.
2. Resolver brechas obligatorias B01–B05: consumidores y casos funcionales, separadores variables conservando localizadores, morfología (incluidas ausencias de generación útil), A12 reconstrucción y A13 tesauro con comparación funcional cuando corresponda; excluir solo con disposición compatible y autorizada. No forzar sinónimos, eliminación de guiones ni integración acústica.
3. Ejecutar pruebas de integración, aislamiento focalizado, igualdad completa de las 78 alertas históricas, regresión acumulada real (351 es proyección anterior), conciliación E10, dependencias R01, licencias y catálogo. Demostrar que fuentes/PT05/candidatos/PC03/memoria permanecen intactos.
4. Evaluar CC01–CC23 conjuntamente; resolver brechas obligatorias antes de publicar WP06-07 final y verificar desde extracción independiente. No considerar este expediente de gestión cierre.
5. Ejecutar L11 de consolidación WP06 solo después del cierre válido de WP06-07: fichas, evidencia, estado, manifiesto, recuperación y publicación final. Después continuar conforme al plan autorizado.

## Transferencias a evaluar en CR-0001 (no aprobadas)

WP07: clasificación y ejecución general de pruebas históricas/E10 que no bloqueen contratos de WP06, incluidos 387 hallazgos históricos únicamente si corresponde a su autoridad. WP08: migración de datos BABOK y aislamiento de conocimiento de proyecto; WP09: organización de recursos y documentación sin diferir licencias necesarias de WP06; WP10: coordinación y contexto de agentes; WP11: demostración multiproyecto y promoción definitiva. Estas responsabilidades ya previstas no eliminan CC10 ni CC11. Los intentos P111/P503 sin identidad conciliada deben conservarse y recuperarse si existe fuente; no aprobarlos por reorganización. Si una transferencia modifica un CC o alcance obligatorio, requiere autorización específica del usuario y evidencia alternativa antes de cerrar.

## Control

Las matrices anexas separan WP06-A, WP06-L, WP06-07 operativo y CC. `verified` y `verified_limited` se conservan como estados reportados, no se convierten silenciosamente a `completed`. Todo resultado reportado mantiene el alcance de su evidencia. WP06-07 y WP06 siguen abiertos.


## Actualización de evidencia — TTQA-EXEC-02 (no autorizativa)

Regresión CP11: 369; incremento: 384 pruebas satisfactorias, seis subtests, código 0. Reproducción estructurada de las 78 alertas. Se implementaron consumidores auxiliares de reconstrucción, separadores variables, morfología y consulta exacta de tesauro, con fuentes/decisiones PT05/candidatos preservados. En BABOK se identificaron 51 cortes potenciales en 41 páginas, 12 candidatos morfológicos (7 literales + 5 adicionales) y cuatro relaciones léxicas de contexto. Las capacidades no sustituyen la evaluación de significado ni la validación visual de un PDF completo. Pruebas de aislamiento focalizadas en dos proyectos sintéticos. CC02 sigue abierto; B01, B03 y B04 conservan brechas. La matriz CC01–CC23 se evalúa por evidencia, no por aprobación. No se aprueba CR-0001 ni se modifica la línea base, no se transfiere alcance, no se cierra WP06-07, WP06-L11 ni WP06, ni se inicia WP07. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02/` y `plans/wp06_gap_matrix.csv`.


## Actualización TTQA-EXEC-03 — evidencia, no autorización

Integración opt-in en inventario PDF, A19 y recepción local Batch-001: nueve unidades y 112 campos reales; 28 coincidencias literales conservadas y 14 variantes adicionales; cuatro unidades y ocho bloques del recibo de control sintético (no evaluación independiente). Recuperación contextual: 232 relaciones TF-IDF y 64 por raíces, 31 comunes; no se acredita relevancia semántica general. Tesauro auxiliar sin expansión indiscriminada. Reconstrucción derivada reversible, no composición visual de libro. Generación Hunspell 0/24 histórico: no promover por ausencia de necesidad/resultado útil; preservar mecanismo. Regresión 399, seis subtests, código 0; 78 alertas con igualdad estructurada. CC02 abierto: propuesta sustitutiva concreta, no autorizada. CC12 parcial: cuatro binarios y seis encabezados ICU verificados, encabezado exacto Hunspell pendiente por fallo DNS. CC06 conserva límite histórico. No se aprueba CR-0001, revisión 1.1.0, transición, transferencias, cierre, L11 ni WP07. Línea base vigente. Evidencias: `evidence/engineering/wp06_07/ttqa_exec_03/`; matrices y propuesta en `docs/project_management/plans/`.


## Actualización TTQA-EXEC-04 — evidencia, no autorización

CP13 restaurado y 3,040 entradas verificadas. Se corrigieron siete fallos conductuales: cuatro separadores estructurales interpretados como cortes y tres localizadores redundantes contradictorios en recepción. RED 7/GREEN 7, regresión 406, seis subtests, una advertencia intencional, código 0; reproducción estructurada 78, código 0. Recibo real previo revalidado (8 bloques). E10 sin hallazgos en cuatro archivos modificados. Matriz TDD por comportamiento, 25 grupos; la evidencia histórica de interfaz ausente/solo GREEN no sustituye RED conductual. 37 secciones originales, 23 criterios y 26 actividades propuestas cruzadas; 15 WP06-A y 11 WP06-L separados. BreakIterator: seis combinaciones focalizadas modo/locale; texto técnico bilingüe, abreviaturas y offsets comprobados, no promoción. CC02 abierto, CC03 y CC06 parciales; CC12 parcial por paquete exacto Hunspell inaccesible (DNS exit 6, descarga alternativa fallida), nueve interfaces sin contraste estático. CC23 abierto. Límite de reconstrucción, generación, tesauro, aislamiento y L11 contrastado con §§14,15,17,21 del original y plan vigente; sin transferencia. Véase `wp06_closure_decisions.md`, `wp06_original_obligations.csv`, `wp06_tdd_behavior_matrix.csv` y `evidence/engineering/wp06_07/ttqa_exec_04/`. CR-0001, plan 1.1.0, transición y sustitución siguen propuestas. No cierre WP06-07/WP06 ni WP07.
