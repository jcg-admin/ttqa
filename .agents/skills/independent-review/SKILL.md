# independent-review

## Propósito y rol
qa.

## Autoridad o entrada
`exchange/batch-001/contracts/0.3.0/result_schema.json`.

## Procedimiento
Exportar solo entrada autorizada; evaluar en sesión separada; validar resultado; adjudicar sin alterar criterios.

## Control y evidencia
Consultar `tools/export_exchange.py`; registrar identidad de entradas, resultado observado, limitaciones y siguiente paso. Un fallo afecta solo la operación dependiente.

## Finalización
Evidencia persistida y comprobada; distinguir estado provisional de aceptación.
