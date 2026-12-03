# Escritorios · objetivos 61–79

Fase P5. Entorno: Sesiones gráficas reales en VM. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M061 · BASE

**Meta antes de fabricar:** diseñar y revisar Sesión LXDE mínima y fallback. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M061.A — Diseño: producir y revisar Sesión LXDE mínima y fallback; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M061.B — Camino positivo: Login real y abrir aplicaciones esenciales.
- M061.C — Límite / fallo: Dotfile defectuoso no impide acceso de rescate.
- M061.D — Recuperación / repetición: Restaurar baseline y reloguear.
- M061.E — Evidencia y verificación independiente: Captura y RSS en reposo; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M062 · HACKER

**Meta antes de fabricar:** diseñar y revisar i3, terminal y atajos coherentes. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M062.A — Diseño: producir y revisar i3, terminal y atajos coherentes; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M062.B — Camino positivo: Login y realizar flujo completo por teclado.
- M062.C — Límite / fallo: Atajo en conflicto y aplicación sin ventana.
- M062.D — Recuperación / repetición: Restaurar configuración i3 anterior.
- M062.E — Evidencia y verificación independiente: Captura y tiempo de interacción; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M063 · MINIMAL

**Meta antes de fabricar:** diseñar y revisar Sway y Waybar con alternativa compatible. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M063.A — Diseño: producir y revisar Sway y Waybar con alternativa compatible; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M063.B — Camino positivo: Login Wayland y ejecutar terminal y launcher.
- M063.C — Límite / fallo: GPU incompatible bloquea selección o ofrece fallback.
- M063.D — Recuperación / repetición: Volver a BASE sin perder HOME.
- M063.E — Evidencia y verificación independiente: Captura, renderizador y RSS; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M064 · FRIENDLY

**Meta antes de fabricar:** diseñar y revisar Xfce y cuenta invitado separada. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M064.A — Diseño: producir y revisar Xfce y cuenta invitado separada; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M064.B — Camino positivo: Invitado navega y abre archivos propios.
- M064.C — Límite / fallo: Intentar leer documentos, claves y sesiones del dueño.
- M064.D — Recuperación / repetición: Cerrar sesión y limpiar datos según política.
- M064.E — Evidencia y verificación independiente: Captura y auditoría ACL; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M065 · WORKSTATION

**Meta antes de fabricar:** diseñar y revisar Plasma y herramientas de desarrollo. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M065.A — Diseño: producir y revisar Plasma y herramientas de desarrollo; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M065.B — Camino positivo: Compilar proyecto fixture y usar multitarea.
- M065.C — Límite / fallo: Presión de memoria y dependencia faltante.
- M065.D — Recuperación / repetición: Salir y volver al perfil anterior.
- M065.E — Evidencia y verificación independiente: Capturas, compilación y RSS; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M066 · LABORATORY

**Meta antes de fabricar:** diseñar y revisar QEMU/KVM con disco overlay y red desactivada por defecto. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M066.A — Diseño: producir y revisar QEMU/KVM con disco overlay y red desactivada por defecto; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M066.B — Camino positivo: Arrancar VM descartable y crear snapshot.
- M066.C — Límite / fallo: Intentar adjuntar dispositivo físico no autorizado.
- M066.D — Recuperación / repetición: Borrar overlay y confirmar host intacto.
- M066.E — Evidencia y verificación independiente: Comando QEMU, hashes y captura; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M067 · Cambio de perfiles

**Meta antes de fabricar:** diseñar y revisar Selector y transacción de sesión. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M067.A — Diseño: producir y revisar Selector y transacción de sesión; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M067.B — Camino positivo: Recorrer los seis perfiles y regresar a BASE.
- M067.C — Límite / fallo: Perfil inexistente o sesión activa incompatible.
- M067.D — Recuperación / repetición: Rollback de configuración al fallar login.
- M067.E — Evidencia y verificación independiente: Timeline de seis logins; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M068 · Temas independientes

**Meta antes de fabricar:** diseñar y revisar Tokens visuales separados del WM. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M068.A — Diseño: producir y revisar Tokens visuales separados del WM; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M068.B — Camino positivo: Aplicar tema claro y oscuro en dos perfiles.
- M068.C — Límite / fallo: Tema inválido o asset faltante.
- M068.D — Recuperación / repetición: Restaurar tema previo sin cambiar sesión.
- M068.E — Evidencia y verificación independiente: Diff y capturas comparables; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M069 · Dotfiles históricos

**Meta antes de fabricar:** diseñar y revisar Inventario por commit y licencia. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M069.A — Diseño: producir y revisar Inventario por commit y licencia; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M069.B — Camino positivo: Recuperar y validar configs V5–V10/Linux Kit halladas.
- M069.C — Límite / fallo: Ruta ausente no se marca recuperada.
- M069.D — Recuperación / repetición: Reaplicar versión conocida y comparar.
- M069.E — Evidencia y verificación independiente: Hashes y tabla de cobertura; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M070 · Dotfiles externos

**Meta antes de fabricar:** diseñar y revisar Curaduría, licencias y adaptación. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M070.A — Diseño: producir y revisar Curaduría, licencias y adaptación; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M070.B — Camino positivo: Importar configuración libre en sandbox.
- M070.C — Límite / fallo: Script remoto o licencia incompatible se excluye.
- M070.D — Recuperación / repetición: Revertir importación sin tocar secretos.
- M070.E — Evidencia y verificación independiente: Fuente, licencia y diff; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M071 · Barras y notificaciones

**Meta antes de fabricar:** diseñar y revisar Componentes con recursos acotados. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M071.A — Diseño: producir y revisar Componentes con recursos acotados; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M071.B — Camino positivo: Mostrar red, volumen, hora y notificaciones correctas.
- M071.C — Límite / fallo: Servicio ausente no congela barra.
- M071.D — Recuperación / repetición: Reiniciar barra y recuperar estado.
- M071.E — Evidencia y verificación independiente: Captura y RSS por proceso; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M072 · Assets gráficos

**Meta antes de fabricar:** diseñar y revisar Manifest de fuentes, fondos e iconos. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M072.A — Diseño: producir y revisar Manifest de fuentes, fondos e iconos; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M072.B — Camino positivo: Renderizar assets a tres escalas.
- M072.C — Límite / fallo: Archivo corrupto o licencia desconocida se rechaza.
- M072.D — Recuperación / repetición: Volver a recursos incluidos.
- M072.E — Evidencia y verificación independiente: Licencias, hashes y capturas; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M073 · Adaptación por equipo

**Meta antes de fabricar:** diseñar y revisar Reglas de selección por hardware. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M073.A — Diseño: producir y revisar Reglas de selección por hardware; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M073.B — Camino positivo: Comparar perfiles en VM 2/4/8 GiB.
- M073.C — Límite / fallo: Recursos insuficientes: no recomendar perfil pesado.
- M073.D — Recuperación / repetición: Recalcular al cambiar RAM.
- M073.E — Evidencia y verificación independiente: Benchmark y recomendación justificada; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M074 · Escalado

**Meta antes de fabricar:** diseñar y revisar Config de DPI por monitor. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M074.A — Diseño: producir y revisar Config de DPI por monitor; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M074.B — Camino positivo: Probar 1366x768, 1920x1080 y escala 200%.
- M074.C — Límite / fallo: Hotplug o resolución extrema no pierde controles.
- M074.D — Recuperación / repetición: Volver a escala anterior.
- M074.E — Evidencia y verificación independiente: Capturas con áreas clicables; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M075 · Atajos

**Meta antes de fabricar:** diseñar y revisar Mapa común y detección conflictos. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M075.A — Diseño: producir y revisar Mapa común y detección conflictos; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M075.B — Camino positivo: Ejecutar cada atajo en perfiles aplicables.
- M075.C — Límite / fallo: Tecla reservada no ejecuta dos acciones.
- M075.D — Recuperación / repetición: Restaurar mapa default.
- M075.E — Evidencia y verificación independiente: Tabla acción/resultado; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M076 · Comparativa escritorios

**Meta antes de fabricar:** diseñar y revisar Protocolo idéntico GNOME/KDE/Xfce/Sway/i3/LXDE. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M076.A — Diseño: producir y revisar Protocolo idéntico GNOME/KDE/Xfce/Sway/i3/LXDE; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M076.B — Camino positivo: Medir login, RSS y tarea común en VM equivalente.
- M076.C — Límite / fallo: Backend incompatible se etiqueta no comparable.
- M076.D — Recuperación / repetición: Repetir tres veces desde snapshot.
- M076.E — Evidencia y verificación independiente: Datos crudos y mediana/p90; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M077 · Nix/Home Manager opcional

**Meta antes de fabricar:** diseñar y revisar ADR de integración sin sustituir APT. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M077.A — Diseño: producir y revisar ADR de integración sin sustituir APT; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M077.B — Camino positivo: Probar perfil declarativo en VM separada.
- M077.C — Límite / fallo: Conflicto PATH o consumo excesivo bloquea adopción.
- M077.D — Recuperación / repetición: Eliminar perfil sin afectar BASE.
- M077.E — Evidencia y verificación independiente: Manifest, diff y decisión; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M078 · Capturas reales

**Meta antes de fabricar:** diseñar y revisar Pipeline screenshots asociado a commit y sesión. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M078.A — Diseño: producir y revisar Pipeline screenshots asociado a commit y sesión; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M078.B — Camino positivo: Capturar cada perfil en ejecución.
- M078.C — Límite / fallo: Rechazar mock, render de referencia o captura vieja.
- M078.D — Recuperación / repetición: Repetir tras corregir un defecto visual.
- M078.E — Evidencia y verificación independiente: PNG, hash, resolución y commit; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M079 · Rescate gráfico

**Meta antes de fabricar:** diseñar y revisar Sesión BASE y acceso TTY. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M079.A — Diseño: producir y revisar Sesión BASE y acceso TTY; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M079.B — Camino positivo: Romper config de perfil descartable y entrar por BASE.
- M079.C — Límite / fallo: Fallo de display manager no bloquea TTY.
- M079.D — Recuperación / repetición: Restaurar config desde copia.
- M079.E — Evidencia y verificación independiente: Transcript y nueva captura; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

