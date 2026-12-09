# **Plan de implementación — TTQA 0.3.4**

## **Recuperación, generalización y cualificación de mecanismos reutilizables para múltiples proyectos de traducción**

|Identificación|Definición|
|---|---|
|Versión objetivo|0.3.4|
|Línea base|`ttqa-production-0.3.3.zip`|
|Autoridad metodológica|Proceso integral de traducción técnica de documentos de gran extensión — Versión 0.1.0|
|Autoridad de ingeniería|E10 y sus ampliaciones|
|Referencia de continuidad|Instrucción operativa TTQA 1.3.0|
|Método de implementación|Test-Driven Development (TDD)|
|Lenguajes|Python y C cuando esté justificado|
|Candidato arquitectónico|Modular Monolith|
|Proyecto real|BABOK Guide v3|
|Proyecto complementario|Documento sintético de cualificación|
|Entorno|ChatGPT convencional y ejecución local|
|Nombre definitivo del producto|Pendiente de definición|

# **PARTE I. Objetivos y alcance**

## **1. Objetivo general**

Consolidar los mecanismos experimentales desarrollados durante las versiones anteriores de TTQA en una base de código organizada, verificable, mantenible y reutilizable, que permita ejecutar progresivamente el proceso integral de traducción técnica sobre **n proyectos independientes**, sin duplicar implementaciones ni perder los resultados obtenidos.

La versión 0.3.4 deberá establecer una separación efectiva entre:

- Metodología y conocimiento.
    
- Implementación reutilizable.
    
- Investigación y cualificación.
    
- Ejecución de procedimientos.
    
- Pruebas automatizadas.
    
- Recursos lingüísticos compartidos.
    
- Proyectos particulares de traducción.
    
- Coordinación operativa.
    
- Evidencia y continuidad.
    

## **2. Objetivos específicos**

|ID|Objetivo|
|---|---|
|OBJ01|Preservar íntegramente el estado recuperable de 0.3.3.|
|OBJ02|Conocer la población completa de código existente.|
|OBJ03|Identificar mecanismos susceptibles de reutilización.|
|OBJ04|Eliminar duplicaciones injustificadas de código.|
|OBJ05|Aplicar las convenciones E10.|
|OBJ06|Establecer TDD como método obligatorio de implementación.|
|OBJ07|Incorporar código Python reutilizable en `src/`.|
|OBJ08|Aprovechar capacidades nativas y C cuando sea pertinente.|
|OBJ09|Separar los recursos generales de los datos particulares del BABOK.|
|OBJ10|Demostrar reutilización mediante dos proyectos independientes.|
|OBJ11|Preservar la totalidad del código fuente y sus pruebas.|
|OBJ12|Reducir el costo de recuperación y continuación de futuras ejecuciones.|

## **3. Resultado esperado**

**Proceso integral de traducción técnica**

Autoridad metodológica independiente de herramientas y documentos

**Implementación reutilizable — src/**

Python · C · Contratos · TDD

**BABOK**

Proyecto real de 514 páginas

**Proyecto sintético**

Cualificación de reutilización

**Resultados independientes**

Inventarios, contextos, terminología, traducciones, evaluaciones y entregables

El criterio fundamental no será la cantidad de carpetas, módulos o funciones creadas, sino la capacidad demostrada de reutilizar los mecanismos existentes sobre diferentes documentos.

## **4. Alcance excluido**

La versión 0.3.4 no tiene como objetivo desarrollar:

|Elemento|Disposición|
|---|---|
|Aplicación informática completa|Fuera del alcance|
|Nombre comercial definitivo|Pendiente|
|Interfaz gráfica|Fuera del alcance|
|API REST|Fuera del alcance|
|Microservicios|Fuera del alcance|
|Infraestructura distribuida|Fuera del alcance|
|Sistema multiagente ejecutable|Fuera del alcance|
|Arquitectura definitiva|Prematuro|
|Motor universal de extracción|Fuera del alcance|
|Traducción integral del BABOK|Continúa en las siguientes versiones|
|Modificación de PC03|No autorizada por esta reorganización|

No se deberá convertir una actividad de recuperación y generalización en el desarrollo anticipado de una aplicación completa.

# **PARTE II. Estrategia de implementación**

## **5. Divide and Conquer**

Aplicaremos la estrategia de **divide y vencerás** mediante paquetes de trabajo con dependencias, resultados y criterios de cierre propios.

La ejecución no deberá intentar migrar simultáneamente todos los archivos, funciones y contratos.

Primero se identificará la población original. Posteriormente se clasificarán sus responsabilidades, se seleccionarán mecanismos y se realizarán migraciones incrementales acompañadas por pruebas.

## **6. Paquetes de trabajo**

|Paquete|Denominación|Prioridad|
|---|---|---|
|WP01|Recuperación y línea base|Obligatoria|
|WP02|Censo estructural y dependencias|Obligatoria|
|WP03|Autoridades y convenciones de ingeniería|Obligatoria|
|WP04|Investigación y cualificación de herramientas|Según necesidad|
|WP05|Recuperación y generalización del código|Obligatoria|
|WP06|Implementación e integración nativa|Condicional|
|WP07|Reorganización de pruebas y ejecución|Obligatoria|
|WP08|Reorganización de proyectos de traducción|Obligatoria|
|WP09|Reorganización documental y recursos|Obligatoria|
|WP10|Coordinación mediante `.agents/`|Obligatoria|
|WP11|Demostración de reutilización|Obligatoria|
|WP12|Regresión, auditoría y publicación|Obligatoria|

## **7. Dependencias entre paquetes**

Dependencias generales. La integración nativa es condicional y no deberá bloquear la generalización de mecanismos independientes.

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20340%20635"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><line%20x1%3D"170"%20y1%3D"46"%20x2%3D"170"%20y2%3D"62"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"102"%20x2%3D"170"%20y2%3D"118"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"158"%20x2%3D"170"%20y2%3D"169"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"169"%20x2%3D"55"%20y2%3D"169"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"169"%20x2%3D"285"%20y2%3D"169"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"55"%20y1%3D"169"%20x2%3D"55"%20y2%3D"182"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"285"%20y1%3D"169"%20x2%3D"285"%20y2%3D"182"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"169"%20x2%3D"170"%20y2%3D"182"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"55"%20y1%3D"222"%20x2%3D"55"%20y2%3D"238"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"222"%20x2%3D"170"%20y2%3D"238"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"285"%20y1%3D"222"%20x2%3D"285"%20y2%3D"238"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"55"%20y1%3D"278"%20x2%3D"55"%20y2%3D"295"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"285"%20y1%3D"278"%20x2%3D"285"%20y2%3D"295"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"278"%20x2%3D"170"%20y2%3D"295"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"55"%20y1%3D"335"%20x2%3D"55"%20y2%3D"352"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"335"%20x2%3D"170"%20y2%3D"352"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"285"%20y1%3D"335"%20x2%3D"285"%20y2%3D"352"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"55"%20y1%3D"352"%20x2%3D"285"%20y2%3D"352"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"352"%20x2%3D"170"%20y2%3D"369"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"409"%20x2%3D"170"%20y2%3D"425"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"465"%20x2%3D"170"%20y2%3D"481"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><line%20x1%3D"170"%20y1%3D"521"%20x2%3D"170"%20y2%3D"537"%20stroke%3D"currentColor"%20stroke-opacity%3D".42"%20stroke-width%3D"1.5"%2F><rect%20x%3D"70"%20y%3D"6"%20width%3D"200"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"170"%20y%3D"30"%20font-size%3D"12"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP01%20·%20Línea%20base<%2Ftext><rect%20x%3D"70"%20y%3D"62"%20width%3D"200"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"170"%20y%3D"86"%20font-size%3D"12"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP02%20·%20Censo%20estructural<%2Ftext><rect%20x%3D"70"%20y%3D"118"%20width%3D"200"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"170"%20y%3D"142"%20font-size%3D"12"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP03%20·%20E10%20y%20TDD<%2Ftext><rect%20x%3D"5"%20y%3D"182"%20width%3D"100"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"55"%20y%3D"206"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP04%20·%20Recursos<%2Ftext><rect%20x%3D"120"%20y%3D"182"%20width%3D"100"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"170"%20y%3D"206"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP05%20·%20Código<%2Ftext><rect%20x%3D"235"%20y%3D"182"%20width%3D"100"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"285"%20y%3D"206"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP08%20·%20Proyectos<%2Ftext><rect%20x%3D"5"%20y%3D"238"%20width%3D"100"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"55"%20y%3D"262"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP06%20·%20C%20nativo<%2Ftext><rect%20x%3D"120"%20y%3D"238"%20width%3D"100"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"170"%20y%3D"262"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP07%20·%20Pruebas<%2Ftext><rect%20x%3D"235"%20y%3D"238"%20width%3D"100"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"285"%20y%3D"262"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP09%20·%20Docs<%2Ftext><rect%20x%3D"5"%20y%3D"295"%20width%3D"100"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"55"%20y%3D"319"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">Cualificación<%2Ftext><rect%20x%3D"120"%20y%3D"295"%20width%3D"100"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"170"%20y%3D"319"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">Regresión<%2Ftext><rect%20x%3D"235"%20y%3D"295"%20width%3D"100"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"285"%20y%3D"319"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">Recuperación<%2Ftext><rect%20x%3D"70"%20y%3D"369"%20width%3D"200"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"170"%20y%3D"393"%20font-size%3D"12"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP10%20·%20.agents<%2Ftext><rect%20x%3D"70"%20y%3D"425"%20width%3D"200"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"170"%20y%3D"449"%20font-size%3D"12"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP11%20·%20Reutilización<%2Ftext><rect%20x%3D"70"%20y%3D"481"%20width%3D"200"%20height%3D"40"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".25"%2F><text%20x%3D"170"%20y%3D"505"%20font-size%3D"12"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">WP12%20·%20Auditoría<%2Ftext><rect%20x%3D"70"%20y%3D"537"%20width%3D"200"%20height%3D"44"%20rx%3D"6"%20fill%3D"%2327966B"%20fill-opacity%3D".17"%20stroke%3D"%2327966B"%20stroke-opacity%3D".8"%2F><text%20x%3D"170"%20y%3D"563"%20font-size%3D"12"%20text-anchor%3D"middle"%20fill%3D"currentColor"%20font-weight%3D"500">Publicación%200.3.4<%2Ftext><%2Fsvg>
```

La independencia entre paquetes permitirá continuar actividades cuyos requisitos estén satisfechos, aun cuando otra capacidad requiera investigación adicional.

# **PARTE III. Plan detallado por paquetes de trabajo**

## **8. WP01 — Recuperación y establecimiento de la línea base**

**Objetivo:** disponer de una población original verificable antes de realizar cualquier modificación.

|ID|Actividad|
|---|---|
|WP01-A01|Recuperar el expediente 0.3.3.|
|WP01-A02|Calcular y verificar su SHA-256.|
|WP01-A03|Comprobar CRC e integridad del ZIP.|
|WP01-A04|Verificar la cobertura del manifiesto.|
|WP01-A05|Persistir el inventario completo de archivos.|
|WP01-A06|Recuperar el checkpoint global.|
|WP01-A07|Recuperar las asignaciones de `.agents/workspace/`.|
|WP01-A08|Recuperar las autoridades metodológicas.|
|WP01-A09|Identificar los resultados vigentes del BABOK.|
|WP01-A10|Establecer la línea base de pruebas y métricas.|

### **Productos de trabajo**

```
evidence/
└── engineering/
    └── baseline/
        ├── file_inventory.json
        ├── source_identity.json
        ├── baseline_verification.json
        ├── historical_test_inventory.json
        └── baseline_status.json
```

### **Criterio de cierre**

Todos los archivos recuperados deberán disponer de identidad, ubicación, tamaño, SHA-256 y estado.

Los resultados históricos conservarán su alcance original. Una comprobación histórica satisfactoria no deberá presentarse como una prueba nuevamente ejecutada.

## **9. WP02 — Censo estructural y clasificación del código**

**Objetivo:** conocer todo el código que hemos desarrollado, recuperado y utilizado.

### **9.1. Población que deberá analizarse**

El censo comprenderá:

- Código Python.
    
- Código C.
    
- Encabezados.
    
- Scripts de shell.
    
- Configuraciones de compilación.
    
- Pruebas y fixtures.
    
- Código experimental.
    
- Código histórico recuperado.
    
- Funciones presentes dentro de expedientes primarios de evidencia.
    

Se distinguirá el código propio de TTQA del código de terceros, como RLA-ES.

### **9.2. Métricas estructurales**

|Elemento|Información requerida|
|---|---|
|Archivos|Ruta, lenguaje, tamaño y huella|
|Módulos|Nombre y dependencias|
|Clases|Nombre, herencia y responsabilidad|
|Funciones|Nombre, firma y ubicación|
|Métodos|Clase propietaria y firma|
|Propiedades|Acceso y responsabilidad|
|Atributos|Identidad y tipo cuando pueda determinarse|
|Constantes|Nombre y valor cuando sea estáticamente recuperable|
|Importaciones|Dependencias internas y externas|
|Excepciones|Tratamiento de errores|
|Pruebas|Funciones verificadas|
|Rutas absolutas|Acoplamiento al entorno|
|Identificadores BABOK|Acoplamiento al proyecto|
|Código duplicado|Igualdad o similitud estructural|

### **9.3. Actividades**

|ID|Actividad|
|---|---|
|WP02-A01|Elaborar inventario de lenguajes y archivos.|
|WP02-A02|Analizar código Python mediante AST.|
|WP02-A03|Recuperar clases, funciones y métodos.|
|WP02-A04|Recuperar firmas y anotaciones.|
|WP02-A05|Identificar importaciones y dependencias.|
|WP02-A06|Censar funciones y estructuras C.|
|WP02-A07|Identificar rutas absolutas y valores particulares.|
|WP02-A08|Detectar duplicaciones exactas.|
|WP02-A09|Detectar posibles duplicaciones estructurales.|
|WP02-A10|Identificar consumidores de las funciones.|
|WP02-A11|Relacionar cada mecanismo con su evidencia.|
|WP02-A12|Clasificar la madurez de cada componente.|
|WP02-A13|Establecer la disposición propuesta.|

### **9.4. Clasificación del código**

Cada componente deberá recibir una disposición.

|Clasificación|Tratamiento|
|---|---|
|`reusable`|Candidato a `src/`|
|`experimental`|Conservar como experimento|
|`qualification_tool`|Herramienta de cualificación|
|`inspection_tool`|Herramienta de inspección|
|`maintenance_tool`|Herramienta de mantenimiento|
|`execution_script`|Punto de entrada|
|`test`|Prueba automatizada|
|`fixture`|Entrada controlada|
|`project_specific`|Particular de un proyecto|
|`third_party`|Recurso externo|
|`historical`|Código histórico|
|`unresolved`|Requiere investigación adicional|

### **9.5. Matriz de disposición**

```
evidence/
└── engineering/
    └── code_inventory/
        ├── files.json
        ├── modules.json
        ├── classes.json
        ├── functions.json
        ├── methods.json
        ├── dependencies.json
        ├── duplicates.json
        ├── coupling.json
        └── disposition.json
```

No se eliminará una función solamente porque exista otra con el mismo nombre.

La equivalencia funcional deberá demostrarse considerando sus contratos, consumidores y resultados.

## **10. WP03 — Convenciones E10 y TDD**

**Objetivo:** establecer las condiciones obligatorias para el desarrollo y refactorización del código.

### **10.1. Autoridad documental**

```
docs/
└── engineering/
    ├── README.md
    ├── engineering_conventions.md
    ├── code_classification.md
    ├── code_promotion.md
    ├── test_driven_development.md
    ├── native_development.md
    └── verification_policy.md
```

`engineering_conventions.md` deberá conservar íntegramente el contenido E10 proporcionado, con las ampliaciones de TDD y C nativo identificadas explícitamente.

No se sustituirá silenciosamente la autoridad histórica.

### **10.2. Actividades**

|ID|Actividad|
|---|---|
|WP03-A01|Recuperar E10.|
|WP03-A02|Establecer su ubicación canónica.|
|WP03-A03|Incorporar TDD como requisito obligatorio.|
|WP03-A04|Definir convenciones de desarrollo C.|
|WP03-A05|Definir criterios de incorporación a `src/`.|
|WP03-A06|Establecer mecanismos de verificación de estilo.|
|WP03-A07|Definir condiciones para refactorizar código histórico.|
|WP03-A08|Definir el contrato de evidencia TDD.|

### **10.3. Ciclo obligatorio de implementación**

**Caracterización**

Para mecanismos históricos cuyo comportamiento debe preservarse

**Contrato**

Comportamiento verificable y condiciones de error

RED

Prueba que falla por el comportamiento faltante

GREEN

Implementación mínima que satisface el contrato

**REFACTOR**

Mejora del diseño sin modificar el comportamiento verificado

**Regresión y cualificación**

Una prueba RED deberá fallar por la razón esperada. Los errores de configuración, importación o dependencias no deberán presentarse como evidencia válida de una falla funcional.

### **10.4. Criterios para promover código**

Un mecanismo podrá incorporarse a `src/` cuando disponga de una responsabilidad concreta, contrato explícito, dependencias identificadas, pruebas satisfactorias, independencia respecto del documento particular y evidencia recuperable.

La promoción será progresiva, no una migración indiscriminada.

## **11. WP04 — Investigación y cualificación de herramientas**

**Objetivo:** recuperar las capacidades existentes necesarias para la implementación, evitando duplicar mecanismos disponibles.

### **11.1. Herramientas Python**

|Herramienta|Aplicación prevista|
|---|---|
|`ast`|Censo estructural|
|`inspect`|Inspección de interfaces|
|`tokenize`|Análisis léxico del código|
|`hashlib`|Integridad|
|`pathlib`|Manipulación de rutas|
|`importlib`|Identificación y carga de módulos|
|`ctypes`|Interfaces nativas|
|`struct`|Estructuras binarias|
|`mmap`|Acceso a datos binarios|
|`unittest`|Pruebas|
|`pytest`|Ejecución y organización de pruebas|
|`ruff`|Análisis estático|
|`pycodestyle`|Convenciones PEP 8|
|`pydocstyle`|Convenciones PEP 257|
|`mypy`|Comprobación estática de tipos|
|`coverage`|Cobertura de pruebas|

### **11.2. Herramientas nativas**

|Herramienta|Aplicación prevista|
|---|---|
|`gcc`|Compilación C|
|`clang`|Compilación y análisis|
|`file`|Identificación de formatos|
|`readelf`|Inspección ELF|
|`nm`|Inventario de símbolos|
|`objdump`|Análisis de bibliotecas y binarios|
|`strings`|Recuperación de cadenas|
|`xxd`|Inspección hexadecimal|
|`ldconfig`|Localización de bibliotecas|
|`pkg-config`|Configuración de compilación|
|`gdb`|Depuración|
|`valgrind`|Análisis de recursos y memoria|

La disponibilidad y el funcionamiento de estas herramientas deberán verificarse efectivamente.

### **11.3. Actividades**

|ID|Actividad|
|---|---|
|WP04-A01|Recuperar el catálogo de 56 herramientas.|
|WP04-A02|Censar paquetes Python disponibles.|
|WP04-A03|Censar herramientas nativas.|
|WP04-A04|Recuperar sus versiones y ubicaciones.|
|WP04-A05|Identificar herramientas necesarias no cualificadas.|
|WP04-A06|Ejecutar pruebas funcionales focalizadas.|
|WP04-A07|Documentar interfaces y limitaciones.|
|WP04-A08|Actualizar las fichas técnicas.|

La investigación deberá responder a necesidades de implementación. No será obligatorio cualificar todas las herramientas identificadas antes de continuar.

## **12. WP05 — Recuperación y generalización del código**

**Objetivo:** establecer la primera base reutilizable dentro de `src/`.

### **12.1. Orden preliminar de implementación**

Considero conveniente comenzar por mecanismos de menor dependencia y avanzar hacia los que utilizan sus capacidades.

|Orden|Componente|Justificación|
|---|---|---|
|1|Persistencia e integridad|Utilizado transversalmente|
|2|Normalización|Necesaria para comparaciones|
|3|Identidad documental|Permite trabajar con diferentes documentos|
|4|Integración lingüística|Hunspell e ICU ya cualificados parcialmente|
|5|Extracción e inventario|Recuperación de contenido y estructura|
|6|Validación|Comprobación de invariantes|
|7|Terminología|Recursos compartidos y particulares|
|8|Contexto|Preparación de unidades|
|9|Evaluación e intercambio|Contratos y recepción|
|10|Continuidad|Recuperación de estados y revisiones|
|11|Reconstrucción|Composición de documentos|

El orden definitivo dependerá del grafo de dependencias recuperado en WP02.

### **12.2. Primeros candidatos a reutilización**

|Componente|Mecanismo que deberá recuperarse|
|---|---|
|`persistence/`|SHA-256, manifiestos y verificación|
|`normalization/`|Normalización Unicode|
|`linguistics/`|Adaptador Hunspell y auditoría ortográfica|
|`extraction/`|Recuperación documental mediante PyMuPDF|
|`validation/`|Controles de identidad, cobertura e invariantes|
|`evaluation/`|Exportación y recepción de evaluaciones|
|`continuity/`|Identidades, revisiones y recuperación|

Estos son candidatos de implementación, no módulos cuya incorporación esté garantizada.

### **12.3. Estructura inicial**

```
src/
├── __init__.py
├── persistence/
│   ├── __init__.py
│   └── integrity.py
├── normalization/
│   ├── __init__.py
│   └── unicode.py
├── linguistics/
│   ├── __init__.py
│   └── hunspell.py
└── ...
```

No se utilizará `nemexan` ni otro nombre provisional de producto.

### **12.4. Actividades**

|ID|Actividad|
|---|---|
|WP05-A01|Seleccionar mecanismos según evidencia y dependencias.|
|WP05-A02|Recuperar el código fuente original.|
|WP05-A03|Ejecutar pruebas de caracterización.|
|WP05-A04|Identificar contratos y consumidores.|
|WP05-A05|Diseñar interfaces independientes del BABOK.|
|WP05-A06|Crear pruebas para los comportamientos nuevos.|
|WP05-A07|Ejecutar RED.|
|WP05-A08|Implementar la capacidad mínima.|
|WP05-A09|Ejecutar GREEN.|
|WP05-A10|Refactorizar conforme a E10.|
|WP05-A11|Ejecutar regresiones.|
|WP05-A12|Actualizar los consumidores.|
|WP05-A13|Verificar ausencia de dependencias circulares injustificadas.|
|WP05-A14|Documentar los contratos.|
|WP05-A15|Determinar la promoción a código reutilizable.|

Cada mecanismo será tratado individualmente para evitar una refactorización de gran alcance sin controles intermedios.

## **13. WP06 — Investigación e implementación nativa**

**Objetivo:** aprovechar capacidades nativas que no estén disponibles mediante las interfaces Python utilizadas.

Este paquete es **condicional**. La implementación en C deberá responder a una necesidad demostrada.

### **13.1. Recursos que deberán recuperarse**

|Recurso|Investigación|
|---|---|
|ICU|Unicode, locales y capacidades lingüísticas|
|Hunspell|Ortografía, morfología e interfaces nativas|
|eSpeak|Reglas fonéticas y representaciones de pronunciación|
|PocketSphinx|Recursos fonéticos y diccionarios|
|Bibliotecas del sistema|Capacidades reutilizables pertinentes|

### **13.2. Ejemplo de investigación**

```
/usr/lib/x86_64-linux-gnu/espeak-data/
```

No deberá tratarse únicamente como una carpeta de datos.

Se investigará, cuando sea pertinente:

- Qué biblioteca consume sus recursos.
    
- Qué formatos utiliza.
    
- Qué interfaces públicas existen.
    
- Qué capacidades están expuestas mediante adaptadores.
    
- Qué símbolos adicionales existen.
    
- Qué estructuras pueden recuperarse legítimamente.
    
- Qué restricciones de licencia y compatibilidad aplican.
    

### **13.3. Decisión de implementación**

```
data:image/svg+xml;charset=utf-8,<svg%20font-family%3D"-apple-system-body%2C%20ui-sans-serif%2C%20-apple-system%2C%20system-ui%2C%20%26quot%3BSegoe%20UI%26quot%3B%2C%20Helvetica%2C%20%26quot%3BApple%20Color%20Emoji%26quot%3B%2C%20Arial%2C%20sans-serif%2C%20%26quot%3BSegoe%20UI%20Emoji%26quot%3B%2C%20%26quot%3BSegoe%20UI%20Symbol%26quot%3B"%20font-weight%3D"400"%20data-d-component%3D"svg"%20fill%3D"currentColor"%20style%3D"color%3Argb(237%2C%20237%2C%20237)"%20viewBox%3D"0%200%20340%20465"%20width%3D"100%25"%20xmlns%3D"http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg"><rect%20x%3D"70"%20y%3D"8"%20width%3D"200"%20height%3D"42"%20rx%3D"6"%20fill%3D"%238296AB"%20fill-opacity%3D".12"%20stroke%3D"currentColor"%20stroke-opacity%3D".3"%2F><text%20x%3D"170"%20y%3D"25"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">Necesidad%20técnica<%2Ftext><text%20x%3D"170"%20y%3D"39"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">demostrada<%2Ftext><path%20d%3D"M170%2050V65"%20stroke%3D"currentColor"%20stroke-opacity%3D".6"%2F><polygon%20points%3D"170%2C65%20315%2C108%20170%2C151%2025%2C108"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".3"%2F><text%20x%3D"170"%20y%3D"103"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">¿Existe%20una%20interfaz<%2Ftext><text%20x%3D"170"%20y%3D"117"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">Python%20adecuada%3F<%2Ftext><path%20d%3D"M25%20108H14V183H55%20M170%20151V166"%20fill%3D"none"%20stroke%3D"currentColor"%20stroke-opacity%3D".5"%2F><text%20x%3D"26"%20y%3D"98"%20font-size%3D"10"%20fill%3D"currentColor">Sí<%2Ftext><text%20x%3D"178"%20y%3D"162"%20font-size%3D"10"%20fill%3D"currentColor">No<%2Ftext><rect%20x%3D"5"%20y%3D"183"%20width%3D"100"%20height%3D"40"%20rx%3D"5"%20stroke%3D"currentColor"%20stroke-opacity%3D".3"%20fill%3D"%2327966B"%20fill-opacity%3D".12"%2F><text%20x%3D"55"%20y%3D"199"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Reutilizar<%2Ftext><text%20x%3D"55"%20y%3D"212"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Python<%2Ftext><polygon%20points%3D"220%2C166%20333%2C209%20220%2C252%20107%2C209"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".3"%2F><text%20x%3D"220"%20y%3D"204"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">¿Existe%20una%20interfaz<%2Ftext><text%20x%3D"220"%20y%3D"218"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">C%20utilizable%3F<%2Ftext><path%20d%3D"M107%20209H112V266H63V277%20M220%20252V277"%20fill%3D"none"%20stroke%3D"currentColor"%20stroke-opacity%3D".5"%2F><text%20x%3D"126"%20y%3D"248"%20font-size%3D"10"%20fill%3D"currentColor">Sí<%2Ftext><text%20x%3D"229"%20y%3D"267"%20font-size%3D"10"%20fill%3D"currentColor">No<%2Ftext><rect%20x%3D"5"%20y%3D"277"%20width%3D"116"%20height%3D"43"%20rx%3D"5"%20stroke%3D"currentColor"%20stroke-opacity%3D".3"%20fill%3D"%2327966B"%20fill-opacity%3D".12"%2F><text%20x%3D"63"%20y%3D"294"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Integrar%20mediante<%2Ftext><text%20x%3D"63"%20y%3D"307"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">ctypes%20u%20otra%20interfaz<%2Ftext><rect%20x%3D"145"%20y%3D"277"%20width%3D"180"%20height%3D"43"%20rx%3D"5"%20stroke%3D"currentColor"%20stroke-opacity%3D".3"%20fill%3D"%238296AB"%20fill-opacity%3D".12"%2F><text%20x%3D"235"%20y%3D"294"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">Investigar%20fuentes%2C%20formatos<%2Ftext><text%20x%3D"235"%20y%3D"307"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">y%20binarios<%2Ftext><path%20d%3D"M235%20320V337"%20stroke%3D"currentColor"%20stroke-opacity%3D".5"%2F><polygon%20points%3D"235%2C337%20333%2C376%20235%2C415%20137%2C376"%20fill%3D"%238296AB"%20fill-opacity%3D".09"%20stroke%3D"currentColor"%20stroke-opacity%3D".3"%2F><text%20x%3D"235"%20y%3D"371"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">¿Se%20justifica%20una<%2Ftext><text%20x%3D"235"%20y%3D"385"%20font-size%3D"10.5"%20text-anchor%3D"middle"%20fill%3D"currentColor">implementación%20C%3F<%2Ftext><path%20d%3D"M137%20376H65V424%20M235%20415V424"%20fill%3D"none"%20stroke%3D"currentColor"%20stroke-opacity%3D".5"%2F><text%20x%3D"91"%20y%3D"368"%20font-size%3D"10"%20fill%3D"currentColor">No<%2Ftext><text%20x%3D"245"%20y%3D"422"%20font-size%3D"10"%20fill%3D"currentColor">Sí<%2Ftext><rect%20x%3D"5"%20y%3D"424"%20width%3D"120"%20height%3D"34"%20rx%3D"5"%20stroke%3D"currentColor"%20stroke-opacity%3D".3"%20fill%3D"%238296AB"%20fill-opacity%3D".12"%2F><text%20x%3D"65"%20y%3D"445"%20font-size%3D"10"%20text-anchor%3D"middle"%20fill%3D"currentColor">Alternativa%20o%20aplazar<%2Ftext><rect%20x%3D"165"%20y%3D"424"%20width%3D"170"%20height%3D"34"%20rx%3D"5"%20stroke%3D"%2327966B"%20fill%3D"%2327966B"%20fill-opacity%3D".12"%2F><text%20x%3D"250"%20y%3D"445"%20font-size%3D"11"%20text-anchor%3D"middle"%20fill%3D"currentColor">Implementar%20C%20con%20TDD<%2Ftext><%2Fsvg>
```

### **13.4. Actividades**

|ID|Actividad|
|---|---|
|WP06-A01|Identificar necesidades de integración nativa.|
|WP06-A02|Recuperar bibliotecas y encabezados.|
|WP06-A03|Identificar versiones y ABI.|
|WP06-A04|Examinar interfaces y símbolos.|
|WP06-A05|Analizar formatos binarios cuando sea necesario.|
|WP06-A06|Revisar licenciamiento y restricciones.|
|WP06-A07|Comparar alternativas Python y C.|
|WP06-A08|Establecer contratos de memoria y errores.|
|WP06-A09|Crear fixtures nativos.|
|WP06-A10|Aplicar TDD.|
|WP06-A11|Compilar y ejecutar pruebas.|
|WP06-A12|Evaluar advertencias y sanitizadores disponibles.|
|WP06-A13|Integrar con Python.|
|WP06-A14|Ejecutar pruebas de integración.|
|WP06-A15|Preservar fuentes, encabezados y evidencia.|

### **13.5. Organización del código nativo**

Cuando esté justificado:

```
src/
└── native/
    ├── README.md
    ├── __init__.py
    ├── bindings/
    ├── include/
    └── c/
```

Las compilaciones deberán identificar el compilador, plataforma, dependencias, opciones y códigos de salida.

No será suficiente entregar una biblioteca `.so` sin sus fuentes y mecanismos de reproducción.

## **14. WP07 — Pruebas y mecanismos de ejecución**

**Objetivo:** separar la lógica reutilizable de los puntos de entrada y establecer una estructura de verificación coherente.

```
scripts/
    ...
tools/
├── research/
├── qualification/
├── inspection/
├── maintenance/
└── legacy/
tests/
├── unit/
├── integration/
├── contracts/
├── regression/
├── fixtures/
└── acceptance/
```

### **Actividades**

|ID|Actividad|
|---|---|
|WP07-A01|Recuperar todas las pruebas históricas.|
|WP07-A02|Clasificarlas según responsabilidad.|
|WP07-A03|Recuperar los fixtures.|
|WP07-A04|Identificar dependencias de ejecución.|
|WP07-A05|Separar herramientas de investigación.|
|WP07-A06|Separar scripts de coordinación.|
|WP07-A07|Resolver importaciones afectadas.|
|WP07-A08|Actualizar `pyproject.toml`.|
|WP07-A09|Ejecutar pruebas positivas y negativas.|
|WP07-A10|Comprobar códigos de salida.|
|WP07-A11|Verificar diagnósticos técnicos en inglés.|
|WP07-A12|Documentar instrucciones de reproducción.|

Las pruebas deberán poder ejecutarse desde un directorio limpio y con rutas recuperables.

## **15. WP08 — Reorganización de proyectos de traducción**

**Objetivo:** separar la implementación reutilizable de los datos particulares del BABOK.

### **15.1. Estructura objetivo**

```
projects/
└── babok/
    ├── README.md
    ├── project.json
    ├── source/
    ├── inventory/
    ├── terminology/
    ├── context/
    ├── units/
    ├── translations/
    ├── evaluations/
    ├── corrections/
    ├── memory/
    ├── exchange/
    ├── evidence/
    ├── delivery/
    ├── checkpoint.json
    └── manifest.json
```

### **15.2. Migración de componentes existentes**

|Ubicación actual|Destino por responsabilidad|
|---|---|
|PDF original en `sources/`|`projects/babok/source/`|
|`inventory/`|`projects/babok/inventory/`|
|Contextos A19|`projects/babok/context/`|
|Política terminológica|`projects/babok/terminology/`|
|Unidades de los lotes|`projects/babok/units/`|
|Candidatos de traducción|`projects/babok/translations/`|
|Evaluaciones|`projects/babok/evaluations/`|
|Defectos y correcciones|`projects/babok/corrections/`|
|Memoria de traducción|`projects/babok/memory/`|
|Contratos de intercambio|`projects/babok/exchange/`|
|Capítulo 1 reconstruido|`projects/babok/delivery/`|
|Evidencia particular|`projects/babok/evidence/`|

La migración deberá basarse en la inspección individual de cada archivo. Las carpetas actuales pueden contener diferentes responsabilidades.

### **15.3. Actividades**

|ID|Actividad|
|---|---|
|WP08-A01|Identificar la población particular del BABOK.|
|WP08-A02|Crear su descriptor `project.json`.|
|WP08-A03|Recuperar identidades y especificaciones.|
|WP08-A04|Clasificar archivos por responsabilidad.|
|WP08-A05|Establecer las rutas canónicas.|
|WP08-A06|Migrar los archivos.|
|WP08-A07|Actualizar referencias y consumidores.|
|WP08-A08|Preservar los manifiestos históricos.|
|WP08-A09|Crear el checkpoint particular.|
|WP08-A10|Verificar la integridad del proyecto.|

### **15.4. Condiciones de preservación**

Se deberán conservar, entre otros resultados:

|Resultado histórico|Estado que deberá preservarse|
|---|---|
|Páginas inventariadas|514|
|Bloques físicos|11,340|
|Marcadores|626|
|Enlaces|2,488|
|Unidades piloto|9|
|Capítulo 1 reconstruido|10 páginas provisionales|
|Alertas ortográficas|78 pendientes de clasificación|
|PC03|Abierto|
|Memoria aceptada|Vacía|

Los valores anteriores constituyen la línea base histórica conocida. Durante la ejecución deberán contrastarse con los artefactos efectivamente recuperados.

La reorganización no deberá cambiar el estado de aceptación de ninguna unidad.

## **16. WP09 — Documentación y recursos compartidos**

**Objetivo:** establecer ubicaciones canónicas para el conocimiento y los recursos independientes de los proyectos particulares.

### **16.1. Documentación**

```
docs/
├── methodology/
├── procedures/
├── engineering/
├── reports/
└── utilities/
    ├── README.md
    ├── CHANGELOG.md
    ├── catalog.json
    ├── native/
    ├── python/
    ├── commands/
    └── linguistic-resources/
```

### **16.2. Recursos compartidos**

```
resources/
└── linguistic/
    ├── dictionaries/
    │   └── es-MX/
    ├── terminology/
    ├── phonetics/
    └── hyphenation/
```

Se crearán únicamente las carpetas que dispongan de recursos efectivos o responsabilidades justificadas.

### **16.3. Actividades**

|ID|Actividad|
|---|---|
|WP09-A01|Clasificar la documentación existente.|
|WP09-A02|Recuperar las autoridades metodológicas.|
|WP09-A03|Preservar los procedimientos A01–A36.|
|WP09-A04|Reorganizar documentos técnicos.|
|WP09-A05|Recuperar las 56 fichas existentes.|
|WP09-A06|Clasificar recursos lingüísticos compartidos.|
|WP09-A07|Preservar las distribuciones originales de Hunspell.|
|WP09-A08|Documentar licencias y procedencia.|
|WP09-A09|Resolver referencias documentales.|
|WP09-A10|Actualizar el catálogo de utilidades.|

Los términos particulares del BABOK permanecerán dentro de su proyecto. Los recursos compartidos no deberán sustituir la autoridad conceptual de cada documento.

## **17. WP10 — Coordinación mediante** `.agents/`

**Objetivo:** aplicar las responsabilidades recuperadas de ehangor y de la instrucción TTQA 1.3.0.

### **17.1. Organización**

```
.agents/
├── README.md
├── context/
├── roles/
├── skills/
└── workspace/
```

### **17.2. Ampliaciones previstas**

|Componente|Ampliación|
|---|---|
|`context/`|E10, TDD, desarrollo nativo y organización multiproyecto|
|`roles/`|Incorporación de Software Engineering|
|`skills/`|TDD, análisis nativo y generalización de código|
|`workspace/`|Nuevas asignaciones y recuperación por actividad|
|`README.md`|Actualización del orden de recuperación|

### **17.3. Skills adicionales**

```
.agents/skills/
├── test-driven-development/
│   └── SKILL.md
├── native-component-analysis/
│   └── SKILL.md
├── code-generalization/
│   └── SKILL.md
└── project-recovery/
    └── SKILL.md
```

### **17.4. Actividades**

|ID|Actividad|
|---|---|
|WP10-A01|Recuperar los once roles existentes.|
|WP10-A02|Recuperar las catorce skills existentes.|
|WP10-A03|Actualizar el contexto permanente.|
|WP10-A04|Incorporar Software Engineering.|
|WP10-A05|Desarrollar las skills adicionales necesarias.|
|WP10-A06|Crear las asignaciones de implementación.|
|WP10-A07|Actualizar las referencias a los proyectos.|
|WP10-A08|Registrar hallazgos y decisiones.|
|WP10-A09|Actualizar las fronteras recuperables.|

La separación de roles no constituye por sí misma una ejecución independiente. No se declarará cumplido PC03 únicamente por asignar diferentes responsabilidades dentro de una sesión.

## **18. WP11 — Demostración de reutilización**

Este paquete será uno de los más importantes para determinar si la versión 0.3.4 satisface su objetivo.

### **18.1. Proyectos de demostración**

**BABOK Guide v3**

# **514 páginas**

Documento real, con resultados históricos preservados.

**Synthetic Technical Document**

# **5–10 páginas**

Extensión propuesta para un documento controlado.

El documento sintético deberá contener elementos que permitan probar responsabilidades concretas:

|Elemento|Propósito|
|---|---|
|Párrafos|Extracción y cobertura|
|Encabezados|Jerarquía documental|
|Términos técnicos|Gestión terminológica|
|Tabla|Asociaciones entre celdas|
|Figura|Conservación estructural|
|Referencias internas|Integridad de destinos|
|Variantes Unicode|Normalización|
|Errores ortográficos deliberados|Detección y diagnóstico|
|Página sin contenido|Tratamiento de excepciones|
|Contexto distante|Recuperación de dependencias|

No deberá presentarse como evidencia representativa de la complejidad completa de un libro real.

### **18.2. Actividades**

|ID|Actividad|
|---|---|
|WP11-A01|Crear el proyecto sintético.|
|WP11-A02|Generar su documento fuente.|
|WP11-A03|Definir resultados esperados.|
|WP11-A04|Ejecutar mecanismos de integridad sobre ambos proyectos.|
|WP11-A05|Ejecutar extracción e inventario.|
|WP11-A06|Aplicar normalización.|
|WP11-A07|Aplicar mecanismos lingüísticos.|
|WP11-A08|Ejecutar controles de cobertura e invariantes.|
|WP11-A09|Comprobar intercambio y recepción de resultados.|
|WP11-A10|Verificar aislamiento de recursos y memorias.|
|WP11-A11|Interrumpir controladamente una actividad.|
|WP11-A12|Recuperar su estado desde artefactos.|
|WP11-A13|Demostrar independencia entre ambos proyectos.|
|WP11-A14|Documentar limitaciones de reutilización.|

### **18.3. Pruebas obligatorias de aislamiento**

|Caso|Resultado esperado|
|---|---|
|Procesar BABOK|Resultados en su propio proyecto|
|Procesar documento sintético|Resultados independientes|
|Cambiar de proyecto|No sobrescribir estados|
|Recuperar BABOK|Continuar desde su checkpoint|
|Utilizar Hunspell|Reutilizar el mismo mecanismo|
|Modificar terminología sintética|No alterar PT05 del BABOK|
|Recibir resultado de otro proyecto|Rechazar identidad incompatible|
|Recibir una revisión obsoleta|Detectar la discrepancia|
|Alterar una fuente|Detectar cambio de identidad|

La demostración se considerará válida solamente si el mismo código reutilizable opera sin modificaciones particulares para cada documento, dentro de las capacidades promovidas.

## **19. WP12 — Auditoría, regresión y publicación**

**Objetivo:** determinar si la versión está en condiciones de convertirse en el siguiente punto de recuperación.

### **19.1. Actividades**

|ID|Actividad|
|---|---|
|WP12-A01|Comparar inventarios inicial y final.|
|WP12-A02|Verificar la disposición de cada archivo.|
|WP12-A03|Comprobar la preservación del código histórico.|
|WP12-A04|Verificar las métricas estructurales.|
|WP12-A05|Ejecutar pruebas unitarias.|
|WP12-A06|Ejecutar pruebas de integración.|
|WP12-A07|Ejecutar pruebas contractuales.|
|WP12-A08|Ejecutar regresiones históricas aplicables.|
|WP12-A09|Comprobar evidencias TDD.|
|WP12-A10|Auditar dependencias de rutas.|
|WP12-A11|Verificar convenciones E10.|
|WP12-A12|Comprobar integridad de ambos proyectos.|
|WP12-A13|Revisar redundancias del expediente.|
|WP12-A14|Actualizar los manifiestos.|
|WP12-A15|Actualizar los checkpoints.|
|WP12-A16|Generar el ZIP.|
|WP12-A17|Verificar nuevamente el ZIP definitivo.|
|WP12-A18|Registrar los resultados y limitaciones.|

No deberán incorporarse nuevamente las publicaciones acumulativas anteriores dentro del nuevo ZIP.

# **PARTE IV. Organización objetivo**

## **20. Estructura general de TTQA 0.3.4**

```
ttqa/
├── .agents/
│   ├── README.md
│   ├── context/
│   ├── roles/
│   ├── skills/
│   └── workspace/
│
├── docs/
│   ├── methodology/
│   ├── procedures/
│   ├── engineering/
│   ├── reports/
│   └── utilities/
│       ├── native/
│       ├── python/
│       ├── commands/
│       ├── linguistic-resources/
│       ├── catalog.json
│       ├── README.md
│       └── CHANGELOG.md
│
├── src/
│   ├── __init__.py
│   ├── documents/
│   ├── extraction/
│   ├── normalization/
│   ├── segmentation/
│   ├── terminology/
│   ├── context/
│   ├── translation/
│   ├── evaluation/
│   ├── linguistics/
│   ├── memory/
│   ├── reconstruction/
│   ├── validation/
│   ├── persistence/
│   ├── continuity/
│   └── native/
│
├── tools/
│   ├── research/
│   ├── qualification/
│   ├── inspection/
│   ├── maintenance/
│   └── legacy/
│
├── scripts/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── contracts/
│   ├── regression/
│   ├── fixtures/
│   └── acceptance/
│
├── resources/
│   └── linguistic/
│
├── projects/
│   ├── babok/
│   │   ├── README.md
│   │   ├── project.json
│   │   ├── source/
│   │   ├── inventory/
│   │   ├── terminology/
│   │   ├── context/
│   │   ├── units/
│   │   ├── translations/
│   │   ├── evaluations/
│   │   ├── corrections/
│   │   ├── memory/
│   │   ├── exchange/
│   │   ├── evidence/
│   │   ├── delivery/
│   │   ├── checkpoint.json
│   │   └── manifest.json
│   │
│   └── synthetic/
│
├── evidence/
│   ├── engineering/
│   ├── qualification/
│   └── regression/
│
├── history/
│   ├── README.md
│   ├── releases.json
│   ├── provenance.json
│   ├── changes.json
│   └── revisions/
│
├── README.md
├── pyproject.toml
├── checkpoint.json
└── manifest.json
```

Esta es una estructura objetivo de responsabilidades. No significa que todas las carpetas deban existir al concluir 0.3.4.

La creación de cada módulo estará condicionada por el código recuperado y las necesidades demostradas.

# **PARTE V. Gestión del código y sus revisiones**

## **21. Política de preservación**

Cada mecanismo nuevo, recuperado o modificado deberá conservar:

|Elemento|Obligatorio|
|---|---|
|Código fuente|Sí|
|Identidad y revisión|Sí|
|Contrato|Sí|
|Dependencias|Sí|
|Pruebas|Sí|
|Fixtures utilizados|Cuando corresponda|
|Evidencia RED|Para nuevos comportamientos|
|Evidencia GREEN|Sí|
|Evidencia REFACTOR|Sí, indicando cambios o ausencia justificada|
|Regresiones|Sí|
|Encabezados C|Cuando corresponda|
|Configuración de compilación|Cuando corresponda|
|Limitaciones|Sí|
|Procedencia y licencias|Sí|

La conservación de funciones no obliga a mantener múltiples implementaciones activas de la misma responsabilidad.

Cuando se demuestre equivalencia y pueda sustituirse una implementación, la revisión anterior se conservará como evidencia histórica, con su disposición documentada.

## **22. Registro de evidencia TDD**

```
evidence/
└── engineering/
    └── tdd/
        └── <mechanism_id>/
            ├── contract.json
            ├── characterization.json
            ├── red.log
            ├── green.log
            ├── refactor.log
            ├── regression.log
            └── manifest.json
```

Cada ciclo deberá poder relacionarse con la revisión exacta del código fuente y de sus pruebas.

No se deberá reconstruir retrospectivamente una evidencia RED que no fue ejecutada.

# **PARTE VI. Puntos de control**

## **23. Controles de ingeniería de la implementación**

Propongo introducir controles específicos para esta versión, identificados mediante el prefijo `EC`, evitando modificar los puntos de control metodológicos PC01, PC02 y PC03.

|Control|Condición|
|---|---|
|EC01|Línea base íntegra|
|EC02|Censo estructural completo|
|EC03|Disposición documentada del código|
|EC04|Convenciones E10 establecidas|
|EC05|Pruebas de caracterización disponibles cuando correspondan|
|EC06|Evidencia TDD de nuevas implementaciones|
|EC07|Mecanismos promovidos a `src/` cualificados|
|EC08|Integración nativa comprobada, si se realizó|
|EC09|Migración del BABOK verificada|
|EC10|Independencia entre proyectos demostrada|
|EC11|Regresiones satisfactorias|
|EC12|Expediente acumulativo íntegro|

Los controles EC son condiciones de ingeniería propuestas para esta implementación, no nuevos puntos de control del proceso metodológico 0.1.0.

## **24. Estados de ejecución**

|Estado|Significado|
|---|---|
|`pending`|Actividad pendiente|
|`in_progress`|En ejecución|
|`completed`|Criterios satisfechos|
|`completed_limited`|Resultados satisfactorios con alcance limitado|
|`blocked`|Impedimento efectivo|
|`deferred`|Diferida justificadamente|
|`not_applicable`|No aplicable|
|`failed`|Criterios no satisfechos|

No se utilizará `completed` para una actividad cuyo único resultado sea una propuesta o un plan, salvo que ese sea precisamente su entregable.

# **PARTE VII. Medición y seguimiento**

## **25. Comparación estructural antes y después**

La versión deberá generar una matriz equivalente a la siguiente, utilizando valores calculados durante la ejecución.

|Métrica|Línea base 0.3.3|Resultado 0.3.4|Variación|
|---|---|---|---|
|Archivos Python|Por verificar|Por calcular|—|
|Archivos C propios|Por verificar|Por calcular|—|
|Módulos|Por calcular|Por calcular|—|
|Clases|Por calcular|Por calcular|—|
|Funciones|Por calcular|Por calcular|—|
|Métodos|Por calcular|Por calcular|—|
|Funciones reutilizables|Por calcular|Por calcular|—|
|Duplicaciones exactas|Por calcular|Por calcular|—|
|Rutas absolutas|Por calcular|Por calcular|—|
|Acoplamientos a BABOK|Por calcular|Por calcular|—|
|Pruebas automatizadas|Por verificar|Por calcular|—|
|Proyectos cualificados|1 caso real|Objetivo: 2|—|
|Fichas técnicas|56 históricas|Por calcular|—|

No se establecerán metas arbitrarias sobre la cantidad de clases o funciones.

Una reducción de funciones podría representar una mejora si corresponde a la eliminación demostrada de duplicaciones.

## **26. Indicadores de aceptación**

|Indicador|Meta|
|---|---|
|Archivos originales con disposición|100 %|
|Código propio utilizado y preservado|100 %|
|Nuevos comportamientos con TDD|100 %|
|Mecanismos promovidos con contratos|100 %|
|Proyectos independientes demostrados|2|
|Pruebas obligatorias del alcance|100 % satisfactorias|
|Eliminaciones silenciosas|0|
|Nuevas dependencias injustificadas|0|
|Publicaciones acumulativas históricas duplicadas|0|
|Pérdidas de traducciones o veredictos|0|

Las metas se aplican al alcance efectivamente definido. No deberán interpretarse como afirmaciones de cobertura total de todas las posibles condiciones de ejecución.

# **PARTE VIII. Riesgos y tratamiento**

## **27. Riesgos de implementación**

|ID|Riesgo|Tratamiento|
|---|---|---|
|R01|Pérdida de evidencia durante la migración|Inventario y comparación SHA-256|
|R02|Ruptura de rutas históricas|Matriz de dependencias y regresiones|
|R03|Generalización incorrecta|Pruebas de caracterización|
|R04|Código innecesariamente complejo|KISS y YAGNI|
|R05|Duplicación de mecanismos|Censo y equivalencia contractual|
|R06|Dependencia excesiva del BABOK|Proyecto sintético|
|R07|Errores de memoria en C|Pruebas y sanitizadores disponibles|
|R08|Incompatibilidad ABI|Identificación de versiones e interfaces|
|R09|Restricciones de licenciamiento|Análisis de procedencia y licencias|
|R10|Falta de herramientas|Alternativas disponibles y registro de limitaciones|
|R11|Evidencia TDD incompleta|Preservación durante cada ciclo|
|R12|Incremento innecesario del ZIP|Política de empaquetado|
|R13|Desviación hacia una arquitectura definitiva|Mantener el alcance experimental|
|R14|Modificación indebida de estados metodológicos|Comparación de checkpoints|
|R15|Investigación indefinida de bibliotecas|Cualificación basada en necesidades concretas|

# **PARTE IX. Entregables**

## **28. Productos de trabajo de la versión 0.3.4**

Para evitar confundirlos con los entregables E01–E28 históricos, utilizaría identificadores específicos de esta implementación.

|ID|Entregable|
|---|---|
|IMP01|Línea base verificada|
|IMP02|Inventario completo de archivos|
|IMP03|Censo estructural del código|
|IMP04|Catálogo de funciones, clases y métodos|
|IMP05|Matriz de dependencias|
|IMP06|Informe de redundancias|
|IMP07|Matriz de clasificación y disposición|
|IMP08|Convenciones E10 actualizadas|
|IMP09|Política TDD|
|IMP10|Política de desarrollo nativo|
|IMP11|Código reutilizable en `src/`|
|IMP12|Mecanismos nativos, cuando estén justificados|
|IMP13|Pruebas y fixtures|
|IMP14|Evidencia de caracterización y TDD|
|IMP15|Documentación técnica actualizada|
|IMP16|Proyecto BABOK reorganizado|
|IMP17|Proyecto sintético|
|IMP18|Resultados de reutilización|
|IMP19|Persistent Agent Workspace actualizado|
|IMP20|Informe de regresiones|
|IMP21|Informe de auditoría y disposición|
|IMP22|Checkpoints y manifiestos|
|IMP23|Expediente acumulativo 0.3.4|

No es necesario crear veintitrés documentos independientes. Los entregables podrán consolidarse siempre que conserven su identidad, responsabilidad y trazabilidad.

# **PARTE X. Criterios de aceptación**

## **29. Lista de comprobación para el cierre**

**Criterios de aceptación**

## **0****/20**

**Integridad y preservación**

Expediente padre verificado.

Inventario original persistido.

Disposición de todos los archivos documentada.

Código histórico y evidencia recuperables.

**Ingeniería**

Convenciones E10 preservadas.

Paquete src/ sin nombre de producto.

Nuevas capacidades desarrolladas mediante TDD.

Contratos y dependencias documentados.

Código C justificado y verificado, cuando corresponda.

**Reutilización**

Mecanismos independientes del BABOK.

Proyecto BABOK reorganizado.

Proyecto sintético ejecutado.

Aislamiento entre proyectos demostrado.

Recuperación desde checkpoints comprobada.

**Verificación y publicación**

Regresiones obligatorias satisfactorias.

Fichas técnicas actualizadas.

Estados metodológicos preservados.

Ausencia de ZIP históricos redundantes.

Manifiestos verificados.

ZIP definitivo comprobado.

Lista de comprobación del plan. Todavía no representa resultados de ejecución.Restablecer comprobaciones

# **PARTE XI. Continuidad de la implementación**

## **30. Orden operativo**

La ejecución de la versión 0.3.4 deberá seguir esta secuencia:

|Etapa|Trabajo|
|---|---|
|1|Recuperar y verificar la línea base|
|2|Censar y clasificar código y dependencias|
|3|Establecer las autoridades de ingeniería|
|4|Caracterizar los mecanismos existentes|
|5|Generalizar incrementalmente mediante TDD|
|6|Investigar e integrar capacidades nativas necesarias|
|7|Reorganizar proyectos, recursos y documentación|
|8|Actualizar consumidores y pruebas|
|9|Demostrar reutilización sobre dos proyectos|
|10|Ejecutar regresiones y verificar integridad|
|11|Consolidar evidencia y publicar|

## **31. Persistencia por hitos**

No debemos esperar hasta concluir toda la implementación para guardar los resultados.

En cada hito se deberá:

1. Persistir la población original utilizada.
    
2. Registrar las transformaciones realizadas.
    
3. Conservar los resultados anteriores y actuales.
    
4. Verificar su identidad SHA-256.
    
5. Registrar las pruebas ejecutadas.
    
6. Actualizar el manifiesto correspondiente.
    
7. Actualizar el punto de recuperación.
    
8. Continuar con la siguiente actividad viable.
    

Esto permitirá recuperar una ejecución interrumpida sin comenzar nuevamente el trabajo.

## **32. Tratamiento de impedimentos**

Ante una falla funcional, se deberá aplicar _stop-on-error_ sobre la operación afectada, conservar su diagnóstico y resolverla antes de declarar satisfecho su contrato.

Cuando existan otras actividades independientes que no dependan del resultado fallido, podrán continuar.

No se deberá detener toda la implementación debido a una dependencia opcional, una herramienta no instalada o una capacidad nativa todavía pendiente de cualificación.

# **PARTE XII. Resultado final esperado**

## **33. Estado al concluir la versión 0.3.4**

Deberemos disponer de:

**Código reutilizable**

Mecanismos existentes generalizados dentro de src/.

**Ingeniería verificable**

E10, TDD, contratos y pruebas recuperables.

**Capacidades nativas**

Integración Python y C según necesidades demostradas.

**Proyectos independientes**

BABOK y documento sintético con estados particulares.

**Conocimiento técnico**

Documentación y catálogo de utilidades actualizados.

**Continuidad operativa**

Contexto, roles, skills, asignaciones y checkpoints.

**Expediente consolidado**

Sin pérdidas ni publicaciones históricas redundantes.

## **34. Relación con la versión 0.4.0**

La versión 0.3.4 deberá concluir sin desviar el objetivo general del proyecto.

Una vez establecida la base reutilizable, la versión 0.4.0 deberá utilizarla para:

- Consolidar terminología.
    
- Resolver las alertas ortográficas.
    
- Evaluar y corregir el capítulo 1.
    
- Producir la traducción del capítulo 2.
    
- Integrar ambos capítulos.
    
- Continuar progresivamente con el documento completo.
    

La implementación técnica estará al servicio de la traducción, no al contrario.

## **35. Disposición final del plan**

El presente plan define el alcance, las dependencias, los paquetes de trabajo, las actividades, los entregables, los riesgos, las condiciones de ingeniería y los criterios de aceptación de TTQA 0.3.4.

He adoptado como decisiones de planificación los doce paquetes de trabajo, los identificadores EC e IMP y el documento sintético de extensión reducida. Estas decisiones organizan la ejecución sin modificar la metodología original.

**Todavía no he generado la versión 0.3.4 ni ejecutado sus migraciones o pruebas.** Las cantidades estructurales pendientes deberán obtenerse del expediente real, no estimarse ni inventarse.

El criterio rector de la implementación será:

> Recuperar antes de desarrollar, comprobar antes de modificar, reutilizar antes de duplicar, aplicar TDD antes de implementar y preservar la evidencia antes de continuar.

Con ello, la versión 0.3.4 establecerá una base técnica reutilizable para el proceso integral de traducción de n documentos, sin perder el objetivo inmediato de completar las 514 páginas del BABOK.