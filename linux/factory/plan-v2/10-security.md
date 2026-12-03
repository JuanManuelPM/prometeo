# Seguridad · objetivos 133–144

Fase P0–P7. Entorno: Fixtures y VM aisladas. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M133 · Mínimo privilegio

**Meta antes de fabricar:** diseñar y revisar Mapa de operaciones root y usuario. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M133.A — Diseño: producir y revisar Mapa de operaciones root y usuario; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M133.B — Camino positivo: Abrir menú, actualizar catálogo e inventariar sin sudo.
- M133.C — Límite / fallo: Acción privilegiada sin autorización se niega.
- M133.D — Recuperación / repetición: Cancelar elevación sin estado parcial.
- M133.E — Evidencia y verificación independiente: id y trazas de permisos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M134 · Autorización puntual

**Meta antes de fabricar:** diseñar y revisar Consentimiento ligado a acción y destino. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M134.A — Diseño: producir y revisar Consentimiento ligado a acción y destino; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M134.B — Camino positivo: Aprobar operación fixture con resumen exacto.
- M134.C — Límite / fallo: Reutilizar consentimiento caducado o de otro disco falla.
- M134.D — Recuperación / repetición: Cancelar antes de commit y revalidar.
- M134.E — Evidencia y verificación independiente: ID de operación y journal sin secretos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M135 · No shell remoto

**Meta antes de fabricar:** diseñar y revisar Parser declarativo con allowlist. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M135.A — Diseño: producir y revisar Parser declarativo con allowlist; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M135.B — Camino positivo: Leer datos públicos y acción tipada inocua.
- M135.C — Límite / fallo: Inyectar shell, URL arbitraria y ANSI peligroso.
- M135.D — Recuperación / repetición: Mantener versión local ante catálogo inválido.
- M135.E — Evidencia y verificación independiente: Casos de parser y ausencia de subprocess no permitido; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M136 · Raíz independiente

**Meta antes de fabricar:** diseñar y revisar Ceremonia de clave offline y rotación. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M136.A — Diseño: producir y revisar Ceremonia de clave offline y rotación; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M136.B — Camino positivo: Verificar firma con keyring provisionado independientemente.
- M136.C — Límite / fallo: Repo comprometido publica binario y clave falsa.
- M136.D — Recuperación / repetición: Rotar clave siguiendo política autenticada.
- M136.E — Evidencia y verificación independiente: Huellas, acta de custodia sin clave privada; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M137 · Sin telemetría

**Meta antes de fabricar:** diseñar y revisar Inventario de conexiones necesarias. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M137.A — Diseño: producir y revisar Inventario de conexiones necesarias; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M137.B — Camino positivo: Capturar tráfico en menú y diagnóstico offline.
- M137.C — Límite / fallo: Bloquear destino no autorizado en fixture.
- M137.D — Recuperación / repetición: Actualizar solo tras acción explícita.
- M137.E — Evidencia y verificación independiente: pcap redaccionado y destinos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M138 · Secretos fuera de Git

**Meta antes de fabricar:** diseñar y revisar Escaneo prepublicación y redacción. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M138.A — Diseño: producir y revisar Escaneo prepublicación y redacción; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M138.B — Camino positivo: Escanear ISO, logs y árbol candidato con señuelos.
- M138.C — Límite / fallo: Detectar token fixture codificado y abortar.
- M138.D — Recuperación / repetición: Eliminar señuelo y repetir escaneo.
- M138.E — Evidencia y verificación independiente: Reporte sin contenido secreto; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M139 · Invitado seguro

**Meta antes de fabricar:** diseñar y revisar HOME y sesiones aislados. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M139.A — Diseño: producir y revisar HOME y sesiones aislados; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M139.B — Camino positivo: Invitado usa apps autorizadas.
- M139.C — Límite / fallo: Intentar leer clipboard, HOME, vault y sockets del dueño.
- M139.D — Recuperación / repetición: Cerrar invitado y volver al dueño.
- M139.E — Evidencia y verificación independiente: ACL, sockets y capturas; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M140 · Bloqueo personal

**Meta antes de fabricar:** diseñar y revisar Política de idle y suspend. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M140.A — Diseño: producir y revisar Política de idle y suspend; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M140.B — Camino positivo: Bloquear tras timeout y suspensión.
- M140.C — Límite / fallo: Intentar acceder sin autenticación.
- M140.D — Recuperación / repetición: Desbloquear legítimamente y retomar.
- M140.E — Evidencia y verificación independiente: Eventos y tiempos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M141 · Firmware/licencias

**Meta antes de fabricar:** diseñar y revisar SBOM con componentes no libres. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M141.A — Diseño: producir y revisar SBOM con componentes no libres; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M141.B — Camino positivo: Listar firmware y licencia conocida.
- M141.C — Límite / fallo: Componente sin origen o licencia se marca pendiente.
- M141.D — Recuperación / repetición: Retirar opcional no autorizado.
- M141.E — Evidencia y verificación independiente: SBOM y justificaciones; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M142 · Independencia OpenAI

**Meta antes de fabricar:** diseñar y revisar Núcleo sin APIs externas privadas. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M142.A — Diseño: producir y revisar Núcleo sin APIs externas privadas; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M142.B — Camino positivo: Instalar y usar herramientas locales sin ChatGPT/Codex.
- M142.C — Límite / fallo: Bloquear dominios OpenAI y GitHub al abrir.
- M142.D — Recuperación / repetición: Restaurar conectividad sin dependencia funcional.
- M142.E — Evidencia y verificación independiente: Conexiones y smoke tests; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M143 · No degradar seguridad

**Meta antes de fabricar:** diseñar y revisar ADR de excepciones y bloqueo por defecto. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M143.A — Diseño: producir y revisar ADR de excepciones y bloqueo por defecto; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M143.B — Camino positivo: Resolver incompatibilidad con alternativa soportada.
- M143.C — Límite / fallo: Intentar desactivar Secure Boot, cifrado o aislamiento como atajo.
- M143.D — Recuperación / repetición: Volver al baseline seguro.
- M143.E — Evidencia y verificación independiente: Diff de configuración y decisión; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M144 · Interrupción energía

**Meta antes de fabricar:** diseñar y revisar Atomicidad por operación crítica. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M144.A — Diseño: producir y revisar Atomicidad por operación crítica; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M144.B — Camino positivo: Cortar VM durante update, backup y perfil.
- M144.C — Límite / fallo: Reinicio con journal parcial no declara éxito.
- M144.D — Recuperación / repetición: Recuperar estado válido o bloquear con instrucciones.
- M144.E — Evidencia y verificación independiente: Tres logs de reinicio y hashes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

