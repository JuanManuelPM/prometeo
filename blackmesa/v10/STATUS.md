# BLACK MESA V10 · candidato, no desplegado

## Evidencia
- 28 pruebas locales superadas: 9 heredadas y 19 nuevas (validación, recuperación de perfil sintético con rollback, integridad del payload, firmas, rechazo de replay, estado privado simulado, construcción de argumentos QEMU sin discos físicos).
- Lanzador renderizado en Chromium, escritorio y móvil.
- ZIP de fabricación: SHA-256 `b84687137565cde847e8703f07353b1ee5b710b7d5f484888ab1d51391260ad8`, 44181 bytes. El ZIP fue entregado como archivo de conversación, no se encuentra en este repositorio.
- Canal de estado creado en el repositorio privado `pruebas`, issue 33. No hay token ni transmisión real configurados. No publicar secretos ni datos privados.

## Gates abiertos
- El entorno de fabricación no tiene QEMU, xorriso ni acceso de red desde la terminal. No se construyó ni arrancó la ISO. No se ha probado el ejecutable en Debian de la ThinkPad.
- Restic real, recuperación de identidad, inicio de sesión de servicios, emparejamiento de las laptops, arranque gráfico y firmware requieren pruebas adicionales y autorización local.
- Se mantiene V9 como versión física actual. No borrar discos ni sustituir el comando vigente de BM hasta validar V10.
- Sin Supabase; sin suscripciones adicionales; no se promete gratuidad perpetua de terceros.
