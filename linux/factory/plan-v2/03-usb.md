# Fabricación segura USB · objetivos 25–40

Fase P3. Entorno: Medios virtuales; físico descartable solo con autorización. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M025 · Detectar USB

**Meta antes de fabricar:** diseñar y revisar Inventario lsblk/udev de solo lectura. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M025.A — Diseño: producir y revisar Inventario lsblk/udev de solo lectura; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M025.B — Camino positivo: Conectar dos USB virtuales y enumerarlos.
- M025.C — Límite / fallo: Hub, lector vacío y dispositivo no USB no son destinos.
- M025.D — Recuperación / repetición: Desconectar y refrescar sin entrada obsoleta.
- M025.E — Evidencia y verificación independiente: Topología y eventos udev; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M026 · Identidad de medios

**Meta antes de fabricar:** diseñar y revisar Modelo, capacidad, serial, ruta y diskseq. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M026.A — Diseño: producir y revisar Modelo, capacidad, serial, ruta y diskseq; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M026.B — Camino positivo: Comparar con propiedades de tres medios.
- M026.C — Límite / fallo: Serial ausente o duplicado: bloquear selección ambigua.
- M026.D — Recuperación / repetición: Reenumerar después de reconexión.
- M026.E — Evidencia y verificación independiente: Inventario lsblk y propiedades udev; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M027 · Proteger discos internos

**Meta antes de fabricar:** diseñar y revisar Clasificador y veto a raíz/ancestros. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M027.A — Diseño: producir y revisar Clasificador y veto a raíz/ancestros; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M027.B — Camino positivo: Ofrecer USB descartable sin ofrecer raíz.
- M027.C — Límite / fallo: Simular disco interno marcado removable y raíz sobre LVM.
- M027.D — Recuperación / repetición: Cambiar montaje durante confirmación: abortar.
- M027.E — Evidencia y verificación independiente: Hashes canario de discos no destino; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M028 · Proteger respaldo

**Meta antes de fabricar:** diseñar y revisar Veto a medio de respaldo y a ambigüedad. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M028.A — Diseño: producir y revisar Veto a medio de respaldo y a ambigüedad; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M028.B — Camino positivo: Conectar instalador autorizado con respaldo ausente.
- M028.C — Límite / fallo: Presentar disco de backup identificado y otro desconocido.
- M028.D — Recuperación / repetición: Retirar respaldo y revalidar selección.
- M028.E — Evidencia y verificación independiente: Canarios y trazas de veto; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M029 · USB idénticos

**Meta antes de fabricar:** diseñar y revisar Identidad compuesta y autorización por sesión. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M029.A — Diseño: producir y revisar Identidad compuesta y autorización por sesión; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M029.B — Camino positivo: Distinguir dos dispositivos de igual tamaño/modelo.
- M029.C — Límite / fallo: Intercambiar tras confirmación con serial clonado.
- M029.D — Recuperación / repetición: Abortar y exigir nueva selección inequívoca.
- M029.E — Evidencia y verificación independiente: diskseq y hashes antes/después; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M030 · Descarga Debian

**Meta antes de fabricar:** diseñar y revisar Resolver release oficial y arquitectura fijada. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M030.A — Diseño: producir y revisar Resolver release oficial y arquitectura fijada; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M030.B — Camino positivo: Descargar imagen oficial estable amd64.
- M030.C — Límite / fallo: Mirror con versión vieja o arquitectura errónea.
- M030.D — Recuperación / repetición: Cambiar mirror manteniendo digest esperado.
- M030.E — Evidencia y verificación independiente: URL, versión, tamaño y hash; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M031 · Firma Debian

**Meta antes de fabricar:** diseñar y revisar Keyring y huellas obtenidas independientemente. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M031.A — Diseño: producir y revisar Keyring y huellas obtenidas independientemente; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M031.B — Camino positivo: Validar SUMS firmadas e ISO exacta.
- M031.C — Límite / fallo: Cambiar un byte y presentar clave falsa.
- M031.D — Recuperación / repetición: Retirar clave y fallar cerrado.
- M031.E — Evidencia y verificación independiente: Huella gpgv y SHA512; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M032 · Reanudar descarga

**Meta antes de fabricar:** diseñar y revisar Archivo parcial y verificación final. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M032.A — Diseño: producir y revisar Archivo parcial y verificación final; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M032.B — Camino positivo: Cortar transferencia al 37% y continuar.
- M032.C — Límite / fallo: Servidor ignora Range o cambia ETag.
- M032.D — Recuperación / repetición: Descartar parcial incompatible y descargar completo.
- M032.E — Evidencia y verificación independiente: Bytes transferidos y hash final; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M033 · Remaster ISO

**Meta antes de fabricar:** diseñar y revisar Pipeline xorriso con preservación de arranque. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M033.A — Diseño: producir y revisar Pipeline xorriso con preservación de arranque; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M033.B — Camino positivo: Crear ISO y comparar catálogo El Torito.
- M033.C — Límite / fallo: Falta de espacio o xorriso inexistente.
- M033.D — Recuperación / repetición: Interrumpir y eliminar salida incompleta.
- M033.E — Evidencia y verificación independiente: Log xorriso y árbol ISO; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M034 · PROMETEO dentro de ISO

**Meta antes de fabricar:** diseñar y revisar Manifiesto de payload fijado a commit. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M034.A — Diseño: producir y revisar Manifiesto de payload fijado a commit; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M034.B — Camino positivo: Extraer ejecutable, preseed y módulos y verificar hashes.
- M034.C — Límite / fallo: Alterar archivo embebido: bloquear promoción.
- M034.D — Recuperación / repetición: Reconstruir imagen desde fuentes fijadas.
- M034.E — Evidencia y verificación independiente: Hashes de origen y extracción; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M035 · Escritura USB

**Meta antes de fabricar:** diseñar y revisar Escritor exclusivo con confirmación de identidad. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M035.A — Diseño: producir y revisar Escritor exclusivo con confirmación de identidad; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M035.B — Camino positivo: Escribir imagen a medio virtual y luego USB descartable autorizado.
- M035.C — Límite / fallo: Cambiar diskseq o montar destino antes de abrir.
- M035.D — Recuperación / repetición: Cancelar y marcar medio incompleto.
- M035.E — Evidencia y verificación independiente: Traza de escritura y bytes fsync; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M036 · Readback

**Meta antes de fabricar:** diseñar y revisar Lectura de rango exacto tras cierre del escritor. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M036.A — Diseño: producir y revisar Lectura de rango exacto tras cierre del escritor; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M036.B — Camino positivo: Comparar SHA512 del medio con ISO.
- M036.C — Límite / fallo: Corromper sector virtual después de grabar.
- M036.D — Recuperación / repetición: Detectar error y exigir regrabación autorizada.
- M036.E — Evidencia y verificación independiente: Digest y tamaño leído; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M037 · Recuperar grabación

**Meta antes de fabricar:** diseñar y revisar Estado incompleto persistente sin reanudación ciega. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M037.A — Diseño: producir y revisar Estado incompleto persistente sin reanudación ciega; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M037.B — Camino positivo: Desconectar medio descartable durante escritura.
- M037.C — Límite / fallo: Reconectar otro medio con mismo nombre.
- M037.D — Recuperación / repetición: Reidentificar y regrabar desde cero.
- M037.E — Evidencia y verificación independiente: Estado, diskseq y readback final; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M038 · Flujo de fabricación simple

**Meta antes de fabricar:** diseñar y revisar Asistente con revisión previa única. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M038.A — Diseño: producir y revisar Asistente con revisión previa única; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M038.B — Camino positivo: Completar flujo normal y contar pantallas.
- M038.C — Límite / fallo: Opción ambigua o cancelación no produce escritura.
- M038.D — Recuperación / repetición: Volver al menú sin perder diagnóstico.
- M038.E — Evidencia y verificación independiente: Grabación de flujo y acciones humanas; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M039 · Dependencias automáticas

**Meta antes de fabricar:** diseñar y revisar Lista APT mínima con dry-run. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M039.A — Diseño: producir y revisar Lista APT mínima con dry-run; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M039.B — Camino positivo: Resolver dependencias en Debian limpio.
- M039.C — Límite / fallo: Paquete no disponible o conflicto crítico.
- M039.D — Recuperación / repetición: Abortar y reintentar tras reparar fuentes.
- M039.E — Evidencia y verificación independiente: Plan APT y dpkg antes/después; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M040 · Timeout V10

**Meta antes de fabricar:** diseñar y revisar Hipótesis falsables por fase y watchdog. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M040.A — Diseño: producir y revisar Hipótesis falsables por fase y watchdog; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M040.B — Camino positivo: Reproducir timeout en fixture/VM con logs visibles.
- M040.C — Límite / fallo: Simular espera de red, prompt y falta de espacio por separado.
- M040.D — Recuperación / repetición: Corregir causa reproducida y repetir tres instalaciones.
- M040.E — Evidencia y verificación independiente: Serial, consola, eventos de fase y causa raíz; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

