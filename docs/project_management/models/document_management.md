# Modelo de gestión documental, identificación y recuperación de conocimiento de TTQA

Versión 0.1.0 — GM01

## Autoridad y alcance

TTQA-GM-01 1.0.0 y orden complementaria 1.0.1. La ubicación canónica es `docs/project_management/`. El modelo organiza conocimiento, no sustituye las autoridades metodológicas ni modifica el plan vigente.

## Responsabilidades

Cada registro Markdown representa una responsabilidad coherente; su identificador inmutable es su nombre de archivo. Los metadatos estructurados permiten selección; el archivo individual es canónico y el índice JSON es derivado. Los manifiestos, historial y checkpoints existentes conservan identidad, revisiones y continuidad. No duplicar registros técnicos ni decisiones PT05.

## Identificación

Espacios LL (lección), LA (aplicación), ISS (incidencia), RSK (riesgo), ASM (supuesto), CR (solicitud de cambio), DEC (decisión), ACT (acción), REQ (requisito), CAP (capacidad). Numeración independiente de cuatro dígitos, sin reutilización ni renumeración; calificación por proyecto, por ejemplo TTQA:LL-0001. El título y estado no determinan el ID. Antes de asignar, comprobar registros y revisiones existentes.

## Estructura y contratos

`models/` contiene modelos; `registers/` contiene registros individuales, README, plantilla, esquema e índice por tipo activo; `reports/` contiene verificaciones; `plans/` se habilitará cuando corresponda. No materializar registros vacíos. Los metadatos incluyen ID, tipo, versión de esquema, revisión, título, estado documental, fecha de registro, alcance, origen, etiquetas y relaciones. Fecha histórica desconocida: null. Relaciones admitidas: related_to, derived_from, addresses, depends_on, supports, supersedes, implements, verified_by, applies. Resolver destinos y revisiones sin inventar referencias.

## Recuperación selectiva

Identificar objetivo y autoridades obligatorias; consultar índices; buscar primero ID exacto, luego alcance, etiquetas y relaciones. Resolver dependencias y decisiones vigentes; leer íntegramente registros seleccionados y autoridades, verificar revisiones e identidades, construir contexto suficiente, ejecutar y persistir resultados. No excluir restricciones por baja similitud textual. Consultar índices por registro cuando crezcan. No se requiere plataforma RAG.

## Alcance y aislamiento

El conocimiento general de TTQA se separa del particular de cada libro. La promoción de experiencias particulares exige decisión justificada. No compartir automáticamente terminología, traducciones ni memoria. No reorganizar los proyectos durante GM-01.

## Integridad

Reutilizar WP05 para JSON, SHA-256 y manifiestos; preservar revisiones con el mecanismo de publicación existente. Un checkpoint no equivale a cierre. Consultar el modelo de estados y el modelo de lecciones aprendidas para interpretar resultados y aplicaciones.
