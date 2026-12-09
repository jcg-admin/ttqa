# Promoción a src/

No cree subpaquetes vacíos. `src/__init__.py` será la raíz importable provisional cuando WP05 promueva código. No use un nombre de producto. Mantenga Modular Monolith como candidato, no decisión definitiva.

Para cada mecanismo: identifique responsabilidad, fuente y revisión; determine entradas, salidas, excepciones, dependencias y consumidores; caracterice conducta anterior; escriba pruebas nuevas antes de modificar; generalice pasando rutas e identidades explícitas; verifique regresiones y equivalencia; documente limitaciones, estilo y licencias; pruebe la misma implementación sobre dos proyectos sin sobrescribir sus estados. Solo entonces declare reusable para el alcance probado. La demostración multiproyecto final se realiza en WP11; antes de ella la promoción es provisional y su estado debe indicarlo. No promocione evaluaciones semánticas deterministas como sustituto de IA.

Cuando el código histórico tiene rutas absolutas o contratos específicos, preserve su revisión y adapte consumidores con pruebas; no traslade solamente por el nombre de archivo. La función canónica debe probarse con casos positivos y negativos y no duplicarse en scripts. Una falla interrumpe el contrato afectado; las actividades independientes pueden continuar.
