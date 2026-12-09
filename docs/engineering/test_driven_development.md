# Desarrollo dirigido por pruebas

Autoridad: E10, ampliación autorizada; WP03-A03 y WP03-A08.

## Ciclo

1. Defina `requirement_id`, contrato, entradas, errores, invariantes y criterios observables.
2. Para código histórico registre una caracterización ejecutada antes de cambios funcionales. No invente un RED para comportamiento existente.
3. Escriba la prueba y preserve prueba, fuente y sus huellas antes de ejecutarla. RED debe fallar por el comportamiento faltante; una falla de infraestructura no es un RED válido. Si la prueba es defectuosa, preserve el diagnóstico, corríjala y repita.
4. Implemente la capacidad mínima. Ejecute GREEN con las pruebas del contrato. Mantenga negativos y no cambie expectativas para aprobar sin una justificación versionada.
5. Refactorice sin modificar comportamiento. Registre cambios, o ausencia justificada de cambios. Ejecute las pruebas y regresiones afectadas.
6. Persista cada etapa en un directorio de ejecución nuevo: fuente, prueba, configuración, fixtures, comando, entorno, resultados, código de salida y SHA-256. Registre el juicio sobre la razón real de RED y las limitaciones; la mera presencia de un log no lo acredita.
7. Publique el hito recuperable antes de avanzar al siguiente WP.

## Contrato de evidencia

`evidence/engineering/tdd/<mechanism_id>/cycle.json` identifica `requirement_id`, `red_reason`, `environment`, `review`, y `stages` en orden `red`, `green`, `refactor`. Cada etapa tiene `exit_code` entero, y referencias `source`, `test`, `log` con `path` relativo al directorio del ciclo y `sha256`. RED exige código distinto de cero; GREEN y REFACTOR exigen cero. Si se requieren múltiples fuentes o fixtures, regístrelos adicionalmente en un manifiesto de etapa y preserve sus bytes. Una etapa sin refactor debe declarar expresamente su motivo. No sustituya la regresión amplia por una prueba focalizada.

`tools/inspection/engineering_policy.py:validate_cycle` verifica el subconjunto mecánico de este contrato: orden, códigos, metadatos mínimos, confinamiento y huellas. No puede acreditar cronología, independencia, propósito semántico de RED ni suficiencia del conjunto de pruebas. Una revisión de los registros ejecutados sigue siendo necesaria. Las evidencias históricas anteriores conservan su esquema, sus limitaciones y su estado; no se regeneran retrospectivamente para aparentar conformidad.

TDD es obligatorio también para cambios funcionales propios en C, bindings, interfaces CLI y contratos de persistencia. Los registros de pruebas de ingeniería no sustituyen PC03 ni la evaluación bilingüe separada.
