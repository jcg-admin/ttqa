# WP05-06 — Evaluación e intercambio contractual

## Alcance y autoridad

Se recuperan los perfiles P24 1.0 y Batch-001 0.3.0. El exportador histórico
conserva además la revisión 0.2.0. Los perfiles no se fusionan. Las
validaciones computacionales no constituyen evaluación semántica, prueba de
independencia del evaluador, adjudicación o promoción de memoria. PC03 sigue
abierto. El esquema P24 conserva la población histórica de 17 casos y los
segmentos del piloto; no se presenta como esquema universal para todos los
libros. La recepción Batch verifica identidades declaradas y correspondencia
entre candidato, resumen, contexto y bloques. La identidad externa depende de
una huella autorizada por el consumidor, no de una firma digital del evaluador.

## Uso activo

- `src/evaluation/exchange.py`: exportación, identidad y confinamiento.
- `src/evaluation/intake.py`: validación de perfiles y recepción de bytes.
- `scripts/evaluation_exchange.py`: CLI general. Las anclas son obligatorias.
- `tools/export_exchange.py`: compatibilidad histórica con anclas recuperadas
  del ZIP WP05-05, no calculadas sobre un contrato recibido.
- `tools/receive.py`: compatibilidad Batch-001; requiere `--anchor`.
- `tools/test_receive.py`: reproduce 14 casos sintéticos. Exige una ruta de
  salida nueva y no depende de `exchange_030`.

El receptor P24 histórico `recovered/p24_work_intake_and_evidence/intake/
receive_evaluation.py` se conserva intacto. La reproducción de sus diez
escenarios utiliza la interfaz canónica y compara aceptación/rechazo y
campos comunes; el recibo nuevo no tiene el mismo esquema que el histórico y
no emite un PT16 derivado. Las decisiones metodológicas permanecen intactas.
El constructor histórico `tools/complete.py` no es un consumidor activo: su
procedimiento de reorganización pertenece a 0.3.3 y no debe ejecutarse contra
este árbol (sus copias aisladas dependen de los consumidores de esa revisión).

```sh
python -B -m scripts.evaluation_exchange export ROOT MANIFEST MAPPING OUTPUT --anchor SHA256
python -B -m scripts.evaluation_exchange receive batch EXCHANGE RESULT OUTPUT --anchor SHA256
python -B -m scripts.evaluation_exchange receive p24 ROOT RESULT OUTPUT --anchor REGISTRY_SHA256 --schema-anchor SCHEMA_SHA256
python -B tools/export_exchange.py 0.3.0 /ruta/nueva.zip
python -B tools/test_receive.py /ruta/nueva.json
python -B -m tools.qualification.replay_wp05_06 . /ruta/nueva
```

## Criterios y evidencia

`evidence/engineering/wp05_06/anchor_registry.json` registra la procedencia de
las anclas, verificadas con el ZIP padre. La reproducción de controles
conserva los 10 escenarios P24 y 14 Batch-001, así como 17 casos, 60 citas y
los veredictos históricos 6/11. Los ZIP Batch conservan los miembros de los
contratos, no necesariamente los metadatos ZIP. El original P24 de seis
miembros se recupera byte por byte. Se preservan los registros históricos.
Los dos contratos sintéticos independientes usan fuentes textuales distintas,
las mismas identidades locales y anclas separadas. Las pruebas de cruce no
constituyen una demostración multiproyecto integral; WP11 permanece pendiente.

## Límites

La verificación de citas prueba pertenencia textual, no interpretación ni
suficiencia de la evidencia. El resultado previo P24 no fue ciego ni
independiente. Batch-001 no dispone de evaluación semántica separada real.
No se ejecuta una nueva evaluación IA. Los esquemas históricos anclados usan
las restricciones recuperadas; no se cualifica la resolución de referencias
externas en esquemas arbitrarios. La persistencia no garantiza atomicidad
ante fallas del sistema ni seguridad ante escritura concurrente. El análisis
E10 es parcial. Los contratos TDD son comprobaciones mecánicas de las fuentes,
pruebas y registros, no una certificación independiente de cronología.
La promoción definitiva de código sigue condicionada a WP11.
