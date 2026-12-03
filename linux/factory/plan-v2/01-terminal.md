# Terminal e identidad visual · objetivos 1–12

Fase P1. Entorno: PTY y fixtures locales. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M001 · Comando permanente

**Meta antes de fabricar:** diseñar y revisar Binario local y resolución PATH. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M001.A — Diseño: producir y revisar Binario local y resolución PATH; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M001.B — Camino positivo: Instalar en HOME nuevo y abrir por nombre tras login.
- M001.C — Límite / fallo: Colisión con otro prometeo: no sobrescribirlo.
- M001.D — Recuperación / repetición: Reinstalar dos veces y revertir la copia previa.
- M001.E — Evidencia y verificación independiente: which, hash y transcript de sesión reiniciada; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M002 · Prometeo entrega el fuego

**Meta antes de fabricar:** diseñar y revisar Storyboard y sprites ASCII originales. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M002.A — Diseño: producir y revisar Storyboard y sprites ASCII originales; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M002.B — Camino positivo: Reproducir escena completa en PTY real.
- M002.C — Límite / fallo: Reducir terminal a 40x12 durante la escena.
- M002.D — Recuperación / repetición: Saltar con tecla y restaurar cursor tras SIGINT.
- M002.E — Evidencia y verificación independiente: Captura de frames inicial, medio y final; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M003 · Biblioteca de personajes

**Meta antes de fabricar:** diseñar y revisar Catálogo de sprites con licencia y dimensiones. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M003.A — Diseño: producir y revisar Catálogo de sprites con licencia y dimensiones; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M003.B — Camino positivo: Reproducir cada personaje completo.
- M003.C — Límite / fallo: Rechazar sprite truncado o secuencia ANSI hostil.
- M003.D — Recuperación / repetición: Desactivar un recurso y mantener menú operativo.
- M003.E — Evidencia y verificación independiente: Hoja de contacto y manifiesto de licencias; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M004 · Dona y objetos 3D ASCII

**Meta antes de fabricar:** diseñar y revisar Renderizador con sombreado y reloj monotónico. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M004.A — Diseño: producir y revisar Renderizador con sombreado y reloj monotónico; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M004.B — Camino positivo: Verificar giro de 360 grados y profundidad.
- M004.C — Límite / fallo: Cambiar aspecto y terminal pequeña.
- M004.D — Recuperación / repetición: Interrumpir render y comprobar terminal restaurada.
- M004.E — Evidencia y verificación independiente: Frames y tiempo de cada ciclo; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M005 · Fuego y partículas

**Meta antes de fabricar:** diseñar y revisar Motor con límites de partículas y FPS. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M005.A — Diseño: producir y revisar Motor con límites de partículas y FPS; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M005.B — Camino positivo: Simular 60 s con fuego estable.
- M005.C — Límite / fallo: Forzar carga CPU y tamaño mínimo.
- M005.D — Recuperación / repetición: Reducir FPS sin bloquear menú.
- M005.E — Evidencia y verificación independiente: CPU, RSS y distribución de frame time; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M006 · Variedad de inicio

**Meta antes de fabricar:** diseñar y revisar Selector con historial local acotado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M006.A — Diseño: producir y revisar Selector con historial local acotado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M006.B — Camino positivo: Ejecutar 20 aperturas y observar variedad.
- M006.C — Límite / fallo: Catálogo vacío o corrupto activa escena base.
- M006.D — Recuperación / repetición: Borrar historial y comprobar reconstrucción.
- M006.E — Evidencia y verificación independiente: Secuencia de IDs y tasa de repetición; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M007 · Menú de teclado

**Meta antes de fabricar:** diseñar y revisar Mapa de acciones y foco explícito. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M007.A — Diseño: producir y revisar Mapa de acciones y foco explícito; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M007.B — Camino positivo: Recorrer cada acción por flechas y Enter.
- M007.C — Límite / fallo: Teclas desconocidas y entrada pegada no disparan escritura.
- M007.D — Recuperación / repetición: Salir con Esc/Q y restaurar eco.
- M007.E — Evidencia y verificación independiente: Transcript PTY por acción; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M008 · Adaptación a tamaño

**Meta antes de fabricar:** diseñar y revisar Layouts compacto y completo. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M008.A — Diseño: producir y revisar Layouts compacto y completo; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M008.B — Camino positivo: Probar 40x12, 80x24, 160x50.
- M008.C — Límite / fallo: Resize repetido y terminal sin color.
- M008.D — Recuperación / repetición: Cambiar a salida de texto sin TTY.
- M008.E — Evidencia y verificación independiente: Capturas sin solapamiento ni scroll accidental; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M009 · Progreso real

**Meta antes de fabricar:** diseñar y revisar Eventos de etapas con unidades verificables. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M009.A — Diseño: producir y revisar Eventos de etapas con unidades verificables; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M009.B — Camino positivo: Medir bytes o tareas confirmadas contra indicador.
- M009.C — Límite / fallo: Simular tarea fallida: jamás 100%.
- M009.D — Recuperación / repetición: Reanudar con checkpoint y recalcular.
- M009.E — Evidencia y verificación independiente: Traza de eventos y contador independiente; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M010 · Tiempo restante

**Meta antes de fabricar:** diseñar y revisar Estimador con muestras y confianza. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M010.A — Diseño: producir y revisar Estimador con muestras y confianza; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M010.B — Camino positivo: Medir 10 operaciones repetidas contra ETA.
- M010.C — Límite / fallo: Pausar red: mostrar ETA desconocida.
- M010.D — Recuperación / repetición: Recalcular tras cambio de velocidad.
- M010.E — Evidencia y verificación independiente: Error absoluto mediano y p90; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M011 · Información secundaria

**Meta antes de fabricar:** diseñar y revisar Vista resumida y registro local. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M011.A — Diseño: producir y revisar Vista resumida y registro local; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M011.B — Camino positivo: Abrir detalle de cada error desde resumen.
- M011.C — Límite / fallo: Inyectar secreto sintético y verificar redacción.
- M011.D — Recuperación / repetición: Reabrir registro tras reinicio.
- M011.E — Evidencia y verificación independiente: Capturas y escaneo de secretos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M012 · Estética coherente

**Meta antes de fabricar:** diseñar y revisar Tokens de color y tipografía de terminal. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M012.A — Diseño: producir y revisar Tokens de color y tipografía de terminal; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M012.B — Camino positivo: Comparar todas las pantallas con guía visual.
- M012.C — Límite / fallo: Modo monocromo y daltonismo simulado.
- M012.D — Recuperación / repetición: Volver al tema base desde tema inválido.
- M012.E — Evidencia y verificación independiente: Capturas y revisión de contraste; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

