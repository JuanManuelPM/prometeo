# Metas adicionales de ingeniería · objetivos 161–200

Fase P0–P7. Entorno: Según escenario; nunca disco real por defecto. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M161 · Contrato de arquitectura

**Meta antes de fabricar:** diseñar y revisar ADR con opciones, riesgos y criterio de elección. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M161.A — Diseño: producir y revisar ADR con opciones, riesgos y criterio de elección; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M161.B — Camino positivo: Comparar mínimo dos diseños para cada módulo crítico.
- M161.C — Límite / fallo: Diseño que depende de un servicio no disponible se descarta.
- M161.D — Recuperación / repetición: Revisar ADR cuando falla spike.
- M161.E — Evidencia y verificación independiente: Decisión fechada y evidencia; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M162 · Presupuesto de recursos

**Meta antes de fabricar:** diseñar y revisar Límites por fase y perfil antes de fabricar. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M162.A — Diseño: producir y revisar Límites por fase y perfil antes de fabricar; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M162.B — Camino positivo: Medir disco RAM CPU de baseline.
- M162.C — Límite / fallo: Simular espacio inferior a requisito y bloquear.
- M162.D — Recuperación / repetición: Recalcular plan tras liberar espacio.
- M162.E — Evidencia y verificación independiente: Mediciones y umbrales justificados; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M163 · Entorno de fabricación reproducible

**Meta antes de fabricar:** diseñar y revisar Manifest de herramientas, versiones y mirrors. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M163.A — Diseño: producir y revisar Manifest de herramientas, versiones y mirrors; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M163.B — Camino positivo: Construir dos veces desde VM limpia fijada.
- M163.C — Límite / fallo: Toolchain distinta no se compara como idéntica.
- M163.D — Recuperación / repetición: Restaurar entorno desde manifest.
- M163.E — Evidencia y verificación independiente: Versiones, hashes y diferencias explicadas; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M164 · Capacidad del entorno

**Meta antes de fabricar:** diseñar y revisar Preflight no destructivo con matriz disponible/ausente. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M164.A — Diseño: producir y revisar Preflight no destructivo con matriz disponible/ausente; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M164.B — Camino positivo: Detectar QEMU, xorriso, gpgv y virtualización.
- M164.C — Límite / fallo: Ausencia de KVM no se confunde con QEMU ausente.
- M164.D — Recuperación / repetición: Habilitar alternativa TCG en fixture y revalidar.
- M164.E — Evidencia y verificación independiente: Reporte de capacidad y decisión; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M165 · Fixtures representativos

**Meta antes de fabricar:** diseñar y revisar Inventario de discos y datos sintéticos con canarios. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M165.A — Diseño: producir y revisar Inventario de discos y datos sintéticos con canarios; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M165.B — Camino positivo: Crear fixtures de raíz LVM, USB, respaldo y duplicados.
- M165.C — Límite / fallo: Fixture que apunta a dispositivo real se rechaza.
- M165.D — Recuperación / repetición: Regenerar fixture desde semilla fijada.
- M165.E — Evidencia y verificación independiente: Hashes y mapa de topología; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M166 · Separación simulación/realidad

**Meta antes de fabricar:** diseñar y revisar Etiquetas obligatorias de evidencia. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M166.A — Diseño: producir y revisar Etiquetas obligatorias de evidencia; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M166.B — Camino positivo: Clasificar unit, fixture, VM y físico.
- M166.C — Límite / fallo: Intentar promover mock como VM y bloquear.
- M166.D — Recuperación / repetición: Corregir registro sin alterar evidencia original.
- M166.E — Evidencia y verificación independiente: Lint de evidencia y nivel; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M167 · Oráculos independientes

**Meta antes de fabricar:** diseñar y revisar Verificadores distintos de código productor. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M167.A — Diseño: producir y revisar Verificadores distintos de código productor; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M167.B — Camino positivo: Comparar hash por herramienta externa y estado por inspección.
- M167.C — Límite / fallo: Productor devuelve éxito falso y verificador detecta.
- M167.D — Recuperación / repetición: Repetir con artefacto sano.
- M167.E — Evidencia y verificación independiente: Salida de ambos verificadores; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M168 · Pruebas de propiedades

**Meta antes de fabricar:** diseñar y revisar Generadores de entradas con semilla reproducible. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M168.A — Diseño: producir y revisar Generadores de entradas con semilla reproducible; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M168.B — Camino positivo: Ejecutar 1000 combinaciones de parser/selector sintéticas.
- M168.C — Límite / fallo: Valores extremos, unicode y null no rompen seguridad.
- M168.D — Recuperación / repetición: Reproducir semilla mínima de fallo.
- M168.E — Evidencia y verificación independiente: Semillas y contraejemplos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M169 · Concurrencia local

**Meta antes de fabricar:** diseñar y revisar Locks y journal por recurso. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M169.A — Diseño: producir y revisar Locks y journal por recurso; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M169.B — Camino positivo: Lanzar dos actualizaciones simultáneas.
- M169.C — Límite / fallo: Segunda escritura USB o perfil se bloquea.
- M169.D — Recuperación / repetición: Matar titular y recuperar lock de forma segura.
- M169.E — Evidencia y verificación independiente: PID, lock y diff; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M170 · TOCTOU de medios

**Meta antes de fabricar:** diseñar y revisar Revalidación fd y propiedades justo antes de escribir. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M170.A — Diseño: producir y revisar Revalidación fd y propiedades justo antes de escribir; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M170.B — Camino positivo: Cambiar ruta simbólica de fixture entre revisión y apertura.
- M170.C — Límite / fallo: Diskseq o major/minor distintos abortan.
- M170.D — Recuperación / repetición: Repetir con dispositivo inequívoco.
- M170.E — Evidencia y verificación independiente: Traza de identidad y canarios; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M171 · Inyección en terminal

**Meta antes de fabricar:** diseñar y revisar Sanitizador de texto no confiable. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M171.A — Diseño: producir y revisar Sanitizador de texto no confiable; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M171.B — Camino positivo: Mostrar catálogo con caracteres normales.
- M171.C — Límite / fallo: OSC52, ESC, bidi y controles se neutralizan.
- M171.D — Recuperación / repetición: Reabrir menú y preservar terminal.
- M171.E — Evidencia y verificación independiente: Bytes emitidos y captura; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M172 · Tolerancia catálogo hostil

**Meta antes de fabricar:** diseñar y revisar Esquema estricto y límites bytes/profundidad. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M172.A — Diseño: producir y revisar Esquema estricto y límites bytes/profundidad; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M172.B — Camino positivo: Cargar catálogo válido máximo permitido.
- M172.C — Límite / fallo: JSON enorme, duplicado o anidado se rechaza.
- M172.D — Recuperación / repetición: Usar caché válida etiquetada.
- M172.E — Evidencia y verificación independiente: RSS, tiempo y error; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M173 · Rollback anti-downgrade

**Meta antes de fabricar:** diseñar y revisar Contador de versiones y excepción local explícita. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M173.A — Diseño: producir y revisar Contador de versiones y excepción local explícita; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M173.B — Camino positivo: Actualizar de versión inferior a superior firmada.
- M173.C — Límite / fallo: Replay y manifest expirado se bloquean.
- M173.D — Recuperación / repetición: Recuperación local deliberada sin confiar en red.
- M173.E — Evidencia y verificación independiente: Contador y log; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M174 · Rotación y pérdida de clave

**Meta antes de fabricar:** diseñar y revisar Política de revocación y recuperación offline. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M174.A — Diseño: producir y revisar Política de revocación y recuperación offline; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M174.B — Camino positivo: Rotar claves de laboratorio con cadena autorizada.
- M174.C — Límite / fallo: Clave antigua revocada intenta firmar release.
- M174.D — Recuperación / repetición: Restaurar trust store desde copia confiable.
- M174.E — Evidencia y verificación independiente: Huellas y pruebas gpgv; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M175 · Reloj incorrecto

**Meta antes de fabricar:** diseñar y revisar Política de expiración y fecha mínima confiable. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M175.A — Diseño: producir y revisar Política de expiración y fecha mínima confiable; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M175.B — Camino positivo: Verificar manifest con tiempo correcto.
- M175.C — Límite / fallo: Reloj atrasado/adelantado no permite replay.
- M175.D — Recuperación / repetición: Corregir tiempo y revalidar.
- M175.E — Evidencia y verificación independiente: Fecha, expiración y decisión; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M176 · Red adversa

**Meta antes de fabricar:** diseñar y revisar Timeouts, tamaño máximo y política de redirects. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M176.A — Diseño: producir y revisar Timeouts, tamaño máximo y política de redirects; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M176.B — Camino positivo: Consultar servicio fixture HTTPS válido.
- M176.C — Límite / fallo: Redirect a host no permitido, TLS inválido y conexión lenta fallan.
- M176.D — Recuperación / repetición: Reintentar sin alterar binario.
- M176.E — Evidencia y verificación independiente: Trazas red y tiempos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M177 · Actualización APT segura

**Meta antes de fabricar:** diseñar y revisar Simulación, espacio y salud de dpkg. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M177.A — Diseño: producir y revisar Simulación, espacio y salud de dpkg; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M177.B — Camino positivo: Actualizar paquetes en VM y comprobar reboot.
- M177.C — Límite / fallo: Lock activo, dpkg roto o removals críticos bloquean.
- M177.D — Recuperación / repetición: Reparar mediante procedimiento documentado.
- M177.E — Evidencia y verificación independiente: Plan APT y salud postboot; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M178 · Almacenamiento casi lleno

**Meta antes de fabricar:** diseñar y revisar Preflight de bytes y reservas. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M178.A — Diseño: producir y revisar Preflight de bytes y reservas; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M178.B — Camino positivo: Completar update con espacio justo superior al mínimo.
- M178.C — Límite / fallo: ENOSPC durante extracción o log no pierde versión válida.
- M178.D — Recuperación / repetición: Liberar espacio y retomar.
- M178.E — Evidencia y verificación independiente: df, journal y hashes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M179 · Permisos y umask

**Meta antes de fabricar:** diseñar y revisar Política de modos para binarios y secretos. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M179.A — Diseño: producir y revisar Política de modos para binarios y secretos; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M179.B — Camino positivo: Instalar con umask 022 y 077.
- M179.C — Límite / fallo: Directorio escribible por terceros se rechaza para trust store.
- M179.D — Recuperación / repetición: Corregir permisos sin chmod recursivo peligroso.
- M179.E — Evidencia y verificación independiente: stat y ACL; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M180 · Rutas hostiles

**Meta antes de fabricar:** diseñar y revisar Validación de rutas absolutas y relativas. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M180.A — Diseño: producir y revisar Validación de rutas absolutas y relativas; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M180.B — Camino positivo: Aplicar perfil en HOME con espacios y unicode.
- M180.C — Límite / fallo: Traversal, symlink y hardlink fuera de alcance se rechazan.
- M180.D — Recuperación / repetición: Restaurar copia sin seguir links.
- M180.E — Evidencia y verificación independiente: Canarios y lista de rutas; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M181 · Compatibilidad shell

**Meta antes de fabricar:** diseñar y revisar Bootstrap portable y PATH persistente documentado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M181.A — Diseño: producir y revisar Bootstrap portable y PATH persistente documentado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M181.B — Camino positivo: Probar bash y shell POSIX soportado tras login.
- M181.C — Límite / fallo: Shell no soportado recibe ruta explícita, no ediciones ciegas.
- M181.D — Recuperación / repetición: Desinstalar launcher sin tocar dotfiles ajenos.
- M181.E — Evidencia y verificación independiente: Transcript de sesiones; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M182 · Accesibilidad terminal

**Meta antes de fabricar:** diseñar y revisar Modo sin animación, color opcional y texto claro. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M182.A — Diseño: producir y revisar Modo sin animación, color opcional y texto claro; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M182.B — Camino positivo: Navegar en TERM=dumb y tamaño pequeño.
- M182.C — Límite / fallo: NO_COLOR y usuario que desactiva animación se respetan.
- M182.D — Recuperación / repetición: Restaurar preferencias sin modificar shell.
- M182.E — Evidencia y verificación independiente: Capturas y salida texto plano; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M183 · Latencia de interacción

**Meta antes de fabricar:** diseñar y revisar Presupuesto de inicio y respuesta antes de implementar. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M183.A — Diseño: producir y revisar Presupuesto de inicio y respuesta antes de implementar; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M183.B — Camino positivo: Medir 20 aperturas offline y pulsaciones.
- M183.C — Límite / fallo: Servidor lento no bloquea apertura del menú.
- M183.D — Recuperación / repetición: Cancelar consulta y volver en tiempo acotado.
- M183.E — Evidencia y verificación independiente: p50/p95 de inicio y acción; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M184 · Gestión de caché

**Meta antes de fabricar:** diseñar y revisar Cuotas y expiración por tipo de objeto. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M184.A — Diseño: producir y revisar Cuotas y expiración por tipo de objeto; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M184.B — Camino positivo: Consultar catálogo y limpiar caché caducada.
- M184.C — Límite / fallo: No borrar release de rollback ni backup privado.
- M184.D — Recuperación / repetición: Reconstruir caché sin internet cuando posible.
- M184.E — Evidencia y verificación independiente: Tamaños y archivos protegidos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M185 · Diagnóstico V10 no invasivo

**Meta antes de fabricar:** diseñar y revisar Búsqueda acotada de rutas históricas verificadas. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M185.A — Diseño: producir y revisar Búsqueda acotada de rutas históricas verificadas; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M185.B — Camino positivo: Localizar logs de fixture en ruta real del script V10.
- M185.C — Límite / fallo: Symlink fuera de alcance y secretos se omiten.
- M185.D — Recuperación / repetición: Actualizar detector sin publicar logs crudos.
- M185.E — Evidencia y verificación independiente: Rutas relativas, conteos y clasificación; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M186 · Evidencia de instalación en vivo

**Meta antes de fabricar:** diseñar y revisar Canales serial, consola y eventos persistentes. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M186.A — Diseño: producir y revisar Canales serial, consola y eventos persistentes; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M186.B — Camino positivo: Capturar fase real hasta primer login.
- M186.C — Límite / fallo: Pantalla negra con serial activo se clasifica como parcial.
- M186.D — Recuperación / repetición: Recuperar captura tras reinicio VM.
- M186.E — Evidencia y verificación independiente: Logs sincronizados y timestamps; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M187 · Matriz de fallos críticos

**Meta antes de fabricar:** diseñar y revisar FMEA con severidad y mitigación previa. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M187.A — Diseño: producir y revisar FMEA con severidad y mitigación previa; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M187.B — Camino positivo: Relacionar cada riesgo con test y acción segura.
- M187.C — Límite / fallo: Riesgo sin test bloquea construcción destructiva.
- M187.D — Recuperación / repetición: Actualizar FMEA tras fallo observado.
- M187.E — Evidencia y verificación independiente: Matriz riesgo/mitigación/evidencia; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M188 · Pruebas de migración

**Meta antes de fabricar:** diseñar y revisar Versionar esquemas config y journal. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M188.A — Diseño: producir y revisar Versionar esquemas config y journal; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M188.B — Camino positivo: Migrar fixture V1 a V2 preservando datos.
- M188.C — Límite / fallo: Esquema futuro desconocido bloquea escritura.
- M188.D — Recuperación / repetición: Revertir desde backup antes de migración.
- M188.E — Evidencia y verificación independiente: Diff y hashes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M189 · Desinstalación limpia

**Meta antes de fabricar:** diseñar y revisar Manifest de archivos propios y límites. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M189.A — Diseño: producir y revisar Manifest de archivos propios y límites; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M189.B — Camino positivo: Retirar launcher de usuario y conservar documentos.
- M189.C — Límite / fallo: Archivo modificado o ajeno se preserva.
- M189.D — Recuperación / repetición: Reinstalar desde versión conocida.
- M189.E — Evidencia y verificación independiente: Diff HOME y canarios; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M190 · Integridad cadena de suministro

**Meta antes de fabricar:** diseñar y revisar SBOM y versiones fijadas de terceros. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M190.A — Diseño: producir y revisar SBOM y versiones fijadas de terceros; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M190.B — Camino positivo: Verificar fuentes, hashes y licencias de bundle.
- M190.C — Límite / fallo: Dependencia descargada desde origen no previsto se rechaza.
- M190.D — Recuperación / repetición: Cambiar versión y repetir pruebas afectadas.
- M190.E — Evidencia y verificación independiente: SBOM y manifest de origen; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M191 · Auditoría de repositorio

**Meta antes de fabricar:** diseñar y revisar Escaneo de binarios, paths y tamaño. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M191.A — Diseño: producir y revisar Escaneo de binarios, paths y tamaño; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M191.B — Camino positivo: Verificar árbol candidato y referencias públicas.
- M191.C — Límite / fallo: Archivo privado, ISO sin autorización o LFS roto bloquea publicación.
- M191.D — Recuperación / repetición: Revertir commit candidato y reconstruir árbol.
- M191.E — Evidencia y verificación independiente: Listado y escaneo; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M192 · Reproducibilidad semántica ISO

**Meta antes de fabricar:** diseñar y revisar Separar campos variables de contenido. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M192.A — Diseño: producir y revisar Separar campos variables de contenido; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M192.B — Camino positivo: Dos builds fijados conservan boot entries y payload.
- M192.C — Límite / fallo: Diferencia inexplicada en binario crítico bloquea.
- M192.D — Recuperación / repetición: Normalizar timestamps cuando viable y repetir.
- M192.E — Evidencia y verificación independiente: Diff ISO y hashes de archivos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M193 · Matriz de plataformas

**Meta antes de fabricar:** diseñar y revisar Separar amd64 soportado y hardware no confirmado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M193.A — Diseño: producir y revisar Separar amd64 soportado y hardware no confirmado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M193.B — Camino positivo: Ejecutar VM BIOS, UEFI y Secure Boot con recursos definidos.
- M193.C — Límite / fallo: Arquitectura no soportada se informa antes de grabar.
- M193.D — Recuperación / repetición: Seleccionar perfil compatible o detener.
- M193.E — Evidencia y verificación independiente: Matriz entorno/resultado; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M194 · Prueba de usabilidad ciega

**Meta antes de fabricar:** diseñar y revisar Guion sin conocimiento del implementador. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M194.A — Diseño: producir y revisar Guion sin conocimiento del implementador; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M194.B — Camino positivo: Un operador de prueba completa flujo en VM con README.
- M194.C — Límite / fallo: Un error deliberado debe indicar acción segura.
- M194.D — Recuperación / repetición: Reescribir texto y repetir con baseline.
- M194.E — Evidencia y verificación independiente: Acciones, errores y tiempo; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M195 · Retención de evidencias

**Meta antes de fabricar:** diseñar y revisar Directorio por run con hashes y expiración. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M195.A — Diseño: producir y revisar Directorio por run con hashes y expiración; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M195.B — Camino positivo: Recuperar logs/capturas asociados a release anterior.
- M195.C — Límite / fallo: Artefacto ausente o hash distinto invalida resultado.
- M195.D — Recuperación / repetición: Restaurar evidencia desde copia verificada.
- M195.E — Evidencia y verificación independiente: Manifest de evidencia; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M196 · Cobertura de regresión por cambio

**Meta antes de fabricar:** diseñar y revisar Mapa módulos a pruebas críticas. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M196.A — Diseño: producir y revisar Mapa módulos a pruebas críticas; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M196.B — Camino positivo: Cambiar launcher y seleccionar suite pertinente más gates de seguridad.
- M196.C — Límite / fallo: Cambio compartido obliga ampliar alcance.
- M196.D — Recuperación / repetición: Revertir regresión y ejecutar suite requerida.
- M196.E — Evidencia y verificación independiente: Plan de pruebas y rationale; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M197 · Plan de contingencia sin herramientas

**Meta antes de fabricar:** diseñar y revisar Alternativas evaluadas sin falsear ejecución. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M197.A — Diseño: producir y revisar Alternativas evaluadas sin falsear ejecución; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M197.B — Camino positivo: Detectar entorno sin KVM y evaluar TCG/runner autorizado.
- M197.C — Límite / fallo: Sin QEMU ni red: BLOCKED explícito.
- M197.D — Recuperación / repetición: Reanudar en entorno válido sin trasladar pruebas al usuario prematuramente.
- M197.E — Evidencia y verificación independiente: Preflight y justificación; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M198 · Privacidad de informes

**Meta antes de fabricar:** diseñar y revisar Redacción y consentimiento para compartir. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M198.A — Diseño: producir y revisar Redacción y consentimiento para compartir; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M198.B — Camino positivo: Generar diagnóstico sintético sin rutas sensibles ni claves.
- M198.C — Límite / fallo: Inyectar secreto canario y detectar filtración.
- M198.D — Recuperación / repetición: Regenerar informe local redaccionado.
- M198.E — Evidencia y verificación independiente: Escaneo y diff; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M199 · Ensayo de entrega

**Meta antes de fabricar:** diseñar y revisar Release candidato congelado y runbook mínimo. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M199.A — Diseño: producir y revisar Release candidato congelado y runbook mínimo; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M199.B — Camino positivo: Instalar desde enlace permanente y reproducir 10 gates aplicables.
- M199.C — Límite / fallo: Checksum o evidencia faltante impide entregar como final.
- M199.D — Recuperación / repetición: Volver al candidato anterior y repetir.
- M199.E — Evidencia y verificación independiente: Commit, manifest y acta de gates; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M200 · Cierre acumulativo

**Meta antes de fabricar:** diseñar y revisar Registro de pendientes, exclusiones y próximos bloques. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M200.A — Diseño: producir y revisar Registro de pendientes, exclusiones y próximos bloques; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M200.B — Camino positivo: Comprobar 200 objetivos y matriz histórica sin huérfanos.
- M200.C — Límite / fallo: Intentar cerrar con BLOCKED crítico o evidencia sintética inadecuada.
- M200.D — Recuperación / repetición: Reabrir objetivo afectado sin perder historial.
- M200.E — Evidencia y verificación independiente: Informe de cobertura, estado y decisión de promoción; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

