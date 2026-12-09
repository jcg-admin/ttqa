# Desarrollo nativo y capacidades lingüísticas

Autoridad: E10 ampliada. Python es el lenguaje principal. C es una alternativa justificada, no un requisito de cantidad de código.

## Investigación y decisión

1. Defina la necesidad de TTQA y el contrato de la capacidad. Revise bibliotecas estándar, paquetes, comandos e interfaces C existentes.
2. Identifique origen, versión, licencia, ABI, plataforma, encabezados, símbolos exportados, dependencias y formatos de datos. Priorice fuentes y documentación; inspeccione binarios con herramientas de solo lectura cuando haga falta. No ejecute artefactos desconocidos. Una coincidencia de símbolo no demuestra un contrato.
3. Compare alternativas con pruebas. Si una interfaz existente cubre la necesidad, reutilícela. Si no, documente si conviene una implementación propia Python, C, un adaptador o aplazar.
4. Para C propio, evalúe C17 y advertencias `-Wall -Wextra -Wpedantic`. Declare excepciones de estándar y compatibilidad, tamaños, codificación, propiedad de memoria y duración de punteros, errores, límites, rutas y concurrencia cuando sean pertinentes. Use sanitizadores disponibles y controles positivos y negativos. Compile y pruebe con TDD antes de integrar. Preserve encabezados, fuentes, scripts y opciones, dependencias, fixtures, registros y huellas. No sustituya fuentes por binarios.
5. Identificadores descriptivos en inglés y snake_case, macros y constantes UPPER_CASE, comentarios en español de México, diagnósticos en inglés. No imponga PEP 8 como estándar de C; aplique las reglas comunes de E10 y documente el estándar y estilo C elegidos.
6. Promueva solo capacidades reutilizables verificadas; no modifique en sitio recursos de terceros. Cualquier adaptación debe estar separada, atribuida y acompañada de licencias aplicables.

## Ampliación del alcance WP06

Consulte [plan de capacidades lingüísticas](linguistic_capabilities_plan.md). La investigación y cualificación de sus interfaces es trabajo explícito de WP04/WP06; una nueva implementación C sigue siendo condicional. En WP05 se recuperan los mecanismos ya cualificados, en WP07 se ejecutan regresiones, en WP09 se preservan los recursos y licencias, y WP11 prueba reutilización multiproyecto dentro del alcance promovido.
