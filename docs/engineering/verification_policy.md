# Política de verificación de E10

## Controles ejecutables

`tools/inspection/engineering_policy.py` inspecciona sin ejecutar fuentes: sintaxis Python, líneas superiores a 79 y 99 columnas, tabulaciones de sangría, espacios finales y ausencia de docstrings en módulo, clase y función. Sus hallazgos son localizadores; los controles son deliberadamente acotados. No prueban nomenclatura inglesa, agrupación de imports, contratos de tipos, Clean Code, SOLID, DRY, KISS, YAGNI ni cumplimiento integral de PEP 8/257. Las funciones privadas y fixtures pueden necesitar una disposición específica.

La meta de 79 columnas se revisa por localizador; una excepción hasta 99 necesita motivo. Líneas superiores a 99 no se aceptan para código nuevo salvo que el contrato externo impida corregir y se registre una excepción autorizada. No reescriba código histórico solo para ocultar métricas. Revise las líneas WP02 registradas y corrija las que afecten mecanismos promovidos; conserve su estado antes/después.

Censo de herramientas: `evidence/engineering/wp03/environment.json`. No instalar herramientas redundantes sin necesidad; si no existe analizador completo, aplique controles locales y declare límites. Las herramientas localizadas no equivalen a cualificadas. Pruebas por módulo y regresiones deben registrar comandos, códigos de salida, fuente y fixtures. Validar manifiestos y disposición de todos los archivos antes de publicar cada WP.

## Revisión humana no requerida

La política de traducción permanece IA + automatización. La revisión de ingeniería y el contrato semántico son responsabilidades distintas. No atribuya independencia a la misma sesión. No declare PC03 satisfecho por controles ortográficos, estáticos o estructurales.
