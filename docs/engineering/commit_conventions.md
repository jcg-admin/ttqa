# Convenciones de commit TTQA

Todo mensaje sigue el estilo Tim Pope en inglés. Escriba un asunto imperativo
y capitalizado de hasta 50 caracteres, sin punto final. Separe asunto y cuerpo
con una línea en blanco. Limite cada línea del cuerpo a 72 caracteres y explique
qué cambió y por qué. Revise el imperativo, el inglés y el sentido del cuerpo
explícitamente. El verificador comprueba las reglas mecánicas y rechaza
encabezados del estilo Conventional Commits y atribuciones a asistentes.

Antes de cada commit autorizado, establezca explícitamente las cuatro variables:

```sh
export GIT_AUTHOR_NAME="Nestor Monroy"
export GIT_AUTHOR_EMAIL="46802445+NestorMonroy@users.noreply.github.com"
export GIT_COMMITTER_NAME="jcg-admin"
export GIT_COMMITTER_EMAIL="169318663+jcg-admin@users.noreply.github.com"
```

Use `tools/cloud/commit_message.py ARCHIVO` y compruebe la identidad
con `git var GIT_AUTHOR_IDENT` y `git var GIT_COMMITTER_IDENT`. La
activación local obligatoria de hooks versionados es
`git config --local core.hooksPath .githooks`. Los hooks son comprobaciones
locales. Antes de invocar Git, compruebe que las cuatro variables
se hayan establecido explícitamente. Git puede rellenar datos de autor
antes de entregar el control al hook. Después de un commit autorizado,
coteje `git show -s --format='%an%n%ae%n%cn%n%ce%n%B' HEAD` con la identidad,
el mensaje y la lista aprobada. Quedan prohibidos `--reset-author`, los
cambios de configuración global y los créditos voluntarios de asistentes.
Registre la procedencia real de las ejecuciones en las evidencias técnicas.

Véanse [AGENTS.md](../../AGENTS.md), [contexto común](../../.agents/context/common.md)
y [convenciones de ingeniería](engineering_conventions.md).
