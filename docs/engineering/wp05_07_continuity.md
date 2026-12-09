# WP05-07 — Continuidad y recuperación

## Alcance

Se preserva el perfil histórico PT16 y se incorpora un contrato técnico
reutilizable en `src/continuity/`. No se adopta una arquitectura definitiva,
no se renombra el producto y no se altera el documento ni las traducciones.
Una verificación de identidad o una transición técnica no autoriza PC03 ni
promueve memoria de traducciones aceptadas.

## Identidades y responsabilidades

- `checkpoint.py`: identidad externa del checkpoint, proyecto, fuente,
  revisión, secuencia, esquema, dependencias acíclicas, identidad de productos
  materializados, transición y persistencia de una revisión nueva.
- `legacy.py`: perfil PT16 histórico; verifica entradas, contexto, evidencia y
  relación entre intentos declarados y productos disponibles.
- `scripts/recover_checkpoint.py`: consumidor genérico; exige una huella
  autorizada del estado de entrada y escribe una salida distinta.
- `tools/qualification/replay_wp05_07.py`: consumidor particular del piloto;
  reproduce el estado sin migrar destructivamente sus fuentes históricas.

El contrato técnico contiene `project_id`, `source_path`, `source_sha256`,
`revision`, `sequence`, `products`, `pc03` y `accepted_memory_count`.
Los productos contienen identidad de archivo, revisión, estado técnico y
referencias de dependencias por identificador y SHA-256. Las referencias
locales se resuelven dentro de una raíz autorizada. El estado `verified`
corresponde aquí a la identidad computacional del producto y dependencias;
no demuestra corrección funcional, suficiencia semántica ni aceptación.

| Origen | Destinos permitidos |
|---|---|
| pending | recovered, produced |
| recovered | verified |
| produced | verified |
| verified | ninguno en la misma revisión |

Las transiciones validan las dependencias, incrementan la secuencia y
conservan los estados metodológicos. Una revisión persistida registra la
ruta y huella de su predecesor. La recuperación comprueba el enlace inmediato,
su identidad, secuencia y estados metodológicos. No recorre toda la cadena.
El llamador conserva las anclas autorizadas fuera de los datos recibidos;
una huella calculada sobre una entrada recibida no autoriza su procedencia.

```sh
python -B -m scripts.recover_checkpoint ROOT initial.json next.json \
    --anchor AUTHORIZED_SHA256 --project PROJECT \
    --source-sha256 SOURCE_SHA256 --revision REVISION \
    --product PRODUCT --status produced
python -B -m tools.qualification.replay_wp05_07 . /ruta/informe-nuevo.json
```

Las transiciones no sustituyen archivos existentes. Una salida incompleta
se rechaza por identidad y no invalida la última revisión previa. Se probó
un productor que termina con código 17 después de persistir su revisión y
un consumidor en otro proceso que recupera una identidad esperada y continúa.
También se verificó el rechazo de un archivo truncado. No se simula una
falla física del sistema de archivos ni se afirma atomicidad o durabilidad
ante cortes eléctricos o escritura concurrente.

## Reconciliación histórica

Los seis insumos y los 17 archivos de `result_evidence` de PT16 se verifican
contra los bytes preservados; los nueve paquetes A19 son íntegros y coinciden
con las identidades de fuente, revisión y unidad. Las nueve decisiones PC02
por tramo siguen satisfechas y PC03 permanece abierto. La evaluación P24
continúa `received_pending_adjudication`.

Las tres referencias `pilot_attempts` son provisionales. Una coincide con
sus bytes históricos; dos no coinciden con las huellas registradas en el
intento. Las versiones disponibles de P111 y P503 coinciden con las huellas
posteriores de `result_evidence` y `manifest_140.json`. P111 registra un
segundo intento en `translated_candidates.json`; P503 conserva su nombre de
intento, pero su identidad de archivo difiere. No se reemplazan las huellas
históricas ni se afirma que se recuperaron los bytes exactos de esos dos
intentos. El informe distingue las dos responsabilidades. Se registran los
resultados de la búsqueda de versiones adicionales sin confundirlas con
versiones autorizadas.

## Publicación y límites

Se incorporan la auditoría independiente WP05-06 y los registros de
publicaciones que faltaban, comprobando sus archivos originales. Se conserva
el estado de WP05 como `in_progress`: el cierre integrado de WP05 es una
actividad posterior a sus siete hitos. Los controles técnicos se promueven
provisionalmente hasta WP11. No hay nueva adjudicación IA, código C nuevo,
ni modificación del catálogo de 97 utilidades. Las pruebas de aislamiento
son contractuales y sintéticas; no sustituyen la demostración integral
multiproyecto. E10 se comprueba mediante los controles estáticos disponibles.
Los scripts auxiliares de consolidación se comprueban por ejecución integrada.
