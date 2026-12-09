# Autoridad operativa — Ejecución continua y gestión por excepciones

Versión 1.0.0. Autorización: TTQA-GM-01 1.0.3, reiterada en 1.0.5 y en la orden de continuidad actual. DEC-0002.

Ejecutar la totalidad del alcance autorizado y viable, respetando dependencias, criterios de aceptación y fronteras de autorización. Tras cada unidad: verificar, persistir evidencia, actualizar estado, identificar la siguiente unidad viable y continuar. Un informe, prueba o checkpoint no constituye una condición de terminación. Aplicar stop-on-error únicamente a la operación afectada y sus dependientes; resolver dentro del alcance y continuar las operaciones independientes. Registrar impedimentos observados, sin atribuir causas no demostradas. No solicitar reiteración de autorizaciones vigentes. Reutilizar los mecanismos de continuidad e integridad existentes. Ejecutar en Codex Cloud con agentes nativos cuando existan tareas independientes. El coordinador delimita alcance, evita ediciones incompatibles, verifica resultados y conserva la responsabilidad de integración. No se requiere CI/CD externo.

Esta autoridad no autoriza cambios de alcance, aceptación de traducciones, cierre de WP06-07 ni inicio de WP07. No garantiza continuidad indefinida de una sesión. Ante una interrupción, recuperar el último estado verificable y continuar desde la primera operación pendiente.
