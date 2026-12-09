# WP05-05 — Terminología, contexto y validación

## Alcance

Implementación de referencia reutilizable con alcance limitado. Se preservan
los contratos PT05 y A19, sin aprobar propuestas terminológicas ni cerrar PC03.
El informe GP01–GP02 permanece como autoridad para distinguir inventario físico
y estructura lógica. No se convierte automáticamente un bloque en unidad semántica.

## Interfaces

| Módulo | Contrato |
|---|---|
| `src/terminology/retrieval.py` | Índices únicos, lectura CSV estricta y candidatos RapidFuzz |
| `src/context/recovery.py` | Identidad de entradas, recuperación PT16/A19, firma y ranking TF-IDF |
| `src/validation/structures.py` | Asociaciones de celdas, relaciones no dirigidas y localizadores |
| `scripts/recover_context.py` | Recuperación con checkpoint y variante explícitamente identificados |
| `tools/verify_structures.py` | Consumidor particular del BABOK que reutiliza los validadores |

`recover_packages` requiere la huella autorizada del checkpoint, comprueba las
entradas PT16, la fuente y la revisión PT03. Una variante requiere ruta y huella
explícitas y no puede dispensar la comprobación de la línea base. El resultado
conserva PC02, mantiene PC03 abierto y distingue la variante experimental.
`verify_context` admite identidad esperada, unidad y revisión del plan. Sin una
huella esperada externa, comprobar el digest demuestra coherencia, no autenticidad.

`build_packages` reproduce el perfil histórico PT03 con secciones, tabla, figura
y apéndice. `context_excerpt` conserva la selección posicional histórica; no es
un selector semántico universal. Las dependencias explícitas del plan prevalecen
sobre las sugerencias léxicas. TF-IDF usa una matriz de similitudes entre unidades;
no se ha cualificado su escalabilidad para el inventario completo de un libro.
RapidFuzz no modifica decisiones. Los validadores estructurales no juzgan
fidelidad semántica. Las relaciones de figuras probadas son no dirigidas.

## Reproducción

Desde la raíz de una extracción limpia:

```bash
python -B -m tools.qualification.replay_wp05_05 /ruta/nueva/resultados
python -B -m pytest -q -p no:cacheprovider tests
```

La recuperación de producción puede ejecutarse mediante
`python -B -m scripts.recover_context ROOT SOURCE OUTPUT --checkpoint-sha256 SHA`.
No se permite sobrescribir una salida. Los consumidores originales de investigación
se conservan como antecedentes; el punto de entrada nuevo usa el código canónico.

## Evidencia

`evidence/engineering/wp05_05/replay_final/` conserva las nueve unidades, las
poblaciones de candidatos, los tres escenarios PT05 y los controles estructurales.
Los diez casos E22 se recuperaron, pero no se reevaluaron semánticamente. Los 250
candidatos de glosario conservan su estado de revisión. Los 11 pasajes PT03 se
vincularon al inventario físico con intervalos de puntos de código del original.
La prueba de dos PDF sintéticos verifica aislamiento de identidades y políticas,
no la cualificación integral multiproyecto, que corresponde a WP11.

No se introdujeron dependencias nuevas ni código C. No se modificaron fuentes,
candidatos, veredictos ni memoria aceptada. No se garantiza atomicidad frente a
modificaciones concurrentes de entradas. E10 se comprueba mediante los controles
estáticos locales, sin certificación exhaustiva de PEP 8/257.
