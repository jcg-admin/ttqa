# WP05-04 — Extracción e inventario documental

Estado: `completed_limited`. Promoción provisional hasta WP11.

## Revisión lingüística previa

Se revisaron los módulos y pruebas de WP05-03. La auditoría es independiente
del libro, pero el adaptador JSON reconoce los campos `target` y
`target_text`. El tokenizador no es un segmentador universal. Se rechazaron
cadenas, bytes, mapas y entradas no iterables como colección de términos
mediante TDD. La regresión activa reproduce exactamente los 3,522 registros
históricos, incluidas 78 alertas y las sugerencias. No se calificó generación
morfológica, concurrencia ni seguridad exhaustiva del ABI.

## Identidad y contratos

`src/documents/identity.py` conserva bytes, tamaño y SHA-256 del mismo
snapshot utilizado para extraer; admite SHA-256 esperado. La lectura completa
mantiene el documento en memoria; no garantiza una captura atómica frente a
escrituras concurrentes. `src/extraction/pdf.py` recupera inventario físico,
texto original, coordenadas, rotación, etiquetas, matrices, enlaces,
marcadores, destinos nombrados, recursos y apariciones de imágenes y trazados.
Se conservan las representaciones nativas sin inferir relaciones semánticas.
Los localizadores combinan identidad documental e identificador físico local.
La normalización NFC es derivada y conserva huellas y mapeos cuando cambian.
El orden espacial es candidato, no orden lógico validado. Un bloque vacío no
implica una página visualmente blanca. Las coordenadas son puntos PDF de las
interfaces PyMuPDF respectivas; no son coordenadas de píxeles.

## Reproducción y reconciliación

Los cuatro inventarios activos y el censo por página coinciden campo por campo.
Los 11,340 bloques no vacíos y un bloque de espacios de la página 343 explican
los 11,341 registros GP01–GP02. Se recuperaron los dos ZIP originales de GP02
y el informe del piloto; los cuatro CSV del script normalizado se regeneraron
byte por byte. Hay 35 entradas de recursos de imagen y 188 apariciones
posicionadas, no cantidades de figuras editoriales. Se registraron 7,864
trazados, 3,260 destinos nombrados, 626 marcadores conciliados y 2,486 enlaces
internos resueltos; no se comprobó disponibilidad de los dos enlaces externos.
El perfil histórico NFKC sin blancos ni guiones blandos reproduce 507 páginas
con secuencia distinta; 511 diferencias raw/sort son otro indicador. El
contraste de motores bajo NFC y espacios se conserva por página, sin declarar
superioridad semántica de un motor. Poppler emite Invalid Font Weight.

## Pruebas y consumidores

Tres PDF sintéticos (4, 2 y 1 páginas) prueban orden, imágenes repetidas,
rotación, dibujo sin texto, página blanca, enlaces, destinos nombrados,
etiquetas, bloque vacío e independencia de identificadores. Se inspeccionaron
las miniaturas de siete páginas sintéticas y ocho del BABOK (24,111,480,481,
503,2,511,513): figura, tablas, matriz girada, índice y páginas blancas.
No constituye cotejo exhaustivo de geometría ni validación semántica.
El CLI `python -B -m scripts.inventory_pdf INPUT OUTPUT_DIR` admite
`--expected-sha256 SHA` y rechaza directorios existentes. El verificador
estructural `python -B -m tools.verify_structures --output OUTPUT_JSON`
usa la fuente y el checkpoint del expediente; reproduce 32 comprobaciones y
5 controles negativos. El replay histórico de WP05-02 conserva su dependencia
explícita del ZIP 0.3.0; se corrigió la preparación aislada que colocaba
candidatos fuera de la raíz autorizada mediante enlaces simbólicos.
La ejecución activa de auditoría no necesita ese archivo histórico.

## Reproducción

Desde la raíz, `python -B -m tools.qualification.replay_wp05_04 OUTPUT_DIR`
produce inventario extendido, textos alternativos, comparación por página y
resultados sintéticos en directorio nuevo. `python -B -m pytest -q -p
no:cacheprovider tests` ejecuta la suite. Los ciclos TDD conservan fuentes,
pruebas, hashes y resultados previos; los coordinadores se prueban de manera
integrada. No se declara conformidad integral E10. No se implementó C nuevo:
las interfaces disponibles cubrieron los contratos seleccionados.

## Límites y continuidad

No se efectuó OCR, análisis exhaustivo de tablas, agrupación semántica de
trazados, validación de orden de lectura ni reconstrucción de PDF. No se
modificaron las unidades, traducciones, decisiones PT05, PC03 ni memoria
aceptada. WP05-05 continuará con terminología, contexto y validación.
