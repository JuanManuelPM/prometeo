# PROMETEO INDEPENDENT · PLAN-350

70 criterios × 5 = 350 pruebas de aceptación. Conserva 210 subpruebas exactas de PLAN-250, revisa 40 (C01–C05, C14, C18, C30) para quitar dependencia OAuth obligatoria y añade 100. El plan anterior queda archivado sin modificar. Ninguna prueba nueva está ejecutada.

## Arquitectura elegida
- Núcleo local primero: identidades por nodo, almacenamiento duradero, cola y contratos propios. Descubrimiento no equivale a confianza. Un nodo nuevo requiere aprobación autenticada local; no credencial GitHub por worker.
- Gateway opcional para ChatGPT: dos repositorios privados dedicados (inbox de propuestas y resultados), claves SSH de despliegue distintas, lectura en inbox y escritura sólo en salida. No se necesita registrar GitHub App ni distribuir PAT. Se requieren permisos de administrador para autorizar claves y crear repositorios si no existen. El conector actual no expone esas operaciones. QR transfiere sólo clave pública; no autoriza automáticamente. La escritura de deploy key es amplia dentro de su repositorio: no reutilizar repositorio de proyectos o datos personales.
- Autoridad de órdenes: el chat publica propuestas en inbox. Gateway valida autenticación del transporte y política local de tipos preautorizados; firma para nodos LAN con clave propia. No confundir permisos GitHub con firma independiente del chat. Si inbox es comprometido, operaciones permitidas podrían abusarse dentro de límites; operaciones sensibles, ampliación de permisos y actualización del núcleo requieren autorización independiente. Raíz de confianza y firmas de release fuera del repositorio mutable. Usar protocolos y librerías criptográficas mantenidas; no inventar criptografía.
- USB: arranque manual en hardware compatible, modo temporal no destructivo, instalación explícita sólo después de respaldo real verificado y elección del disco. Evaluar capacidades reales de HP. USB sin claves privadas compartidas. Dos releases con un mismo medio; modificaciones fundamentales de arranque pueden requerir renovarlo.
- Datos: nodo de trabajo no recibe identidad personal automáticamente. Restic para respaldo y recuperación, Syncthing para carpetas elegidas; evaluar compatibilidad y recursos. Evidencia privada y cifrado para destinatario autorizado, con límites explícitos de descifrado en chat. No servidor público ni costo obligatorio nuevo; operación local sin Internet, ChatGPT remoto necesita transporte accesible.

## Puertas y acciones humanas
G0: recuperar fuente R3, inventario y pruebas anteriores; especificar contratos, amenazas, claves, política, presupuestos de hardware y fricción. G1: fabricar runner, fixtures positivos/negativos, prototipo local con dos nodos y desconexión de Internet; probar incorporación, identidad y revocación, reinstalación/migración y arranque temporal en VM. G2: validar adaptadores local/LAN/GitHub simulado, actualización firmada y restauración de estado, sin usar datos reales. G3: primera intervención agrupada: iniciar paquete en ThinkPad y aprobar raíz/identidad; si se desea chat remoto, crear dos repositorios privados dedicados y autorizar dos claves públicas del gateway desde móvil; sólo si todas las pruebas previas aplicables pasan. No registrar app ni teclear tokens. G4: verificar ciclo real chat→gateway→worker→resultado; recuperar diagnóstico V10 y reparar antes de repetir VM. G5: incorporar HP sin borrado, inventario real; usar entorno temporal si compatible o instalación sólo tras autorización y respaldo. Aprobar identidad del nodo por canal local. G6: módulos productivos, QA, evidencias, panel Android, failover, firmas, actualización y pruebas prolongadas; verificar resultados reales, no simulaciones. G7: respaldo e identidad personal: destino físico, clave privada y restauración de muestra; sincronización selectiva; intervención agrupada. G8: USB universal y prueba de dos releases, BIOS/UEFI, arranque desde disco virtual, seguridad y recuperación de gateway; no degradar seguridad ni regrabar innecesariamente. G9: instalación definitiva opcional por equipo sólo con confirmación de destino y respaldo; C70 y C50 requieren evidencia real; no borrar un Linux existente sólo para demostrar la instalación. G10: operación continua, mantenimiento, rotación y contingencias; medir cero intervención por tarea cotidiana, no prometer cero autorizaciones para siempre.

## Evidencia
Conservar reglas PLAN-250: prueba antes de función; positivo, negativo, repetibilidad, interrupción, evidencia. 350 × 5 = hasta 1750 controles metodológicos, no todos scripts separados. Registrar entorno, commit, resultado esperado/observado, duración, hash y estado. No mezclar mock con hardware ni marcar PASS por salida 0. El transporte externo no garantiza gratuidad perpetua. No ejecutar código arbitrario ni subir datos personales sin autorización.

## Referencias técnicas
- https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys
- https://docs.github.com/en/rest/deploy-keys/deploy-keys
- https://theupdateframework.io/docs/security/
- https://docs.syncthing.net/dev/device-ids.html

## Matriz completa
### C01 · PAIR — Vinculación por QR local

- [ ] C01.1: QR real contiene sólo datos públicos de incorporación, nunca claves privadas ni tokens.
- [ ] C01.2: Android escanea y muestra huella, equipo, duración y permisos sin iniciar sesión en laptop.
- [ ] C01.3: Comparación de código corto autenticado vincula la sesión correcta y rechaza MITM simulado.
- [ ] C01.4: Verificar escaneo en resoluciones reales y con baja luz; alternativa accesible sin teclear claves largas.
- [ ] C01.5: QR vencido o reutilizado no autoriza ningún equipo.

### C02 · PAIR — Autorizar equipo sin cuenta externa en laptop

- [ ] C02.1: Equipo limpio genera identidad local sin cuenta GitHub, OAuth App o PAT.
- [ ] C02.2: Autorización local desde equipo confiable o teléfono sólo incorpora la huella aprobada.
- [ ] C02.3: Mostrar alcance y rol antes de aceptar; denegar por defecto.
- [ ] C02.4: Clave privada permanece en disco protegido; sólo clave pública sale en QR.
- [ ] C02.5: Primera sesión autenticada y tarea permitida funcionan sin una segunda autorización.

### C03 · PAIR — Invitación vencida

- [ ] C03.1: Reloj monotónico simulado alcanza vencimiento y cierra sesión.
- [ ] C03.2: Solicitud vencida queda rechazada en ambos extremos.
- [ ] C03.3: Reutilizar QR o desafío anterior no permite incorporar un equipo.
- [ ] C03.4: Esperas acotadas y límites de intentos protegen recursos.
- [ ] C03.5: Nueva invitación usa desafío nuevo y funciona independientemente.

### C04 · PAIR — Cancelar y reintentar

- [ ] C04.1: Cancelar en equipo solicitante detiene incorporación.
- [ ] C04.2: Rechazar desde dispositivo confiable impide emitir certificado.
- [ ] C04.3: No quedan permisos ni servicios remotos habilitados tras cancelar.
- [ ] C04.4: Reintento genera desafío distinto.
- [ ] C04.5: Reiniciar el equipo no revive una solicitud cancelada.

### C05 · AUTH — Rechazar identidades no autorizadas

- [ ] C05.1: Equipo no registrado falla autenticación mutua.
- [ ] C05.2: Clave desconocida o revocada no puede consultar tareas privadas.
- [ ] C05.3: Cambiar hostname no altera identidad criptográfica.
- [ ] C05.4: Certificado con rol incorrecto no habilita tareas ni acceso a datos.
- [ ] C05.5: Clonar el pendrive no permite hacerse pasar por un equipo aprobado.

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

- [ ] C14.1: Revocar identidad del nodo bloquea nuevas tareas en controlador y pares conectados.
- [ ] C14.2: Rechazar resultados posteriores al vencimiento o revocación efectiva.
- [ ] C14.3: Revocar deploy key del adaptador GitHub impide su acceso; verificar en proveedor real.
- [ ] C14.4: Otro equipo conserva identidad y acceso; un gateway revocado detiene su transporte hasta recuperación.
- [ ] C14.5: Volver a habilitar exige identidad nueva o procedimiento de recuperación autenticado; documentar límites mientras nodo está offline.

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

### C18 · AUTH — Rotación de credenciales sin OAuth obligatorio

- [ ] C18.1: Renovar certificado local antes de vencer sin intervención por cada tarea.
- [ ] C18.2: Rotar clave de dispositivo con prueba de posesión y escritura atómica.
- [ ] C18.3: Dos rotaciones simultáneas no crean identidades activas ambiguas.
- [ ] C18.4: Clave revocada o vencida produce REPAIR_REQUIRED y niega acceso.
- [ ] C18.5: Probar rotación real de deploy key: requiere administrador del repositorio o herramienta autorizada; no prometer automatización sin ese permiso.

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

### C30 · AUTH-ARCH — Arquitectura sin aplicación externa obligatoria

- [ ] C30.1: Dos nodos funcionan sobre LAN aislada sin GitHub, OAuth, PAT ni cuenta externa.
- [ ] C30.2: Adaptador GitHub utiliza inbox privado separado de resultados y deploy keys por repositorio con permisos mínimos verificables.
- [ ] C30.3: Clave pública se transfiere desde QR o archivo; ninguna clave privada se copia al teléfono o a un repositorio.
- [ ] C30.4: Probar identidad, permisos y revocación con proveedor real; si no hay permiso de administrar deploy keys, bloquear activación.
- [ ] C30.5: Autoridad de firma de releases y política de admisión del gateway permanecen separadas de claves de transporte; no confiar en comentarios ni asumir que el chat posee clave de firma.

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

### C51 · TRUST — Raíz de confianza propia y segura

- [ ] C51.1: Usar biblioteca criptográfica mantenida y protocolo estándar, no cifrado inventado.
- [ ] C51.2: Anclar claves públicas de autoridad por medio confiable fuera del repositorio de descarga.
- [ ] C51.3: Crear claves privadas localmente con permisos restrictivos y copia cifrada de recuperación.
- [ ] C51.4: Separar claves de autoridad, distribución, transporte e identidad por nodo.
- [ ] C51.5: Demostrar rechazo de paquete válido criptográficamente pero firmado por rol no autorizado.

### C52 · BOOT-LIVE — Modo incorporación sin instalar ni borrar

- [ ] C52.1: Boot del USB ofrece Probar/incorporar/instalar/recuperar, con prueba no destructiva por defecto.
- [ ] C52.2: Ejecutar live o entorno temporal compatible sin montar discos internos en escritura.
- [ ] C52.3: Inventariar equipo y mostrar recursos; impedir envío de datos personales por defecto.
- [ ] C52.4: Al apagar modo temporal, no quedan servicios persistentes ni secretos en USB.
- [ ] C52.5: Confirmar en VM con discos señuelo que ninguna ruta live modifica disco interno.

### C53 · BOOT-EXISTING — Incorporar un Linux existente

- [ ] C53.1: Detectar distribución, arquitectura y versiones soportadas antes de modificar.
- [ ] C53.2: ThinkPad V10 conserva Debian, vault, Firefox y escritorios anteriores.
- [ ] C53.3: HP existente compatible se incorpora sin reinstalar; si no, ofrecer modo temporal o bloquear.
- [ ] C53.4: Ejecutar dos veces sin duplicar servicios, claves o dependencias.
- [ ] C53.5: Revertir incorporación sin pérdida de archivos ni cambios de firmware.

### C54 · DISCOVERY — Descubrimiento local de nodos

- [ ] C54.1: Descubrir dos nodos en LAN con Internet desconectado.
- [ ] C54.2: Anuncio falso con nombre conocido no autoriza ni recibe datos.
- [ ] C54.3: Probar DHCP cambiante, Ethernet/Wi-Fi y red que bloquea multicast; fallback manual no secreto.
- [ ] C54.4: No anunciar documentos, credenciales ni inventario sensible en broadcast.
- [ ] C54.5: Descubrimiento deshabilitable y restringido a interfaz/red autorizada.

### C55 · ENROLL — Incorporación transitiva desde equipo confiable

- [ ] C55.1: Nodo A aprobado ofrece incorporar B con QR público y comprobación de huella.
- [ ] C55.2: B prueba posesión de clave y obtiene rol mínimo; descubrimiento por sí solo no confiere confianza.
- [ ] C55.3: Worker sin permiso de administración no puede aprobar C.
- [ ] C55.4: Invitación de un solo uso, vencimiento y limitación de intentos verificados.
- [ ] C55.5: B completa primera tarea local sin credenciales GitHub propias; reinicio conserva identidad.

### C56 · LAN — Transporte local autenticado

- [ ] C56.1: Autenticación mutua con identidades aprobadas sobre canal cifrado estándar.
- [ ] C56.2: Transferir tarea y resultado entre dos nodos sin Internet y validar hashes.
- [ ] C56.3: MITM, certificado extraño, replay y tráfico no autenticado rechazados.
- [ ] C56.4: Escuchar sólo en LAN autorizada y limitar firewall; no habilitar puertos públicos ni UPnP.
- [ ] C56.5: Desconectar y reconectar conserva cola sin duplicar efectos.

### C57 · GATEWAY — Gateway de comunicación con ChatGPT

- [ ] C57.1: Gateway único consulta inbox privado con clave de sólo lectura; sin secreto compartido a workers.
- [ ] C57.2: Gateway devuelve resultados usando clave distinta limitada a repositorio de salida.
- [ ] C57.3: Publicación desde conector GitHub se verifica como propuesta autorizada bajo política local, no como firma independiente del chat.
- [ ] C57.4: Compromiso de credencial de resultados no permite modificar inbox ni instalar código.
- [ ] C57.5: Si gateway está apagado, LAN sigue operativa y órdenes externas quedan pendientes con estado verificable.

### C58 · SSH-ENROLL — Activación SSH sin escribir tokens

- [ ] C58.1: Generar dos claves distintas localmente; exportar sólo claves públicas mediante QR o archivo.
- [ ] C58.2: Desde Android autorizar cada deploy key en el repositorio y modo correcto sin transcribir clave privada.
- [ ] C58.3: Verificar huella de host SSH de fuente confiable y rechazar host falso.
- [ ] C58.4: Prueba real: clave inbox no puede escribir; clave salida no puede acceder a inbox ni a repositorios ajenos.
- [ ] C58.5: Revocar y rotar ambas claves con procedimiento documentado; verificar permiso real disponible del controlador.

### C59 · TRANSPORT — Adaptadores de transporte intercambiables

- [ ] C59.1: Mismo esquema de trabajo funciona en adaptadores archivos locales, LAN y GitHub.
- [ ] C59.2: Ejecutar suite de contrato idéntica sobre cada adaptador sin cambiar ejecutor.
- [ ] C59.3: No se depende de campos GitHub para IDs, leases, versiones o evidencias.
- [ ] C59.4: Cambiar adaptador conserva pendientes, resultados y deduplicación.
- [ ] C59.5: Simular caída del proveedor: operación local continúa y el remoto no se declara conectado.

### C60 · MAILBOX — Separación de confianza y autorización de órdenes

- [ ] C60.1: Inbox y resultados aislados; repositorio comprometido no puede alterar raíz de confianza.
- [ ] C60.2: Gateway admite sólo tipos preautorizados, argumentos con esquema estricto, límites, destino y expiración.
- [ ] C60.3: Propuesta de GitHub no puede convertirse en shell arbitrario, actualización privilegiada o acceso personal.
- [ ] C60.4: Firma del gateway para entrega LAN se verifica por nodo; registrar origen y decisión de política.
- [ ] C60.5: Para ampliar permisos o instalar releases, exigir autoridad independiente y aprobación cuando corresponda; documentar daño residual si se compromete inbox.

### C61 · LOCAL-FIRST — Trabajo local y reconciliación

- [ ] C61.1: Completar pipeline local con red externa bloqueada.
- [ ] C61.2: Crear cola local y persistir resultados en reinicio.
- [ ] C61.3: Reconectar y sincronizar pendientes sin cambiar sus identificadores.
- [ ] C61.4: Resolver conflictos y orden causal sin repetir tareas de efecto externo.
- [ ] C61.5: Probar relojes desfasados y evitar prometer consenso distribuido sin autoridad disponible.

### C62 · FAILOVER — Recuperación del coordinador

- [ ] C62.1: Respaldar configuración y estado del gateway cifrados sin clonar identidad de worker.
- [ ] C62.2: Apagar gateway y comprobar que nodos mantienen trabajo local autorizado.
- [ ] C62.3: Promover gateway alternativo mediante autorización y generación nueva; impedir dos coordinadores activos.
- [ ] C62.4: Restaurar cola, leases y recibos sin repetir efectos ya realizados.
- [ ] C62.5: Simular pérdida del equipo primario y recuperar desde copia verificada; registrar tiempo y datos perdidos.

### C63 · RELEASE-TRUST — Actualizaciones seguras de larga duración

- [ ] C63.1: Evaluar e integrar TUF o mecanismo estándar equivalente con metadatos firmados y expiración.
- [ ] C63.2: Bloquear rollback, freeze, mix-and-match y descargas sin límite.
- [ ] C63.3: Instalar sólo releases compatibles con versión de bootstrap, arquitectura y política.
- [ ] C63.4: Probar dos releases con mismo USB y rollback autorizado sin reemplazar raíz de confianza.
- [ ] C63.5: Rotar autoridad raíz mediante procedimiento de confianza y probar recuperación de clave comprometida.

### C64 · FLEET-PROFILES — Perfiles de hardware heterogéneo

- [ ] C64.1: Inventariar arquitectura y firmware reales de HP y ThinkPad, sin asumir amd64 o UEFI.
- [ ] C64.2: Elegir perfil ligero según RAM/CPU/GPU y verificar arranque del perfil.
- [ ] C64.3: Un nodo con pocos recursos rechaza tareas incompatibles y acepta tareas ligeras.
- [ ] C64.4: Medir presupuesto de CPU/RAM/disco, temperatura y batería; pausar trabajo cuando corresponda.
- [ ] C64.5: Incorporar tercer nodo virtual sin modificar código del núcleo ni redistribuir credenciales.

### C65 · CACHE — Distribución local y ahorro de recursos

- [ ] C65.1: Gateway almacena paquetes públicos firmados y los reutiliza entre equipos.
- [ ] C65.2: Nodo verifica firma y hash aun si descarga desde otro nodo.
- [ ] C65.3: Interrumpir transferencia y reanudar o reintentar sin archivo parcial activo.
- [ ] C65.4: Cuotas y limpieza de cache preservan paquetes activos y espacio libre.
- [ ] C65.5: Comparar consumo de red y tiempo en dos equipos frente a descarga independiente.

### C66 · DATA — Bóveda, identidad y datos separados de la flota

- [ ] C66.1: Ningún nodo recibe documentos ni sesiones al incorporarse sólo como worker.
- [ ] C66.2: Seleccionar carpetas autorizadas y cifrar respaldo con Restic; sincronización separada.
- [ ] C66.3: Restaurar entorno personal sólo en equipo expresamente elegido.
- [ ] C66.4: Revocar nodo detiene sincronización futura; documentar imposibilidad de borrar copias ya obtenidas.
- [ ] C66.5: Probar restauración cifrada, conflicto Syncthing y exclusión de perfiles activos con datos sintéticos antes de usar reales.

### C67 · PRIVACY — Evidencia cifrada y metadatos mínimos

- [ ] C67.1: Usar cifrado autenticado estándar para evidencias sensibles entre nodos y controlador local.
- [ ] C67.2: Verificar clave de destinatario y rechazo de evidencia manipulada; no publicar imágenes o logs personales.
- [ ] C67.3: Probar que credenciales de transporte no permiten descifrar evidencia cifrada para otro destinatario.
- [ ] C67.4: Medir exposición residual de metadatos, tamaños y horarios; no prometer anonimato.
- [ ] C67.5: Verificar retención, ACK y descarga con destinatario autorizado; declarar límite si ChatGPT no puede descifrar sin mecanismo autorizado.

### C68 · OPERATOR — Control local desde Android sin app registrada

- [ ] C68.1: Panel local en red autorizada abre en navegador Android con autenticación y huella verificada.
- [ ] C68.2: Mostrar trabajos, equipos, recursos y estado offline sin inventar porcentajes.
- [ ] C68.3: Aprobar incorporación, pausar ejecución y revocar un nodo con confirmaciones claras.
- [ ] C68.4: Tercero sin autorización no puede ver datos ni ejecutar acciones; probar CSRF y sesión vencida.
- [ ] C68.5: Probar ausencia de gateway y acceso local alternativo desde equipo confiable; no abrir administración a Internet.

### C69 · FRICTION — Medir fricción humana real

- [ ] C69.1: Contar comandos, autorizaciones, claves tecleadas y cambios de pantalla en primera instalación.
- [ ] C69.2: Incorporar segundo nodo en LAN sin registrar cuenta ni autorizar deploy key nueva.
- [ ] C69.3: Completar 20 tareas cotidianas preautorizadas con cero interacción física en laptops.
- [ ] C69.4: Ejecutar dos actualizaciones no privilegiadas y una recuperación sin pasos manuales no previstos.
- [ ] C69.5: Registrar tiempos y bloqueos por fase; objetivo no sustituye medición real ni elimina confirmación destructiva.

### C70 · INDEPENDENT-E2E — Demostración integral de independencia

- [ ] C70.1: Desde mismo USB incorporar nodo virtual limpio y un segundo equipo compatible existente, sin borrar datos.
- [ ] C70.2: Con Internet desconectado ejecutar tarea, QA, transferencia, verificación y ACK entre dos nodos.
- [ ] C70.3: Reconectar gateway y completar ciclo ChatGPT→inbox→gateway→worker→resultado privado sin tocar worker.
- [ ] C70.4: Cambiar a adaptador local alternativo y reconstruir gateway desde copia cifrada; verificar revocación y rollback.
- [ ] C70.5: Aprobar arranque, restauración real, seguridad, rendimiento, fricción y documentación antes de declarar producto definitivo.
