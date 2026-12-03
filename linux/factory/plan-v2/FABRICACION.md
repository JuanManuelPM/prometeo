# Dependencias, orden de fabricación y decisiones

La unidad de trabajo es una meta Mnnn. No es una tarea asignada a agentes ni requiere infraestructura remota. Cada meta tiene cinco controles A–E. El estado inicial es NOT_RUN, incluso donde existan resultados históricos parciales. El mapa histórico de 80 criterios/400 casos se conserva sin reescribir; este plan no presupone equivalencia uno-a-uno ni suma casos como si fueran todos independientes.

| Fase | Entrega previa a pasar de fase | Metas y dependencias |
|---|---|---|
| P0 | Fuentes recuperadas, baseline, riesgos y entorno de pruebas | M145–M148, M151–M154, M157, M161–M168, M185–M187, M190–M193, M195–M198. Inventario de capacidades, GAP explícito. |
| P1 | Lanzador local usable y reversible | M001–M012, M133–M135, M169, M171–M172, M178–M184, M188–M189. P0 básico previo. |
| P2 | Canal de consulta y actualizaciones firmadas en laboratorio | M013–M024, M136–M138, M173–M177. Depende de P1; clave producción independiente antes de promover update real. |
| P3 | Fabricación ISO y protección de destinos | M025–M040, M109, M143–M144, M165, M170, M187, M190–M193. Puede diseñarse en paralelo a P1/P2; no escritura física hasta pruebas de veto y readback virtuales. |
| P4 | Debian cifrado instalado desde ISO real y primer arranque | M041–M060, M133–M134, M141–M144, M154, M186, M193. Depende de ISO P3 validada en VM; no depende de una actualización de producción. |
| P5 | Seis sesiones, selección y administración | M061–M095, M139–M140, M155–M156, M188. Depende de P4 para aceptación integrada; prototipos en VM limpia antes. |
| P6 | Identidad, cápsulas y respaldo/restauración | M096–M132, M106–M109, M138–M140, M144, M198. Prototipos aislados temprano; aceptación integrada tras P4/P5. |
| P7 | Congelar candidato, auditoría, entrega y validación física final | M149–M160, M191, M194–M200 y regresiones históricas aplicables. Depende de P0–P6. |

La repetición de IDs entre fases refleja controles transversales, no casos nuevos. La HP y ThinkPad no son laboratorios descartables: la ThinkPad actual cifrada no se reinstala, particiona ni formatea. Las pruebas de hardware se separan de las de software, y la autorización de un USB jamás implica autorización de otro disco.

## Trabajo que se hace antes de implementar cada bloque
1. Recuperar código y resultados históricos con commit y hash; registrar ausencias. No reconstruir una pieza que ya funciona sin justificarlo.
2. Escribir una decisión de arquitectura (ADR) con al menos dos opciones razonables para decisiones de alto impacto, coste, permisos, riesgos, alternativas y criterio falsable.
3. Definir contrato de entrada/salida y límites de mutación; especificar oráculo, entorno, fixture, timeout por fase y evidencia.
4. Ejecutar spike de la incógnita de mayor riesgo en entorno descartable. Si no hay herramienta, declarar bloqueo o probar alternativa real; no usar un mock como sustituto.
5. Congelar objetivo mínimo y presupuesto; implementar primero el camino difícil y después la interfaz bonita.
6. Ejecutar B–E y regresión selectiva según impacto; después integración. Conservar evidencia negativa y la corrección.
7. Si tres intentos no mejoran la hipótesis, registrar causa, alternativa y bloqueo. No repetir indefinidamente el mismo comando; no es una obligación de detener todas las líneas independientes.

## Presupuestos iniciales propuestos, no mediciones
- Lanzador offline: p95 <= 2 s hasta menú utilizable en VM referencia 2 vCPU/4 GiB; animación no bloqueante o saltable; interacción local p95 <= 200 ms. Revisar con hardware real.
- Consulta de red: límite global 20 s, respuesta máxima 256 KiB para catálogo, error accionable y retorno al menú. Descargas grandes tienen presupuesto separado según tamaño y ancho de banda.
- Instalación: sin límite universal arbitrario de 90 min; medir duración y actividad por fase, identificar prompts y falta de progreso. Repetir en tres VM limpias por modalidad crítica; TCG y KVM no se comparan directamente.
- Espacio: estimar suma de ISO, temporales, salida y reserva; exigir preflight antes de escribir, medir pico real. Sin estimación fiable, bloquear.
- Seguridad: cero bytes modificados en discos no autorizados; cero secretos fixture en artefactos públicos; cero promociones con gate crítico fallido.
- UX: una descarga inicial de PROMETEO por equipo; el menú se abre sin internet. No eliminar consentimientos imprescindibles: autorización de escritura, selección inequívoca, contraseña de cifrado y autenticación oficial. Medir acciones; no fijar un número engañoso antes del ensayo.
- Recuperación: RPO/RTO se miden con volumen de datos declarado; propuesta fixture: 1 GiB de datos sintéticos, todos los hashes restaurados; no prometer tiempo de restauración universal.
- Rendimiento gráfico: medir 3 repeticiones por perfil en mismas condiciones (RSS idle, tiempo de login, latencia); definir presupuesto por hardware antes de seleccionar perfil. No imponer mismo límite RAM a LXDE y Plasma.

## Evidencia y estado
Formato mínimo de un resultado: id, objetivo, run_id, commit, hash de artefacto, tipo de entorno (UNIT/FIXTURE/VM/PHYSICAL), especificación del entorno, fixture/semilla, comando o protocolo, esperado, observado, salida, duración, estado, rutas y SHA256 de evidencias, verificador, fecha, reason. Datos sensibles redactados. Estados: NOT_RUN, BLOCKED, RUNNING, FAIL, PASS, STALE, NOT_APPLICABLE (justificación revisada, no para controles críticos obligatorios). Un cambio de artefacto invalida resultados afectados; no borrar los viejos. Una prueba de estructura no demuestra funcionamiento del producto. Los resultados históricos solo se reutilizan si artefacto, alcance, entorno y evidencia siguen siendo aplicables.

## Regresión
Conservar linux/factory/acceptance-20261203/matrix/INDEX.json (400 casos + 2000 controles) y ADVERSARIAL.json (100 escenarios). Vincular IDs P históricos a M objetivos al implementar; cruce exhaustivo queda trabajo explícito M151. Una vez implementado el runner, reportar resultados por ID sin agregación que esconda bloqueos. No trasladar todo este catálogo al usuario como tarea de validación.
