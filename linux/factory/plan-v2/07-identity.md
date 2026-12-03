# Identidad privada · objetivos 96–109

Fase P6. Entorno: VM y datos exclusivamente sintéticos. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M096 · Identidad portable

**Meta antes de fabricar:** diseñar y revisar Formato cifrado independiente del host. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M096.A — Diseño: producir y revisar Formato cifrado independiente del host; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M096.B — Camino positivo: Restaurar identidad sintética en VM nueva.
- M096.C — Límite / fallo: Versión incompatible o clave errónea.
- M096.D — Recuperación / repetición: Migrar esquema en copia y revertir.
- M096.E — Evidencia y verificación independiente: Manifest y verificación funcional; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M097 · KeePassXC

**Meta antes de fabricar:** diseñar y revisar Base KDBX local con política de clave. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M097.A — Diseño: producir y revisar Base KDBX local con política de clave; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M097.B — Camino positivo: Crear abrir y recuperar registros sintéticos.
- M097.C — Límite / fallo: Contraseña errónea y base manipulada.
- M097.D — Recuperación / repetición: Restaurar copia anterior.
- M097.E — Evidencia y verificación independiente: Hash cifrado y conteos sin secretos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M098 · Credenciales restaurables

**Meta antes de fabricar:** diseñar y revisar Import/export cifrado y sin logs sensibles. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M098.A — Diseño: producir y revisar Import/export cifrado y sin logs sensibles; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M098.B — Camino positivo: Restaurar vault sintético en otro usuario autorizado.
- M098.C — Límite / fallo: Usuario invitado no puede abrirlo.
- M098.D — Recuperación / repetición: Cambiar clave y restaurar copia conocida.
- M098.E — Evidencia y verificación independiente: Conteo y hash de registros normalizados en fixture; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M099 · Passkeys

**Meta antes de fabricar:** diseñar y revisar Clasificar exportables y ligadas a hardware. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M099.A — Diseño: producir y revisar Clasificar exportables y ligadas a hardware; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M099.B — Camino positivo: Autenticar en servicio de prueba con passkey exportable compatible.
- M099.C — Límite / fallo: Passkey hardware-bound no se promete exportar.
- M099.D — Recuperación / repetición: Registrar nuevo autenticador por vía oficial.
- M099.E — Evidencia y verificación independiente: Resultado WebAuthn de fixture; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M100 · Documentos cifrados

**Meta antes de fabricar:** diseñar y revisar Directorio privado y política de acceso. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M100.A — Diseño: producir y revisar Directorio privado y política de acceso; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M100.B — Camino positivo: Crear y leer archivo sintético desbloqueado.
- M100.C — Límite / fallo: Usuario ajeno y volumen cerrado no leen texto.
- M100.D — Recuperación / repetición: Bloquear y desbloquear tras reinicio.
- M100.E — Evidencia y verificación independiente: ACL y prueba de lectura denegada; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M101 · gocryptfs

**Meta antes de fabricar:** diseñar y revisar Montaje local y recuperación de config. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M101.A — Diseño: producir y revisar Montaje local y recuperación de config; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M101.B — Camino positivo: Montar, escribir y desmontar bóveda fixture.
- M101.C — Límite / fallo: Clave errónea o config dañada falla cerrado.
- M101.D — Recuperación / repetición: Restaurar config y comprobar contenido.
- M101.E — Evidencia y verificación independiente: Hashes y estado de montaje; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M102 · Configuraciones personales

**Meta antes de fabricar:** diseñar y revisar Allowlist por aplicación y esquema. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M102.A — Diseño: producir y revisar Allowlist por aplicación y esquema; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M102.B — Camino positivo: Restaurar editor y preferencias en VM.
- M102.C — Límite / fallo: Archivo con secreto no autorizado se excluye.
- M102.D — Recuperación / repetición: Revertir restauración selectiva.
- M102.E — Evidencia y verificación independiente: Diff redaccionado y smoke tests; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M103 · Marcadores

**Meta antes de fabricar:** diseñar y revisar Export/import compatible. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M103.A — Diseño: producir y revisar Export/import compatible; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M103.B — Camino positivo: Restaurar árbol de marcadores sintéticos.
- M103.C — Límite / fallo: Formato dañado no borra originales.
- M103.D — Recuperación / repetición: Importar desde copia conocida.
- M103.E — Evidencia y verificación independiente: Conteo y estructura normalizada; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M104 · Perfiles navegador

**Meta antes de fabricar:** diseñar y revisar Respaldo consistente con navegador cerrado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M104.A — Diseño: producir y revisar Respaldo consistente con navegador cerrado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M104.B — Camino positivo: Reabrir perfil sintético en versión compatible.
- M104.C — Límite / fallo: Base SQLite bloqueada o incompatible: detener.
- M104.D — Recuperación / repetición: Restaurar snapshot y abrir.
- M104.E — Evidencia y verificación independiente: Integridad SQLite y captura sin datos reales; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M105 · Sesiones autorizadas

**Meta antes de fabricar:** diseñar y revisar Política de persistencia y reauth. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M105.A — Diseño: producir y revisar Política de persistencia y reauth; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M105.B — Camino positivo: Conservar sesión fixture que admite restauración.
- M105.C — Límite / fallo: Token expirado o MFA requerido no se elude.
- M105.D — Recuperación / repetición: Reautenticar por flujo oficial.
- M105.E — Evidencia y verificación independiente: Resultado de login sin token; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M106 · Separación público/privado

**Meta antes de fabricar:** diseñar y revisar Allowlist de artefactos publicables. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M106.A — Diseño: producir y revisar Allowlist de artefactos publicables; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M106.B — Camino positivo: Publicar bundle sintético sin información privada.
- M106.C — Límite / fallo: Inyectar secreto señuelo y bloquear publicación.
- M106.D — Recuperación / repetición: Retirar material y rotar secreto de prueba.
- M106.E — Evidencia y verificación independiente: Escaneo y listado de archivos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M107 · Git local privado

**Meta antes de fabricar:** diseñar y revisar Repo local dentro de almacenamiento cifrado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M107.A — Diseño: producir y revisar Repo local dentro de almacenamiento cifrado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M107.B — Camino positivo: Versionar configuración y recuperar commit.
- M107.C — Límite / fallo: Remote accidental o archivo secreto fuera de allowlist.
- M107.D — Recuperación / repetición: Eliminar remote y restaurar copia local.
- M107.E — Evidencia y verificación independiente: git remote, diff y permisos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M108 · Syncthing opcional

**Meta antes de fabricar:** diseñar y revisar Modelo de confianza entre dos equipos locales. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M108.A — Diseño: producir y revisar Modelo de confianza entre dos equipos locales; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M108.B — Camino positivo: Sincronizar carpeta sintética autorizada.
- M108.C — Límite / fallo: Conflicto concurrente y dispositivo desconocido.
- M108.D — Recuperación / repetición: Recuperar versión de conflicto sin pérdida.
- M108.E — Evidencia y verificación independiente: Hashes y eventos de sincronización; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M109 · Separación instalador/respaldo

**Meta antes de fabricar:** diseñar y revisar Identidad y etiquetas inequívocas de medios. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M109.A — Diseño: producir y revisar Identidad y etiquetas inequívocas de medios; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M109.B — Camino positivo: Fabricar instalador con respaldo desconectado.
- M109.C — Límite / fallo: Respaldo conectado o indistinguible bloquea escritura.
- M109.D — Recuperación / repetición: Retirar respaldo y revalidar.
- M109.E — Evidencia y verificación independiente: Canarios y propiedades de dispositivos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

