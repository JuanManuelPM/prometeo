# Respaldo y recuperación · objetivos 120–132

Fase P6. Entorno: VM y repositorios cifrados sintéticos. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M120 · Restic

**Meta antes de fabricar:** diseñar y revisar Repositorio cifrado separado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M120.A — Diseño: producir y revisar Repositorio cifrado separado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M120.B — Camino positivo: Crear backup y ejecutar check --read-data.
- M120.C — Límite / fallo: Clave errónea y corrupción inducida detectadas.
- M120.D — Recuperación / repetición: Restaurar snapshot conocido.
- M120.E — Evidencia y verificación independiente: restic check y hashes restaurados; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M121 · Incrementales

**Meta antes de fabricar:** diseñar y revisar Política de snapshots y retención. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M121.A — Diseño: producir y revisar Política de snapshots y retención; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M121.B — Camino positivo: Cambiar un archivo y verificar segundo snapshot.
- M121.C — Límite / fallo: Borrado de origen no elimina copia anterior.
- M121.D — Recuperación / repetición: Recuperar versión anterior.
- M121.E — Evidencia y verificación independiente: Estadísticas de datos añadidos y hashes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M122 · Restauración individual

**Meta antes de fabricar:** diseñar y revisar Selector de snapshot y destino seguro. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M122.A — Diseño: producir y revisar Selector de snapshot y destino seguro; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M122.B — Camino positivo: Restaurar archivo a directorio vacío.
- M122.C — Límite / fallo: Ruta existente con contenido diferente no se pisa.
- M122.D — Recuperación / repetición: Repetir en destino alternativo.
- M122.E — Evidencia y verificación independiente: Hash y modo del archivo; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M123 · Config completa

**Meta antes de fabricar:** diseñar y revisar Manifiesto de restauración selectiva. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M123.A — Diseño: producir y revisar Manifiesto de restauración selectiva; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M123.B — Camino positivo: Restaurar perfiles sobre Debian nuevo.
- M123.C — Límite / fallo: Versiones de apps incompatibles se reportan.
- M123.D — Recuperación / repetición: Rollback de archivos restaurados.
- M123.E — Evidencia y verificación independiente: Diff y logins; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M124 · Imagen del sistema

**Meta antes de fabricar:** diseñar y revisar Método documentado para disco cifrado virtual. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M124.A — Diseño: producir y revisar Método documentado para disco cifrado virtual; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M124.B — Camino positivo: Crear imagen y restaurar en disco virtual nuevo.
- M124.C — Límite / fallo: Imagen truncada no se acepta.
- M124.D — Recuperación / repetición: Restaurar copia sana y arrancar.
- M124.E — Evidencia y verificación independiente: Hash de imagen y captura de boot; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M125 · Snapshots

**Meta antes de fabricar:** diseñar y revisar Overlay de VM y etiquetas de estado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M125.A — Diseño: producir y revisar Overlay de VM y etiquetas de estado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M125.B — Camino positivo: Crear snapshot, cambiar fixture y revertir.
- M125.C — Límite / fallo: Snapshot de VM incompatible se rechaza.
- M125.D — Recuperación / repetición: Volver al snapshot base.
- M125.E — Evidencia y verificación independiente: Hashes y prueba de estado; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M126 · Base limpia con documentos

**Meta antes de fabricar:** diseñar y revisar Separar sistema e identidad. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M126.A — Diseño: producir y revisar Separar sistema e identidad; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M126.B — Camino positivo: Reinstalar VM y restaurar documentos fixture.
- M126.C — Límite / fallo: No restaurar binarios o configs no autorizados.
- M126.D — Recuperación / repetición: Revertir restauración selectiva.
- M126.E — Evidencia y verificación independiente: Hashes de documentos y baseline; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M127 · Recuperación Debian

**Meta antes de fabricar:** diseñar y revisar Rescate de boot y paquetes en VM. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M127.A — Diseño: producir y revisar Rescate de boot y paquetes en VM; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M127.B — Camino positivo: Inducir fallo de paquete o boot y recuperar.
- M127.C — Límite / fallo: Kernel alternativo también falla: usar rescate.
- M127.D — Recuperación / repetición: Arrancar copia conocida.
- M127.E — Evidencia y verificación independiente: Serial y salud del sistema; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M128 · Corrupción backup

**Meta antes de fabricar:** diseñar y revisar Verificación programable local. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M128.A — Diseño: producir y revisar Verificación programable local; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M128.B — Camino positivo: Detectar bloque alterado en repo fixture.
- M128.C — Límite / fallo: Snapshot ausente o índice corrupto no se declara sano.
- M128.D — Recuperación / repetición: Restaurar desde segunda copia.
- M128.E — Evidencia y verificación independiente: restic check y reporte; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M129 · Pérdida USB

**Meta antes de fabricar:** diseñar y revisar Receta reproducible y release conservada. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M129.A — Diseño: producir y revisar Receta reproducible y release conservada; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M129.B — Camino positivo: Crear nuevo medio virtual desde versión conocida.
- M129.C — Límite / fallo: Mirror retirado y sin caché: declarar bloqueo.
- M129.D — Recuperación / repetición: Fabricar desde archivo verificado local.
- M129.E — Evidencia y verificación independiente: Hash ISO y readback; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M130 · Pérdida computadora

**Meta antes de fabricar:** diseñar y revisar Runbook reconstrucción desde cero. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M130.A — Diseño: producir y revisar Runbook reconstrucción desde cero; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M130.B — Camino positivo: Restaurar en VM con distinto hardware virtual.
- M130.C — Límite / fallo: Falta clave de backup: no inventar recuperación.
- M130.D — Recuperación / repetición: Usar recuperación autorizada de prueba.
- M130.E — Evidencia y verificación independiente: Timeline, RTO y hashes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M131 · Identidad offline

**Meta antes de fabricar:** diseñar y revisar Bundle cifrado y herramientas incluidas. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M131.A — Diseño: producir y revisar Bundle cifrado y herramientas incluidas; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M131.B — Camino positivo: Restaurar identidad fixture sin NIC.
- M131.C — Límite / fallo: Servicio online no disponible no se promete login.
- M131.D — Recuperación / repetición: Abrir documentos y vault local.
- M131.E — Evidencia y verificación independiente: Pruebas offline y hashes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M132 · Reversión vs restauración

**Meta antes de fabricar:** diseñar y revisar Menús y alcances diferenciados. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M132.A — Diseño: producir y revisar Menús y alcances diferenciados; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M132.B — Camino positivo: Revertir tema sin tocar documentos; restaurar VM aparte.
- M132.C — Límite / fallo: Seleccionar acción ambigua obliga aclarar alcance.
- M132.D — Recuperación / repetición: Cancelar y volver a estado previo.
- M132.E — Evidencia y verificación independiente: Diff separado por operación; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

