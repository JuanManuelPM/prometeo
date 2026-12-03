# Cápsulas · objetivos 110–119

Fase P6. Entorno: VM, servicios de prueba y acceso oficial. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M110 · Cápsula Google

**Meta antes de fabricar:** diseñar y revisar Perfil navegador aislado cifrado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M110.A — Diseño: producir y revisar Perfil navegador aislado cifrado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M110.B — Camino positivo: Abrir servicio de prueba y mantener preferencias.
- M110.C — Límite / fallo: Login caducado o MFA no se evita.
- M110.D — Recuperación / repetición: Reautenticar por vía oficial.
- M110.E — Evidencia y verificación independiente: Captura sintética y permisos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M111 · Cápsula WhatsApp

**Meta antes de fabricar:** diseñar y revisar Cliente web/oficial con almacenamiento separado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M111.A — Diseño: producir y revisar Cliente web/oficial con almacenamiento separado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M111.B — Camino positivo: Abrir entorno y validar persistencia admitida.
- M111.C — Límite / fallo: Sesión desvinculada exige nuevo enlace oficial.
- M111.D — Recuperación / repetición: Restaurar perfil sin prometer sesión activa.
- M111.E — Evidencia y verificación independiente: Estado del cliente sin conversaciones; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M112 · Cápsula Instagram

**Meta antes de fabricar:** diseñar y revisar Perfil separado y acceso oficial. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M112.A — Diseño: producir y revisar Perfil separado y acceso oficial; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M112.B — Camino positivo: Restaurar preferencias y sesión fixture compatible.
- M112.C — Límite / fallo: Challenge o bloqueo exige login oficial.
- M112.D — Recuperación / repetición: Reautenticar sin automatizar evasión.
- M112.E — Evidencia y verificación independiente: Captura sin datos reales; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M113 · Cápsula ChatGPT

**Meta antes de fabricar:** diseñar y revisar Perfil opcional independiente del núcleo. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M113.A — Diseño: producir y revisar Perfil opcional independiente del núcleo; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M113.B — Camino positivo: Abrir cliente y cerrar sin afectar PROMETEO.
- M113.C — Límite / fallo: Servicio inaccesible no bloquea launcher.
- M113.D — Recuperación / repetición: Restaurar acceso por login oficial.
- M113.E — Evidencia y verificación independiente: Prueba offline del núcleo y estado cápsula; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M114 · Cifrado cápsulas

**Meta antes de fabricar:** diseñar y revisar Almacén cifrado por perfil. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M114.A — Diseño: producir y revisar Almacén cifrado por perfil; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M114.B — Camino positivo: Escribir datos fixture y bloquear.
- M114.C — Límite / fallo: Leer almacenamiento cerrado desde invitado: denegado.
- M114.D — Recuperación / repetición: Restaurar copia cifrada.
- M114.E — Evidencia y verificación independiente: Hashes y prueba de acceso; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M115 · Aislamiento cápsulas

**Meta antes de fabricar:** diseñar y revisar Permisos, sandbox y allowlist de mounts. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M115.A — Diseño: producir y revisar Permisos, sandbox y allowlist de mounts; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M115.B — Camino positivo: Abrir cápsula con acceso solo a sus rutas.
- M115.C — Límite / fallo: Intentar lectura de HOME ajeno y socket sensible.
- M115.D — Recuperación / repetición: Cerrar cápsula y revocar mounts.
- M115.E — Evidencia y verificación independiente: Pruebas de permisos y mountinfo; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M116 · Virtualizar aplicaciones

**Meta antes de fabricar:** diseñar y revisar Plantilla QEMU con overlay y límites. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M116.A — Diseño: producir y revisar Plantilla QEMU con overlay y límites; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M116.B — Camino positivo: Arrancar invitado y ejecutar app fixture.
- M116.C — Límite / fallo: Intentar adjuntar disco host o red no autorizada.
- M116.D — Recuperación / repetición: Descartar overlay y reiniciar.
- M116.E — Evidencia y verificación independiente: Hashes host y captura invitado; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M117 · Exportar/importar cápsulas

**Meta antes de fabricar:** diseñar y revisar Bundle versionado cifrado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M117.A — Diseño: producir y revisar Bundle versionado cifrado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M117.B — Camino positivo: Exportar fixture y restaurar en segundo host virtual.
- M117.C — Límite / fallo: Hash o versión inválidos bloquean importación.
- M117.D — Recuperación / repetición: Volver a copia local anterior.
- M117.E — Evidencia y verificación independiente: Hash bundle y smoke test; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M118 · Recuperación sesión

**Meta antes de fabricar:** diseñar y revisar Flujos oficiales documentados. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M118.A — Diseño: producir y revisar Flujos oficiales documentados; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M118.B — Camino positivo: Simular token expirado y reauth legítima.
- M118.C — Límite / fallo: No reutilizar cookies revocadas ni eludir MFA.
- M118.D — Recuperación / repetición: Recuperar acceso mediante cuenta autorizada.
- M118.E — Evidencia y verificación independiente: Resultado sintético sin credenciales; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M119 · Actualización cápsulas

**Meta antes de fabricar:** diseñar y revisar Versiones por cápsula y rollback. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M119.A — Diseño: producir y revisar Versiones por cápsula y rollback; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M119.B — Camino positivo: Actualizar una de tres cápsulas fixture.
- M119.C — Límite / fallo: Dependencia incompatible afecta solo a candidata.
- M119.D — Recuperación / repetición: Volver a versión anterior.
- M119.E — Evidencia y verificación independiente: Hashes de las otras cápsulas intactos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

