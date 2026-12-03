# Instalación Debian · objetivos 41–60

Fase P4. Entorno: QEMU/OVMF; hardware autorizado donde se indique. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M041 · BIOS

**Meta antes de fabricar:** diseñar y revisar ISO con entrada legacy validada. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M041.A — Diseño: producir y revisar ISO con entrada legacy validada; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M041.B — Camino positivo: Arrancar ISO por SeaBIOS hasta instalador.
- M041.C — Límite / fallo: Entrada BIOS ausente: fallo detectable.
- M041.D — Recuperación / repetición: Reconstruir y arrancar tres veces.
- M041.E — Evidencia y verificación independiente: Captura y logs de firmware; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M042 · UEFI

**Meta antes de fabricar:** diseñar y revisar Entrada EFI y OVMF con NVRAM aislada. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M042.A — Diseño: producir y revisar Entrada EFI y OVMF con NVRAM aislada; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M042.B — Camino positivo: Arrancar ISO por UEFI sin kernel externo.
- M042.C — Límite / fallo: NVRAM limpia y ruta EFI defectuosa.
- M042.D — Recuperación / repetición: Recrear NVRAM y recuperar arranque.
- M042.E — Evidencia y verificación independiente: Captura OVMF y árbol EFI; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M043 · Secure Boot

**Meta antes de fabricar:** diseñar y revisar Cadena oficial shim/grub/kernel intacta. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M043.A — Diseño: producir y revisar Cadena oficial shim/grub/kernel intacta; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M043.B — Camino positivo: Arrancar con Secure Boot activo y claves válidas.
- M043.C — Límite / fallo: EFI alterado no debe arrancar.
- M043.D — Recuperación / repetición: Restaurar binario firmado sin deshabilitar protección.
- M043.E — Evidencia y verificación independiente: Estado de Secure Boot y logs; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M044 · Detección hardware

**Meta antes de fabricar:** diseñar y revisar Matriz CPU, RAM, almacenamiento y buses. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M044.A — Diseño: producir y revisar Matriz CPU, RAM, almacenamiento y buses; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M044.B — Camino positivo: Inventariar tres máquinas virtuales distintas.
- M044.C — Límite / fallo: Controlador no soportado informa límite.
- M044.D — Recuperación / repetición: Cambiar hardware virtual y refrescar.
- M044.E — Evidencia y verificación independiente: lspci, lsblk y diagnóstico; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M045 · HP antigua

**Meta antes de fabricar:** diseñar y revisar Ficha de compatibilidad no destructiva. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M045.A — Diseño: producir y revisar Ficha de compatibilidad no destructiva; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M045.B — Camino positivo: Arrancar live en HP compatible autorizada.
- M045.C — Límite / fallo: RAM o CPU insuficiente: no instalar.
- M045.D — Recuperación / repetición: Volver al sistema original sin escritura.
- M045.E — Evidencia y verificación independiente: Modelo, arquitectura y captura live; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M046 · Equipos modernos

**Meta antes de fabricar:** diseñar y revisar Matriz NVMe, UEFI, gráficos y Wi-Fi. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M046.A — Diseño: producir y revisar Matriz NVMe, UEFI, gráficos y Wi-Fi; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M046.B — Camino positivo: Validar VM q35/NVMe y equipo de prueba autorizado.
- M046.C — Límite / fallo: Firmware no disponible se informa.
- M046.D — Recuperación / repetición: Usar alternativa compatible sin desactivar seguridad.
- M046.E — Evidencia y verificación independiente: Inventario y pruebas de dispositivos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M047 · Argentina

**Meta antes de fabricar:** diseñar y revisar Locale, teclado y timezone declarados. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M047.A — Diseño: producir y revisar Locale, teclado y timezone declarados; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M047.B — Camino positivo: Escribir ñ y símbolos y validar America/Argentina/Buenos_Aires.
- M047.C — Límite / fallo: Locale ausente durante instalación: error visible.
- M047.D — Recuperación / repetición: Reaplicar configuración idempotente.
- M047.E — Evidencia y verificación independiente: locale, timedatectl y prueba de teclado; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M048 · Red y firmware

**Meta antes de fabricar:** diseñar y revisar Detección y alternativa cableada/offline. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M048.A — Diseño: producir y revisar Detección y alternativa cableada/offline; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M048.B — Camino positivo: Conectar Ethernet y Wi-Fi en hardware de prueba.
- M048.C — Límite / fallo: Credencial incorrecta o firmware faltante.
- M048.D — Recuperación / repetición: Cambiar a medio offline sin perder progreso seguro.
- M048.E — Evidencia y verificación independiente: Estado de red sin contraseñas; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M049 · Particionado

**Meta antes de fabricar:** diseñar y revisar Plan explícito de disco y LVM cifrado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M049.A — Diseño: producir y revisar Plan explícito de disco y LVM cifrado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M049.B — Camino positivo: Instalar en discos virtuales de varios tamaños.
- M049.C — Límite / fallo: Disco con canario no autorizado permanece intacto.
- M049.D — Recuperación / repetición: Cancelar antes del commit de particiones.
- M049.E — Evidencia y verificación independiente: Tabla antes/después y hashes canario; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M050 · LUKS2

**Meta antes de fabricar:** diseñar y revisar Política cifrado y recuperación de cabecera. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M050.A — Diseño: producir y revisar Política cifrado y recuperación de cabecera; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M050.B — Camino positivo: Instalar, reiniciar y desbloquear con clave sintética.
- M050.C — Límite / fallo: Clave incorrecta y volumen sin cabecera.
- M050.D — Recuperación / repetición: Restaurar cabecera en copia virtual y desbloquear.
- M050.E — Evidencia y verificación independiente: cryptsetup luksDump redaccionado; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M051 · Usuarios seguros

**Meta antes de fabricar:** diseñar y revisar Roles, sudo y cuentas no privilegiadas. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M051.A — Diseño: producir y revisar Roles, sudo y cuentas no privilegiadas; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M051.B — Camino positivo: Crear usuario propietario e invitado de prueba.
- M051.C — Límite / fallo: Invitado intenta sudo y leer HOME ajeno.
- M051.D — Recuperación / repetición: Cambiar contraseña y verificar acceso legítimo.
- M051.E — Evidencia y verificación independiente: id, ACL y resultados de permisos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M052 · Intervención agrupada

**Meta antes de fabricar:** diseñar y revisar Formulario o diálogo mínimo antes de commit. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M052.A — Diseño: producir y revisar Formulario o diálogo mínimo antes de commit; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M052.B — Camino positivo: Registrar acciones humanas en instalación normal.
- M052.C — Límite / fallo: Entrada incompleta y contraseña no coincidente.
- M052.D — Recuperación / repetición: Retomar antes de particionar sin preguntar datos ya dados.
- M052.E — Evidencia y verificación independiente: Timeline de interacción sin secretos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M053 · Instalación automatizada

**Meta antes de fabricar:** diseñar y revisar Preseed y máquina de fases explícita. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M053.A — Diseño: producir y revisar Preseed y máquina de fases explícita; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M053.B — Camino positivo: Instalar tres veces desde ISO real en VM.
- M053.C — Límite / fallo: Mirror falla y prompt inesperado se identifica.
- M053.D — Recuperación / repetición: Reintentar desde estado seguro definido.
- M053.E — Evidencia y verificación independiente: Serial, captura y duración por fase; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M054 · Aplicaciones esenciales

**Meta antes de fabricar:** diseñar y revisar Manifiesto de paquetes y smoke tests. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M054.A — Diseño: producir y revisar Manifiesto de paquetes y smoke tests; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M054.B — Camino positivo: Abrir terminal, editor, navegador y gestor de archivos.
- M054.C — Límite / fallo: Paquete faltante impide declarar completo.
- M054.D — Recuperación / repetición: Reinstalar componente y repetir smoke test.
- M054.E — Evidencia y verificación independiente: dpkg y capturas funcionales; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M055 · Firewall y servicios

**Meta antes de fabricar:** diseñar y revisar Baseline de puertos y reglas. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M055.A — Diseño: producir y revisar Baseline de puertos y reglas; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M055.B — Camino positivo: Verificar puertos previstos y tráfico legítimo.
- M055.C — Límite / fallo: Servicio de prueba abre puerto no permitido.
- M055.D — Recuperación / repetición: Revertir regla defectuosa sin perder acceso local.
- M055.E — Evidencia y verificación independiente: ss y reglas nftables; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M056 · Payload sin GitHub posterior

**Meta antes de fabricar:** diseñar y revisar Bundle incluido con hashes. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M056.A — Diseño: producir y revisar Bundle incluido con hashes; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M056.B — Camino positivo: Instalar con GitHub bloqueado desde arranque ISO.
- M056.C — Límite / fallo: Payload faltante produce fallo explícito.
- M056.D — Recuperación / repetición: Recrear ISO con bundle completo.
- M056.E — Evidencia y verificación independiente: Logs de red y hash instalado; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M057 · Primer arranque desde disco

**Meta antes de fabricar:** diseñar y revisar Bootloader instalado y VM sin ISO. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M057.A — Diseño: producir y revisar Bootloader instalado y VM sin ISO; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M057.B — Camino positivo: Apagar, retirar ISO y arrancar disco cifrado.
- M057.C — Límite / fallo: Orden de boot incorrecto se detecta.
- M057.D — Recuperación / repetición: Restaurar entrada boot en VM.
- M057.E — Evidencia y verificación independiente: Captura login y dispositivo raíz; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M058 · Autoinicio PROMETEO

**Meta antes de fabricar:** diseñar y revisar Servicio de sesión no intrusivo. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M058.A — Diseño: producir y revisar Servicio de sesión no intrusivo; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M058.B — Camino positivo: Iniciar sesión y mostrar menú una vez.
- M058.C — Límite / fallo: Launcher falla no impide escritorio.
- M058.D — Recuperación / repetición: Desactivar autoinicio y recuperar acceso manual.
- M058.E — Evidencia y verificación independiente: Logs de sesión y captura; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M059 · Instalación offline

**Meta antes de fabricar:** diseñar y revisar Medio completo con closure de paquetes. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M059.A — Diseño: producir y revisar Medio completo con closure de paquetes; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M059.B — Camino positivo: Instalar desde ISO con NIC ausente.
- M059.C — Límite / fallo: Dependencia ausente detectada antes de fabricar.
- M059.D — Recuperación / repetición: Agregar paquete fijado y repetir sin red.
- M059.E — Evidencia y verificación independiente: Inventario del medio y cero tráfico; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M060 · Detector de estancamiento

**Meta antes de fabricar:** diseñar y revisar Heartbeat de fase con límites específicos. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M060.A — Diseño: producir y revisar Heartbeat de fase con límites específicos; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M060.B — Camino positivo: Distinguir trabajo lento de progreso detenido.
- M060.C — Límite / fallo: Inyectar prompt oculto y actividad sin progreso.
- M060.D — Recuperación / repetición: Emitir diagnóstico y cancelar sin falso éxito.
- M060.E — Evidencia y verificación independiente: Eventos, captura y clasificación; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

