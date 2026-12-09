# Política de consolidación y recuperación de expedientes TTQA

Revisión de empaquetado: 0.3.2. No modifica el proceso rector 0.1.0 ni sus
criterios de aceptación. Recupera las cuatro revisiones publicadas desde
0.1.0 hasta 0.3.1 y conserva su población completa de rutas.

## Reglas para nuevas versiones

1. Recuperar y verificar el expediente padre antes de modificarlo.
2. Partir de la estructura completa de trabajo. Mantener las rutas de los
   productos, inventarios, recursos, funciones, pruebas, evidencia, contexto,
   memoria de traducción y contratos que no hayan sido retirados expresamente.
3. Incorporar los nuevos artefactos. Si una ruta cambia de contenido, conservar
   la versión anterior con su procedencia, huella y ubicación de recuperación.
4. No retirar silenciosamente archivos. Una sustitución o baja debe quedar
   justificada, trazada y recuperable.
5. Conservar los originales, la población inicial, las revisiones, los
   descartes, los supervivientes, el código fuente y las dependencias.
6. Regenerar el punto de recuperación y el manifiesto, sin cambiar estados
   metodológicos no respaldados por nueva evidencia.
7. Verificar el ZIP definitivo mediante una nueva lectura: CRC, rutas únicas,
   cobertura exacta del manifiesto y SHA-256 de cada archivo.
8. Comprobar que cada entrada de los expedientes padres sigue recuperable byte
   por byte, ya sea en su ruta vigente o en su revisión histórica explícita.
9. Publicar el expediente solo después de esas verificaciones.

## Distinciones de alcance

La revisión más reciente de una ruta queda en la raíz, pero ello no convierte
una evaluación histórica en vigente para un candidato distinto. `production/`
contiene candidatos, no traducciones aceptadas automáticamente. El fichero
`evidence/activity_status.json` conserva el estado registrado en 0.3.0; la
cualificación de 0.3.1 se encuentra en sus propios registros de evidencia,
`workspace/` y el checkpoint consolidado. Consultar la procedencia de cada
artefacto cuando se recuperen actividades de diferentes iteraciones.

El catálogo y sus 56 fichas mantienen las ampliaciones más recientes. No se
unifican ni modifican contratos de intercambio diferentes. No se vuelven a
correr scripts históricos, ni se demuestra aquí su portabilidad. La regla de
preservación se aplica también al código sustituido, disponible bajo
`history/revisions/`, además de los ZIP originales.

## Evidencia y criterios

- Integridad y procedencia: `evidence/consolidation_provenance.json`.
- Código de recuperación, consolidación y verificación:
  `tools/consolidate_archives.py`.
- Estado metodológico: `checkpoint.json` y puntos de recuperación históricos.
- Manifiesto de la versión: `manifest.json`.

El siguiente avance de producción conserva la versión 0.4.0 prevista. Esta
revisión no declara cerrados PC03, las alertas ortográficas, la cualificación
semántica ni la traducción integral del BABOK.
