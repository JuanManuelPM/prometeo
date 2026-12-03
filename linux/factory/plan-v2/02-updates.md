# Actualizaciones permanentes · objetivos 13–24

Fase P2. Entorno: VM Debian y claves de laboratorio. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M013 · Bootstrap único

**Meta antes de fabricar:** diseñar y revisar Instalador mínimo sin root. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M013.A — Diseño: producir y revisar Instalador mínimo sin root; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M013.B — Camino positivo: Instalar en Debian limpio sin más comandos.
- M013.C — Límite / fallo: Checksum incorrecto: no ejecutar payload.
- M013.D — Recuperación / repetición: Cortar descarga y repetir sin residuos peligrosos.
- M013.E — Evidencia y verificación independiente: Transcript, diff HOME y número de acciones; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M014 · Actualizar desde menú

**Meta antes de fabricar:** diseñar y revisar Flujo de consulta y aplicación firmada. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M014.A — Diseño: producir y revisar Flujo de consulta y aplicación firmada; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M014.B — Camino positivo: Actualizar V1 a V2 firmada con clave de prueba.
- M014.C — Límite / fallo: Cancelar confirmación: conservar versión.
- M014.D — Recuperación / repetición: Interrumpir sustitución y arrancar versión sana.
- M014.E — Evidencia y verificación independiente: Versiones, firmas y log transaccional; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M015 · Pendientes GitHub

**Meta antes de fabricar:** diseñar y revisar Esquema de datos y catálogo público. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M015.A — Diseño: producir y revisar Esquema de datos y catálogo público; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M015.B — Camino positivo: Publicar cambio de fixture y leerlo desde cliente.
- M015.C — Límite / fallo: Texto con shell y escapes: mostrar como texto.
- M015.D — Recuperación / repetición: Simular HTTP 503 y usar caché etiquetada.
- M015.E — Evidencia y verificación independiente: Respuesta HTTP, timestamp y captura; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M016 · Nuevas funciones sin bootstrap

**Meta antes de fabricar:** diseñar y revisar Contrato de compatibilidad del lanzador. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M016.A — Diseño: producir y revisar Contrato de compatibilidad del lanzador; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M016.B — Camino positivo: Agregar módulo entre dos releases sin reinstalar.
- M016.C — Límite / fallo: Versión de API incompatible se rechaza.
- M016.D — Recuperación / repetición: Volver a módulo anterior sin perder configuración.
- M016.E — Evidencia y verificación independiente: Hash binario y pruebas de comandos viejos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M017 · Módulos independientes

**Meta antes de fabricar:** diseñar y revisar Manifiesto con dependencias y conflictos. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M017.A — Diseño: producir y revisar Manifiesto con dependencias y conflictos; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M017.B — Camino positivo: Instalar módulo A sin descargar B.
- M017.C — Límite / fallo: Dependencia faltante o ciclo bloquea instalación.
- M017.D — Recuperación / repetición: Desinstalar A y preservar dependencias compartidas.
- M017.E — Evidencia y verificación independiente: Grafo, transacción y diff de archivos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M018 · Operaciones pendientes autorizadas

**Meta antes de fabricar:** diseñar y revisar Catálogo declarativo de acciones permitidas. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M018.A — Diseño: producir y revisar Catálogo declarativo de acciones permitidas; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M018.B — Camino positivo: Ejecutar acción inocua con consentimiento.
- M018.C — Límite / fallo: Rechazar shell arbitrario y escalamiento de privilegios.
- M018.D — Recuperación / repetición: Cancelar operación a mitad y aplicar rollback.
- M018.E — Evidencia y verificación independiente: Registro de autorización y diff de alcance; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M019 · Autenticidad criptográfica

**Meta antes de fabricar:** diseñar y revisar Protocolo firma, hash y origen fijo. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M019.A — Diseño: producir y revisar Protocolo firma, hash y origen fijo; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M019.B — Camino positivo: Verificar release válida con clave de laboratorio.
- M019.C — Límite / fallo: Firma inválida, clave ajena y hash incorrecto rechazados.
- M019.D — Recuperación / repetición: Revocar clave de prueba y bloquear actualización.
- M019.E — Evidencia y verificación independiente: Salida gpgv y hash del artefacto; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M020 · Conservar versiones

**Meta antes de fabricar:** diseñar y revisar Almacén versionado con política de retención. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M020.A — Diseño: producir y revisar Almacén versionado con política de retención; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M020.B — Camino positivo: Instalar tres versiones y listar copias.
- M020.C — Límite / fallo: Disco lleno antes de guardar: no sustituir.
- M020.D — Recuperación / repetición: Restaurar versión previa y comprobar ejecución.
- M020.E — Evidencia y verificación independiente: Hashes de copias y espacio; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M021 · Rollback de actualización

**Meta antes de fabricar:** diseñar y revisar Journal atómico y healthcheck. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M021.A — Diseño: producir y revisar Journal atómico y healthcheck; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M021.B — Camino positivo: Fallar healthcheck de candidata y revertir.
- M021.C — Límite / fallo: Matar proceso entre rename y activación.
- M021.D — Recuperación / repetición: Arrancar de nuevo y reconciliar journal.
- M021.E — Evidencia y verificación independiente: Estados y hashes antes/después; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M022 · Independencia de red

**Meta antes de fabricar:** diseñar y revisar Caché local y menú offline. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M022.A — Diseño: producir y revisar Caché local y menú offline; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M022.B — Camino positivo: Abrir y diagnosticar sin interfaces de red.
- M022.C — Límite / fallo: DNS lento no bloquea indefinidamente.
- M022.D — Recuperación / repetición: Reconectar y refrescar sin perder datos.
- M022.E — Evidencia y verificación independiente: Tiempos de espera y conexiones registradas; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M023 · Historial

**Meta antes de fabricar:** diseñar y revisar Registro local de releases y cambios. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M023.A — Diseño: producir y revisar Registro local de releases y cambios; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M023.B — Camino positivo: Actualizar dos veces y comparar historial.
- M023.C — Límite / fallo: Registro truncado no inventa versiones.
- M023.D — Recuperación / repetición: Reconstruir historial mínimo desde manifiestos.
- M023.E — Evidencia y verificación independiente: Versiones instaladas vs registro; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M024 · Sin cuenta ni CLI externa

**Meta antes de fabricar:** diseñar y revisar Bootstrap con herramientas Debian estándar. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M024.A — Diseño: producir y revisar Bootstrap con herramientas Debian estándar; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M024.B — Camino positivo: Ejecutar sin gh, token ni cookies.
- M024.C — Límite / fallo: Repositorio no disponible: error accionable.
- M024.D — Recuperación / repetición: Reintentar con red pública y sin credenciales.
- M024.E — Evidencia y verificación independiente: Lista de dependencias y captura de tráfico; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

