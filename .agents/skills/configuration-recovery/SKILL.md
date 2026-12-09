# configuration-recovery

## Propósito y rol
coordinator.

## Autoridad o entrada
`checkpoint.json`.

## Procedimiento
Verificar manifiesto; leer estado, recuperar insumos y cotejar identidad antes de actuar.

## Control y evidencia
Consultar `evidence/reorganization/original_inventory.json`; registrar identidad de entradas, resultado observado, limitaciones y siguiente paso. Un fallo afecta solo la operación dependiente.

## Finalización
Evidencia persistida y comprobada; distinguir estado provisional de aceptación.
