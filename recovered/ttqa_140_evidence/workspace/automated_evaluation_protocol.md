# Protocolo automatizado TTQA · revisión 1.4.0

El protocolo 1.0 histórico y su expediente se preservan. Para este piloto, el juicio requerido para cualificar la traducción es un cotejo bilingüe por IA contra el original en una ejecución separada de la generación. El original fija el significado. No se incorporan requisitos ISO. Los controles documentales y léxicos existentes complementan el juicio bilingüe con verificaciones reproducibles.

## Contrato del evaluador

1. Fijar PDF, PT03, PC02, PT05, paquete A19, unidad, intento, candidato y versión del evaluador. Registrar configuración y versión de inferencia y tokenización efectiva si se exponen.
2. En la ejecución separada, proporcionar solo original, contexto y candidato pertinente. Mantener fuera el diagnóstico del productor y las etiquetas esperadas. Para controles contrastivos, fijar y preservar el conjunto de casos y el archivo de resultados esperados antes de ejecutar.
3. Devolver por unidad exactitud, consistencia terminológica, invariantes y fluidez es-MX. Cada hallazgo debe incluir localizador de origen/destino, relación semántica afectada, gravedad, motivo, disposición y acción. Aplicar una segunda comprobación automática a discrepancias materiales. Cuando dos ejecuciones usen un modelo común, registrar separación y riesgo de error correlacionado.
4. Tras cerrar la salida, contrastar etiquetas, falsos rechazos y omisiones. Cuando se ajuste la rúbrica, conservar los resultados anteriores y usar ejemplos distintos para verificar alcance. Las reglas focalizadas pueden aprobar una señal y fallar un contenido que no modelan.
5. Corregir por causa y verificar el alcance afectado. Una elección léxica local no justifica regenerar partes sanas ni alterar PT05. Conservar E2, E4, contexto idéntico y efecto observado. E5 exige evidencia del alcance que se integró.
6. Emitir PC03 por alcance según la transición de fase 3. Con evaluación independiente inconclusa o una discrepancia material sin resolver, registrar el impedimento y mantener abierta la unidad. Solo un alcance que satisface PC03 habilita A20.

**Ejecución efectiva.** La revisión 1.4.0 pudo usar Python 3.12.16 y PyMuPDF 1.26.6. El comparador focalizado procesó P24-DEF en un proceso aparte que desconoce la clave del ensayo. Ambas pruebas de arranque del evaluador IA separado con Codex CLI 0.172.0-alpha.2 fallaron antes de inferencia. Se conservan diagnósticos. El cotejo cualitativo disponible ocurrió en la sesión coordinadora y se registra como provisional. Las fichas del índice no equivalen a integración del texto traducido del documento final.
