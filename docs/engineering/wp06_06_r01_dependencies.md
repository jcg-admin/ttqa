# WP06-06-R01 — Dependencias externas de PocketSphinx

La copia experimental de los 11 archivos (37,853,278 bytes) se conserva
exclusivamente en el ZIP histórico WP06-06, anclado por SHA-256. No se
anida el ZIP histórico ni se duplica el modelo en el árbol activo. El
aviso de licencia se conserva en evidence/engineering/wp06_06_r01/COPYRIGHT.
La matriz de disposición identifica el miembro exacto del ZIP anterior y
el archivo instalado, con su huella. El ZIP anterior sigue siendo necesario
para recuperar los bytes sin depender del entorno instalado.

Se verificaron las 11 identidades SHA-256 de la copia y del modelo instalado.
El contraste con la estructura upstream de GitHub main compara los Git blob
SHA-1 publicados con los calculados localmente: 9 coinciden y 2 difieren
(cmudict-en-us.dict y en-us/feat.params). No se descargaron binarios upstream
ni se sustituyó la revisión Debian. La rama main es mutable; el árbol interno
consultado está identificado por su SHA Git. No se declara una revisión
upstream exacta para los archivos instalados.

## Consumo y contrato

Los consumidores activos `qualify_pocketsphinx.py` y
`replay_pocketsphinx_mapping.py` llaman `resolve_model(root, model)` antes de
utilizar el recurso. El valor predeterminado es el directorio instalado
`/usr/share/pocketsphinx/model/en-us`. La opción CLI `--model` permite indicar
otra ubicación con los mismos once archivos. Se verifica el inventario
histórico mediante una huella anclada, y cada miembro por tamaño y SHA-256.
Se rechazan miembros ausentes, alterados o enlaces internos; no se realiza
fallback a otro modelo. Se permiten archivos adicionales no utilizados.
No se garantiza atomicidad ante modificaciones concurrentes entre la
verificación y la lectura nativa. Los errores son explícitos.

```bash
python -B -m tools.research.qualify_pocketsphinx . /tmp/ttqa-ps-run
python -B -m tools.research.replay_pocketsphinx_mapping . /tmp/ttqa-map.json
```

Las rutas de salida deben ser nuevas. Ambos comandos admiten `--model`.
Las pruebas de resolución usan la instalación cualificada y copias temporales
para controles negativos. No son pruebas independientes de la disponibilidad
 del paquete; no cambian la instalación. La prueba RED caracteriza la ruta
histórica mediante una función extraída que conserva su comportamiento.
Se guardan etapas, fuentes, pruebas, hashes previos y códigos de salida.

La reproducción de los seis WAV, seis PCM y dos informes coincide con WP06-06.
La reproducción no mejora el reconocimiento acústico ni cualifica un modelo
es-MX. Se mantienen las limitaciones ABI, licencias y evaluación acústica.
No se introducen dependencias obligatorias en src ni se altera PC03, PT05,
los candidatos, documentos fuente o memoria aceptada. Los publicadores
históricos conservan sus contratos originales y no se ejecutan sobre R01.

## Política

Las dependencias estándar instaladas se usan mediante identidad registrada;
no se duplican durante el desarrollo. Se preservan código propio, datos
específicos, fuentes de investigación, licencias, inventarios y evidencia.
La revisión de redistribución, empaquetado y selección de plataformas queda
diferida. La decisión se aplica prospectivamente; R01 no elimina otros
recursos históricos de los expedientes anteriores.
