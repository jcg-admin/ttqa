# CC12 · Verificación técnica en Debian amd64

Checkpoint de entrada: CP14, SHA-256
`0adae945bac5998954821c3a1ae9bf88ca793ebcb8eaf17f132a40c78d6d0294`.

Debian trixie publicó `libhunspell-dev_1.7.2+really1.7.2-10+b4_amd64.deb`.
Se verificó la firma de InRelease con el llavero de Debian y se verificó el
SHA-256 de Packages.xz con Release. El paquete coincide con la entrada firmada
y dpkg-deb confirmó nombre, versión y arquitectura. SHA-256 del paquete:
`4572ddca2722f05443ad650d5df9f0340f4fa84ce5661b51f013b8417405c42f`.

Se extrajo el encabezado, sin instalación global. SHA-256 de hunspell.h:
`adcfed1f9aa673aefbd0ef05f3ab290dd4db8132639ed54847e46b29f05104e0`.
Se contrastaron las nueve firmas declaradas por el adaptador ctypes con el
encabezado mediante aserciones C17 y se enlazó contra la biblioteca instalada
de la misma versión y arquitectura, cuyo SHA-256 fue
`7dc4e1d423b3e2c976359ae84a9bd8f6e2c19816322ceeddace6313244c50958`.
GCC 14.2.0 terminó sin advertencias con `-Wall -Wextra -Wpedantic -Werror`.
La prueba representativa ejecutó las nueve interfaces con el diccionario es-MX.
La reproducción de auditoría y cualificación coincidió estructuralmente.

La matriz registra CC12 como satisfecho en el alcance comprobado. La
aceptación final de WP06 y la revisión de distribución quedan pendientes.
La fuente reproducible es `tools/cloud/hunspell_abi.c`.
