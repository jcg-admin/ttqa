# Convenciones de ingeniería · E10

Texto aplicable a las instrucciones permanentes del Project.

- Use inglés en nombres propios de archivos, directorios, módulos, paquetes, tipos, clases, métodos, firmas, variables, constantes, propiedades, excepciones, pruebas, fixtures, opciones CLI, claves de configuración, claves JSON, encabezados CSV y mensajes técnicos. Use nombres descriptivos, minúsculas con guion bajo, CapWords para clases y UPPER_CASE para constantes. Respete los nombres especiales de Python, contratos actuales de terceros y las denominaciones metodológicas.
- Redacte la documentación metodológica en español de México. Los comentarios y docstrings pueden ir en español. Mantenga el contenido fuente, las traducciones, citas y los valores que representen datos externos en su idioma o formato correspondiente.
- Aplique PEP 8 y PEP 257. Use cuatro espacios, imports agrupados, nombres significativos, contratos con anotaciones cuando aclaren expectativas y docstrings con propósito y efectos relevantes. Meta de 79 columnas, con excepciones puntuales hasta 99 cuando mejoren lectura, por ejemplo en un literal de comando o diagnóstico. Las anotaciones complementan la validación en ejecución.
- Separe entrada, lógica, operaciones de archivo y presentación cuando esa separación facilite la verificación. Adopte Clean Code, SOLID, separación de responsabilidades, DRY, KISS y YAGNI según necesidades demostradas. Favorezca alta cohesión, bajo acoplamiento y contratos comprobables.
- Identifique versiones de entradas y dependencias. Ejecute pruebas positivas y negativas, preserve la evidencia anterior y compruebe equivalencia semántica al cambiar esquemas. Las ejecuciones escriben en directorios nuevos. Una falla debe regresar estado distinto de cero y un diagnóstico en inglés con contexto.
- Conserve los documentos originales y la evidencia histórica. Documente cambios de nombre, contrato, resultado y efectos sobre consumidores. Una ejecución parcial conserva el estado de las comprobaciones y su alcance.
- Evalúe un Modular Monolith como candidato conforme se aclaren contratos, cargas, continuidad, concurrencia y límites de responsabilidad. Mantenga decisiones de implementación en revisión hasta disponer de evidencia suficiente. PyMuPDF, Poppler y Tesseract son herramientas del experimento.

Referencias oficiales consultadas. [PEP 8](https://peps.python.org/pep-0008/) y [PEP 257](https://peps.python.org/pep-0257/).

## Ampliaciones autorizadas para la implementación 0.3.4

La transcripción anterior conserva el texto E10 proporcionado por el usuario en la conversación; no se afirma identidad byte por byte con una publicación anterior. Las ampliaciones siguientes no sustituyen esa línea base.

- Aplique TDD a todo comportamiento nuevo, corrección funcional o ampliación. Para código histórico, caracterice primero y preserve sus regresiones. Véase [TDD](test_driven_development.md).
- Investigue bibliotecas, encabezados, fuentes, datos y binarios antes de implementar capacidades faltantes. Python es el lenguaje principal; C se admite cuando exista una necesidad técnica demostrada. Véase [desarrollo nativo](native_development.md).
- Use `src/__init__.py` como paquete provisional; no asigne un nombre de producto. Promueva solamente mecanismos con responsabilidad, contrato, dependencias y evidencia de reutilización verificables. Véase [promoción](code_promotion.md).
- Publique cada WP antes de continuar; preserve fuentes, pruebas, configuraciones y evidencia con SHA-256. No anide publicaciones acumulativas anteriores.


## Dependencias externas — WP06-06-R01

Durante el desarrollo, utilice dependencias instaladas e identificadas. No duplique recursos estándar en tools ni src. Preserve inventarios, licencias, pruebas, versiones y huellas. Los recursos propios o derivados necesarios se conservan. Difiera las decisiones de empaquetado y redistribución.
