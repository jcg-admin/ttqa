# Plan de implementación — TTQA 0.3.4 — Revisión 1.1.0

**Estado: propuesta, pendiente de aprobación de CR-0001.** Esta revisión se compone de la línea base íntegra `implementation_0.3.4_baseline.md` más las modificaciones explícitas de este documento y sus matrices anexas. Ante conflicto sigue vigente la línea base hasta que el usuario autorice el cambio. No se reescribe la metodología 0.1.0 ni se renumeran WP, A, L, PT, IMP o CC. Se conservan las exclusiones y todos los criterios del plan original salvo modificación explícitamente autorizada posterior.

## 1. Propósito y alcance

Implementar mecanismos que permitan ejecutar el proceso integral sobre n libros independientes, inglés → español de México, términos técnicos justificados en inglés, evitando spanglish y preservando significado y localizadores. No construir motores lingüísticos universales, aplicación completa, servicios distribuidos, infraestructura multiagente ni certificaciones nuevas. Priorizar procesamiento local, monolito modular, E10, TDD y revisión automatizada/IA sin sustituir evaluación semántica por conteos. Aceptación del plan de ingeniería por el usuario no equivale a revisión humana de traducciones. El objetivo 0.3.4 conserva la cualificación reutilizable y la demostración multiproyecto; la producción completa de BABOK sigue fuera de su alcance obligatorio.

## 2. Cambio de orientación y cortes funcionales

Cada corte articula A/PT, necesidad, componente, consumidor, contrato y prueba (matriz `functional_traceability.csv`). No implica un módulo por corte o actividad. Los componentes existentes permanecen provisionales hasta WP11.

| Corte | Actividades | Resultado funcional y prueba de flujo |
|---|---|---|
| FI01 | A01–04 | Proyecto identificado, especificación, fuente inmutable; rechazar fuente distinta o modalidad no autorizada |
| FI02 | A05–10 | Inventario y representación trazable; tablas, figuras, enlaces, bloques vacíos y normalización sin perder localizadores |
| FI03 | A11–12 | Conceptos y PT05 versionados; propuestas lexicales con evidencia, sin modificación automática de decisiones |
| FI04 | A13–16 | Dependencias y unidades declaradas; cobertura, orden y restricciones recuperables |
| FI05 | A19 | Paquete contextual A19 con revisiones e identidad; comparar contexto obligatorio y recuperado, rechazo de fuente no declarada |
| FI06 | A20 | Producción/recuperación de candidatos con identidad y modalidad; no confundir candidato con aceptación |
| FI07 | A21 | Cobertura e invariantes estructurales y Unicode; controles positivos/negativos con localizadores originales |
| FI08 | A22–23 | Hallazgos semánticos y lingüísticos bidireccionales; evaluar pérdida/adición; ortografía como alerta, no veredicto |
| FI09 | A24–27 | Diagnóstico, corrección, reverificación y estado; conservar candidato anterior y no promover memoria sin aceptación |
| FI10 | A28–32 | Integración, reconciliación, reconstrucción y validación; controles de tablas, figuras, enlaces y página renderizada |
| FI11 | A33–36 | Aceptación condicionada, entrega, continuidad y mejora; rechazo de recepción incompleta y preservación de revisiones |
| FI12 | A17–18 y transversal | Cualificación de mecanismos y piloto; evidencia de contrato, prueba y límites en dos proyectos cuando corresponda |

## 3. Conciliación de paquetes y dependencias

| WP | Preservar | Énfasis revisado y puerta de aceptación propuesta |
|---|---|---|
| WP01 | Línea base, inventario histórico | No repetir recuperación si estado válido; fuente e identidad reproducibles |
| WP02 | Censo y disposición | Usar censo para eliminar duplicaciones demostradas, no usar crecimiento como KPI de calidad |
| WP03 | E10 y TDD | Pruebas antes de cambios, evidencia auténtica, alcance de las comprobaciones explícito |
| WP04 | Catálogo de herramientas | Cualificar solo contra necesidad y criterio de término; ninguna cuota de herramientas |
| WP05 | Componentes y contratos | Conservar promoción provisional, medir consumidores y paridad; resolver brechas de flujo sin duplicar src |
| WP06 | A01–15, L01–11, subpaquetes, CC | Resolver brechas obligatorias con propuesta GM-06; no cerrar con caracterización sola ni transferencias no autorizadas |
| WP07 | Pruebas y mecanismos de ejecución | Clasificar históricas, fixtures, dependencias, positivas/negativas, CLI/import, diagnósticos, ejecución limpia |
| WP08 | Reorganización de proyectos | Migrar BABOK con inventario 514/11,340/626/2,488, nueve pilotos, diez páginas provisionales y 78 alertas; no aceptar traducciones por migración |
| WP09 | Documentación y recursos | Catálogo único por utilidad, procedencia/licencia/revisión; separar comunes de proyecto |
| WP10 | .agents/ | Recuperar roles, skills y workspace existentes; autoridad única, asignaciones y continuidad, sin afirmar independencia por separación de rol |
| WP11 | Demostración reutilizable | BABOK y documento sintético 5–10 páginas: mismo código sin especialización hardcoded, aislamiento, escala y criterios funcionales; promoción definitiva solo si pasa |
| WP12 | Auditoría y publicación | Verificar todos los criterios base, regresión, disposición, manifiesto, extracción independiente, publicación final; no sustituir EC ni PC |

Dependencias: WP01→WP02→WP03; WP04/05 según contratos ya verificados; WP06 condicionado a necesidad; WP07 depende de componentes y pruebas disponibles; WP08/09 pueden planificarse en paralelo lógico con contratos independientes, no iniciar ahora; WP10 utiliza autoridades recuperadas; WP11 consume WP05–10; WP12 requiere aceptación de todos los paquetes. No se ejecutan subagentes ni se amplía la autoridad actual. Después de aprobación, planificación progresiva por corte: especificar consumidor y contrato, comprobar existente, prueba RED, cambio mínimo, GREEN/refactor, regresión, evidencia y siguiente unidad viable.

## 4. Capacidades y evaluación comparativa

Usar normalización derivada conservando caracteres y posiciones; Hunspell para reconocimiento/sugerencias/análisis/raíces como propuestas; ICU Script y SpoofChecker como observaciones opcionales, no errores automáticos. BreakIterator y UnicodeSet se comparan contra tokenizer/categorías Python para límites concretos. StringSearch requiere distinguir colación y espacios, no equivalencia semántica. Pyphen compara cortes tipográficos con layout, guiones legítimos y términos técnicos ingleses; nunca borrar un guion por patrón solamente. Tesauro y morfología: comparar recuperación terminológica/contextual base contra expansión controlada; medir cobertura de relaciones justificadas, falsos positivos, ambigüedad, latencia y memoria con casos identificados. No promover tesauro si no aporta evidencia; ausencia de consumidor no decide por sí sola. eSpeak/PocketSphinx se mantienen experimentales salvo caso fonético escrito demostrable. R01 conserva bibliotecas/modelos externos y licencias, sin duplicación. Los controles semánticos permanecen bidireccionales y vinculados al original, candidato y contexto; los mecanismos lexicales solo aportan propuestas.

## 5. Escalabilidad, aislamiento y aceptación

Medir tamaño de documento, número de unidades, tiempo, memoria y costo cuando sean observables; no extrapolar n libros a partir de una única ejecución. Comparar con tamaños crecientes y mismo contrato; considerar la similitud exhaustiva TF-IDF como posible cuello de botella, evaluar recuperación selectiva/batching antes de cambiar. Separar código compartido, recursos versionados y conocimiento de proyecto. Pruebas negativas: colisión de ID, sustitución de fuente, memoria/contexto de otro proyecto, revisiones incompatibles, reingreso incompleto; ningún estado debe filtrarse entre proyectos. La matriz A/PT es planificación, no evidencia de que 36 actividades estén implementadas. Aprobación de ingeniería exige los 20 criterios de §29 y EC01–EC12 originales, con verificación trazable, más criterios específicos autorizados; no reemplaza PC03 ni aceptación de traducciones. Registrar límites y evitar declarar completada una obligación transferida sin aprobación.

## 6. Gestión integrada y control

Aplicar DEC-0002, autoridad de ejecución continua y stop-on-error local. Trabajar sobre directorio local, persistir cada unidad coherente y publicar por hito significativo o transferencia; no archivar por cada archivo. Recuperación: localizar exacto, materializar bytes, comprobar identidad, preservar originales, reconstruir, verificar y consumir. Registrar decisiones, riesgos, incidencias, supuestos y acciones como unidades individuales; índices derivados, estados multidimensionales sin reclasificar históricos. Lecciones y aplicaciones separadas por revisión; verificar efectividad contra criterio concreto. Medir contratos completos por autorización, intervenciones, repetición, resultados recuperables y pruebas de flujo; registrar tiempo/costo solo con medición efectiva. Las solicitudes de cambio especifican impacto, alternativas, riesgo, responsables, alcance y criterio; requieren autorización antes de modificar línea base.

## 7. Riesgos, hitos y siguiente decisión

Mantener R01–R15 históricos del plan; ampliar con RSK-0001 (pérdida de estado local) y RSK-0002 (investigación sin necesidad/flujo), ISS-0001 (interrupciones), ASM-0001 (disponibilidad de dependencias se verifica por sesión), ACT-0001/0002. Hitos: decisión de CR-0001; cierre WP06-07 bajo CC y consolidación L11; WP07–WP10 según dependencia; WP11 dos proyectos; WP12 publicación 0.3.4. No inventar calendario, presupuesto o rendimiento. Próxima decisión: autorizar o ajustar CR-0001 y propuesta de transición; mientras tanto plan base vigente, WP06 abierto y WP07 no iniciado. Después de 0.3.4, conservar intención 0.4.0: consolidar terminología, resolver alertas, evaluar/corregir capítulo 1, producir capítulo 2 e integrar progresivamente.


## Actualización de evidencia — TTQA-EXEC-02 (no autorizativa)

Regresión CP11: 369; incremento: 384 pruebas satisfactorias, seis subtests, código 0. Reproducción estructurada de las 78 alertas. Se implementaron consumidores auxiliares de reconstrucción, separadores variables, morfología y consulta exacta de tesauro, con fuentes/decisiones PT05/candidatos preservados. En BABOK se identificaron 51 cortes potenciales en 41 páginas, 12 candidatos morfológicos (7 literales + 5 adicionales) y cuatro relaciones léxicas de contexto. Las capacidades no sustituyen la evaluación de significado ni la validación visual de un PDF completo. Pruebas de aislamiento focalizadas en dos proyectos sintéticos. CC02 sigue abierto; B01, B03 y B04 conservan brechas. La matriz CC01–CC23 se evalúa por evidencia, no por aprobación. No se aprueba CR-0001 ni se modifica la línea base, no se transfiere alcance, no se cierra WP06-07, WP06-L11 ni WP06, ni se inicia WP07. Evidencia: `evidence/engineering/wp06_07/ttqa_exec_02/` y `plans/wp06_gap_matrix.csv`.


## Actualización TTQA-EXEC-03 — evidencia, no autorización

Integración opt-in en inventario PDF, A19 y recepción local Batch-001: nueve unidades y 112 campos reales; 28 coincidencias literales conservadas y 14 variantes adicionales; cuatro unidades y ocho bloques del recibo de control sintético (no evaluación independiente). Recuperación contextual: 232 relaciones TF-IDF y 64 por raíces, 31 comunes; no se acredita relevancia semántica general. Tesauro auxiliar sin expansión indiscriminada. Reconstrucción derivada reversible, no composición visual de libro. Generación Hunspell 0/24 histórico: no promover por ausencia de necesidad/resultado útil; preservar mecanismo. Regresión 399, seis subtests, código 0; 78 alertas con igualdad estructurada. CC02 abierto: propuesta sustitutiva concreta, no autorizada. CC12 parcial: cuatro binarios y seis encabezados ICU verificados, encabezado exacto Hunspell pendiente por fallo DNS. CC06 conserva límite histórico. No se aprueba CR-0001, revisión 1.1.0, transición, transferencias, cierre, L11 ni WP07. Línea base vigente. Evidencias: `evidence/engineering/wp06_07/ttqa_exec_03/`; matrices y propuesta en `docs/project_management/plans/`.


## Actualización TTQA-EXEC-04 — evidencia, no autorización

CP13 restaurado y 3,040 entradas verificadas. Se corrigieron siete fallos conductuales: cuatro separadores estructurales interpretados como cortes y tres localizadores redundantes contradictorios en recepción. RED 7/GREEN 7, regresión 406, seis subtests, una advertencia intencional, código 0; reproducción estructurada 78, código 0. Recibo real previo revalidado (8 bloques). E10 sin hallazgos en cuatro archivos modificados. Matriz TDD por comportamiento, 25 grupos; la evidencia histórica de interfaz ausente/solo GREEN no sustituye RED conductual. 37 secciones originales, 23 criterios y 26 actividades propuestas cruzadas; 15 WP06-A y 11 WP06-L separados. BreakIterator: seis combinaciones focalizadas modo/locale; texto técnico bilingüe, abreviaturas y offsets comprobados, no promoción. CC02 abierto, CC03 y CC06 parciales; CC12 parcial por paquete exacto Hunspell inaccesible (DNS exit 6, descarga alternativa fallida), nueve interfaces sin contraste estático. CC23 abierto. Límite de reconstrucción, generación, tesauro, aislamiento y L11 contrastado con §§14,15,17,21 del original y plan vigente; sin transferencia. Véase `wp06_closure_decisions.md`, `wp06_original_obligations.csv`, `wp06_tdd_behavior_matrix.csv` y `evidence/engineering/wp06_07/ttqa_exec_04/`. CR-0001, plan 1.1.0, transición y sustitución siguen propuestas. No cierre WP06-07/WP06 ni WP07.
