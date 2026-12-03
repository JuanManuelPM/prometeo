# Inventario · objetivos 80–95

Fase P5. Entorno: VM Debian y HOME fixture. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M080 · Inventario total

**Meta antes de fabricar:** diseñar y revisar Esquema unificado con fuentes. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M080.A — Diseño: producir y revisar Esquema unificado con fuentes; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M080.B — Camino positivo: Comparar listado APT con dpkg y gestores presentes.
- M080.C — Límite / fallo: Gestor inaccesible se marca incompleto.
- M080.D — Recuperación / repetición: Refrescar tras instalación/remoción.
- M080.E — Evidencia y verificación independiente: Conteos y discrepancias; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M081 · Motivo de instalación

**Meta antes de fabricar:** diseñar y revisar Mapeo paquete a perfil/usuario/dependencia. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M081.A — Diseño: producir y revisar Mapeo paquete a perfil/usuario/dependencia; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M081.B — Camino positivo: Explicar diez paquetes de fixture.
- M081.C — Límite / fallo: Origen desconocido se marca desconocido.
- M081.D — Recuperación / repetición: Actualizar motivo tras cambio de perfil.
- M081.E — Evidencia y verificación independiente: Manifiesto y apt-mark; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M082 · Espacio por app

**Meta antes de fabricar:** diseñar y revisar Tamaño registrado vs disco real diferenciados. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M082.A — Diseño: producir y revisar Tamaño registrado vs disco real diferenciados; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M082.B — Camino positivo: Comparar tamaños dpkg y archivos fixture.
- M082.C — Límite / fallo: Hardlinks y tamaño compartido no se suman doble como exacto.
- M082.D — Recuperación / repetición: Recalcular tras borrar paquete.
- M082.E — Evidencia y verificación independiente: Método, unidades y margen; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M083 · Origen versión licencia

**Meta antes de fabricar:** diseñar y revisar Metadatos y procedencia verificable. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M083.A — Diseño: producir y revisar Metadatos y procedencia verificable; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M083.B — Camino positivo: Consultar paquete APT y Flatpak instalado.
- M083.C — Límite / fallo: Licencia ausente no se inventa.
- M083.D — Recuperación / repetición: Actualizar inventario tras cambio de origen.
- M083.E — Evidencia y verificación independiente: Fuentes y valores crudos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M084 · Dependencias por perfil

**Meta antes de fabricar:** diseñar y revisar Grafo de paquetes compartidos. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M084.A — Diseño: producir y revisar Grafo de paquetes compartidos; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M084.B — Camino positivo: Identificar paquete requerido por dos perfiles.
- M084.C — Límite / fallo: No borrar dependencia aún requerida.
- M084.D — Recuperación / repetición: Eliminar perfil y recalcular grafo.
- M084.E — Evidencia y verificación independiente: Grafo antes/después; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M085 · APT

**Meta antes de fabricar:** diseñar y revisar Adaptador dpkg-query y apt-mark. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M085.A — Diseño: producir y revisar Adaptador dpkg-query y apt-mark; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M085.B — Camino positivo: Instalar y retirar paquete inocuo en VM.
- M085.C — Límite / fallo: Base dpkg bloqueada o inconsistente.
- M085.D — Recuperación / repetición: Refrescar tras reparar estado de fixture.
- M085.E — Evidencia y verificación independiente: Diff de paquetes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M086 · Flatpak

**Meta antes de fabricar:** diseñar y revisar Adaptador usuario/sistema. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M086.A — Diseño: producir y revisar Adaptador usuario/sistema; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M086.B — Camino positivo: Instalar app fixture y listar permisos.
- M086.C — Límite / fallo: Flatpak ausente no bloquea inventario APT.
- M086.D — Recuperación / repetición: Quitar app y refrescar.
- M086.E — Evidencia y verificación independiente: flatpak list y permisos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M087 · Nix

**Meta antes de fabricar:** diseñar y revisar Adaptador de perfiles y generaciones. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M087.A — Diseño: producir y revisar Adaptador de perfiles y generaciones; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M087.B — Camino positivo: Listar dos generaciones de fixture.
- M087.C — Límite / fallo: Daemon ausente o store inaccesible.
- M087.D — Recuperación / repetición: Rollback y refrescar.
- M087.E — Evidencia y verificación independiente: nix profile y versiones; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M088 · pip

**Meta antes de fabricar:** diseñar y revisar Inventario por intérprete y venv. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M088.A — Diseño: producir y revisar Inventario por intérprete y venv; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M088.B — Camino positivo: Instalar paquete en dos venv aislados.
- M088.C — Límite / fallo: Entorno roto o symlink fuera de HOME se limita.
- M088.D — Recuperación / repetición: Borrar venv registrado y refrescar.
- M088.E — Evidencia y verificación independiente: pip list por entorno; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M089 · Portátiles/manuales

**Meta antes de fabricar:** diseñar y revisar Registro voluntario de rutas y hashes. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M089.A — Diseño: producir y revisar Registro voluntario de rutas y hashes; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M089.B — Camino positivo: Registrar AppImage o script fixture.
- M089.C — Límite / fallo: Ruta externa, symlink y archivo cambiado se alertan.
- M089.D — Recuperación / repetición: Desregistrar sin borrar archivo ajeno.
- M089.E — Evidencia y verificación independiente: Manifiesto y hashes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M090 · Diferencias con base

**Meta antes de fabricar:** diseñar y revisar Baseline versionado y clasificación de cambios. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M090.A — Diseño: producir y revisar Baseline versionado y clasificación de cambios; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M090.B — Camino positivo: Instalar/retirar paquete y modificar config.
- M090.C — Límite / fallo: Baseline de otra versión no se compara ciegamente.
- M090.D — Recuperación / repetición: Recrear baseline explícito.
- M090.E — Evidencia y verificación independiente: Diff de paquetes y archivos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M091 · Conjuntos declarativos

**Meta antes de fabricar:** diseñar y revisar Plan de dependencias y ejecución aprobada. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M091.A — Diseño: producir y revisar Plan de dependencias y ejecución aprobada; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M091.B — Camino positivo: Aplicar set en dos VM limpias.
- M091.C — Límite / fallo: Paquete no disponible aborta sin purgas.
- M091.D — Recuperación / repetición: Reintentar tras corregir manifiesto.
- M091.E — Evidencia y verificación independiente: Versiones resueltas y diff; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M092 · Limpiar experimentos

**Meta antes de fabricar:** diseñar y revisar Registro de propiedad de archivos y paquetes. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M092.A — Diseño: producir y revisar Registro de propiedad de archivos y paquetes; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M092.B — Camino positivo: Retirar módulo descartable registrado.
- M092.C — Límite / fallo: Archivo editado por usuario y dependencia compartida se preservan.
- M092.D — Recuperación / repetición: Restaurar módulo desde snapshot.
- M092.E — Evidencia y verificación independiente: Diff y canarios; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M093 · Protección de esenciales

**Meta antes de fabricar:** diseñar y revisar Veto a paquetes críticos y simulación APT. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M093.A — Diseño: producir y revisar Veto a paquetes críticos y simulación APT; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M093.B — Camino positivo: Proponer eliminación inocua.
- M093.C — Límite / fallo: Intentar purgar kernel, sudo o bootloader y bloquear.
- M093.D — Recuperación / repetición: Cancelar y comprobar estado intacto.
- M093.E — Evidencia y verificación independiente: apt-get -s y lista de veto; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M094 · Restauración config

**Meta antes de fabricar:** diseñar y revisar Journal con hashes y permisos. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M094.A — Diseño: producir y revisar Journal con hashes y permisos; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M094.B — Camino positivo: Restaurar archivos y modos exactos.
- M094.C — Límite / fallo: Edición externa posterior crea conflicto no overwrite.
- M094.D — Recuperación / repetición: Resolver conflicto conservando ambas copias.
- M094.E — Evidencia y verificación independiente: sha256 y stat; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M095 · Idempotencia

**Meta antes de fabricar:** diseñar y revisar Contrato de estado deseado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M095.A — Diseño: producir y revisar Contrato de estado deseado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M095.B — Camino positivo: Aplicar manifiesto tres veces sin diferencias semánticas.
- M095.C — Límite / fallo: Interrupción entre dos operaciones.
- M095.D — Recuperación / repetición: Reaplicar desde estado parcial.
- M095.E — Evidencia y verificación independiente: Diff de ejecuciones y journal; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

