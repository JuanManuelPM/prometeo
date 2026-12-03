# Fabricación acumulativa · objetivos 145–160

Fase P0–P7. Entorno: Git, fixtures y VM. Todos los resultados de este documento: NOT_RUN. Las evidencias indicadas son requisitos, no archivos ya producidos.

## M145 · Recuperación Black Mesa

**Meta antes de fabricar:** diseñar y revisar Inventario V5–V10 con commits y artefactos. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M145.A — Diseño: producir y revisar Inventario V5–V10 con commits y artefactos; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M145.B — Camino positivo: Localizar cada versión y verificar contenido.
- M145.C — Límite / fallo: Versiones desaparecidas quedan GAP explícito.
- M145.D — Recuperación / repetición: Reproducir build histórico seguro donde viable.
- M145.E — Evidencia y verificación independiente: Tabla versión/hash/origen; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M146 · Linux Kit histórico

**Meta antes de fabricar:** diseñar y revisar Búsqueda de fuentes, manifiestos y dotfiles. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M146.A — Diseño: producir y revisar Búsqueda de fuentes, manifiestos y dotfiles; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M146.B — Camino positivo: Recuperar componentes hallados y deduplicar.
- M146.C — Límite / fallo: Referencia sin archivo se marca no recuperada.
- M146.D — Recuperación / repetición: Restaurar una configuración en sandbox.
- M146.E — Evidencia y verificación independiente: Cruce de fuentes y hashes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M147 · R1/R2 reutilización

**Meta antes de fabricar:** diseñar y revisar Mapa de contratos y regresiones. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M147.A — Diseño: producir y revisar Mapa de contratos y regresiones; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M147.B — Camino positivo: Ejecutar suites originales disponibles y nuevas.
- M147.C — Límite / fallo: Comportamiento seguro previo no puede perderse.
- M147.D — Recuperación / repetición: Revertir cambio regresivo y repetir.
- M147.E — Evidencia y verificación independiente: Reporte por commit y casos; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M148 · Repositorio modular

**Meta antes de fabricar:** diseñar y revisar Límites de módulos y dependencias. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M148.A — Diseño: producir y revisar Límites de módulos y dependencias; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M148.B — Camino positivo: Agregar módulo sin editar núcleo innecesariamente.
- M148.C — Límite / fallo: Dependencia circular o interfaz incompatible bloquea.
- M148.D — Recuperación / repetición: Retirar módulo de prueba.
- M148.E — Evidencia y verificación independiente: Grafo y diff; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M149 · Entrada permanente

**Meta antes de fabricar:** diseñar y revisar README y página bm como única puerta. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M149.A — Diseño: producir y revisar README y página bm como única puerta; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M149.B — Camino positivo: Comprobar links y comando fijado al release candidato.
- M149.C — Límite / fallo: Enlace roto o hash discordante bloquea publicación.
- M149.D — Recuperación / repetición: Restaurar página anterior.
- M149.E — Evidencia y verificación independiente: GET de archivos y hash; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M150 · Versiones conservadas

**Meta antes de fabricar:** diseñar y revisar Tags/commits y manifiesto de release. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M150.A — Diseño: producir y revisar Tags/commits y manifiesto de release; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M150.B — Camino positivo: Recuperar dos candidatos históricos.
- M150.C — Límite / fallo: Referencia inexistente no se etiqueta disponible.
- M150.D — Recuperación / repetición: Restaurar release conocida.
- M150.E — Evidencia y verificación independiente: IDs de commit y hashes; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M151 · Trazabilidad requisitos

**Meta antes de fabricar:** diseñar y revisar Mapa objetivo a prueba y artefacto. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M151.A — Diseño: producir y revisar Mapa objetivo a prueba y artefacto; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M151.B — Camino positivo: Verificar que cada objetivo tiene dueño lógico y evidencias.
- M151.C — Límite / fallo: Objetivo huérfano o prueba sin objetivo falla lint.
- M151.D — Recuperación / repetición: Corregir mapa sin renumerar IDs históricos.
- M151.E — Evidencia y verificación independiente: Reporte de cobertura; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M152 · Registro errores

**Meta antes de fabricar:** diseñar y revisar Formato reproducible y severidad. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M152.A — Diseño: producir y revisar Formato reproducible y severidad; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M152.B — Camino positivo: Registrar fallo con entorno, comando y salida.
- M152.C — Límite / fallo: Error sin pasos o con secretos no se acepta.
- M152.D — Recuperación / repetición: Reproducir desde baseline.
- M152.E — Evidencia y verificación independiente: ID de incidencia y log redaccionado; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M153 · Corrección autónoma acotada

**Meta antes de fabricar:** diseñar y revisar Bucle reproduce, hipótesis, patch, retest. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M153.A — Diseño: producir y revisar Bucle reproduce, hipótesis, patch, retest; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M153.B — Camino positivo: Corregir fallo fixture y ejecutar regresión.
- M153.C — Límite / fallo: Tres intentos sin mejora escalan bloqueo, no loop.
- M153.D — Recuperación / repetición: Revertir patch fallido.
- M153.E — Evidencia y verificación independiente: Diff y resultados antes/después; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M154 · VM reales

**Meta antes de fabricar:** diseñar y revisar Harness QEMU con snapshots y timeouts por fase. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M154.A — Diseño: producir y revisar Harness QEMU con snapshots y timeouts por fase; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M154.B — Camino positivo: Ejecutar instalación desde ISO real.
- M154.C — Límite / fallo: VM no disponible se marca BLOCKED, no mock PASS.
- M154.D — Recuperación / repetición: Recrear VM y repetir.
- M154.E — Evidencia y verificación independiente: Comando, serial, capturas, hash ISO; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M155 · Inspección visual

**Meta antes de fabricar:** diseñar y revisar Checklist por pantalla y captura real. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M155.A — Diseño: producir y revisar Checklist por pantalla y captura real; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M155.B — Camino positivo: Detectar texto cortado y contraste bajo en fixture.
- M155.C — Límite / fallo: Captura simulada no sirve como aceptación.
- M155.D — Recuperación / repetición: Corregir y recapturar mismo entorno.
- M155.E — Evidencia y verificación independiente: Pares antes/después; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M156 · Comparar versiones

**Meta antes de fabricar:** diseñar y revisar Benchmark A/B controlado. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M156.A — Diseño: producir y revisar Benchmark A/B controlado; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M156.B — Camino positivo: Medir V anterior y candidata en misma VM.
- M156.C — Límite / fallo: Cambio de hardware invalida comparación.
- M156.D — Recuperación / repetición: Repetir desde snapshot idéntico.
- M156.E — Evidencia y verificación independiente: Datos crudos, mediana y p90; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M157 · Runner de pruebas

**Meta antes de fabricar:** diseñar y revisar IDs estables, timeout y resultados estructurados. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M157.A — Diseño: producir y revisar IDs estables, timeout y resultados estructurados; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M157.B — Camino positivo: Ejecutar suite fixture con PASS y FAIL conocidos.
- M157.C — Límite / fallo: Crash del runner deja NOT_RUN/BLOCKED, nunca PASS.
- M157.D — Recuperación / repetición: Reanudar solo casos pendientes con entorno igual.
- M157.E — Evidencia y verificación independiente: Reporte por ID y código de salida; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M158 · Publicación con evidencia

**Meta antes de fabricar:** diseñar y revisar Manifiesto commit-artefacto-resultados. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M158.A — Diseño: producir y revisar Manifiesto commit-artefacto-resultados; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M158.B — Camino positivo: Validar candidato con hashes coincidentes.
- M158.C — Límite / fallo: Cambiar un byte luego de prueba bloquea promoción.
- M158.D — Recuperación / repetición: Reconstruir y volver a probar.
- M158.E — Evidencia y verificación independiente: Manifest y verificación independiente; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M159 · Bloqueo release

**Meta antes de fabricar:** diseñar y revisar Política de gates obligatorios. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M159.A — Diseño: producir y revisar Política de gates obligatorios; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M159.B — Camino positivo: Promover fixture con todos gates reales PASS.
- M159.C — Límite / fallo: Un FAIL/BLOCKED crítico impide promoción.
- M159.D — Recuperación / repetición: Corregir y repetir gate afectado.
- M159.E — Evidencia y verificación independiente: Log de decisión y estados; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

## M160 · Fricción humana

**Meta antes de fabricar:** diseñar y revisar Presupuesto de acciones y agrupación. Identificar implementación histórica reutilizable, dependencia exacta, contrato de entrada/salida, impacto y punto de reversión. Si no hay entorno válido, registrar BLOCKED y el requisito faltante; no declarar terminada la meta.

- M160.A — Diseño: producir y revisar Presupuesto de acciones y agrupación; identificar cómo se comprobará el resultado sin depender del mensaje de éxito del productor.
- M160.B — Camino positivo: Cronometrar recorrido completo por usuario de prueba.
- M160.C — Límite / fallo: Pregunta repetida o paso sin motivo se registra.
- M160.D — Recuperación / repetición: Rediseñar flujo y repetir sin omitir consentimientos.
- M160.E — Evidencia y verificación independiente: Conteo y video/transcript; contrastar con B–D, registrar esperado/observado y commit exacto.

**Cierre:** A–E aprobados con evidencia aplicable al mismo candidato, regresiones afectadas aprobadas, sin fallos críticos abiertos. Estado: NOT_RUN.

