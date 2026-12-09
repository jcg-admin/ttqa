# **Proceso integral de traducción técnica de documentos de gran extensión**

**Versión:** 0.1.0  
**Estado:** propuesta metodológica para evaluación y refinamiento.  
**Base metodológica:** Fundamentos metodológicos para el proceso integral de traducción técnica de documentos de gran extensión.  
**Ámbito inicial:** documentos técnicos en formato PDF de más de 500 páginas, del inglés al español de México.

# **PARTE I. Definición general del proceso**

## **1. Introducción**

El presente documento establece una propuesta de proceso integral para la traducción técnica de documentos de gran extensión, fundamentada en las investigaciones metodológicas, profesionales, científicas y prácticas realizadas anteriormente.

El proceso integra actividades de preparación, comprensión, investigación, planificación, contextualización, traducción, evaluación, diagnóstico, corrección, reconciliación, reconstrucción documental, aceptación y aprendizaje.

Su diseño recupera conocimientos existentes de:

- ISO 11669, ISO 17100, ISO 18587 e ISO 5060.
    
- Computer-Assisted Translation (CAT).
    
- Machine Translation y Machine Translation Post-Editing (MTPE).
    
- Divide and Conquer.
    
- Context Engineering.
    
- Document-Level Machine Translation (DocMT).
    
- Multidimensional Quality Metrics (MQM).
    
- Technical Translation Quality Assurance (TTQA).
    
- Flujos de traducción asistida por inteligencia artificial previamente investigados.
    
- Experiencias y lecciones recuperadas de `ai-course-notes`.
    

Estas referencias constituyen fundamentos del proceso, pero no establecen la utilización obligatoria de herramientas o implementaciones específicas.

El proceso deberá poder ejecutarse mediante personas, inteligencia artificial, mecanismos deterministas de automatización o combinaciones de estos, conforme a las capacidades demostradas de cada participante.

## **2. Propósito**

Proporcionar una forma organizada, reproducible, verificable y susceptible de mejora continua para traducir documentos técnicos de gran extensión, conservando el conocimiento expresado en el original y produciendo un documento adecuado para su utilización en el idioma de destino.

El proceso deberá resolver tanto las necesidades lingüísticas como las documentales y operativas de la traducción.

## **3. Objetivo general**

Transformar un documento técnico original en un documento traducido que satisfaga las especificaciones establecidas, preservando su contenido, significado, terminología, relaciones conceptuales, estructura documental y características funcionales.

El resultado deberá estar respaldado por evidencia suficiente para determinar qué contenido fue tratado, cómo se evaluó, qué problemas se identificaron, cómo se resolvieron y bajo qué condiciones se aceptó.

## **4. Objetivos específicos**

| ID    | Objetivo                                                        |
| ----- | --------------------------------------------------------------- |
| OBJ01 | Comprender el documento antes de iniciar su traducción          |
| OBJ02 | Preservar la totalidad de su contenido significativo            |
| OBJ03 | Mantener la fidelidad semántica                                 |
| OBJ04 | Utilizar terminología técnica apropiada y consistente           |
| OBJ05 | Producir una traducción natural en español de México            |
| OBJ06 | Evitar el Spanglish y los extranjerismos injustificados         |
| OBJ07 | Preservar estructuras, datos, fórmulas y referencias            |
| OBJ08 | Organizar el trabajo mediante unidades manejables               |
| OBJ09 | Proporcionar contexto suficiente para cada actividad            |
| OBJ10 | Identificar, diagnosticar y corregir defectos                   |
| OBJ11 | Mantener la coherencia del documento completo                   |
| OBJ12 | Aprovechar mecanismos existentes de traducción y evaluación     |
| OBJ13 | Reducir la repetición innecesaria de trabajo                    |
| OBJ14 | Permitir la suspensión y recuperación del proceso               |
| OBJ15 | Conservar conocimiento y mejorar mediante la experiencia        |
| OBJ16 | Demostrar el cumplimiento de las especificaciones de traducción |

## **5. Alcance**

### **5.1. Alcance funcional**

El proceso comienza con la identificación de una necesidad de traducción y concluye con la entrega de un documento aceptado y la preservación del conocimiento generado durante el trabajo.

Comprende dos modalidades principales.

**Modalidad A**

Traducción desde el documento original.

No requiere una traducción previa.

**Modalidad B**

Revisión, recuperación y corrección de una traducción existente.

Requiere contrastarla con el original.

**Proceso integral común**

Las actividades se ajustan al estado y calidad del material disponible.

La segunda modalidad deberá permitir aprovechar traducciones existentes sin asumir que son correctas ni ordenar automáticamente su sustitución completa.

### **5.2. Alcance documental**

El proceso deberá considerar todos los componentes significativos del documento.

| Componente                      | Incluido                       |
| ------------------------------- | ------------------------------ |
| Portadas y páginas preliminares | Sí                             |
| Capítulos y secciones           | Sí                             |
| Párrafos y listas               | Sí                             |
| Definiciones y ejemplos         | Sí                             |
| Demostraciones y algoritmos     | Sí                             |
| Tablas y datos                  | Sí                             |
| Ecuaciones y símbolos           | Sí                             |
| Figuras y diagramas             | Sí                             |
| Texto incorporado en imágenes   | Sí, conforme a su tratamiento  |
| Código y comentarios            | Sí, conforme a sus invariantes |
| Notas al pie                    | Sí                             |
| Referencias cruzadas            | Sí                             |
| Bibliografía                    | Sí                             |
| Apéndices                       | Sí                             |
| Índices                         | Sí                             |

Estar incluido en el alcance no significa que todos los componentes deban traducirse lingüísticamente. Significa que deberán identificarse, recibir un tratamiento explícito y comprobarse durante la integración.

### **5.3. Fuera del alcance actual**

No forma parte de esta definición el desarrollo de una aplicación informática, la creación de un motor propio de traducción, el entrenamiento de modelos, el diseño de una infraestructura multiagente ni la selección definitiva de proveedores y tecnologías.

Estas decisiones corresponden a una etapa posterior de evaluación de mecanismos de ejecución.

# **PARTE II. Principios rectores y reglas generales**

## **6. Fundamentos metodológicos aplicables**

El proceso conserva las siete familias metodológicas establecidas en la consolidación anterior.

|ID|Familia metodológica|Aplicación dentro del proceso|
|---|---|---|
|FM01|Fidelidad y calidad lingüística|Comprensión, traducción y evaluación semántica|
|FM02|Descomposición y organización documental|Preparación, división, integración y reconstrucción|
|FM03|Contexto y conocimiento|Investigación, terminología y contextualización|
|FM04|Aseguramiento y evaluación|Verificación, diagnóstico, corrección y aceptación|
|FM05|Continuidad y trazabilidad|Preservación y recuperación del trabajo|
|FM06|Separación de responsabilidades|Organización de actividades y participantes|
|FM07|Aprovechamiento del conocimiento existente|Selección, adaptación y evaluación de mecanismos|

Estas familias proporcionan las razones metodológicas que justifican las actividades del proceso.

## **7. Reglas generales**

Se establecen las siguientes reglas preliminares para orientar todas las actividades.

|ID|Regla|
|---|---|
|RG01|El documento original constituye la fuente primaria de información|
|RG02|La traducción deberá preservar el significado, no necesariamente la construcción sintáctica|
|RG03|No se deberá agregar, resumir, omitir o reinterpretar silenciosamente contenido|
|RG04|Los términos técnicos deberán tratarse conforme a su significado y contexto|
|RG05|La conservación de expresiones inglesas deberá estar justificada|
|RG06|Toda unidad documental deberá recibir un tratamiento explícito|
|RG07|Las unidades de trabajo deberán conservar sus relaciones con el documento completo|
|RG08|La preparación documental deberá verificarse antes de utilizar sus resultados|
|RG09|La inteligencia artificial deberá recibir conocimiento pertinente para la actividad|
|RG10|Toda traducción deberá someterse a las verificaciones correspondientes|
|RG11|La corrección deberá responder a defectos y causas identificados|
|RG12|Toda modificación deberá considerar sus posibles efectos sobre resultados anteriores|
|RG13|Los resultados válidos deberán reutilizarse cuando continúen siendo pertinentes|
|RG14|La ausencia de señales no deberá interpretarse automáticamente como aceptación|
|RG15|El trabajo y el conocimiento deberán preservarse progresivamente|
|RG16|Los impedimentos operativos deberán distinguirse de los defectos de traducción|
|RG17|Deberán aprovecharse mecanismos existentes antes de desarrollar alternativas propias|
|RG18|Toda incorporación metodológica deberá justificar su utilidad|
|RG19|Los resultados publicados deberán distinguirse de los resultados reproducidos|
|RG20|La finalización deberá determinarse mediante evidencia, no solamente por volumen procesado|

Estas reglas no constituyen una especificación de software. Representan condiciones generales que deberán mantenerse independientemente de la forma de ejecución.

# **PARTE III. Modelo general y ciclo de vida**

## **8. Organización del proceso**

El proceso se organiza en seis fases principales y un conjunto de responsabilidades transversales.

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20340%20672"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><rect%20x%3D"38"%20y%3D"5"%20width%3D"264"%20height%3D"35"%20rx%3D"5"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%2F><text%20x%3D"170"%20y%3D"27"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Necesidad%20de%20traducción<%2Ftext><path%20d%3D"M150%2040%20V61"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"9"%20y%3D"61"%20width%3D"282"%20height%3D"66"%20rx%3D"5"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"150"%20y%3D"77"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Fase%201<%2Ftext><text%20x%3D"150"%20y%3D"94"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Iniciación%20y%20especificación<%2Ftext><text%20x%3D"150"%20y%3D"113"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Proyecto%20de%20traducción%20definido<%2Ftext><path%20d%3D"M150%20127%20V149"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"9"%20y%3D"149"%20width%3D"282"%20height%3D"66"%20rx%3D"5"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"150"%20y%3D"165"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Fase%202<%2Ftext><text%20x%3D"150"%20y%3D"182"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Comprensión%20y%20preparación<%2Ftext><text%20x%3D"150"%20y%3D"201"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Documento%20y%20conocimiento%20preparados<%2Ftext><path%20d%3D"M150%20215%20V237"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"9"%20y%3D"237"%20width%3D"282"%20height%3D"66"%20rx%3D"5"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"150"%20y%3D"253"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Fase%203<%2Ftext><text%20x%3D"150"%20y%3D"270"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Planificación%20y%20cualificación<%2Ftext><text%20x%3D"150"%20y%3D"289"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Unidades%20y%20condiciones%20de%20trabajo<%2Ftext><path%20d%3D"M150%20303%20V325"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"9"%20y%3D"325"%20width%3D"282"%20height%3D"66"%20rx%3D"5"%20stroke%3D"%232563eb"%20fill%3D"%232563eb"%20fill-opacity%3D".08"%2F><text%20x%3D"150"%20y%3D"341"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Fase%204<%2Ftext><text%20x%3D"150"%20y%3D"358"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Producción%20y%20revisión<%2Ftext><text%20x%3D"150"%20y%3D"377"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Unidades%20traducidas%20y%20revisadas<%2Ftext><path%20d%3D"M150%20391%20V413"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"9"%20y%3D"413"%20width%3D"282"%20height%3D"66"%20rx%3D"5"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"150"%20y%3D"429"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Fase%205<%2Ftext><text%20x%3D"150"%20y%3D"446"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Integración%20y%20validación<%2Ftext><text%20x%3D"150"%20y%3D"465"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Documento%20completo%20evaluado<%2Ftext><path%20d%3D"M150%20479%20V501"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"9"%20y%3D"501"%20width%3D"282"%20height%3D"66"%20rx%3D"5"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"150"%20y%3D"517"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Fase%206<%2Ftext><text%20x%3D"150"%20y%3D"534"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Aceptación%2C%20entrega%20y%20cierre<%2Ftext><text%20x%3D"150"%20y%3D"553"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Producto%20y%20conocimiento%20preservados<%2Ftext><path%20d%3D"M291%20358%20H312%20V182%20H291%20M297%20178%20L291%20182%20L297%20186"%20stroke%3D"%2364748b"%20stroke-dasharray%3D"4%203"%20fill%3D"none"%2F><path%20d%3D"M291%20446%20H330%20V94%20H291%20M297%2090%20L291%2094%20L297%2098"%20stroke%3D"%2364748b"%20stroke-dasharray%3D"4%203"%20fill%3D"none"%2F><text%20x%3D"324"%20y%3D"270"%20font-size%3D"9"%20transform%3D"rotate(-90%20324%20270)"%20text-anchor%3D"middle"%20fill%3D"currentColor">Retroalimentación%20y%20ajustes<%2Ftext><path%20d%3D"M150%20567%20V592%20H170%20V610"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"25"%20y%3D"610"%20width%3D"290"%20height%3D"49"%20rx%3D"5"%20stroke%3D"%2315803d"%20fill%3D"%2315803d"%20fill-opacity%3D".08"%2F><text%20x%3D"170"%20y%3D"629"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Documento%20traducido%20y%20aceptado<%2Ftext><text%20x%3D"170"%20y%3D"645"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Evidencias%20y%20conocimiento%20reutilizable<%2Ftext><%2Fsvg>
```

**Responsabilidades transversales**

TTQA

Gestión terminológica

Context Engineering

Trazabilidad

Continuidad

Medición

Gestión de cambios

Aprendizaje

Modelo de ciclo de vida propuesto. Las fases pueden superponerse y retroalimentarse de manera controlada.

## **9. Naturaleza iterativa e incremental**

El proceso no deberá ejecutarse como una secuencia rígida en la que sea necesario completar todo el documento en una fase antes de comenzar la siguiente.

En un libro de 600 páginas, por ejemplo, puede iniciarse la traducción de un capítulo cuya preparación y contextualización hayan concluido, mientras se continúa investigando terminología de capítulos posteriores.

Sin embargo, esto no elimina las dependencias entre actividades.

Una unidad no deberá traducirse utilizando contenido extraído que todavía presenta problemas conocidos de integridad. Tampoco deberá aceptarse definitivamente un capítulo si existen cambios terminológicos pendientes que lo afectan.

El modelo combina tres formas de organización:

|Forma|Aplicación|
|---|---|
|Secuencial|Actividades que dependen necesariamente de resultados anteriores|
|Iterativa|Actividades que requieren evaluación, corrección y refinamiento|
|Incremental|Producción y validación progresiva de partes del documento|

La ejecución paralela podrá utilizarse cuando las dependencias lo permitan, pero no constituye una condición obligatoria del proceso.

## **10. Niveles de aplicación**

La magnitud del documento requiere distinguir diferentes niveles de trabajo.

Nivel 1

Proyecto de traducción

Especificaciones, recursos, alcance y aceptación

Nivel 2

Documento

Estructura global, conocimiento y relaciones

Nivel 3

Parte o capítulo

Coherencia temática y dependencias

Nivel 4

Sección o conjunto de unidades

Continuidad y organización local

Nivel 5

Unidad de traducción

Transformación y revisión del contenido

Nivel 6

Elemento especializado

Término, fórmula, tabla, referencia o figura

Esta jerarquía es conceptual y adaptable. No todos los documentos poseen capítulos, secciones y elementos organizados de la misma manera.

La evaluación deberá realizarse en los niveles pertinentes. La aceptación de todas las unidades individuales no elimina la necesidad de validar el documento completo.

# **PARTE IV. Participantes y responsabilidades**

## **11. Modelo de participación**

Las responsabilidades se definen independientemente de los participantes que las ejecuten.

Una misma persona podría asumir varias responsabilidades, o una actividad podría distribuirse entre personas, modelos de inteligencia artificial y mecanismos deterministas.

No debe confundirse una responsabilidad metodológica con la obligación de crear un agente especializado.

## **12. Inventario de responsabilidades**

|ID|Responsabilidad|Función principal|
|---|---|---|
|R01|Solicitante de traducción|Establecer necesidad y especificaciones|
|R02|Coordinación del proyecto|Organizar actividades, dependencias y progreso|
|R03|Análisis documental|Comprender estructura y características del original|
|R04|Investigación del dominio|Comprender conceptos especializados|
|R05|Gestión terminológica|Resolver y conservar decisiones sobre términos|
|R06|Preparación documental|Obtener y verificar contenido de trabajo|
|R07|Gestión contextual|Proporcionar conocimiento pertinente|
|R08|Traducción|Producir contenido en el idioma de destino|
|R09|Revisión bilingüe|Evaluar correspondencia con el original|
|R10|Revisión lingüística|Evaluar calidad del español de México|
|R11|Aseguramiento de calidad|Organizar controles y evidencias|
|R12|Diagnóstico y corrección|Identificar causas y resolver defectos|
|R13|Integración documental|Ensamblar y reconciliar resultados|
|R14|Reconstrucción documental|Producir el documento final|
|R15|Preservación del conocimiento|Conservar resultados y facilitar continuidad|
|R16|Aceptación|Determinar el cumplimiento de especificaciones|
|R17|Evaluación metodológica|Identificar mejoras del proceso|

## **13. Asignación según capacidades**

|Participante|Responsabilidades potenciales|
|---|---|
|Persona responsable del proyecto|Especificaciones, coordinación y aceptación|
|Especialista lingüístico|Terminología, traducción, revisión y resolución de ambigüedades|
|Especialista del dominio|Validación conceptual y técnica|
|Modelo de inteligencia artificial cualificado|Investigación auxiliar, traducción, evaluación y posedición|
|Mecanismo determinista|Inventario, comparaciones, extracción, controles exactos e integración|
|Herramienta especializada|Tratamiento de elementos documentales concretos|

La asignación deberá fundamentarse en la capacidad de realizar la actividad correspondiente.

Un modelo cualificado para traducir prosa técnica no necesariamente estará cualificado para verificar demostraciones matemáticas o reconstruir diagramas.

## **14. Independencia de la evaluación**

El proceso deberá distinguir la producción de un resultado de su evaluación.

Esto no exige necesariamente utilizar dos modelos diferentes o dos participantes humanos en todos los casos. Sin embargo, utilizar el mismo mecanismo para generar y evaluar puede producir errores correlacionados.

En contenido de mayor riesgo, deberá considerarse una evaluación independiente, un mecanismo de verificación complementario o la intervención de un especialista.

La independencia necesaria dependerá de las especificaciones y de la evidencia obtenida durante la cualificación.

# **PARTE V. Entradas, resultados y productos de trabajo**

## **15. Entradas del proceso integral**

|Entrada|Condición|
|---|---|
|Documento original|Obligatoria|
|Idioma de origen y destino|Obligatoria|
|Necesidad de traducción|Obligatoria|
|Especificaciones particulares|Deberán definirse|
|Traducción existente|Opcional|
|Glosarios previos|Opcional|
|Memorias bilingües|Opcional|
|Documentación del dominio|Según necesidad|
|Guías de estilo|Según necesidad|
|Decisiones terminológicas anteriores|Cuando existan|
|Recursos y mecanismos de ejecución|Deberán identificarse|

## **16. Resultados principales**

El proceso deberá producir tres clases de resultados.

**Producto documental**

Documento traducido completo, reconstruido y evaluado conforme a sus especificaciones.

**Evidencia de conformidad**

Información que permite conocer qué se evaluó, qué defectos se resolvieron y por qué se aceptó el resultado.

**Conocimiento reutilizable**

Terminología, traducciones, decisiones, errores, soluciones y experiencia metodológica.

## **17. Inventario de productos de trabajo**

|ID|Producto de trabajo|Finalidad|
|---|---|---|
|PT01|Especificaciones de traducción|Definir el resultado esperado|
|PT02|Inventario documental|Conocer la totalidad del contenido|
|PT03|Representación de trabajo|Facilitar traducción y reconstrucción|
|PT04|Mapa estructural y conceptual|Identificar relaciones|
|PT05|Recurso terminológico|Administrar conceptos y denominaciones|
|PT06|Conocimiento contextual|Apoyar comprensión y traducción|
|PT07|Plan de trabajo|Organizar unidades y dependencias|
|PT08|Evidencia de cualificación|Demostrar capacidades|
|PT09|Unidades traducidas|Conservar resultados lingüísticos|
|PT10|Hallazgos de evaluación|Identificar posibles problemas|
|PT11|Diagnósticos y correcciones|Resolver defectos|
|PT12|Memoria bilingüe|Reutilizar traducciones válidas|
|PT13|Documento integrado|Reunir contenido y relaciones|
|PT14|Documento reconstruido|Representar el producto final|
|PT15|Evidencia de validación|Comprobar conformidad|
|PT16|Estado recuperable del trabajo|Facilitar continuidad|
|PT17|Documento aceptado|Entregar el producto|
|PT18|Conocimiento metodológico|Mejorar futuras traducciones|

Los productos de trabajo no necesariamente deberán corresponder a 18 archivos diferentes.

Son resultados de información que deberán existir y estar disponibles cuando una actividad los necesite. Su representación física se determinará posteriormente.

# **PARTE VI. Inventario general de actividades**

## **18. Organización de actividades por fase**

Propongo establecer un inventario inicial de actividades identificables y trazables.

Los identificadores A01–A36 se utilizarán exclusivamente para facilitar la organización metodológica y sus referencias posteriores.

|Fase|ID|Actividad|
|---|---|---|
|1|A01|Identificar la necesidad de traducción|
|1|A02|Identificar y preservar el material original|
|1|A03|Establecer especificaciones de traducción|
|1|A04|Determinar la modalidad y viabilidad inicial|
|2|A05|Caracterizar el documento|
|2|A06|Elaborar el inventario documental|
|2|A07|Recuperar la estructura lógica|
|2|A08|Clasificar elementos documentales|
|2|A09|Preparar la representación de trabajo|
|2|A10|Verificar la preparación documental|
|2|A11|Investigar el dominio y sus conceptos|
|2|A12|Establecer recursos terminológicos iniciales|
|3|A13|Identificar dependencias y relaciones|
|3|A14|Definir unidades de trabajo|
|3|A15|Organizar el contexto|
|3|A16|Planificar la producción|
|3|A17|Cualificar mecanismos de ejecución|
|3|A18|Realizar y evaluar un piloto|
|4|A19|Preparar el contexto de cada unidad|
|4|A20|Producir o recuperar la traducción|
|4|A21|Verificar invariantes y cobertura|
|4|A22|Evaluar fidelidad semántica|
|4|A23|Evaluar terminología y calidad lingüística|
|4|A24|Diagnosticar los defectos|
|4|A25|Realizar correcciones|
|4|A26|Verificar las correcciones|
|4|A27|Consolidar la unidad revisada|
|5|A28|Ensamblar unidades traducidas|
|5|A29|Reconciliar el contenido|
|5|A30|Reconstruir el documento|
|5|A31|Validar la integridad documental|
|5|A32|Evaluar la calidad global|
|6|A33|Determinar la aceptación|
|6|A34|Entregar el documento|
|6|A35|Consolidar y preservar el trabajo|
|6|A36|Evaluar y mejorar el proceso|

Estas 36 actividades constituyen una propuesta de descomposición del proceso. No significan 36 operaciones informáticas, instrucciones a modelos ni pasos obligatoriamente independientes.

Algunas actividades podrán realizarse conjuntamente cuando se conserve su propósito y exista evidencia de sus resultados.

# **PARTE VII. Fase 1 — Iniciación y especificación**

## **19. Propósito**

Establecer las condiciones que permitan comprender por qué se requiere la traducción, qué documento deberá tratarse, qué resultado se espera y cuáles son las condiciones que permitirán aceptarlo.

Esta fase recupera principalmente los fundamentos de ISO 11669 y las prácticas profesionales de gestión de proyectos de traducción.

1. Identificar la necesidad de traducción.
    
2. Identificar y preservar el material original.
    
3. Establecer las especificaciones.
    
4. Determinar la modalidad y viabilidad inicial.
    

**Resultado:** proyecto de traducción suficientemente definido para comenzar su preparación.

## **20. A01 — Identificar la necesidad de traducción**

|Aspecto|Definición|
|---|---|
|Propósito|Comprender la necesidad que origina el proyecto|
|Entrada|Solicitud o necesidad identificada|
|Responsabilidad principal|Solicitante y coordinación|
|Resultado|Propósito y alcance inicial|
|Dependencia|Ninguna actividad anterior|
|Fundamentos|FM06, FM07|

El procedimiento deberá identificar quién utilizará la traducción, con qué propósito, en qué idioma y registro, y si se necesita una traducción integral o una recuperación de trabajo existente.

Un manual destinado a operadores puede requerir condiciones diferentes de un libro universitario de Machine Learning, aunque ambos estén escritos en inglés y tengan más de 500 páginas.

La actividad estará suficientemente realizada cuando la necesidad y el producto esperado puedan distinguirse de los mecanismos que eventualmente se utilizarán para producirlo.

## **21. A02 — Identificar y preservar el material original**

|Aspecto|Definición|
|---|---|
|Propósito|Establecer la fuente primaria del proyecto|
|Entrada|Documento o conjunto de documentos|
|Resultado|Material original identificado y preservado|
|Dependencia|A01|
|Fundamentos|FM02, FM05|

Deberá comprobarse la identificación del documento, su edición, versión, extensión, disponibilidad y estado general.

Cuando existan archivos complementarios —por ejemplo, código fuente, imágenes originales o una versión editable— deberán identificarse como recursos adicionales.

Si existe una traducción previa, deberá conservarse como un producto de trabajo separado del original.

No deberá utilizarse una versión modificada como fuente primaria sin establecer explícitamente su relación con el documento original.

## **22. A03 — Establecer especificaciones de traducción**

Las especificaciones constituyen la referencia principal para determinar si el resultado satisface las necesidades.

## **Ejemplo de especificación del proyecto**



Configuración ilustrativa; no establece todavía las condiciones de un documento real.

Idioma original

**Inglés**

Idioma de destino

**Español de México**

Formato inicial

**PDF**

Alcance

**Traducción integral**

Modalidad

Traducción desde el original

Revisión de traducción existente

Presentación documental

Preservar estructura lógica y legibilidad

Preservar distribución visual lo más fielmente posible

Mantener correspondencia estricta entre páginas

Texto incorporado en figuras

Traducir cuando corresponda

Preservar y documentar excepciones

Proporcionar correspondencia bilingüe

Copiar ejemplo

Además de estas condiciones, deberá establecerse el tratamiento de terminología técnica, ambigüedades, elementos invariantes, bibliografía, referencias cruzadas, formato final y evidencia requerida.

Cuando una condición no pueda determinarse inicialmente, deberá registrarse como una cuestión pendiente, evitando que se convierta en una suposición silenciosa.

## **23. A04 — Determinar la modalidad y viabilidad inicial**

El proceso deberá identificar qué material está disponible y cuál es su estado.

|Situación|Tratamiento inicial|
|---|---|
|Solo existe el original|Traducción desde el original|
|Existe una traducción parcial|Recuperación y evaluación de resultados previos|
|Existe una traducción completa sin revisar|Evaluación de cobertura y fidelidad|
|Existe una traducción defectuosa|Diagnóstico y corrección dirigida|
|El PDF presenta problemas de extracción|Preparación documental especializada|
|Faltan recursos esenciales|Identificación del impedimento y alternativas|

La viabilidad inicial no equivale a demostrar que todos los mecanismos funcionarán correctamente. Permite decidir si existen condiciones suficientes para iniciar la preparación y la experimentación.

## **24. Condición de transición de la fase 1**

La fase podrá considerarse suficientemente realizada cuando exista un original identificado, una necesidad comprendida, especificaciones iniciales y una modalidad de trabajo definida.

Las incertidumbres que no impidan comenzar la preparación podrán mantenerse abiertas, siempre que tengan un tratamiento explícito.

# **PARTE VIII. Fase 2 — Comprensión y preparación documental**

## **25. Propósito**

Transformar el conocimiento inicial del documento en una representación suficientemente fiel y organizada para permitir su tratamiento.

Esta fase es una de las principales diferencias entre traducir texto directamente y realizar una traducción técnica integral de documentos PDF.

No se deberá confundir la extracción de caracteres con la recuperación del documento.

## **26. A05 — Caracterizar el documento**

El análisis inicial deberá identificar su naturaleza, dominio, organización y dificultades.

|Dimensión|Elementos por identificar|
|---|---|
|Naturaleza|Libro, manual, especificación, artículos o informe|
|Dominio|Disciplina y áreas especializadas|
|Formato|PDF digital, escaneado o mixto|
|Estructura|Partes, capítulos, secciones y anexos|
|Presentación|Columnas, recuadros y estilos|
|Elementos especializados|Ecuaciones, código, tablas y figuras|
|Dependencias|Referencias internas y convenciones|
|Dificultades|OCR, caracteres, texto gráfico o estructura irregular|

Esta caracterización deberá orientar la selección posterior de procedimientos.

No se pretende utilizar exactamente el mismo tratamiento para una página de prosa continua que para una página con una demostración matemática y tres diagramas.

## **27. A06 — Elaborar el inventario documental**

El inventario establece qué contenido existe y deberá recibir tratamiento.

Por ejemplo, para un documento hipotético:

### **Inventario documental ilustrativo**

Páginas físicas

# **600**

Capítulos

# **18**

Figuras

# **124**

Tablas

# **47**

Ecuaciones

# **286**

Bloques de código

# **53**

Datos hipotéticos utilizados para ilustrar el producto de trabajo PT02.

El inventario deberá facilitar la comprobación de cobertura posterior.

No deberá limitarse a contar páginas, porque una página puede contener múltiples elementos con tratamientos distintos.

Los conteos de capítulos, figuras, ecuaciones y demás categorías deberán mantenerse diferenciados. Su suma no representa necesariamente una cantidad de unidades independientes.

## **28. A07 — Recuperar la estructura lógica**

El documento deberá organizarse conforme a su contenido significativo.

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20340%20252"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><rect%20x%3D"95"%20y%3D"5"%20width%3D"150"%20height%3D"30"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%2F><text%20x%3D"170"%20y%3D"24"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Documento<%2Ftext><path%20d%3D"M170%2035%20V48%20H55%20M170%2048%20H285%20M55%2048%20V62%20M170%2048%20V62%20M285%2048%20V62"%20fill%3D"none"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"3"%20y%3D"62"%20width%3D"104"%20height%3D"32"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"55"%20y%3D"82"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Preliminares<%2Ftext><rect%20x%3D"118"%20y%3D"62"%20width%3D"104"%20height%3D"32"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"170"%20y%3D"82"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Contenido%20principal<%2Ftext><rect%20x%3D"233"%20y%3D"62"%20width%3D"104"%20height%3D"32"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"285"%20y%3D"82"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Apéndices<%2Ftext><path%20d%3D"M170%2094%20V110%20H105%20M170%20110%20H235%20M105%20110%20V123%20M235%20110%20V123"%20fill%3D"none"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"48"%20y%3D"123"%20width%3D"114"%20height%3D"30"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"105"%20y%3D"142"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Capítulo%20A<%2Ftext><rect%20x%3D"178"%20y%3D"123"%20width%3D"114"%20height%3D"30"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"235"%20y%3D"142"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Capítulo%20B<%2Ftext><path%20d%3D"M105%20153%20V174%20M235%20153%20V174"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"48"%20y%3D"174"%20width%3D"114"%20height%3D"27"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"105"%20y%3D"191"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Secciones<%2Ftext><rect%20x%3D"178"%20y%3D"174"%20width%3D"114"%20height%3D"27"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"235"%20y%3D"191"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Secciones<%2Ftext><path%20d%3D"M105%20201%20V215%20H235%20V201%20M170%20215%20V224"%20fill%3D"none"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"43"%20y%3D"224"%20width%3D"254"%20height%3D"23"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".1"%2F><text%20x%3D"170"%20y%3D"239"%20font-size%3D"9.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Párrafos%20·%20fórmulas%20·%20tablas%20·%20figuras<%2Ftext><%2Fsvg>
```

Ejemplo de jerarquía lógica. Deberán conservarse también las relaciones que atraviesan sus ramas.

La estructura deberá contrastarse con el original, considerando el orden de lectura, párrafos que atraviesan páginas, notas, figuras y referencias.

Podrán aprovecharse mecanismos existentes de Document Parsing, CAT y representación intermedia. Su selección no forma parte de esta definición.

## **29. A08 — Clasificar elementos documentales**

Cada elemento deberá recibir una clasificación conforme al tratamiento requerido.

|Clase|Tratamiento|
|---|---|
|Contenido lingüístico|Traducir|
|Identificadores y símbolos|Preservar|
|Terminología especializada|Aplicar decisión contextual|
|Datos numéricos|Preservar valor y asociación|
|Elementos mixtos|Separar contenido traducible e invariante|
|Elementos estructurales|Mantener o reconstruir relaciones|
|Elementos auxiliares|Tratar conforme a su función|
|Contenido ambiguo|Investigar o resolver mediante juicio especializado|

Por ejemplo, un algoritmo podría contener instrucciones de programación, identificadores, comentarios explicativos y etiquetas lingüísticas.

No debería enviarse indiscriminadamente todo ese bloque a una operación de traducción textual.

## **30. A09 — Preparar la representación de trabajo**

La representación deberá permitir acceder al contenido original, organizarlo y conservar sus relaciones.

**Contenido original ilustrativo**

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20145%20190"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><rect%20x%3D"5"%20y%3D"4"%20width%3D"135"%20height%3D"180"%20rx%3D"3"%20fill%3D"%23f8fafc"%20stroke%3D"%2394a3b8"%2F><text%20x%3D"15"%20y%3D"20"%20font-size%3D"10"%20font-weight%3D"600"%20fill%3D"%23334155">3.%20Model%20Training<%2Ftext><rect%20x%3D"15"%20y%3D"31"%20width%3D"112"%20height%3D"2"%20fill%3D"%2394a3b8"%2F><rect%20x%3D"15"%20y%3D"37"%20width%3D"112"%20height%3D"2"%20fill%3D"%2394a3b8"%2F><rect%20x%3D"15"%20y%3D"43"%20width%3D"112"%20height%3D"2"%20fill%3D"%2394a3b8"%2F><rect%20x%3D"15"%20y%3D"49"%20width%3D"112"%20height%3D"2"%20fill%3D"%2394a3b8"%2F><rect%20x%3D"15"%20y%3D"55"%20width%3D"112"%20height%3D"2"%20fill%3D"%2394a3b8"%2F><rect%20x%3D"20"%20y%3D"64"%20width%3D"105"%20height%3D"21"%20fill%3D"%23e2e8f0"%20stroke%3D"%2394a3b8"%2F><text%20x%3D"72"%20y%3D"78"%20text-anchor%3D"middle"%20font-size%3D"9"%20fill%3D"%23334155">L%20%3D%20f(x%2C%20θ)<%2Ftext><rect%20x%3D"15"%20y%3D"94"%20width%3D"112"%20height%3D"2"%20fill%3D"%2394a3b8"%2F><rect%20x%3D"15"%20y%3D"100"%20width%3D"112"%20height%3D"2"%20fill%3D"%2394a3b8"%2F><rect%20x%3D"15"%20y%3D"106"%20width%3D"112"%20height%3D"2"%20fill%3D"%2394a3b8"%2F><rect%20x%3D"25"%20y%3D"114"%20width%3D"95"%20height%3D"39"%20fill%3D"%23dbeafe"%20stroke%3D"%2394a3b8"%2F><path%20d%3D"M35%20145%20L50%20131%20L65%20137%20L95%20122"%20stroke%3D"%2364748b"%20stroke-width%3D"1.5"%20fill%3D"none"%2F><text%20x%3D"72"%20y%3D"163"%20text-anchor%3D"middle"%20font-size%3D"7"%20fill%3D"%23334155">Figure%203.1<%2Ftext><text%20x%3D"72"%20y%3D"177"%20text-anchor%3D"middle"%20font-size%3D"8"%20fill%3D"%2364748b">81<%2Ftext><%2Fsvg>
```

**Representación lógica**

Título

Traducible

Párrafo

Traducible

Ecuación

Invariante

Párrafo

Traducible

Figura

Tratamiento mixto

Pie de figura

Traducible

Ejemplo de separación del contenido y sus funciones, sin imponer un formato de almacenamiento.

La representación de trabajo deberá conservar suficiente información para recuperar la procedencia de las unidades, sus relaciones y las características necesarias para reconstruir el documento.

## **31. A10 — Verificar la preparación documental**

Antes de utilizar la representación obtenida deberá comprobarse que corresponde suficientemente al original.

|Control|Propósito|
|---|---|
|Cobertura|Detectar contenido no recuperado|
|Orden|Identificar alteraciones de lectura|
|Caracteres|Detectar pérdidas o sustituciones|
|Estructura|Comprobar jerarquías|
|Asociaciones|Verificar tablas, figuras y notas|
|Ecuaciones|Preservar símbolos y relaciones|
|Referencias|Mantener correspondencias|
|Continuidad|Identificar elementos divididos entre páginas|

Si se detecta un defecto de extracción, deberá resolverse en esta actividad o en A09.

No deberá compensarse mediante una traducción que intente reconstruir contenido ausente mediante inferencias no verificadas.

## **32. A11 — Investigar el dominio y sus conceptos**

La investigación deberá proporcionar conocimiento suficiente para interpretar el documento.

Comprende la identificación de conceptos centrales, definiciones del autor, convenciones, tecnologías, relaciones conceptuales y antecedentes pertinentes.

La investigación podrá utilizar documentación oficial, literatura especializada, estándares técnicos y otros recursos del dominio.

Sin embargo, las fuentes externas no deberán sustituir las definiciones del autor ni autorizar la modificación silenciosa de sus afirmaciones.

Cuando existan discrepancias, deberán distinguirse de los problemas propiamente lingüísticos.

## **33. A12 — Establecer recursos terminológicos iniciales**

El proceso deberá producir un recurso terminológico que represente conceptos, contextos y decisiones.

|Término|Concepto|Decisión ilustrativa|Justificación|
|---|---|---|---|
|`embedding`|Representación vectorial|Conservar|Uso especializado establecido para el proyecto|
|`training`|Ajuste de parámetros|Entrenamiento|Equivalencia conceptual|
|`batch`|Conjunto procesado conjuntamente|Lote|Denominación técnica adecuada|
|`pipeline`|Secuencia organizada de procesamiento|Conservar o traducir según sentido|Requiere contexto|
|`state`|Condición de un sistema|Estado|Decisión limitada a ese significado|

Estas decisiones son ejemplos metodológicos, no un glosario definitivo.

El recurso terminológico deberá evolucionar durante la traducción. No será necesario resolver exhaustivamente todos los términos de un libro antes de iniciar las primeras unidades, siempre que las decisiones pendientes no comprometan su interpretación.

## **34. Condición de transición de la fase 2**

Deberá existir una preparación documental verificada para el contenido que vaya a procesarse, junto con conocimiento suficiente para comenzar su organización.

Las unidades afectadas por problemas de extracción o interpretación deberán mantenerse identificadas y no avanzar como si hubieran sido preparadas correctamente.

# **PARTE IX. Fase 3 — Planificación, Divide and Conquer y cualificación**

## **35. Propósito**

Organizar el trabajo de manera que las unidades puedan traducirse y evaluarse sin perder las relaciones que les proporcionan significado.

Esta fase recupera directamente los fundamentos de Divide and Conquer, CAT, Context Engineering, Document-Level Machine Translation y las experiencias de `ai-course-notes`.

## **36. A13 — Identificar dependencias y relaciones**

No todas las dependencias son físicas o secuenciales.

|Tipo de dependencia|Ejemplo|
|---|---|
|Estructural|Una subsección pertenece a un capítulo|
|Conceptual|Una definición del capítulo 2 se utiliza en el capítulo 12|
|Terminológica|Varias secciones utilizan el mismo concepto especializado|
|Matemática|Un teorema depende de hipótesis anteriores|
|Referencial|Un párrafo remite a una figura posterior|
|Lingüística|Un pronombre depende de una entidad anterior|
|Operativa|Una unidad requiere una preparación previamente verificada|

El resultado deberá permitir identificar qué conocimiento necesita cada unidad y qué relaciones deberán verificarse durante la reconciliación.

No se exige construir un grafo mediante software. Se exige comprender y preservar las dependencias pertinentes.

## **37. A14 — Definir unidades de trabajo**

La división deberá seguir la estructura lógica y la naturaleza del contenido.

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20340%20263"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><rect%20x%3D"60"%20y%3D"5"%20width%3D"220"%20height%3D"30"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%2F><text%20x%3D"170"%20y%3D"24"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Sección%20técnica<%2Ftext><path%20d%3D"M170%2035%20V50%20H57%20V65"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"5"%20y%3D"65"%20width%3D"104"%20height%3D"45"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"57"%20y%3D"82"%20font-size%3D"10"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Definición<%2Ftext><text%20x%3D"57"%20y%3D"98"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Unidad%20A<%2Ftext><path%20d%3D"M170%2035%20V50%20H170%20V65"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"118"%20y%3D"65"%20width%3D"104"%20height%3D"45"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"170"%20y%3D"82"%20font-size%3D"10"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Demostración<%2Ftext><text%20x%3D"170"%20y%3D"98"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Unidad%20B<%2Ftext><path%20d%3D"M170%2035%20V50%20H283%20V65"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"231"%20y%3D"65"%20width%3D"104"%20height%3D"45"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"283"%20y%3D"82"%20font-size%3D"10"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Ejemplo<%2Ftext><text%20x%3D"283"%20y%3D"98"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Unidad%20C<%2Ftext><path%20d%3D"M109%2087%20H118%20M222%2087%20H231"%20stroke%3D"%2364748b"%20stroke-width%3D"2"%2F><path%20d%3D"M57%20110%20V126%20H170%20M170%20110%20V126%20M283%20110%20V126%20H170%20M170%20126%20V144"%20fill%3D"none"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"40"%20y%3D"144"%20width%3D"260"%20height%3D"36"%20rx%3D"4"%20stroke%3D"%2364748b"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%2F><text%20x%3D"170"%20y%3D"166"%20font-size%3D"10.5"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Contexto%20y%20dependencias%20compartidas<%2Ftext><path%20d%3D"M170%20180%20V199"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"40"%20y%3D"199"%20width%3D"260"%20height%3D"40"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"170"%20y%3D"215"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">Revisión%20conjunta%20de%20la%20sección<%2Ftext><text%20x%3D"170"%20y%3D"229"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Hipótesis%20·%20desarrollo%20·%20conclusión<%2Ftext><text%20x%3D"170"%20y%3D"257"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Tres%20unidades%20de%20traducción%3B%20una%20unidad%20de%20revisión.<%2Ftext><%2Fsvg>
```

El tamaño de las unidades deberá establecerse considerando:

- Integridad conceptual.
    
- Complejidad del contenido.
    
- Dependencias documentales.
    
- Capacidad efectiva de los mecanismos.
    
- Facilidad de revisión y corrección.
    
- Posibilidad de recuperación.
    

No se prescribe un número fijo de páginas o tokens.

## **38. A15 — Organizar el contexto**

El contexto se organizará en diferentes niveles de pertinencia.

|Nivel|Contenido|
|---|---|
|Permanente del proyecto|Especificaciones y reglas generales|
|Global del documento|Propósito, estructura y conceptos principales|
|Específico del dominio|Conocimiento técnico pertinente|
|Compartido|Terminología y convenciones vigentes|
|Local|Contenido relacionado con la unidad|
|Histórico|Decisiones, errores y traducciones pertinentes|

La organización deberá permitir recuperar conocimiento distante sin proporcionar indiscriminadamente todo el historial del proyecto.

Esta responsabilidad puede aprovechar mecanismos existentes de CAT, Translation Memory, Termbase y estrategias documentadas de selección contextual.

## **39. A16 — Planificar la producción**

La planificación deberá considerar la disponibilidad de unidades, sus dependencias, el esfuerzo estimado y las capacidades cualificadas.

Una unidad podrá considerarse disponible para producción cuando:

|Condición|Comprobación|
|---|---|
|Original recuperado|Contenido accesible|
|Preparación|Suficientemente verificada|
|Dependencias|Identificadas y satisfechas cuando sean necesarias|
|Terminología|Decisiones pertinentes disponibles|
|Contexto|Suficiente para comenzar|
|Mecanismo|Cualificado para la actividad|
|Impedimentos|Sin problemas conocidos que impidan su ejecución|

Esto permite distinguir el orden físico del documento del orden necesario para realizar el trabajo.

No obstante, modificar el orden de producción no deberá alterar el orden lógico del documento final.

## **40. A17 — Cualificar mecanismos de ejecución**

La cualificación deberá realizarse de acuerdo con la responsabilidad que se pretende asignar.

|Capacidad|Ejemplos de casos de cualificación|
|---|---|
|Preparación documental|Columnas, notas, tablas y ecuaciones|
|Traducción técnica|Definiciones, ambigüedades y prosa especializada|
|Terminología|Conceptos polisémicos y términos conservados|
|Fidelidad semántica|Negaciones, condiciones, cantidades y modalidad|
|Evaluación|Casos correctos y deliberadamente alterados|
|Corrección|Resolución dirigida sin introducir regresiones|
|Reconstrucción|Preservación de elementos y legibilidad|
|Continuidad|Recuperación de resultados tras una interrupción|

No se considerará suficiente la cualificación general de un modelo de inteligencia artificial.

Deberán conservarse las condiciones de evaluación, las capacidades demostradas y los límites observados.

## **41. A18 — Realizar y evaluar un piloto**

El piloto deberá utilizar contenido representativo del documento real.

Su propósito será comprobar si las actividades preparadas pueden producir resultados aceptables y detectar problemas antes de ampliar el volumen de trabajo.

La evaluación deberá considerar la traducción y también la preparación, la terminología, la revisión, la integración y la reconstrucción.

Seleccionar una muestra representativa

Ejecutar las actividades previstas

Evaluar resultados y esfuerzo

Identificar defectos y causas

Ajustar el proceso o sus mecanismos

Confirmar condiciones para ampliar el trabajo

Si el piloto revela defectos importantes, deberán corregirse las condiciones correspondientes antes de aplicar masivamente el mismo procedimiento.

No será conveniente ampliar el volumen para después descubrir que una regla, herramienta o mecanismo introdujo el mismo defecto en centenares de páginas.

## **42. Condición de transición de la fase 3**

La producción deberá comenzar sobre unidades organizadas, con dependencias pertinentes identificadas, contexto suficiente y mecanismos cuya capacidad haya sido evaluada.

Cuando ya exista una cualificación aplicable, podrá reutilizarse en lugar de repetirla innecesariamente. Será necesario comprobar que las condiciones no han cambiado de manera relevante.

# **PARTE X. Fase 4 — Producción de la traducción**

## **43. Propósito**

Producir unidades traducidas que preserven el contenido y significado original, satisfagan las decisiones terminológicas y hayan recibido las verificaciones correspondientes.

Esta fase constituye el núcleo productivo del proceso.

Recupera las prácticas de traducción profesional, Translating Step-by-Step, AIDA-term, Automatic Post-Editing, MQM, Diagnose, Then Repair y la experiencia de corrección iterativa de `ai-course-notes`.

## **44. Ciclo de producción por unidad**

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20340%20665"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><rect%20x%3D"45"%20y%3D"5"%20width%3D"250"%20height%3D"32"%20rx%3D"5"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%2F><text%20x%3D"170"%20y%3D"25"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Unidad%20disponible<%2Ftext><path%20d%3D"M145%2037%20V55"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"12"%20y%3D"55"%20width%3D"266"%20height%3D"33"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"145"%20y%3D"75"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">A19.%20Contextualizar<%2Ftext><path%20d%3D"M145%2088%20V105"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"12"%20y%3D"105"%20width%3D"266"%20height%3D"33"%20rx%3D"4"%20stroke%3D"%232563eb"%20fill%3D"%232563eb"%20fill-opacity%3D".08"%2F><text%20x%3D"145"%20y%3D"125"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">A20.%20Traducir%20o%20recuperar<%2Ftext><path%20d%3D"M145%20138%20V155"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"12"%20y%3D"155"%20width%3D"266"%20height%3D"33"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"145"%20y%3D"175"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">A21.%20Verificar%20invariantes%20y%20cobertura<%2Ftext><path%20d%3D"M145%20188%20V205"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"12"%20y%3D"205"%20width%3D"266"%20height%3D"33"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"145"%20y%3D"225"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">A22.%20Evaluar%20fidelidad%20semántica<%2Ftext><path%20d%3D"M145%20238%20V255"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"12"%20y%3D"255"%20width%3D"266"%20height%3D"33"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"145"%20y%3D"275"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">A23.%20Evaluar%20terminología%20y%20calidad<%2Ftext><path%20d%3D"M145%20288%20V305"%20stroke%3D"%2394a3b8"%2F><path%20d%3D"M145%20305%20L253%20342%20L145%20379%20L37%20342%20Z"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".07"%2F><text%20x%3D"145"%20y%3D"339"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">¿Existen%20defectos<%2Ftext><text%20x%3D"145"%20y%3D"352"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">pendientes%3F<%2Ftext><path%20d%3D"M253%20342%20H299%20V402%20H278"%20fill%3D"none"%20stroke%3D"%2394a3b8"%2F><text%20x%3D"270"%20y%3D"334"%20font-size%3D"9"%20fill%3D"currentColor">Sí<%2Ftext><rect%20x%3D"155"%20y%3D"388"%20width%3D"123"%20height%3D"29"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".09"%2F><text%20x%3D"216.5"%20y%3D"406"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">A24.%20Diagnosticar<%2Ftext><path%20d%3D"M216%20417%20V435"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"155"%20y%3D"435"%20width%3D"123"%20height%3D"29"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".09"%2F><text%20x%3D"216.5"%20y%3D"453"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">A25.%20Corregir<%2Ftext><path%20d%3D"M216%20464%20V482"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"155"%20y%3D"482"%20width%3D"123"%20height%3D"29"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".09"%2F><text%20x%3D"216.5"%20y%3D"500"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">A26.%20Verificar%20correcciones<%2Ftext><path%20d%3D"M278%20496%20H325%20V221%20H278%20M283%20217%20L278%20221%20L283%20225"%20stroke%3D"%2364748b"%20fill%3D"none"%20stroke-dasharray%3D"4%203"%2F><text%20x%3D"336"%20y%3D"354"%20font-size%3D"9"%20text-anchor%3D"middle"%20transform%3D"rotate(-90%20336%20354)"%20fill%3D"currentColor">Reevaluación%20del%20alcance%20afectado<%2Ftext><path%20d%3D"M145%20379%20H76%20V537%20H145%20V548"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><text%20x%3D"80"%20y%3D"397"%20font-size%3D"9"%20fill%3D"currentColor">No<%2Ftext><rect%20x%3D"12"%20y%3D"548"%20width%3D"266"%20height%3D"34"%20rx%3D"4"%20stroke%3D"%2315803d"%20fill%3D"%2315803d"%20fill-opacity%3D".08"%2F><text%20x%3D"145"%20y%3D"569"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">A27.%20Consolidar%20unidad%20revisada<%2Ftext><path%20d%3D"M145%20582%20V601%20H170%20V613"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"40"%20y%3D"613"%20width%3D"260"%20height%3D"42"%20rx%3D"5"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%2F><text%20x%3D"170"%20y%3D"630"%20font-size%3D"10.5"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Resultado%20disponible%20para%20integración<%2Ftext><text%20x%3D"170"%20y%3D"644"%20font-size%3D"9"%20text-anchor%3D"middle"%20fill%3D"currentColor">Con%20evidencia%20y%20conocimiento%20preservados<%2Ftext><%2Fsvg>
```

Flujo ordinario de producción. Si existe incertidumbre no resuelta, falta de evidencia o un impedimento, la unidad no deberá avanzar automáticamente a consolidación.

Este ciclo no deberá interpretarse como una obligación de utilizar nueve llamadas independientes a modelos de inteligencia artificial.

Las actividades representan responsabilidades que pueden combinarse cuando se demuestre que sus resultados y controles permanecen satisfechos.

## **45. A19 — Preparar el contexto de cada unidad**

|Aspecto|Definición|
|---|---|
|Propósito|Proporcionar conocimiento pertinente|
|Entradas|Unidad original, recursos conceptuales y terminológicos|
|Resultado|Unidad contextualizada|
|Dependencias|A10, A12, A13, A14 y A15|
|Fundamentos|FM01, FM03|

Deberá recuperarse el contenido exacto por traducir, su posición dentro del documento, las definiciones necesarias, las decisiones terminológicas vigentes y las reglas de preservación aplicables.

También podrán recuperarse traducciones anteriores y errores aprendidos, siempre que sean pertinentes.

### **Ejemplo de Context Package**

Unidad hipotética · Capítulo 8 · Sección 8.3

**Contenido original**

During inference, the model uses the previously learned embeddings without updating its weights.

**Conocimiento conceptual**

En este contexto, `weights` corresponde a los parámetros ponderados del modelo. La afirmación describe un comportamiento durante la inferencia.

**Decisiones terminológicas**

|Término|Tratamiento|
|---|---|
|inference|inferencia|
|embeddings|conservar|
|weights|pesos|

**Invariantes semánticos**

La utilización de embeddings aprendidos previamente y la ausencia de actualización de pesos.

**Instrucción metodológica**

Traducir exclusivamente el contenido original. No incorporar las explicaciones auxiliares a la traducción.

El Context Package no es necesariamente un prompt. Puede utilizarse mediante herramientas CAT, documentación auxiliar, mecanismos de recuperación o cualquier procedimiento cualificado.

## **46. A20 — Producir o recuperar la traducción**

La actividad deberá permitir diferentes rutas según el estado y naturaleza de la unidad.

### **46.1. Ruta de traducción directa**

Aplicable cuando el contenido está suficientemente comprendido y no requiere investigación o refinamiento adicional.

Deberá producir una traducción completa utilizando las decisiones terminológicas y reglas aplicables.

### **46.2. Ruta de traducción mediante etapas**

Recupera el principio de Translating Step-by-Step.

Podrá comprender investigación específica, elaboración de un borrador, refinamiento lingüístico y revisión.

Las etapas adicionales deberán responder a una necesidad identificada. No deberán ejecutarse automáticamente cuando no aporten un beneficio comprobable.

### **46.3. Ruta especializada**

Aplicable a definiciones complejas, demostraciones, especificaciones, procedimientos, ambigüedades o contenidos con consecuencias técnicas relevantes.

Podrá requerir investigación del dominio, comparación de alternativas o intervención especializada.

### **46.4. Ruta de recuperación**

Cuando exista una traducción previa, deberá evaluarse su aplicabilidad.

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20340%20245"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><rect%20x%3D"55"%20y%3D"5"%20width%3D"230"%20height%3D"31"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".1"%2F><text%20x%3D"170"%20y%3D"24"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Traducción%20existente<%2Ftext><path%20d%3D"M170%2036%20V53"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"55"%20y%3D"53"%20width%3D"230"%20height%3D"32"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"170"%20y%3D"73"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">Contrastar%20con%20original%20y%20decisiones<%2Ftext><path%20d%3D"M170%2085%20V102%20H56%20M170%20102%20H284%20M56%20102%20V119%20M170%20102%20V119%20M284%20102%20V119"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"4"%20y%3D"119"%20width%3D"106"%20height%3D"45"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"57"%20y%3D"137"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Válida<%2Ftext><text%20x%3D"57"%20y%3D"151"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Reutilizar<%2Ftext><path%20d%3D"M57%20164%20V183%20H170%20V201"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"117"%20y%3D"119"%20width%3D"106"%20height%3D"45"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"170"%20y%3D"137"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Corregible<%2Ftext><text%20x%3D"170"%20y%3D"151"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Poseditar<%2Ftext><path%20d%3D"M170%20164%20V183%20H170%20V201"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"230"%20y%3D"119"%20width%3D"106"%20height%3D"45"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"283"%20y%3D"137"%20font-size%3D"11"%20font-weight%3D"600"%20text-anchor%3D"middle"%20fill%3D"currentColor">Inadecuada<%2Ftext><text%20x%3D"283"%20y%3D"151"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Retraducir<%2Ftext><path%20d%3D"M283%20164%20V183%20H170%20V201"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"45"%20y%3D"201"%20width%3D"250"%20height%3D"34"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%2F><text%20x%3D"170"%20y%3D"222"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">Verificación%20correspondiente<%2Ftext><%2Fsvg>
```

No deberá retraducirse una unidad válida solamente porque fue producida mediante otro mecanismo.

La reutilización dependerá de su correspondencia con el original y las especificaciones vigentes.

## **47. A21 — Verificar invariantes y cobertura**

La revisión deberá identificar si se preservaron los elementos que no debían sufrir modificaciones.

|Elemento|Comprobación|
|---|---|
|Números|Valores y asociaciones|
|Unidades|Magnitud y referencia|
|Fórmulas|Símbolos y relaciones|
|Código|Identificadores y comportamiento|
|URLs|Correspondencia de destinos|
|Referencias|Identidad y asociación|
|Marcadores|Correspondencia estructural|
|Contenido|Ausencia de omisiones o adiciones conocidas|

Deberán aprovecharse verificaciones deterministas cuando la condición pueda comprobarse exactamente.

Sin embargo, la presencia de los mismos números o símbolos no demuestra que mantengan sus relaciones originales. Esas situaciones requerirán evaluación adicional.

## **48. A22 — Evaluar fidelidad semántica**

La evaluación deberá contrastar el original y la traducción para determinar si se preserva el significado.

Deberá prestar atención especial a entidades, afirmaciones, modalidad, negaciones, condiciones, excepciones, relaciones causales, cantidades y grados de certeza.

Original

The algorithm may terminate before convergence if the stopping criterion is met.

Traducción candidata

El algoritmo termina antes de converger cuando se cumple el criterio de detención.

**Hallazgo semántico**

La traducción elimina la modalidad de posibilidad expresada mediante `may`.

Traducción corregida

El algoritmo puede terminar antes de converger si se cumple el criterio de detención.

La evaluación podrá aprovechar MQM, Quality Estimation y otros procedimientos investigados, siempre que sus capacidades estén cualificadas.

Una puntuación global favorable no deberá justificar la aceptación de una alteración de significado previamente identificada.

## **49. A23 — Evaluar terminología y calidad lingüística**

Esta actividad comprende dos responsabilidades relacionadas.

|Evaluación terminológica|Evaluación lingüística|
|---|---|
|Concepto representado|Naturalidad de la expresión|
|Denominación apropiada|Construcción gramatical|
|Uso contextual|Ortografía|
|Consistencia|Registro técnico|
|Términos ingleses autorizados|Adecuación al español de México|

La revisión lingüística deberá evitar el Spanglish sin eliminar indiscriminadamente terminología inglesa legítima.

Por ejemplo, la expresión «realizar el training del modelo» puede requerir una corrección a «realizar el entrenamiento del modelo», conforme a una decisión terminológica apropiada.

En cambio, conservar `embedding` puede constituir una decisión válida si está fundamentada para el dominio y proyecto correspondiente.

La mera detección de palabras inglesas no deberá interpretarse automáticamente como defecto.

## **50. A24 — Diagnosticar los defectos**

El diagnóstico deberá determinar qué ocurrió, dónde ocurrió y qué condición pudo originarlo.

|Origen posible|Ejemplo|
|---|---|
|Preparación|Se perdió una línea durante la extracción|
|Contextualización|No se proporcionó una definición necesaria|
|Terminología|Se utilizó una equivalencia incorrecta|
|Traducción|Se omitió una condición|
|Instrucciones|La solicitud permitió resumir contenido|
|Evaluación|Un mecanismo clasificó una variante válida como error|
|Integración|Una unidad quedó duplicada|
|Operación|La generación terminó de manera incompleta|

El diagnóstico podrá identificar causas confirmadas o hipótesis pendientes de comprobación.

No deberá presentar una causa supuesta como si hubiese sido demostrada.

## **51. A25 — Realizar correcciones**

La corrección deberá responder a la naturaleza del defecto.

**Corrección determinista**

Aplicar cambios exactos cuando el significado y alcance sean inequívocos.

**Corrección por causa compartida**

Resolver una regla, decisión terminológica o condición que afecta múltiples unidades.

**Corrección contextual localizada**

Modificar la traducción del contenido afectado mediante comprensión de su significado.

**Resolución especializada**

Investigar problemas que no pudieron resolverse mediante las rutas anteriores.

La corrección deberá limitarse al alcance necesario cuando sea posible.

Una traducción válida no deberá sustituirse completamente para corregir un defecto localizado, salvo que exista una razón fundamentada.

## **52. A26 — Verificar las correcciones**

Después de modificar un resultado deberá comprobarse:

- Que el defecto original fue resuelto.
    
- Que la corrección preserva los elementos válidos.
    
- Que no se introdujeron nuevas alteraciones.
    
- Que se revisaron las unidades afectadas por cambios compartidos.
    
- Que el conocimiento actualizado permanece consistente.
    

Si el defecto persiste después de una corrección, deberá revisarse el diagnóstico o la capacidad del mecanismo utilizado.

No se establecerá todavía un número fijo de reintentos.

El proceso deberá impedir iteraciones improductivas, identificando cuándo es necesario cambiar la estrategia o solicitar una resolución especializada.

## **53. A27 — Consolidar la unidad revisada**

Una unidad deberá considerarse disponible para integración cuando:

|Condición|Resultado esperado|
|---|---|
|Traducción|Contenido completo|
|Fidelidad|Evaluación correspondiente realizada|
|Terminología|Decisiones vigentes aplicadas|
|Invariantes|Verificaciones pertinentes realizadas|
|Defectos|Resueltos o tratados explícitamente|
|Trazabilidad|Correspondencia recuperable con el original|
|Preservación|Resultado y evidencia disponibles|

La consolidación de una unidad no representa todavía la aceptación definitiva del documento.

Podrán aparecer inconsistencias durante la reconciliación global que requieran volver a evaluar unidades previamente revisadas.

## **54. Condición de transición de la fase 4**

El contenido deberá estar disponible en unidades revisadas y trazables, con sus hallazgos, correcciones y decisiones correspondientes.

La integración podrá comenzar de forma incremental sobre conjuntos suficientemente completos, sin necesidad de esperar la traducción de todas las páginas.

Sin embargo, la aceptación global requerirá comprobar la totalidad del alcance.

# **PARTE XI. Fase 5 — Integración, reconciliación y validación documental**

## **55. Propósito**

Transformar las unidades traducidas y revisadas en un documento completo, coherente y utilizable.

Esta fase materializa la parte Conquer de Divide and Conquer.

No basta con haber resuelto correctamente los problemas individuales. Es necesario comprobar que su integración conserva las relaciones que daban significado al documento original.

## **56. A28 — Ensamblar unidades traducidas**

El ensamblaje deberá recuperar el orden y pertenencia de las unidades.

Deberá comprobarse que todas las unidades esperadas están presentes, que no existen duplicaciones indebidas y que se conservan los vínculos con sus componentes estructurales.

El resultado será contenido integrado, aunque todavía podrá requerir reconciliación.

## **57. A29 — Reconciliar el contenido**

La reconciliación deberá comprobar relaciones que no pueden evaluarse adecuadamente mediante la revisión aislada de unidades.

|Nivel|Comprobaciones|
|---|---|
|Entre párrafos|Continuidad, referencias y correferencia|
|Entre secciones|Definiciones y relaciones argumentativas|
|Entre capítulos|Terminología y conceptos compartidos|
|Entre prosa y ecuaciones|Correspondencia de símbolos y explicaciones|
|Entre prosa y tablas|Valores, resultados y asociaciones|
|Entre texto y figuras|Referencias, etiquetas y significado|
|Documento completo|Convenciones, estilo y coherencia|

### **Ejemplo de reconciliación**

Resultados revisados individualmente

Capítulo 2

política de actuación

Capítulo 7

estrategia

Capítulo 14

política

**Reconciliación conceptual**

Determinar si las tres expresiones corresponden a un mismo concepto de `policy` o si representan sentidos diferentes.

Si representan el mismo concepto y la variación resulta perjudicial, se aplica la decisión terminológica correspondiente a las unidades afectadas.

La reconciliación no consiste en imponer uniformidad absoluta.

Diferentes expresiones pueden resultar válidas cuando preservan el concepto y no introducen ambigüedades.

## **58. A30 — Reconstruir el documento**

El contenido traducido deberá reintegrarse en una representación documental que satisfaga las especificaciones.

La reconstrucción deberá conservar o restablecer, según corresponda, jerarquías, figuras, tablas, ecuaciones, referencias, índices y características de presentación.

Los antecedentes de CAT, Okapi, BabelDOC y PDFMathTranslate proporcionan mecanismos que deberán evaluarse antes de considerar una implementación propia.

La selección concreta dependerá de la naturaleza del PDF y de los requisitos visuales del proyecto.

## **59. A31 — Validar la integridad documental**

La validación deberá comprobar el producto reconstruido frente al original y los productos de trabajo correspondientes.

|Control|Evidencia requerida|
|---|---|
|Cobertura|Correspondencia de unidades y elementos|
|Orden|Organización correcta del contenido|
|Tablas|Preservación de encabezados y asociaciones|
|Fórmulas|Conservación de símbolos y relaciones|
|Figuras|Preservación del contenido y tratamiento lingüístico|
|Referencias|Destinos válidos|
|Índices|Correspondencia con el documento resultante|
|Caracteres|Representación correcta|
|Presentación|Legibilidad y ausencia de truncamientos|

La reconstrucción puede introducir defectos nuevos, incluso cuando las traducciones individuales son correctas.

Por ello, deberá realizarse una validación del producto generado, no solamente de los archivos o unidades utilizados para construirlo.

## **60. A32 — Evaluar la calidad global**

La evaluación global deberá considerar el documento como una unidad comunicativa.

No deberá limitarse a calcular el promedio de evaluaciones individuales.

Podrá recuperar procedimientos de Document-Level Machine Translation, SEGALE, TermJudge y MQM, complementados por controles documentales.

Deberán distinguirse:

|Dimensión|Pregunta|
|---|---|
|Semántica|¿El documento expresa el conocimiento original?|
|Lingüística|¿Puede leerse naturalmente en español de México?|
|Terminológica|¿Las decisiones son conceptualmente consistentes?|
|Discursiva|¿Se preservan las relaciones argumentativas?|
|Documental|¿Todos los componentes fueron tratados correctamente?|
|Funcional|¿El documento resulta utilizable para su propósito?|

La evaluación global podrá identificar defectos que requieran regresar a preparación, terminología, contextualización, traducción o reconstrucción.

La corrección deberá realizarse en la actividad donde se origine el problema.

## **61. Condición de transición de la fase 5**

Deberá existir un documento reconstruido con evidencia de cobertura, integridad, reconciliación y evaluación global.

Los defectos o incertidumbres que impidan satisfacer las especificaciones deberán mantenerse abiertos hasta su resolución.

Un archivo PDF generado correctamente no constituye, por sí mismo, evidencia suficiente para pasar a aceptación.

# **PARTE XII. Fase 6 — Aceptación, entrega y cierre**

## **62. Propósito**

Determinar si el documento resultante satisface la necesidad de traducción, entregar el producto correspondiente y conservar los conocimientos necesarios para futuras actividades.

## **63. A33 — Determinar la aceptación**

La aceptación deberá realizarse mediante la comparación entre especificaciones y evidencia obtenida.

|Condición|Evidencia|
|---|---|
|Alcance completo|Inventario y cobertura reconciliados|
|Fidelidad semántica|Evaluaciones correspondientes|
|Calidad lingüística|Revisión del idioma de destino|
|Terminología|Decisiones aplicadas y conflictos resueltos|
|Integridad documental|Validación del documento reconstruido|
|Defectos pendientes|Situación y tratamiento explícitos|
|Trazabilidad|Correspondencia con el original|
|Presentación|Cumplimiento de especificaciones|

La decisión podrá adoptar diferentes resultados.

|Resultado|Significado|
|---|---|
|Aceptado|Satisface las condiciones establecidas|
|Requiere corrección|Existen incumplimientos que deben resolverse|
|Requiere evidencia adicional|No existe información suficiente para decidir|
|Impedido|Una condición externa o técnica impide finalizar|
|Entrega parcial|Se entrega un alcance delimitado, sin declarar completo el documento|

No deberá utilizarse la entrega parcial para declarar terminado un alcance que permanece incompleto.

## **64. A34 — Entregar el documento**

La entrega deberá incluir el documento traducido en el formato especificado y los productos complementarios acordados.

Según las necesidades del proyecto, podrá incluir glosario, correspondencia bilingüe, relación de excepciones, informe de evaluación y evidencia de integridad.

La evidencia que no forme parte de la entrega al destinatario deberá preservarse cuando sea necesaria para la continuidad o revisión posterior.

## **65. A35 — Consolidar y preservar el trabajo**

El cierre deberá permitir recuperar qué se hizo, qué decisiones se adoptaron, qué contenido fue aceptado y cuáles fueron las condiciones del trabajo.

Esta actividad no sustituye la preservación progresiva durante las fases anteriores.

Su propósito consiste en consolidar el estado final de manera comprensible y reutilizable.

## **66. A36 — Evaluar y mejorar el proceso**

La evaluación metodológica deberá considerar la efectividad de las actividades y mecanismos utilizados.

|Aspecto|Pregunta|
|---|---|
|Preparación|¿Se recuperó correctamente el contenido?|
|Contexto|¿Fue suficiente y pertinente?|
|Terminología|¿Previno inconsistencias?|
|Producción|¿Qué rutas resultaron adecuadas?|
|Evaluación|¿Qué defectos fueron detectados o pasaron inadvertidos?|
|Corrección|¿Se resolvieron las causas?|
|Integración|¿Qué problemas aparecieron globalmente?|
|Continuidad|¿Se pudo recuperar el trabajo?|
|Productividad|¿Qué actividades introdujeron esfuerzo innecesario?|
|Aprendizaje|¿Qué conocimiento puede reutilizarse?|

La mejora deberá fundamentarse en resultados observados.

No toda dificultad requiere modificar el proceso general. Algunas podrán resolverse ajustando un mecanismo, una instrucción, un recurso terminológico o una condición particular del proyecto.

# **PARTE XIII. Responsabilidades transversales**

## **67. Naturaleza de las responsabilidades transversales**

Las seis fases anteriores organizan el ciclo de vida de la traducción.

Sin embargo, determinadas responsabilidades deberán mantenerse activas durante varias fases y no podrán tratarse como actividades que se realizan exclusivamente una vez.

Se propone identificar ocho responsabilidades transversales.

|ID|Responsabilidad transversal|
|---|---|
|RT01|Technical Translation Quality Assurance|
|RT02|Gestión terminológica|
|RT03|Context Engineering|
|RT04|Trazabilidad|
|RT05|Preservación y continuidad|
|RT06|Medición y seguimiento|
|RT07|Gestión de cambios e impacto|
|RT08|Aprendizaje y mejora continua|

## **68. Aplicación durante el ciclo de vida**

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20340%20334"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><rect%20x%3D"136"%20y%3D"12"%20width%3D"29"%20height%3D"25"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%20stroke%3D"%2394a3b8"%2F><text%20x%3D"150.5"%20y%3D"28"%20text-anchor%3D"middle"%20font-size%3D"10"%20font-weight%3D"600"%20fill%3D"currentColor">F1<%2Ftext><rect%20x%3D"169"%20y%3D"12"%20width%3D"29"%20height%3D"25"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%20stroke%3D"%2394a3b8"%2F><text%20x%3D"183.5"%20y%3D"28"%20text-anchor%3D"middle"%20font-size%3D"10"%20font-weight%3D"600"%20fill%3D"currentColor">F2<%2Ftext><rect%20x%3D"202"%20y%3D"12"%20width%3D"29"%20height%3D"25"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%20stroke%3D"%2394a3b8"%2F><text%20x%3D"216.5"%20y%3D"28"%20text-anchor%3D"middle"%20font-size%3D"10"%20font-weight%3D"600"%20fill%3D"currentColor">F3<%2Ftext><rect%20x%3D"235"%20y%3D"12"%20width%3D"29"%20height%3D"25"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%20stroke%3D"%2394a3b8"%2F><text%20x%3D"249.5"%20y%3D"28"%20text-anchor%3D"middle"%20font-size%3D"10"%20font-weight%3D"600"%20fill%3D"currentColor">F4<%2Ftext><rect%20x%3D"268"%20y%3D"12"%20width%3D"29"%20height%3D"25"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%20stroke%3D"%2394a3b8"%2F><text%20x%3D"282.5"%20y%3D"28"%20text-anchor%3D"middle"%20font-size%3D"10"%20font-weight%3D"600"%20fill%3D"currentColor">F5<%2Ftext><rect%20x%3D"301"%20y%3D"12"%20width%3D"29"%20height%3D"25"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%20stroke%3D"%2394a3b8"%2F><text%20x%3D"315.5"%20y%3D"28"%20text-anchor%3D"middle"%20font-size%3D"10"%20font-weight%3D"600"%20fill%3D"currentColor">F6<%2Ftext><text%20x%3D"4"%20y%3D"58"%20font-size%3D"10"%20fill%3D"currentColor">TTQA<%2Ftext><rect%20x%3D"136"%20y%3D"44"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><rect%20x%3D"169"%20y%3D"44"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"202"%20y%3D"44"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"235"%20y%3D"44"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"268"%20y%3D"44"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"301"%20y%3D"44"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><text%20x%3D"4"%20y%3D"89"%20font-size%3D"10"%20fill%3D"currentColor">Terminología<%2Ftext><rect%20x%3D"136"%20y%3D"75"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><rect%20x%3D"169"%20y%3D"75"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"202"%20y%3D"75"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"235"%20y%3D"75"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"268"%20y%3D"75"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"301"%20y%3D"75"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><text%20x%3D"4"%20y%3D"120"%20font-size%3D"10"%20fill%3D"currentColor">Context%20Engineering<%2Ftext><rect%20x%3D"136"%20y%3D"106"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><rect%20x%3D"169"%20y%3D"106"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"202"%20y%3D"106"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"235"%20y%3D"106"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"268"%20y%3D"106"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"301"%20y%3D"106"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><text%20x%3D"4"%20y%3D"151"%20font-size%3D"10"%20fill%3D"currentColor">Trazabilidad<%2Ftext><rect%20x%3D"136"%20y%3D"137"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"169"%20y%3D"137"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"202"%20y%3D"137"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"235"%20y%3D"137"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"268"%20y%3D"137"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"301"%20y%3D"137"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><text%20x%3D"4"%20y%3D"182"%20font-size%3D"10"%20fill%3D"currentColor">Continuidad<%2Ftext><rect%20x%3D"136"%20y%3D"168"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><rect%20x%3D"169"%20y%3D"168"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"202"%20y%3D"168"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"235"%20y%3D"168"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"268"%20y%3D"168"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"301"%20y%3D"168"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><text%20x%3D"4"%20y%3D"213"%20font-size%3D"10"%20fill%3D"currentColor">Medición<%2Ftext><rect%20x%3D"136"%20y%3D"199"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><rect%20x%3D"169"%20y%3D"199"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><rect%20x%3D"202"%20y%3D"199"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"235"%20y%3D"199"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"268"%20y%3D"199"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"301"%20y%3D"199"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><text%20x%3D"4"%20y%3D"244"%20font-size%3D"10"%20fill%3D"currentColor">Gestión%20de%20cambios<%2Ftext><rect%20x%3D"136"%20y%3D"230"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"169"%20y%3D"230"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"202"%20y%3D"230"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"235"%20y%3D"230"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"268"%20y%3D"230"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"301"%20y%3D"230"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><text%20x%3D"4"%20y%3D"275"%20font-size%3D"10"%20fill%3D"currentColor">Aprendizaje<%2Ftext><rect%20x%3D"136"%20y%3D"261"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%20stroke%3D"none"%2F><rect%20x%3D"169"%20y%3D"261"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"202"%20y%3D"261"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"235"%20y%3D"261"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"268"%20y%3D"261"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"301"%20y%3D"261"%20width%3D"29"%20height%3D"22"%20rx%3D"3"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%20stroke%3D"none"%2F><rect%20x%3D"7"%20y%3D"306"%20width%3D"12"%20height%3D"12"%20rx%3D"2"%20fill%3D"%232563eb"%20fill-opacity%3D".73"%2F><text%20x%3D"25"%20y%3D"316"%20font-size%3D"9.5"%20fill%3D"currentColor">Participación%20predominante<%2Ftext><rect%20x%3D"184"%20y%3D"306"%20width%3D"12"%20height%3D"12"%20rx%3D"2"%20fill%3D"%2364748b"%20fill-opacity%3D".19"%2F><text%20x%3D"202"%20y%3D"316"%20font-size%3D"9.5"%20fill%3D"currentColor">Participación%20de%20apoyo<%2Ftext><%2Fsvg>
```

Distribución metodológica propuesta. La intensidad de participación podrá variar según las necesidades del documento.

## **69. RT01 — Technical Translation Quality Assurance**

TTQA deberá prevenir, detectar, diagnosticar y comprobar la resolución de problemas durante todo el ciclo de vida.

Sus principales responsabilidades serán establecer condiciones de calidad, comprobar resultados intermedios, identificar defectos, mantener evidencia y apoyar las decisiones de aceptación.

TTQA no deberá convertirse en una actividad separada que recibe miles de páginas traducidas al final del proceso sin conocer sus condiciones de producción.

## **70. RT02 — Gestión terminológica**

La gestión terminológica deberá mantenerse activa desde la investigación inicial hasta la validación global.

Comprende la identificación de términos, investigación conceptual, selección de denominaciones, resolución de discrepancias, aplicación de decisiones y revisión de consistencia.

Cuando se adopte una nueva decisión, deberá evaluarse si afecta unidades previamente traducidas.

El glosario no se considerará un producto inmutable.

## **71. RT03 — Context Engineering**

Esta responsabilidad deberá mantener disponible el conocimiento necesario para interpretar, traducir, revisar y corregir el contenido.

Deberá evitar tanto la insuficiencia de contexto como la acumulación indiscriminada de información.

El conocimiento recuperado deberá distinguir su procedencia y vigencia.

No deberá incorporarse al contenido traducido información externa que solamente tenía la finalidad de explicar o contextualizar el original.

## **72. RT04 — Trazabilidad**

La trazabilidad deberá permitir recuperar las relaciones entre:

Documento original

Elemento o unidad documental

Traducción y versiones

Evaluaciones y hallazgos

Correcciones y decisiones

Resultado integrado

La trazabilidad deberá ser suficiente para identificar el origen de un contenido, comprender su transformación y localizar los elementos afectados por una corrección.

No implica necesariamente conservar todos los datos internos de ejecución de una herramienta. Deberá preservarse la información que tenga valor para la revisión, recuperación o aprendizaje.

## **73. RT05 — Preservación y continuidad**

El proceso deberá poder suspenderse y retomarse sin depender exclusivamente de la sesión que realizó el trabajo.

Deberá conservarse el material original, las unidades preparadas, traducciones, decisiones terminológicas, hallazgos, correcciones, estados y evidencias.

### **73.1. Suspensión controlada**

Cuando sea necesario interrumpir el trabajo, deberán identificarse:

|Información|Propósito|
|---|---|
|Trabajo realizado|Evitar su repetición|
|Trabajo en curso|Conocer resultados parciales|
|Trabajo pendiente|Determinar la continuación|
|Defectos abiertos|Recuperar problemas pendientes|
|Decisiones vigentes|Mantener consistencia|
|Impedimentos|Comprender restricciones|
|Resultados reutilizables|Preservar avances válidos|

### **73.2. Recuperación**

La reanudación deberá comenzar comprendiendo el estado preservado.

Será necesario comprobar si cambiaron el original, las especificaciones, las decisiones terminológicas o las condiciones de los mecanismos utilizados.

Los resultados válidos deberán reutilizarse. Los resultados afectados por cambios deberán reevaluarse conforme a su alcance.

La continuidad no consiste en volver a ejecutar todo el proceso desde el principio.

## **74. RT06 — Medición y seguimiento**

El seguimiento deberá permitir conocer el progreso real sin confundir actividad con resultados.

Por ejemplo, consideremos un inventario hipotético de 1,000 unidades de traducción.

## **Ejemplo de seguimiento del trabajo**

Revisadas y disponibles para integración

300

Traducidas, pendientes de revisión

150

Con defectos pendientes

50

Preparadas, pendientes de traducción

200

Pendientes de preparación

300

Contenido traducido

# **50 %**

Disponible para integración

# **30 %**

Datos hipotéticos. Las categorías son mutuamente excluyentes para este ejemplo. No representan aceptación definitiva del documento.

El ejemplo demuestra por qué es necesario mantener indicadores diferenciados.

Un proyecto puede haber producido traducciones para el 50 % del contenido, mientras solamente el 30 % está disponible para integración.

### **74.1. Indicadores metodológicos preliminares**

|Indicador|Finalidad|
|---|---|
|Cobertura de preparación|Conocer cuánto contenido está preparado|
|Cobertura de traducción|Conocer cuánto contenido fue traducido|
|Cobertura de revisión|Conocer cuánto contenido recibió evaluación|
|Defectos pendientes|Identificar problemas sin resolver|
|Cobertura de integración|Conocer cuánto contenido fue reunificado|
|Cobertura de validación|Conocer qué contenido fue evaluado globalmente|
|Reutilización|Identificar trabajo válido recuperado|
|Regresiones|Detectar defectos introducidos por modificaciones|
|Esfuerzo total|Evaluar productividad|
|Aceptación|Determinar cumplimiento de especificaciones|

La medición deberá especificar su unidad, alcance y denominador.

La cantidad de páginas, palabras, segmentos o tokens no deberá utilizarse indistintamente para expresar el mismo indicador.

## **75. RT07 — Gestión de cambios e impacto**

Los cambios podrán originarse en las especificaciones, el documento original, el conocimiento del dominio, la terminología o los mecanismos de ejecución.

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20340%20302"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><rect%20x%3D"50"%20y%3D"5"%20width%3D"240"%20height%3D"33"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".1"%2F><text%20x%3D"170"%20y%3D"26"%20text-anchor%3D"middle"%20font-size%3D"11"%20font-weight%3D"600"%20fill%3D"currentColor">Cambio%20identificado<%2Ftext><path%20d%3D"M170%2038%20V54"%20stroke%3D"%2394a3b8"%2F><rect%20x%3D"50"%20y%3D"54"%20width%3D"240"%20height%3D"33"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".08"%2F><text%20x%3D"170"%20y%3D"75"%20text-anchor%3D"middle"%20font-size%3D"11"%20fill%3D"currentColor">Analizar%20su%20alcance%20e%20impacto<%2Ftext><path%20d%3D"M170%2087%20V103"%20stroke%3D"%2394a3b8"%2F><path%20d%3D"M170%20103%20L280%20141%20L170%20179%20L60%20141%20Z"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".07"%2F><text%20x%3D"170"%20y%3D"138"%20text-anchor%3D"middle"%20font-size%3D"10"%20fill%3D"currentColor">¿Afecta%20resultados<%2Ftext><text%20x%3D"170"%20y%3D"151"%20text-anchor%3D"middle"%20font-size%3D"10"%20fill%3D"currentColor">existentes%3F<%2Ftext><path%20d%3D"M60%20141%20H35%20V199%20H79%20M280%20141%20H305%20V199%20H261"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><text%20x%3D"29"%20y%3D"133"%20font-size%3D"9"%20fill%3D"currentColor">No<%2Ftext><text%20x%3D"299"%20y%3D"133"%20font-size%3D"9"%20fill%3D"currentColor">Sí<%2Ftext><rect%20x%3D"4"%20y%3D"199"%20width%3D"150"%20height%3D"39"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".07"%2F><text%20x%3D"79"%20y%3D"214"%20text-anchor%3D"middle"%20font-size%3D"10"%20fill%3D"currentColor">Conservar%20resultados<%2Ftext><text%20x%3D"79"%20y%3D"227"%20text-anchor%3D"middle"%20font-size%3D"9"%20fill%3D"currentColor">Aplicar%20en%20trabajo%20futuro<%2Ftext><rect%20x%3D"186"%20y%3D"199"%20width%3D"150"%20height%3D"39"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".1"%2F><text%20x%3D"261"%20y%3D"214"%20text-anchor%3D"middle"%20font-size%3D"10"%20fill%3D"currentColor">Reevaluar%20afectados<%2Ftext><text%20x%3D"261"%20y%3D"227"%20text-anchor%3D"middle"%20font-size%3D"9"%20fill%3D"currentColor">Corregir%20cuando%20corresponda<%2Ftext><path%20d%3D"M79%20238%20V251%20H170%20V263%20M261%20238%20V251%20H170"%20stroke%3D"%2394a3b8"%20fill%3D"none"%2F><rect%20x%3D"40"%20y%3D"263"%20width%3D"260"%20height%3D"31"%20rx%3D"4"%20stroke%3D"%2394a3b8"%20fill%3D"%2364748b"%20fill-opacity%3D".12"%2F><text%20x%3D"170"%20y%3D"283"%20text-anchor%3D"middle"%20font-size%3D"10.5"%20fill%3D"currentColor">Consolidar%20decisión%20y%20estado%20vigente<%2Ftext><%2Fsvg>
```

Un cambio no deberá provocar automáticamente la invalidación del documento completo.

Tampoco deberá aplicarse sin considerar los resultados que dependían de la decisión anterior.

## **76. RT08 — Aprendizaje y mejora continua**

El aprendizaje deberá conservarse durante el trabajo, no exclusivamente al finalizar.

El proceso deberá distinguir una solución particular de una regla generalizable.

Una corrección podrá convertirse en conocimiento reutilizable cuando se comprenda su causa, se determine su alcance y exista evidencia de su efectividad.

Esto permite recuperar la experiencia de `translation_memory.jsonl` de `ai-course-notes`, manteniendo su responsabilidad diferenciada respecto de una Translation Memory convencional.

# **PARTE XIV. Relaciones y dependencias entre actividades**

## **77. Dependencias principales**

El siguiente inventario establece las principales dependencias de información.

No representa una secuencia rígida de ejecución ni una cadena de llamadas informáticas.

|Actividad|Requiere principalmente|Habilita|
|---|---|---|
|A01. Identificar necesidad|Solicitud|A02, A03|
|A02. Preservar original|Material disponible|A05, A06|
|A03. Especificar|Necesidad y material|A04 y demás actividades|
|A04. Determinar modalidad|Especificaciones y estado|Preparación y planificación|
|A05. Caracterizar|Original|A06, A07, A08|
|A06. Inventariar|Original y caracterización|A09, A10, A31|
|A07. Recuperar estructura|Original|A09, A13|
|A08. Clasificar elementos|Caracterización e inventario|A09, A21|
|A09. Preparar representación|Estructura y clasificación|A10|
|A10. Verificar preparación|Original y representación|A14, A19|
|A11. Investigar dominio|Documento y fuentes|A12, A15|
|A12. Gestionar terminología inicial|Conceptos y fuentes|A15, A19, A23|
|A13. Identificar dependencias|Estructura y conceptos|A14, A15|
|A14. Definir unidades|Preparación y dependencias|A16, A19|
|A15. Organizar contexto|Conocimiento y relaciones|A19|
|A16. Planificar producción|Unidades y dependencias|A18, A19|
|A17. Cualificar|Capacidades y condiciones|A18 y ejecución|
|A18. Evaluar piloto|Preparación, planificación y capacidades|Ampliación de producción|
|A19. Contextualizar|Unidad y conocimiento|A20|
|A20. Traducir o recuperar|Original contextualizado|A21, A22, A23|
|A21. Verificar invariantes|Original y traducción|A24, A27|
|A22. Evaluar significado|Original y traducción|A24, A27|
|A23. Evaluar lenguaje|Traducción y terminología|A24, A27|
|A24. Diagnosticar|Hallazgos|A25|
|A25. Corregir|Diagnóstico|A26|
|A26. Verificar correcciones|Resultado corregido|A24 o A27|
|A27. Consolidar unidad|Resultado y evidencia|A28|
|A28. Ensamblar|Unidades revisadas|A29|
|A29. Reconciliar|Contenido integrado|A30|
|A30. Reconstruir|Contenido y estructura|A31|
|A31. Validar integridad|Documento reconstruido|A32, A33|
|A32. Evaluar globalmente|Original y documento resultante|A33 o correcciones|
|A33. Determinar aceptación|Especificaciones y evidencia|A34 o correcciones|
|A34. Entregar|Resultado aceptado|Cierre|
|A35. Preservar|Resultados de todas las fases|Continuidad y reutilización|
|A36. Mejorar proceso|Evidencia y experiencia|Proyectos y ciclos posteriores|

## **78. Relaciones de retroalimentación**

El proceso deberá contemplar, como mínimo, los siguientes retornos.

|Problema identificado|Actividad a reconsiderar|
|---|---|
|Especificación insuficiente|A03|
|Contenido ausente|A06, A09, A10|
|Estructura incorrecta|A07, A09|
|Concepto no comprendido|A11|
|Decisión terminológica incorrecta|A12 y RT02|
|Fragmentación inadecuada|A13, A14|
|Contexto insuficiente|A15, A19|
|Mecanismo no cualificado|A17, A18|
|Traducción defectuosa|A24, A25|
|Corrección ineficaz|A24|
|Inconsistencia global|A29 y actividades afectadas|
|Problema de presentación|A30|
|Evidencia insuficiente de aceptación|Actividades de evaluación correspondientes|

Esta organización evita que todos los problemas detectados se conviertan automáticamente en solicitudes de retraducción.

# **PARTE XV. Estados, excepciones y condiciones de control**

## **79. Estado del trabajo**

No considero suficiente utilizar una clasificación binaria de «traducido» y «no traducido».

Para conocer el progreso real, propongo distinguir tres dimensiones del estado de una unidad.

|Dimensión|Qué representa|
|---|---|
|Producción|Qué actividad se ha realizado|
|Calidad|Qué se conoce sobre el resultado|
|Disponibilidad operativa|Si puede continuarse el trabajo|

Esta separación evita confundir una unidad traducida con una unidad aceptada o una unidad temporalmente impedida con una unidad defectuosa.

### **79.1. Estados de producción**

Identificada

Preparada

Contextualizada

Traducida

Revisada

Disponible para integración

Integrada

Secuencia ordinaria. Una modificación puede requerir regresar a una actividad anterior.

### **79.2. Condiciones de calidad**

|Condición|Interpretación|
|---|---|
|No evaluada|No existe evaluación suficiente|
|Señales pendientes|Existen indicios que requieren análisis|
|Defectos confirmados|Se identificaron incumplimientos|
|En corrección|Se está resolviendo un problema|
|Requiere reevaluación|Cambió un resultado o una condición|
|Revisada satisfactoriamente|Satisface los controles aplicables a la unidad|

### **79.3. Condiciones operativas**

|Condición|Interpretación|
|---|---|
|Disponible|Puede realizarse la siguiente actividad|
|En ejecución|Se está trabajando sobre la unidad|
|Suspendida|Se preservó el trabajo para continuar después|
|Impedida|Existe una condición que evita continuar|
|Requiere resolución|Necesita conocimiento o juicio adicional|

Estas clasificaciones son conceptuales y no constituyen una máquina de estados de software.

## **80. Tratamiento de excepciones**

|Excepción|Tratamiento metodológico|
|---|---|
|Original ambiguo|Investigar y preservar la incertidumbre cuando corresponda|
|Original aparentemente incorrecto|Registrar el hallazgo; no corregir silenciosamente|
|Término sin decisión|Realizar investigación terminológica|
|Texto ilegible|Recuperar mediante un mecanismo adecuado|
|Fórmula no recuperada|Contrastar directamente con el original|
|Figura difícil de modificar|Evaluar tratamiento alternativo y documentar decisión|
|Traducción truncada|Preservar contenido válido y recuperar el faltante|
|Evaluaciones contradictorias|Resolver mediante evidencia y juicio pertinente|
|Correcciones sin avance|Reconsiderar el diagnóstico|
|Interrupción de ejecución|Preservar estado y resultados|
|Cambio de especificaciones|Analizar impacto|
|Imposibilidad de reconstrucción|Evaluar mecanismos alternativos sin perder contenido|

No deberá ocultarse una excepción mediante la omisión del contenido afectado.

## **81. Condiciones de transición y aceptación**

Propongo establecer seis puntos de control principales.

PC01

**Especificación suficiente**

La necesidad y las condiciones del proyecto están comprendidas.

PC02

**Preparación verificada**

El contenido puede utilizarse sin defectos conocidos que comprometan su tratamiento.

PC03

**Producción habilitada**

Las unidades, contexto y capacidades satisfacen las condiciones necesarias.

PC04

**Unidad revisada**

La traducción satisface las verificaciones correspondientes a su alcance.

PC05

**Documento validado**

La integración y reconstrucción cuentan con evaluación global.

PC06

**Aceptación**

La evidencia permite determinar el cumplimiento de las especificaciones.

Los puntos de control no deberán convertirse en barreras administrativas innecesarias.

Su propósito es impedir que resultados incompletos, defectuosos o insuficientemente evaluados se consideren válidos por el simple hecho de existir.

Todavía no se establecen puntuaciones o umbrales numéricos universales. Estos requerirán una evaluación experimental y deberán responder a las especificaciones del proyecto.

# **PARTE XVI. Aplicación experimental del proceso**

## **82. Propósito de la experimentación**

El proceso definido en este documento constituye una propuesta metodológica.

Para determinar si realmente mejora la traducción técnica deberá aplicarse y evaluarse mediante casos representativos.

La experimentación deberá responder dos preguntas diferentes:

**Efectividad:** ¿el proceso permite producir traducciones que satisfacen las condiciones lingüísticas, semánticas y documentales?

**Eficiencia:** ¿el proceso permite obtener esos resultados sin introducir trabajo, procesamiento y correcciones innecesarios?

## **83. Diseño comparativo preliminar**

Se conservan las configuraciones experimentales identificadas durante la consolidación metodológica.

|Configuración|Procedimiento|
|---|---|
|E0|Traducción directa como línea base|
|E1|Traducción con conocimiento terminológico|
|E2|Traducción con terminología y contexto pertinente|
|E3|Traducción contextualizada mediante etapas|
|E4|Traducción con diagnóstico y corrección dirigida|
|E5|Aplicación integral, incluyendo preparación y reconstrucción|

E0–E4 deberán compararse sobre contenidos equivalentes y bajo condiciones controladas.

E5 deberá evaluar el proceso de extremo a extremo, incluyendo aspectos que no aparecen en una comparación exclusivamente lingüística.

## **84. Selección del material experimental**

El material deberá proceder de documentos técnicos representativos de nuestro objetivo.

No sería suficiente utilizar exclusivamente párrafos sencillos o ejemplos diseñados para favorecer un mecanismo determinado.

La muestra deberá incluir diferentes dificultades.

### **Cobertura propuesta de la muestra experimental**

[ ] Prosa técnica — Evaluar naturalidad, exactitud y estilo
[ ] Definiciones — Comprobar identidad conceptual
[ ] Terminología ambigua — Evaluar decisiones contextuales
[ ] Negaciones y condiciones — Comprobar relaciones lógicas
[ ] Fórmulas y demostraciones — Preservar contenido matemático
[ ] Tablas — Conservar datos y asociaciones
[ ] Figuras — Evaluar contenido visual y lingüístico
[ ] Código — Preservar elementos invariantes
[ ] Referencias distantes — Comprobar Context Engineering
[ ] Contenido entre páginas — Evaluar continuidad estructural
[ ] Traducción existente — Comprobar recuperación y posedición
[ ] Interrupción controlada — Evaluar continuidad del trabajo

0/12

Prosa técnica

Evaluar naturalidad, exactitud y estilo

Definiciones

Comprobar identidad conceptual

Terminología ambigua

Evaluar decisiones contextuales

Negaciones y condiciones

Comprobar relaciones lógicas

Fórmulas y demostraciones

Preservar contenido matemático

Tablas

Conservar datos y asociaciones

Figuras

Evaluar contenido visual y lingüístico

Código

Preservar elementos invariantes

Referencias distantes

Comprobar Context Engineering

Contenido entre páginas

Evaluar continuidad estructural

Traducción existente

Comprobar recuperación y posedición

Interrupción controlada

Evaluar continuidad del trabajo

Copiar cobertura de la muestraLista de preparación para el futuro piloto; no representa pruebas ya realizadas.

## **85. Evaluación progresiva**

La experimentación deberá avanzar desde capacidades particulares hacia la aplicación integral.

1. **Capacidades particulares**
    
    Evaluar extracción, traducción, terminología, revisión y reconstrucción.
    
2. **Unidades representativas**
    
    Comparar rutas de traducción y corrección.
    
3. **Secciones completas**
    
    Comprobar continuidad y relaciones.
    
4. **Capítulos relacionados**
    
    Evaluar coherencia y dependencias distantes.
    
5. **Continuidad operativa**
    
    Comprobar suspensión y recuperación.
    
6. **Documento de gran extensión**
    
    Evaluar la aplicación de extremo a extremo.
    

El avance entre niveles deberá responder a la evidencia obtenida.

El objetivo no es demostrar solamente que pueden procesarse más páginas, sino comprobar que la calidad y continuidad se mantienen al incrementar la extensión.

## **86. Criterios de comparación**

|Dimensión|Medición propuesta|
|---|---|
|Fidelidad semántica|Defectos confirmados y significado preservado|
|Terminología|Conformidad conceptual y consistencia|
|Calidad lingüística|Naturalidad, corrección y adecuación a es-MX|
|Cobertura|Elementos tratados frente al inventario|
|Integridad|Relaciones y elementos preservados|
|Corrección|Defectos resueltos y regresiones|
|Contextualización|Capacidad para resolver dependencias|
|Productividad|Esfuerzo total hasta obtener un resultado aceptable|
|Continuidad|Resultados válidos recuperados sin repetición innecesaria|
|Reproducibilidad|Condiciones y evidencias suficientemente documentadas|

No se recomienda combinar todavía todas estas dimensiones en una única puntuación.

Una mejora en productividad no debe ocultar un deterioro semántico. De igual manera, una mejora en fluidez no demuestra necesariamente una mejora en fidelidad.

# **PARTE XVII. Trazabilidad con los fundamentos metodológicos**

## **87. Correspondencia entre fundamentos y actividades**

|Fundamento|Actividades principales|Responsabilidad transversal|
|---|---|---|
|F01. Fidelidad semántica|A20, A22, A29, A32|RT01|
|F02. Calidad lingüística|A12, A20, A23|RT01, RT02|
|F03. Divide and Conquer|A13, A14, A16, A28, A29|RT03, RT04|
|F04. Contextualización|A11, A15, A19|RT03|
|F05. Integridad documental|A06–A10, A21, A30, A31|RT01, RT04|
|F06. TTQA|A10, A21–A26, A31–A33|RT01|
|F07. Aprendizaje acumulativo|A24–A27, A35, A36|RT08|
|F08. Cualificación|A17, A18|RT06|
|F09. Continuidad|A02, A27, A35|RT05|
|F10. Medición|A18, A26, A32, A36|RT06|
|F11. Trazabilidad documental|A06, A09, A14, A28, A31|RT04|
|F12. Preservación de relaciones|A07, A13, A29, A31|RT03, RT04|
|F13. Separación de responsabilidades|A01–A36|Todas|
|F14. Análisis de impacto|A24–A26, A29|RT07|
|F15. Aprovechamiento de antecedentes|A04, A09, A17, A18, A36|RT08|

Esta matriz conserva la relación con los 15 fundamentos originales.

No se crea un nuevo conjunto de fundamentos que los sustituya.

## **88. Correspondencia con las 71 lecciones metodológicas**

Las lecciones históricas se incorporan mediante las agrupaciones establecidas anteriormente.

|Familia de lecciones|Cantidad|Aplicación principal|
|---|---|---|
|Fidelidad y calidad lingüística|6|A20, A22, A23|
|Preparación y estructura|15|A05–A10, A28–A31|
|Contexto y conocimiento|12|A11–A15, A19, RT02, RT03|
|Aseguramiento y evaluación|15|A21–A26, A31–A33, RT01|
|Experimentación|7|A17, A18, A36|
|Preservación y continuidad|7|A02, A27, A35, RT04, RT05|
|Responsabilidades y antecedentes|9|Organización general y selección de mecanismos|
|**Total**|**71**||

La trazabilidad individual L01–L71 permanece en el documento de fundamentos.

En esta primera definición se establece su correspondencia por familias. La matriz individual entre cada lección, actividad, regla y evidencia deberá completarse durante el desarrollo detallado de los procedimientos.

## **89. Correspondencia con los antecedentes existentes**

|Referencia|Aplicación dentro del proceso|
|---|---|
|ISO 11669|Especificación, planificación y gestión|
|ISO 17100|Prácticas profesionales de traducción y revisión|
|ISO 18587|Posedición humana como referencia diferenciada|
|ISO 5060|Evaluación de resultados|
|CAT|Segmentación, memorias, terminología e integración|
|OmegaT|Organización de proyectos y recursos reutilizables|
|Okapi|Separación entre contenido y formato|
|XLIFF, TMX, TBX y SRX|Modelos de información e interoperabilidad|
|Translating Step-by-Step|Producción mediante etapas|
|AIDA-term|Traducción terminológicamente controlada|
|Loong|Selección contextual y memorias diferenciadas|
|MQM|Evaluación multidimensional|
|Diagnose, Then Repair|Diagnóstico y corrección dirigida|
|TermJudge|Evaluación terminológica contextual|
|xCOMET y Quality Estimation|Apoyo a la identificación de defectos|
|SEGALE|Evaluación de documentos extensos|
|QEbreak|Cualificación de mecanismos de evaluación|
|BabelDOC y PDFMathTranslate|Tratamiento y reconstrucción de PDF|
|`ai-course-notes`|Continuidad, corrección por causa y aprendizaje|

Las referencias recuperan la selección metodológica de las investigaciones anteriores.

No se afirma que su combinación haya sido evaluada experimentalmente ni que el proceso cumpla íntegramente las normas internacionales mencionadas.

# **PARTE XVIII. Ejemplo de aplicación integral**

## **90. Escenario hipotético**

Consideremos un libro técnico de Machine Learning de 600 páginas, escrito en inglés, con ecuaciones, código, figuras y dependencias entre capítulos.

El objetivo será obtener una traducción íntegra al español de México.

### **Recorrido de una unidad dentro del proyecto**

1. **Especificación**
    
    Se determina que la traducción deberá preservar ecuaciones, identificadores y conceptos técnicos.
    
2. **Preparación**
    
    Se recupera una definición distribuida entre las páginas 81 y 82, conservando su estructura.
    
3. **Investigación**
    
    Se identifica que `embedding` posee un significado especializado y se establece una decisión terminológica.
    
4. **División**
    
    La definición se conserva como una unidad lógica, aunque abarque dos páginas.
    
5. **Contextualización**
    
    Se recupera una convención matemática introducida en el capítulo 1.
    
6. **Traducción**
    
    Se transforma la prosa y se preserva la notación.
    
7. **Evaluación**
    
    Se identifica que una condición necesaria perdió su carácter restrictivo.
    
8. **Corrección**
    
    Se modifica exclusivamente la expresión afectada.
    
9. **Reconciliación**
    
    Se comprueba que la definición mantiene el mismo significado cuando vuelve a utilizarse en el capítulo 12.
    
10. **Integración y validación**
    
    Se reconstruye su presentación y se verifica la correspondencia con el original.
    
11. **Preservación**
    
    Se conservan la traducción, decisión terminológica, hallazgo y corrección.
    

Ejemplo conceptual; no corresponde a una ejecución experimental realizada.

Este escenario muestra cómo las actividades se relacionan para conservar el conocimiento original.

No es necesario ejecutar un procedimiento completamente nuevo para cada página. El conocimiento compartido y los resultados válidos podrán reutilizarse en unidades posteriores.

# **PARTE XIX. Consolidación del proceso definido**

## **91. Inventario metodológico**

Fases principales

# **6**

Actividades identificadas

# **36**

Responsabilidades transversales

# **8**

Productos de trabajo

# **18**

Responsabilidades de participación

# **17**

Puntos de control

# **6**

Fundamentos preservados

# **15**

Lecciones de referencia

# **71**

Estas cantidades describen la organización propuesta, no objetivos numéricos que deban mantenerse artificialmente.

Si la evaluación demuestra que determinadas actividades pueden combinarse sin perder sus responsabilidades, deberá considerarse su simplificación.

## **92. Correspondencia con Divide and Conquer**

El proceso integral recupera la estrategia original de manera explícita.

|Principio|Aplicación|
|---|---|
|Divide|Preparar, identificar dependencias y definir unidades|
|Contextualize|Investigar y proporcionar conocimiento pertinente|
|Translate|Producir o recuperar traducciones|
|Validate|Evaluar unidades y documento|
|Correct|Diagnosticar y resolver defectos|
|Reconcile|Integrar y restablecer relaciones globales|
|Learn|Preservar y mejorar el conocimiento|

Divide and Conquer no desaparece dentro del proceso.

Constituye una estrategia fundamental para organizarlo.

## **93. Diferencia respecto de un flujo convencional de traducción automatizada**

#### **Flujo automatizado simplificado**

PDF

Extraer

Traducir

Generar PDF

#### **Proceso integral propuesto**

Comprender y especificar

Preparar y organizar conocimiento

Dividir y contextualizar

Traducir, evaluar y corregir

Integrar y reconciliar

Reconstruir, validar y aceptar

Continuidad, conocimiento, TTQA y aprendizaje durante todo el proceso.

La diferencia fundamental no es necesariamente la cantidad de operaciones.

Es la existencia de responsabilidades explícitas para comprender, preservar, evaluar y aceptar el conocimiento que está siendo traducido.

# **PARTE XX. Estado, limitaciones y siguiente actividad**

## **94. Estado actual del proyecto metodológico**

1. Definición del objetivo

Realizada

2. Investigación metodológica

Realizada documentalmente

3. Análisis de ai-course-notes

Realizado parcialmente

4. Investigaciones complementarias

Realizadas documentalmente

5. Comparación de antecedentes existentes

Realizada

6. Consolidación de fundamentos

Realizada preliminarmente

7. Definición del proceso integral

Propuesta desarrollada

8. Desarrollo de procedimientos particulares

Siguiente actividad

9. Diseño experimental detallado

Pendiente

10. Aplicación experimental

Pendiente

11. Refinamiento y validación

Pendiente

12. Evaluación de automatización

Etapa posterior

## **95. Limitaciones y decisiones de esta definición**

Es necesario declarar que:

- La organización en seis fases, 36 actividades, ocho responsabilidades transversales, 18 productos de trabajo y seis puntos de control es una propuesta elaborada en este documento, no una clasificación impuesta por las normas investigadas.
    
- La investigación original de `ai-course-notes` se recupera de los análisis anteriores; no se realizó una nueva auditoría del repositorio en esta actividad.
    
- No se adjuntaron nuevamente los documentos metodológicos originales. Esta definición se fundamenta en la consolidación disponible en la conversación.
    
- No se han reproducido los experimentos de las publicaciones externas.
    
- No se han establecido procedimientos normativos completos ni se declara conformidad integral con las normas ISO.
    
- No se ha completado la trazabilidad individual de las 71 lecciones.
    
- Los criterios de aceptación requieren mayor precisión durante el desarrollo de los procedimientos.
    
- Las cifras de los escenarios y ejemplos son ilustrativas.
    
- No se ha aplicado todavía el proceso a un documento real de más de 500 páginas.
    
- No se han seleccionado modelos, herramientas o formatos de almacenamiento.
    
- El documento se desarrolla en esta conversación; no se han modificado archivos originales ni el repositorio.
    

Por tanto, su estado correcto es **proceso metodológico definido preliminarmente, pendiente de evaluación experimental**.

## **96. Siguiente actividad: desarrollar los procedimientos particulares**

Considero que, después de definir el proceso integral, no deberíamos pasar directamente a seleccionar herramientas ni empezar a traducir un libro completo.

Debemos desarrollar los procedimientos que permitan realizar sus actividades.

Sin embargo, tampoco considero conveniente crear 36 documentos independientes solamente porque hemos identificado 36 actividades.

Podemos aplicar nuevamente Divide and Conquer, organizando los procedimientos en grupos coherentes.

|ID|Grupo de procedimientos|Actividades relacionadas|
|---|---|---|
|GP01|Especificación y organización del proyecto|A01–A04|
|GP02|Caracterización, preparación y verificación documental|A05–A10|
|GP03|Investigación conceptual y gestión terminológica|A11, A12|
|GP04|Divide and Conquer, planificación y contextualización|A13–A16, A19|
|GP05|Cualificación y aplicación piloto|A17, A18|
|GP06|Producción y recuperación de traducciones|A20|
|GP07|Technical Translation Quality Assurance|A21–A23|
|GP08|Diagnóstico, corrección y reevaluación|A24–A27|
|GP09|Integración, reconciliación y reconstrucción|A28–A32|
|GP10|Aceptación, entrega y cierre|A33–A36|
|GP11|Preservación, continuidad y trazabilidad|RT04, RT05|
|GP12|Gestión de conocimiento, cambios y mejora|RT02, RT03, RT06–RT08|

TTQA seguirá siendo transversal, aunque disponga de procedimientos específicos dentro de GP07.

## **97. Estructura común de los procedimientos**

Cada procedimiento deberá establecer, cuando corresponda:

|Apartado|Contenido|
|---|---|
|Identificación|Nombre y relación con el proceso|
|Propósito|Resultado que pretende conseguir|
|Alcance|Situaciones donde se aplica|
|Fundamento|Referencias profesionales y científicas|
|Entradas|Información necesaria|
|Condiciones previas|Requisitos para comenzar|
|Participantes|Responsabilidades involucradas|
|Desarrollo|Actividades y decisiones|
|Alternativas|Rutas disponibles|
|Controles|Verificaciones aplicables|
|Excepciones|Tratamiento de problemas|
|Resultados|Productos de trabajo|
|Finalización|Condiciones para concluir|
|Preservación|Información que deberá conservarse|
|Evaluación|Forma de determinar su efectividad|
|Trazabilidad|Fundamentos, reglas y lecciones relacionadas|

Antes de definir un procedimiento particular deberá examinarse si existe uno que pueda adoptarse o adaptarse.

Esto mantiene vigente el principio de no inventar el hilo negro.

# **98. Conclusión general**

La definición del proceso permite avanzar desde un conjunto de investigaciones y fundamentos hacia una organización concreta de actividades.

El proceso contempla la traducción desde el original, la recuperación de traducciones existentes, la gestión contextual y terminológica, la evaluación semántica, el tratamiento de documentos PDF, la corrección dirigida y la continuidad del trabajo.

Su organización no depende de una tecnología específica.

Recupera conocimientos de prácticas profesionales, estándares internacionales, mecanismos CAT, investigaciones de traducción asistida por inteligencia artificial y experiencias de `ai-course-notes`.

El resultado principal de esta etapa es que ya podemos distinguir:

- Qué actividades comprende el proceso.
    
- Qué propósito tiene cada actividad.
    
- Qué información necesita.
    
- Qué resultados debe producir.
    
- Cómo se relaciona con otras actividades.
    
- Qué responsabilidades deberán mantenerse durante el trabajo.
    
- Qué condiciones permiten avanzar hacia la aceptación.
    

**La siguiente etapa deberá desarrollar los procedimientos particulares y sus condiciones de evaluación, comenzando por GP01 y GP02: especificación del proyecto, caracterización, preparación y verificación documental.**

Esto permitirá establecer cómo recibir y preparar correctamente un PDF técnico de más de 500 páginas antes de abordar su traducción.

El propósito final permanece inalterado: construir un proceso integral que permita obtener traducciones técnicas fieles, completas, naturales, consistentes y verificables, aprovechando el conocimiento y los mecanismos existentes, y mejorando solamente aquello cuya necesidad pueda justificarse.