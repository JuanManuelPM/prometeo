# PROMETEO · PLAN-250

Plan de aceptación previo a fabricación. 50 criterios × 5 subpruebas = 250. Los primeros 29 preservan la directiva original; 21 amplían el proyecto hasta liberación, mantenimiento y reinstalación. Ninguna de estas pruebas se declara ejecutada por escribir este documento.

## Reglas de evidencia

Cada prueba requiere ID, versión/commit, entorno (mock, VM, hardware, proveedor real), alias de dispositivo, hora UTC, duración, condición esperada, observación, artefacto/hash y resultado. Estados NOT_RUN, PASS, FAIL, BLOCKED, NOT_APPLICABLE justificado. Probar primero fixture correcto e incorrecto: el test debe aprobar lo correcto, detectar defecto deliberado y no reportar PASS sin evidencia. Probar timeout, repetibilidad y aislamiento de efectos. Separar pruebas unitarias de integración y extremo a extremo. Un resultado simulado no sustituye la prueba real. No sumar conteos de versiones incompatibles. Sin secretos en código, logs o repositorios públicos.

## Puertas de fabricación y dependencias

G0: recuperar inventario, V10, R1, QA, Link y evidencia del timeout; especificación, contratos, amenazas, presupuesto y criterios antes de implementar (C31-C32). G1: preparar runner, pruebas mock y negativas, permisos y modelo de confianza, UI y paquetes, probar instalación limpia/migración en VM; registrar GitHub App si el acceso lo permite; no distribuir secretos. G2: primera intervención indispensable: registro/instalación de app si no puede delegarse y autorización en teléfono mediante QR oficial y código corto, no token manual. Comprobar C01-C05, C14, C18, C30 con proveedor real. G3: Link y retorno real, C06-C19, recuperar diagnóstico de timeout; pasar sólo operaciones autorizadas, identidad de worker separada de firma de órdenes. G4: instalar módulos acumulativos y habilitar QA/vision/pipeline/observatorio según política, C20-C29 y C43-C47. G5: construir y probar bootstrap, disco virtual, instalación, primer arranque y seguridad C33-C38, C42. G6: respaldo real, perfil y sincronización C39-C41; requiere elección local de destino, clave privada y reautenticaciones necesarias. G7: pruebas de proveedor alternativo, soak y aceptación C48-C49. G8: autorización explícita de borrado sólo tras respaldo real verificado; instalación por equipo y aprobación final C50. Las fases independientes se adelantan antes de cada intervención humana. No se ejecuta shell arbitrario desde repositorio público. No se promete gratuidad perpetua de terceros.

## Matriz

### C01 · PAIR — Escanear desde Android

- [ ] C01.1: QR de prueba decodifica exclusivamente la URL HTTPS oficial de autorización.
- [ ] C01.2: Un Android real abre la URL con su sesión existente.
- [ ] C01.3: El código corto mostrado coincide con el emitido para ese dispositivo.
- [ ] C01.4: En 738 px y en pantalla pequeña no hay recortes y el QR es legible.
- [ ] C01.5: Un QR caducado no vincula ni reutiliza la sesión; permite regenerarlo.

### C02 · PAIR — Autorizar sin iniciar sesión en la laptop

- [ ] C02.1: Perfil de navegador de laptop vacío: la autorización desde el teléfono funciona.
- [ ] C02.2: No se solicita usuario, contraseña ni token largo en la laptop.
- [ ] C02.3: La aprobación muestra el nombre de la aplicación y los permisos esperados.
- [ ] C02.4: El dispositivo recibe la credencial por el canal oficial, no por portapapeles.
- [ ] C02.5: La primera tarea autenticada confirma el vínculo sin una segunda autorización.

### C03 · PAIR — Código vencido

- [ ] C03.1: Reloj simulado alcanza expires_in: se cierra el flujo anterior.
- [ ] C03.2: El proveedor devuelve expired_token: se genera una opción de reintento.
- [ ] C03.3: El QR anterior no se puede reutilizar.
- [ ] C03.4: La espera termina sin bucle infinito ni solicitudes excesivas.
- [ ] C03.5: El código nuevo funciona independientemente del anterior.

### C04 · PAIR — Cancelar y reintentar

- [ ] C04.1: Cancelar en laptop detiene el polling.
- [ ] C04.2: Rechazar en teléfono devuelve estado DENIED.
- [ ] C04.3: No queda credencial ni temporizador autorizado tras cancelar.
- [ ] C04.4: Reintentar crea una sesión y un código distintos.
- [ ] C04.5: Cerrar y reabrir el programa no revive la sesión cancelada.

### C05 · AUTH — Rechazar cuentas no autorizadas

- [ ] C05.1: Autorizar con identidad ajena queda rechazado por ID de cuenta.
- [ ] C05.2: Una cuenta sin acceso al repositorio no puede leer la cola.
- [ ] C05.3: Un cambio de nombre visible no altera la verificación por ID estable.
- [ ] C05.4: Una autorización con alcance incorrecto no habilita el agente.
- [ ] C05.5: Un dispositivo no registrado no recibe trabajos aunque posea acceso al transporte.

### C06 · LINK — Enviar una tarea

- [ ] C06.1: Una tarea válida tiene ID, destino, versión, tipo y vencimiento.
- [ ] C06.2: La firma o autorización independiente se valida antes de admitirla.
- [ ] C06.3: La tarea aparece en el dispositivo correcto dentro del intervalo objetivo.
- [ ] C06.4: Una tarea dirigida a otro dispositivo se ignora.
- [ ] C06.5: Una tarea malformada se registra como REJECTED, sin ejecución.

### C07 · EXEC — Ejecutar automáticamente

- [ ] C07.1: Una tarea de diagnóstico permitida se ejecuta sin teclado.
- [ ] C07.2: Una tarea de laboratorio usa un entorno aislado.
- [ ] C07.3: El código de salida y duración quedan registrados.
- [ ] C07.4: Un fallo del ejecutor produce FAILED, no OK.
- [ ] C07.5: Una tarea fuera de la política se detiene sin ejecutar ni pedir sudo automáticamente.

### C08 · REPORT — Recibir resultado

- [ ] C08.1: Resultado correlaciona ID, dispositivo seudónimo y versión.
- [ ] C08.2: El resultado llega al canal privado y puede consultarse desde el controlador.
- [ ] C08.3: Se registran inicio, fin y causa de disparo.
- [ ] C08.4: Salida excesiva se limita y los secretos se excluyen.
- [ ] C08.5: Si el envío falla, queda pendiente y se reenvía sin duplicar el resultado lógico.

### C09 · LINK — Evitar duplicados

- [ ] C09.1: Publicar dos veces el mismo ID no ejecuta dos veces.
- [ ] C09.2: Reiniciar después de aceptar no crea una segunda ejecución.
- [ ] C09.3: Reusar ID con contenido distinto se rechaza.
- [ ] C09.4: Un resultado retransmitido conserva su identificador.
- [ ] C09.5: Una tarea no idempotente interrumpida queda en revisión, no se reejecuta a ciegas.

### C10 · LINK — Perder Internet

- [ ] C10.1: Desconectar antes de descargar no activa la tarea.
- [ ] C10.2: Desconectar durante ejecución conserva el resultado local.
- [ ] C10.3: Restablecer red reenvía el resultado pendiente.
- [ ] C10.4: Errores 429/503 respetan backoff y Retry-After cuando corresponda.
- [ ] C10.5: La cola local tiene límites y no crece indefinidamente.

### C11 · SECURITY — Rechazar órdenes de terceros

- [ ] C11.1: Un comentario de tercero autorizado sólo para leer no activa trabajos.
- [ ] C11.2: Un mensaje del propietario sin firma válida tampoco activa operaciones sensibles.
- [ ] C11.3: Un dispositivo comprometido que puede escribir resultados no puede firmar órdenes.
- [ ] C11.4: Un replay vencido se rechaza.
- [ ] C11.5: Una modificación de destino o parámetros invalida la autorización.

### C12 · UPDATE — Rechazar actualizaciones alteradas

- [ ] C12.1: Modificar un byte del paquete invalida su hash y firma.
- [ ] C12.2: Una firma con clave no confiable se rechaza.
- [ ] C12.3: Cambiar el manifiesto sin firmarlo no permite instalar.
- [ ] C12.4: Una versión inferior no se instala sin recuperación explícita autorizada.
- [ ] C12.5: Descarga incompleta conserva intacta la versión activa.

### C13 · SECURITY — Proteger documentos y credenciales

- [ ] C13.1: Un archivo señuelo en HOME no es legible desde el sandbox.
- [ ] C13.2: El entorno de tareas no recibe tokens, cookies ni variables secretas.
- [ ] C13.3: Una tarea de prueba no alcanza sockets del host ni dispositivos no permitidos.
- [ ] C13.4: Los registros públicos y privados pasan detección de secretos ficticios.
- [ ] C13.5: Captura y extracción excluyen perfiles personales y sesiones autenticadas por defecto.

### C14 · AUTH — Revocar una computadora

- [ ] C14.1: Revocar su identidad local/registro detiene nuevas órdenes.
- [ ] C14.2: El controlador rechaza resultados posteriores de esa identidad.
- [ ] C14.3: Revocar el acceso GitHub detiene las solicitudes autenticadas.
- [ ] C14.4: Otro dispositivo sigue funcionando cuando la arquitectura permite revocación individual.
- [ ] C14.5: Volver a habilitar exige una vinculación nueva, no recuperar una credencial revocada.

### C15 · EXEC — Límites de ejecución

- [ ] C15.1: Una tarea infinita termina por timeout y se registra.
- [ ] C15.2: Exceso de RAM termina el proceso sin agotar el host.
- [ ] C15.3: Exceso de procesos se bloquea.
- [ ] C15.4: Archivos y salida superan cuota: se detiene de forma controlada.
- [ ] C15.5: Cancelar mata todo el grupo de procesos y libera recursos.

### C16 · PERSISTENCE — Reiniciar computadora

- [ ] C16.1: Apagado limpio conserva trabajos y configuración.
- [ ] C16.2: Tras desbloquear disco y alcanzar el modo operativo elegido, el agente arranca solo.
- [ ] C16.3: Dos instancias simultáneas quedan impedidas por bloqueo.
- [ ] C16.4: Una tarea interrumpida se clasifica según su política de reanudación.
- [ ] C16.5: Reinicio durante escritura mantiene el estado anterior o nuevo, nunca JSON corrupto.

### C17 · PERSISTENCE — Recuperar conexión

- [ ] C17.1: Arrancar sin red conserva estado OFFLINE.
- [ ] C17.2: Restablecer Wi-Fi inicia polling sin comando manual.
- [ ] C17.3: Cambiar de red no requiere volver a vincular.
- [ ] C17.4: Cambios de reloj se gestionan sin aceptar tareas vencidas ni duplicar.
- [ ] C17.5: Reintentos consecutivos respetan límites del proveedor.

### C18 · AUTH — Renovar credenciales

- [ ] C18.1: Forzar vencimiento de access token simulado y obtener uno nuevo.
- [ ] C18.2: Rotar refresh token de forma atómica y no exponerlo en logs.
- [ ] C18.3: Dos renovaciones simultáneas no compiten.
- [ ] C18.4: Refresh revocado o vencido produce REAUTH_REQUIRED visible.
- [ ] C18.5: Flujo real Device Flow renueva sin client_secret embebido cuando el proveedor lo admite.

### C19 · UPDATE — Recuperarse de actualización fallida

- [ ] C19.1: Error antes de instalar conserva versión anterior.
- [ ] C19.2: Fallo durante preparación no cambia el puntero activo.
- [ ] C19.3: Healthcheck fallido revierte automáticamente el módulo.
- [ ] C19.4: Reinicio durante transición recupera estado consistente.
- [ ] C19.5: Se registra versión fallida y no entra en bucle de actualización.

### C20 · VISION — Capturar una página web

- [ ] C20.1: Capturas reales de escritorio, tablet y móvil tienen dimensiones previstas.
- [ ] C20.2: Se usa contexto nuevo del navegador, sin perfil Firefox personal.
- [ ] C20.3: Página lenta termina con timeout o evidencia parcial etiquetada.
- [ ] C20.4: Captura conserva hash, URL autorizada y versión.
- [ ] C20.5: Una página no autorizada o destino privado queda bloqueado.

### C21 · VISION — Analizar elementos

- [ ] C21.1: Fixture con elementos conocidos devuelve posiciones y tamaños correctos.
- [ ] C21.2: OCR detecta texto sintético y cajas dentro de tolerancia.
- [ ] C21.3: Detecta desbordamiento y solapamiento introducidos deliberadamente.
- [ ] C21.4: Un elemento oculto no se presenta como visible.
- [ ] C21.5: Cada hallazgo cita selector o región y hash de evidencia.

### C22 · PIPELINE — Encadenar dos auditorías

- [ ] C22.1: B no arranca antes de A aceptada.
- [ ] C22.2: B consume el hash de salida de A, no un archivo distinto.
- [ ] C22.3: A fallida bloquea B y explica el motivo.
- [ ] C22.4: Repetir el pipeline no duplica etapas completadas.
- [ ] C22.5: El informe final identifica ambos pasos y sus versiones.

### C23 · STORAGE — Publicar evidencia privada

- [ ] C23.1: Subir una captura sintética a almacenamiento privado autorizado.
- [ ] C23.2: Descargarla desde el controlador y verificar SHA-256.
- [ ] C23.3: Usuario no autorizado no puede verla.
- [ ] C23.4: Archivo demasiado grande se limita sin volverlo público.
- [ ] C23.5: El informe sólo se marca publicado tras comprobar recepción.

### C24 · CLEAN — Eliminar evidencia revisada

- [ ] C24.1: ACK auténtico coincide con ID y hash exactos.
- [ ] C24.2: ACK incorrecto o de tercero no borra nada.
- [ ] C24.3: Un archivo no revisado sigue disponible durante la retención definida.
- [ ] C24.4: Borrado sólo afecta evidencia temporal registrada, nunca documentos ni otras tareas.
- [ ] C24.5: Se registra comprobante de limpieza y se distingue borrado lógico de retención de copias del proveedor.

### C25 · INSTALL — Instalar desde máquina limpia

- [ ] C25.1: VM Debian limpia instala dependencias y módulos sin configuraciones heredadas.
- [ ] C25.2: Los comandos y servicios funcionan con un usuario normal.
- [ ] C25.3: Una descarga fallida no deja instalación declarada completa.
- [ ] C25.4: Instalar por segunda vez es idempotente.
- [ ] C25.5: Desinstalación de prueba conserva datos del usuario.

### C26 · MIGRATION — Migrar desde V10

- [ ] C26.1: Detectar V10 real y conservar rutas de compatibilidad bm.
- [ ] C26.2: Preservar configuraciones, Firefox y vault sin leer sus secretos.
- [ ] C26.3: Evitar que dos agentes anteriores y nuevos ejecuten la misma tarea.
- [ ] C26.4: Renombrar UI a Prometeo sin romper Sway/GNOME.
- [ ] C26.5: Migración fallida restaura lanzadores y configuraciones previas.

### C27 · FLEET — Vincular dos dispositivos independientes

- [ ] C27.1: Dos equipos reciben IDs y credenciales independientes.
- [ ] C27.2: Tarea individual llega sólo a su destinatario.
- [ ] C27.3: Tarea de grupo se ejecuta una vez por equipo permitido.
- [ ] C27.4: Revocar uno no invalida por diseño las identidades restantes; verificar alcance real del proveedor.
- [ ] C27.5: Resultados se distinguen incluso si ambos tienen el mismo hostname.

### C28 · BOOT — Compatibilidad con el pendrive

- [ ] C28.1: Arranque BIOS y UEFI probado en VM, no sólo una captura.
- [ ] C28.2: Bootstrap obtiene una versión verificada desde la red.
- [ ] C28.3: Sin Internet informa el bloqueo y ofrece recuperación local.
- [ ] C28.4: Cambio de tema o módulo no exige regrabar el USB.
- [ ] C28.5: El bootstrap antiguo rechaza una versión incompatible sin romper arranque.

### C29 · RECOVERY — Recuperación y desinstalación

- [ ] C29.1: Desactivar Link detiene temporizadores y nuevas tareas.
- [ ] C29.2: Retirar credenciales y revocar acceso no borra documentos.
- [ ] C29.3: Restaurar configuración anterior recupera el escritorio.
- [ ] C29.4: Instalación parcialmente fallida puede repararse desde el instalador.
- [ ] C29.5: Desinstalación deja sólo los datos elegidos y documenta componentes restantes.

### C30 · AUTH-ARCH — Registrar aplicación y separar confianza

- [ ] C30.1: GitHub App real con Device Flow habilitado y permisos mínimos.
- [ ] C30.2: Instalarla sólo en repositorio privado dedicado; comprobar acceso denegado al resto.
- [ ] C30.3: Verificar que GitHub requiere código corto oficial y no token manual.
- [ ] C30.4: Renovar según contrato del proveedor sin secreto global distribuido.
- [ ] C30.5: Firma de órdenes usa autoridad independiente de credenciales de los workers; ninguna clave privada entra al repositorio.

### C31 · CORE — Contratos y versiones de módulos

- [ ] C31.1: Todos los módulos validan el mismo esquema versionado de tareas y resultados.
- [ ] C31.2: Campos desconocidos sensibles se rechazan; migración de esquemas está probada.
- [ ] C31.3: Dependencia incompatible se detecta antes de instalar.
- [ ] C31.4: Un módulo nuevo se agrega sin recompilar ISO ni romper los anteriores.
- [ ] C31.5: Inventario y manifiesto fijan versiones, dependencias, licencias y hashes.

### C32 · RELEASE — Construcción y firma de versiones

- [ ] C32.1: Compilación desde fuente fijada produce manifiesto reproducible o explica diferencias.
- [ ] C32.2: Clave de confianza inicial se entrega fuera del canal modificable de distribución.
- [ ] C32.3: Verificar firma del manifiesto y hashes de cada componente.
- [ ] C32.4: Probar rotación y revocación de clave mediante procedimiento autorizado.
- [ ] C32.5: Escaneo de dependencias y secretos, rollback y evidencia bloquean publicación si fallan.

### C33 · BOOTSTRAP — Pendrive mínimo estable

- [ ] C33.1: ISO de origen se verifica con firma oficial Debian.
- [ ] C33.2: El bootstrap descarga sólo versiones compatibles y firmadas.
- [ ] C33.3: Probar dos releases sucesivas con exactamente el mismo medio.
- [ ] C33.4: Probar pérdida de red, descarga corrupta y mirror alternativo.
- [ ] C33.5: Ofrecer arranque o recuperación local sin acceso a credenciales ni borrado automático.

### C34 · DISK — Particionado y autorización destructiva

- [ ] C34.1: En VM con dos discos sintéticos se muestra identificador, modelo y capacidad del destino.
- [ ] C34.2: El disco que contiene respaldo o USB queda excluido.
- [ ] C34.3: Sin confirmación explícita no se escribe el disco.
- [ ] C34.4: Probar LUKS para raíz y swap y ausencia de claves reales en preseed.
- [ ] C34.5: Interrumpir el flujo antes de confirmación conserva ambos discos intactos.

### C35 · INSTALL-E2E — Instalación integral y diagnóstico de bloqueos

- [ ] C35.1: Analizar evidencia V10 y reproducir la fase exacta del timeout antes de corregir.
- [ ] C35.2: Prueba automatizada en VM nueva completa particionado, paquetes y cargador.
- [ ] C35.3: Registrar fase efectiva, no sólo crecimiento del log; detectar estancamiento y guardar evidencia.
- [ ] C35.4: Apagado del instalador va seguido de primer arranque desde disco virtual, no ISO.
- [ ] C35.5: Instalación de prueba abre sesión, verifica servicios y acepta tarea de prueba con datos ficticios.

### C36 · HARDWARE — Compatibilidad ThinkPad y HP

- [ ] C36.1: Inventariar CPU, arquitectura, RAM, GPU, almacenamiento y modo de arranque.
- [ ] C36.2: Elegir perfil Sway/i3 y recursos según hardware; bloquear arquitectura no soportada.
- [ ] C36.3: Comprobar Wi-Fi, teclado y gráficos con el perfil elegido.
- [ ] C36.4: Probar suspensión/reanudación, sonido y control de brillo en hardware real.
- [ ] C36.5: Documentar firmware soportado y fallback; no actualizar BIOS sin procedimiento y autorización.

### C37 · SECURITY-BOOT — Primer arranque seguro

- [ ] C37.1: Verificar cifrado efectivo de raíz y swap, y prueba de desbloqueo.
- [ ] C37.2: Arranque con Secure Boot cuando sea compatible, sin desactivarlo silenciosamente.
- [ ] C37.3: Verificar firewall, AppArmor, actualizaciones y repositorios autenticados.
- [ ] C37.4: Probar bloqueo y desbloqueo de pantalla y ausencia de login automático inseguro.
- [ ] C37.5: Verificar firmware, permisos de agentes, acceso a USB y plan de recuperación de claves.

### C38 · DESIGN — Experiencia visual y cotidiana

- [ ] C38.1: Revisar capturas reales de arranque, descifrado, login y escritorio coherentes.
- [ ] C38.2: Probar navegación, atajos, tamaños legibles y resoluciones del equipo.
- [ ] C38.3: Verificar panel, archivos, sonido, Wi-Fi, Bluetooth y accesos sin terminal.
- [ ] C38.4: Probar fallos de Sway y regreso al escritorio de respaldo.
- [ ] C38.5: Completar revisión visual humana agrupada; defectos críticos impiden aprobación.

### C39 · IDENTITY — Restaurar perfil personal real

- [ ] C39.1: Exportar perfil Firefox cerrado a vault cifrado sin enviar cookies a GitHub.
- [ ] C39.2: Restaurar en perfil de prueba separado y preservar el original.
- [ ] C39.3: Marcadores, extensiones y preferencias coinciden según versión compatible.
- [ ] C39.4: Probar sesiones y contraseñas sin exponerlas; exigir reautenticación donde corresponda.
- [ ] C39.5: Contraseña incorrecta no descifra; recuperación interrumpida no sobreescribe perfil activo.

### C40 · VAULT — Respaldos externos y recuperación

- [ ] C40.1: Elegir destino físico independiente y verificar UUID/espacio.
- [ ] C40.2: Copia incremental y cifrada se completa y supera comprobación de integridad.
- [ ] C40.3: Restaurar muestra de documentos reales y comparar hashes localmente.
- [ ] C40.4: Simular pérdida del disco interno con VM y restaurar desde respaldo.
- [ ] C40.5: Destino ausente, lleno o desconectado informa fallo; nunca declara copia exitosa.

### C41 · SYNC — Sincronización entre equipos

- [ ] C41.1: Emparejar ambos equipos con claves independientes sin exponer datos.
- [ ] C41.2: Sincronizar carpeta elegida, excluyendo descargas, secretos y perfiles activos.
- [ ] C41.3: Editar mismo archivo en ambos genera conflicto recuperable.
- [ ] C41.4: Desconexión y reconexión convergen sin pérdidas.
- [ ] C41.5: Borrado propagado tiene versionado y recuperación; sincronización no sustituye respaldo.

### C42 · LAB — Máquinas virtuales desechables

- [ ] C42.1: Crear VM con disco virtual nuevo, sin pasar dispositivos físicos.
- [ ] C42.2: Snapshot se restaura después de romper configuración sintética.
- [ ] C42.3: Prueba con red restringida no alcanza archivos privados del host.
- [ ] C42.4: Registrar recursos, estado, capturas y limpieza del laboratorio.
- [ ] C42.5: Fallo de VM no impide trabajar en el escritorio principal.

### C43 · QA-REAL — Pruebas funcionales y visuales reales

- [ ] C43.1: Sitio público autorizado se abre en tres resoluciones y produce evidencia.
- [ ] C43.2: Acciones de navegación y formularios de prueba no ejecutan efectos reales sin autorización.
- [ ] C43.3: Detectar regresión visual respecto de baseline fijado con tolerancia.
- [ ] C43.4: Detectar errores JS, accesibilidad básica y enlaces rotos controlados.
- [ ] C43.5: Corregir defecto en fixture y demostrar que QA cambia de FAIL a PASS.

### C44 · INTELLIGENCE — Modelo visual ligero

- [ ] C44.1: Comparar OCR/DOM y VLM en corpus sintético etiquetado.
- [ ] C44.2: Medir exactitud por tipo de hallazgo y falsos positivos con referencia humana.
- [ ] C44.3: Medir RAM, latencia y temperatura en perfil ThinkPad y HP compatible.
- [ ] C44.4: Una salida incierta indica incertidumbre y remite a evidencia, no inventa.
- [ ] C44.5: Si VLM no cumple presupuesto o calidad, usar OCR/DOM o análisis remoto consentido.

### C45 · PIPELINE-DISTRIBUTED — Orquestación entre equipos y agentes

- [ ] C45.1: Dos workers toman trabajos distintos con lease/identificador de generación.
- [ ] C45.2: Un worker caído pierde lease y la reasignación no duplica efectos.
- [ ] C45.3: Una dependencia sólo se abre tras resultado aceptado y verificable.
- [ ] C45.4: Control de concurrencia y prioridades respeta recursos y cancelación.
- [ ] C45.5: Una verificación independiente rechaza resultado incorrecto y genera revisión trazable.

### C46 · OBSERVATORY — Observatorio móvil

- [ ] C46.1: Vista móvil muestra equipos, trabajos y última actividad con hora y zona.
- [ ] C46.2: Estado atrasado se distingue de conectado; no se inventa progreso.
- [ ] C46.3: Autenticación impide acceso de terceros a informes y capturas.
- [ ] C46.4: Abrir evidencia, confirmar revisión y cancelar una tarea permitida funcionan.
- [ ] C46.5: Probar 360 px, escritorio, navegación accesible y pérdida de conectividad.

### C47 · ARTIFACTS — Transporte de archivos y ciclo de vida

- [ ] C47.1: Cada archivo tiene ID, tipo, tamaño, hash, visibilidad y política de retención.
- [ ] C47.2: Subida interrumpida se reanuda o falla sin publicar archivo incompleto.
- [ ] C47.3: Cuotas y tamaños máximos impiden saturar proveedor o disco.
- [ ] C47.4: ACK y TTL limpian sólo los objetos autorizados según política.
- [ ] C47.5: Verificar descarga posterior y límites reales de eliminación, cachés y backups del proveedor.

### C48 · PORTABILITY — Costos, dependencia y salida del proveedor

- [ ] C48.1: Inventariar servicios, límites y costos actuales sin suscripciones añadidas.
- [ ] C48.2: Simular cuota o indisponibilidad GitHub y aplicar backoff/fallback local.
- [ ] C48.3: Exportar cola, resultados y manifiestos en formato abierto.
- [ ] C48.4: Probar adaptador de transporte alternativo con los mismos contratos.
- [ ] C48.5: Documentar recuperación sin proveedor y no prometer gratuidad eterna de terceros.

### C49 · SOAK — Resistencia y mantenimiento

- [ ] C49.1: Ejecutar 24 h de cola sintética con métricas y cero efectos duplicados.
- [ ] C49.2: Simular reinicios, suspensión, red intermitente y límites de API.
- [ ] C49.3: Medir CPU/RAM/espacio en reposo y bajo carga contra presupuesto fijado.
- [ ] C49.4: Verificar rotación de registros y alertas de fallos sin crecimiento ilimitado.
- [ ] C49.5: Probar actualización de dependencias, regresiones y restauración de versión previa.

### C50 · FINAL — Liberación y reconstrucción completa

- [ ] C50.1: Puertas anteriores aprobadas con evidencia de VM y hardware, no sólo unit tests.
- [ ] C50.2: Respaldos reales verificados y restauración de muestra antes de autorizar borrado.
- [ ] C50.3: Instalar una computadora por vez usando mismo bootstrap y registrar intervenciones humanas.
- [ ] C50.4: Recuperar entorno y completar ciclo celular→tarea→ejecución→evidencia→QA→ACK sin tocar laptop.
- [ ] C50.5: Entregar runbook de emergencia, inventario, versiones y limitaciones; aprobación final explícita.

## Meta de operación

Cero intervención humana por tarea cotidiana preautorizada; vinculación inicial por dispositivo y autorización explícita para operaciones destructivas o sensibles. El medio de arranque permanece estable entre actualizaciones compatibles. El agente publica sólo evidencia privada autorizada. En caso de fallos, se conserva evidencia y se detiene la promoción; no se solicita al usuario repetir pruebas sin diagnóstico. La matriz JSON es especificación de pruebas, no código ejecutable.
