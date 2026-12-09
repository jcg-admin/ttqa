# Asignación — code-inventory

- Role: research, knowledge-management, QA técnico en la misma sesión.
- Task ID: code-inventory.
- Objective: censar código, dependencias y evidencia del expediente WP01.
- Scope: WP02-A01–WP02-A13; no modificar las traducciones.
- Authorities: E10 existente; `.agents/context/common.md`; plan 0.3.4.
- Dependencies: WP01 verificado y Python; Clang para censo C.
- Allowed operations: inspección estática, pruebas TDD propias y persistencia.
- Write scope: informes WP02, herramientas de inspección y documentación.
- Constraints: no ejecutar código histórico ni de terceros; conservar identidad.
- Acceptance criteria: cobertura del censo, disposición, pruebas, manifiesto.
- Evidence: `evidence/engineering/code_inventory/` y `evidence/engineering/tdd/`.
- Reviewer: controles ejecutados en la misma sesión, sin independencia afirmada.
- Continuation: WP03, formalización E10 y TDD.
