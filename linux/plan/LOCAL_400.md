# PROMETEO LOCAL R5 · PLAN-400

**Especificación previa a fabricación. No ejecutada.**

{"criteria":80,"checks":400,"retained":195,"revised":155,"additional":50,"method_controls":2000}

## Decisiones

- GitHub público es distribución opcional del paquete fijado y verificable, nunca identidad, buzón, sincronización, control, autoridad de firma o dependencia del núcleo. Archivo local equivalente por LAN/USB. No consultar INBOX/RESULTS ni administrar deploy keys. No borrar repositorios existentes.
- ChatGPT se usa voluntariamente como interlocutor externo; importar paquetes declarativos como datos no confiables y copiar informes revisados. No ejecutar texto pegado como shell. No prometer entrega automática ni privacidad exclusivamente local después de pegar datos en el chat.
- Operador confirma lote y hash exacto una vez; sólo operaciones preautorizadas, recursos acotados y efectos visibles. Administración, permisos nuevos, firmware, instalación privilegiada y borrado fuera del flujo automático.
- Prioridad localhost: panel local con autenticación adecuada. Acceso Android por LAN sólo tras establecer confianza y sesión autenticada; nunca exponer panel público ni omitir verificación TLS. Fallback portátil por archivo/USB o localhost. QR local de incorporación sigue siendo opcional, no QR de deploy keys.
- Reutilizar R4 TLS/SQLite/leases e invitaciones tras revalidar; no asumir integración de R3/R4 por tests aislados. Retirar enlace externo histórico de forma reversible y selectiva. No borrar gh ni claves ajenas, no tocar repositorios existentes.
- Software libre verificable, licencias y fuente. Firmware no libre opcional sólo con información y autorización. Dependencias de distribución/actualización documentadas y paquete offline compatible; no declarar independencia si necesita descarga durante prueba offline.
- El primer paso humano objetivo es un comando de piloto local acumulativo. No dar comando nuevo antes de que pruebas previas pertinentes estén ejecutadas; preservar Debian, Sway/GNOME, perfiles, vault y pendrive de respaldo.
- Pendrive universal compatible: modo probar por defecto, incorporar Linux existente, recuperar, instalar opcional con destino y respaldo verificado. No prometer arranque en toda arquitectura; inventariar HP y ThinkPad reales.

## Secuencia de fabricación

- **G0**: Recuperar fuentes y evidencia R4/R3/V10, inventario de unidades, contratos, licencias, política y presupuesto; preservar historial. Escribir tests antes de módulo; probar rojo/verde y controles negativos.
- **G1**: Construir importador, aprobación de lote, exportación y cola local. Probar con datos sintéticos, sin red externa, usuario normal, reinicios, replays, cuotas y secretos señuelo.
- **G2**: Integrar TLS local y dos nodos de laboratorio, tareas limitadas, leases, diagnóstico V10 acotado, QA sintético; probar desconexiones, revocación, recuperación y lote de veinte trabajos. Integrar panel localhost y control móvil seguro o fallback.
- **G3**: Preparar migración reversible R4/R4a/V10, desactivar sólo servicios externos identificados, instalación idempotente, fuente/paquete verificable y offline. Validar piloto en entorno limpio y simulado existente; no afirmar VM si no disponible. Publicar candidato sólo con evidencia, diferenciar piloto de release estable.
- **H1**: Primera acción humana agrupada: ejecutar un comando del candidato en ThinkPad y aceptar dependencias/cambios visibles necesarios. Si se ofrece diagnóstico, autorización local. No tokens, QR GitHub, repositorios o reinstalación.
- **G4**: Verificar retorno manual real, importar lote de diagnóstico V10 y recoger informe acotado, reparar fase demostrada. Ejecutar VM desechable hasta primer arranque desde disco si infraestructura disponible; detectar bloqueo real.
- **G5**: Preparar incorporación HP sin borrar. H2: encender, conectar a LAN, iniciar paquete o USB compatible y aprobar identidad local. Inventariar arquitectura, rendimiento y periféricos reales; perfil ligero y trabajo distribuido.
- **G6**: Integrar QA/DOM/OCR, evidencias privadas, cache, failover, actualizaciones locales firmadas, panel y controles de recursos. Comparar regresiones y ejecutar 24 h reales sin falsificar duración.
- **G7**: H3: seleccionar disco de respaldo independiente, configurar clave local y autorizar datos concretos. Probar Restic, restauración de muestra real, perfil aislado y sincronización selectiva. No confundir sync y backup.
- **G8**: Fabricar y probar USB universal en VM BIOS/UEFI, dos releases, modo temporal no destructivo, recuperación offline, arranque desde disco y seguridad. H4 opcional: instalación física sólo si necesaria tras copia/restauración y confirmación exacta del disco.
- **G9**: Demostración C70/C80 con Internet bloqueado, lote manual y 20 trabajos sin pasos por tarea, recuperación coordinador, auditoría de licencias y recursos, documentación final. No declarar listo con pruebas bloqueadas.

## Método de prueba

Cada requisito tiene cinco controles: positivo, negativo específico, repetición, interrupción y evidencia. Los requisitos conservados mantienen su ficha previa salvo revisión explícita. No equivalen a 2.000 scripts ejecutados. Cada fallo afecta diseño; no se promueve una función sin prueba pertinente. Evidencia por entorno, commit, inicio, duración, esperado/observado, hash y estado. La prueba física no se sustituye por mock.

## 400 pruebas de aceptación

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

### C06 · LINK — Admisión de tareas local y por paquete manual

Fixture: cola local, dos nodos y paquete sintético.

- [ ] C06.1: Una propuesta importada contiene esquema, ID, destino, operación, argumentos y vencimiento; validar tamaño antes de admitir. **Negativo:** omitir campo obligatorio o exceder tamaño.
- [ ] C06.2: La vista previa muestra cada operación, destino, límite y efecto; confirmación local explícita antes de admitir propuestas del chat. **Negativo:** admitir antes de confirmar o cambiar contenido tras vista previa.
- [ ] C06.3: Una vez aprobado el lote, cada tarea llega al nodo correcto dentro del intervalo medido sin interacción por tarea. **Negativo:** retrasar o perder entrega interna.
- [ ] C06.4: Tarea dirigida a nodo distinto no se ejecuta en el nodo actual. **Negativo:** entregar a destinatario incorrecto.
- [ ] C06.5: JSON malformado o tipo no permitido se rechaza sin ejecutar texto como shell. **Negativo:** usar eval o ejecutar propuesta inválida.

### C07 · EXEC — Ejecutar automáticamente

- [ ] C07.1: Una tarea de diagnóstico permitida se ejecuta sin teclado.
- [ ] C07.2: Una tarea de laboratorio usa un entorno aislado.
- [ ] C07.3: El código de salida y duración quedan registrados.
- [ ] C07.4: Un fallo del ejecutor produce FAILED, no OK.
- [ ] C07.5: Una tarea fuera de la política se detiene sin ejecutar ni pedir sudo automáticamente.

### C08 · REPORT — Resultados locales y exportación manual

Fixture: resultado ficticio y panel local.

- [ ] C08.1: Registrar ID de tarea, nodo seudónimo, versión, inicio/fin, duración y motivo de ejecución. **Negativo:** asociar a otro ID u omitir tiempo.
- [ ] C08.2: El resultado aparece en el panel local; exportar un lote revisable en un clic, sin red externa. **Negativo:** exigir subida remota para visualizar.
- [ ] C08.3: Previsualizar contenido y destinatario; exportación a ChatGPT sólo por decisión explícita del operador. **Negativo:** copiar o transmitir sin confirmación.
- [ ] C08.4: Salida limitada a campos permitidos; excluir secretos señuelo, rutas personales y contenido crudo de logs. **Negativo:** incluir token ficticio o salida ilimitada.
- [ ] C08.5: Copiar/exportar dos veces conserva identificador y hash; no declara entregado o leído sin recibo correspondiente. **Negativo:** generar otro ID o marcar recibido por copiar.

### C09 · LINK — Evitar duplicados

- [ ] C09.1: Publicar dos veces el mismo ID no ejecuta dos veces.
- [ ] C09.2: Reiniciar después de aceptar no crea una segunda ejecución.
- [ ] C09.3: Reusar ID con contenido distinto se rechaza.
- [ ] C09.4: Un resultado retransmitido conserva su identificador.
- [ ] C09.5: Una tarea no idempotente interrumpida queda en revisión, no se reejecuta a ciegas.

### C10 · LINK — Operación sin Internet

Fixture: red externa bloqueada, LAN disponible o ausente.

- [ ] C10.1: Sin acceso a Internet arranca CORE y ejecuta tarea local autorizada. **Negativo:** bloquear inicio por falta de Internet.
- [ ] C10.2: Corte de LAN durante ejecución conserva resultado local y estado real. **Negativo:** perder resultado por desconexión.
- [ ] C10.3: Restaurar LAN reenvía resultado interno pendiente con mismo ID. **Negativo:** duplicar resultado al reconectar.
- [ ] C10.4: Errores de transferencia local respetan timeout, backoff y límite de intentos. **Negativo:** reintentar en bucle sin espera.
- [ ] C10.5: Cuotas de cola y artefactos funcionan también sin proveedor remoto. **Negativo:** aceptar cola ilimitada.

### C11 · SECURITY — Órdenes externas como datos, no autoridad

Fixture: texto pegado no confiable y operador autenticado.

- [ ] C11.1: Texto de terceros, comentarios, archivos y URLs no activan tareas por sí solos. **Negativo:** leer un comentario y ejecutarlo.
- [ ] C11.2: Incluso paquete escrito por ChatGPT exige validación local y aprobación del lote; operación sensible no admitida por ese flujo. **Negativo:** interpretar origen declarado como autorización.
- [ ] C11.3: Worker con permiso de resultados no puede emitir órdenes ni aprobar paquetes. **Negativo:** aceptar orden firmada por rol worker.
- [ ] C11.4: Replay vencido o ya ejecutado se rechaza. **Negativo:** omitir expiración o deduplicación.
- [ ] C11.5: Modificar destino, parámetros o contenido entre vista previa y aceptación invalida la confirmación. **Negativo:** cambiar argumentos después de confirmar.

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

### C14 · AUTH — Revocación de dispositivos propios

Fixture: dos nodos locales con certificados distintos.

- [ ] C14.1: Revocar un nodo impide nuevas tareas y conexiones autorizadas en coordinador y pares conectados. **Negativo:** ignorar lista de revocación.
- [ ] C14.2: Resultado tardío de nodo revocado o lease vencido se rechaza. **Negativo:** aceptar resultado obsoleto.
- [ ] C14.3: Probar revocación real en dos procesos TLS y después entre laptops; no depender de una cuenta externa. **Negativo:** consultar proveedor para decidir revocación.
- [ ] C14.4: El segundo nodo conserva acceso; revocar coordinador exige recuperación autorizada y no habilita otro automáticamente. **Negativo:** revocar toda la flota o promover sin permiso.
- [ ] C14.5: Nodo offline no recibe revocación hasta reconectar; expirar autorización y exigir identidad nueva o recuperación autenticada. **Negativo:** afirmar revocación instantánea offline.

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

### C17 · PERSISTENCE — Recuperación de red local

Fixture: dos procesos y red LAN simulada.

- [ ] C17.1: Arranque sin LAN muestra OFFLINE para pares, sin bloquear panel ni trabajo local. **Negativo:** mostrar pares ONLINE sin contacto.
- [ ] C17.2: Restaurar conexión LAN permite reanudar transferencia sin repetir incorporación. **Negativo:** exigir reemparejar al reconectar.
- [ ] C17.3: Cambio de IP/DHCP conserva identidad basada en certificado, no en dirección. **Negativo:** identificar únicamente por IP.
- [ ] C17.4: Desfase de reloj no admite tareas vencidas; documentar necesidad de hora válida para TLS. **Negativo:** ignorar caducidad por desfase.
- [ ] C17.5: Reintentos respetan presupuesto local de CPU/red y backoff. **Negativo:** hacer polling continuo sin límite.

### C18 · AUTH — Rotación de identidad local sin proveedores

Fixture: CA local y dos nodos de laboratorio.

- [ ] C18.1: Renovar certificado local antes de vencer con política autorizada; no requiere GitHub. **Negativo:** exigir token externo.
- [ ] C18.2: Rotar clave mediante prueba de posesión y escritura atómica. **Negativo:** emitir certificado sin prueba de posesión.
- [ ] C18.3: Dos rotaciones simultáneas no crean identidades activas ambiguas. **Negativo:** admitir dos generaciones no autorizadas.
- [ ] C18.4: Clave vencida o revocada produce REPAIR_REQUIRED; no rebajar validación TLS. **Negativo:** aceptar certificado vencido.
- [ ] C18.5: Recuperar clave de autoridad con copia cifrada y aprobación local; probar revocación de la anterior. **Negativo:** restaurar raíz no autorizada o sin prueba.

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

### C23 · STORAGE — Guardar y consultar evidencias privadas localmente

Fixture: capturas sintéticas y almacén local.

- [ ] C23.1: Captura autorizada se guarda en almacén local de permisos mínimos, nunca en repositorio público. **Negativo:** publicar artefacto automáticamente.
- [ ] C23.2: El controlador local lee la evidencia y verifica SHA-256. **Negativo:** aceptar archivo distinto.
- [ ] C23.3: Nodo o sesión sin rol de lectura no obtiene evidencia. **Negativo:** permitir lectura anónima.
- [ ] C23.4: Cuota impide capturas o archivos excesivos; error conserva artefactos válidos. **Negativo:** admitir archivo enorme sin límite.
- [ ] C23.5: Estado distingue guardado, exportado y recibido; ninguna transmisión a ChatGPT es implícita. **Negativo:** marcar recibido sólo por guardar.

### C24 · CLEAN — Confirmación local y limpieza de evidencia

Fixture: artefactos sintéticos y ACKs de laboratorio.

- [ ] C24.1: ACK autorizado identifica resultado y hash exactos. **Negativo:** usar ACK de otro resultado.
- [ ] C24.2: ACK incorrecto, expirado o no autorizado no borra evidencia. **Negativo:** aceptar confirmación ajena.
- [ ] C24.3: Evidencia pendiente permanece según retención definida; avisar antes de vencer. **Negativo:** borrar pendiente sin política.
- [ ] C24.4: Limpieza afecta sólo rutas registradas dentro del almacén; rechazar traversal y symlinks. **Negativo:** seguir symlink hacia documento ajeno.
- [ ] C24.5: Comprobante distingue borrado lógico local, copias de respaldo y copias compartidas manualmente. **Negativo:** prometer eliminación de copias externas.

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

### C27 · FLEET — Dos dispositivos independientes

Fixture: dos nodos con claves propias y mismo hostname simulado.

- [ ] C27.1: Dos equipos generan identidad distinta, sin cuenta ni token externo. **Negativo:** compartir clave privada.
- [ ] C27.2: Tarea individual llega exclusivamente al destinatario autorizado. **Negativo:** enviar a otro equipo.
- [ ] C27.3: Tarea de grupo se ejecuta una vez por nodo permitido. **Negativo:** duplicar tarea colectiva.
- [ ] C27.4: Revocar uno no invalida el otro; verificar con TLS real y después LAN física. **Negativo:** revocar ambos equipos.
- [ ] C27.5: Resultados distinguen identidad criptográfica incluso con hostname idéntico. **Negativo:** correlacionar sólo por hostname.

### C28 · BOOT — Compatibilidad del pendrive y distribución local

Fixture: ISO/USB de laboratorio, VM BIOS y UEFI.

- [ ] C28.1: Arranque BIOS y UEFI compatible probado hasta modo operativo, no sólo captura. **Negativo:** considerar menú de arranque como prueba completa.
- [ ] C28.2: Bootstrap acepta paquete compatible verificado desde USB o nodo LAN, sin GitHub. **Negativo:** requerir GitHub para bootstrap.
- [ ] C28.3: Sin Internet ni LAN ofrece arranque o recuperación con paquete incluido. **Negativo:** bloquear modo offline.
- [ ] C28.4: Cambio de tema o módulo compatible no exige regrabar medio. **Negativo:** regrabar por actualización de tema.
- [ ] C28.5: Versión de bootstrap incompatible rechaza release y conserva arranque anterior. **Negativo:** activar release incompatible.

### C29 · RECOVERY — Recuperación y desinstalación

- [ ] C29.1: Desactivar Link detiene temporizadores y nuevas tareas.
- [ ] C29.2: Retirar credenciales y revocar acceso no borra documentos.
- [ ] C29.3: Restaurar configuración anterior recupera el escritorio.
- [ ] C29.4: Instalación parcialmente fallida puede repararse desde el instalador.
- [ ] C29.5: Desinstalación deja sólo los datos elegidos y documenta componentes restantes.

### C30 · AUTH-ARCH — Arquitectura sin proveedor externo obligatorio

Fixture: dos nodos LAN y medio offline.

- [ ] C30.1: Dos nodos funcionan con DNS externo e Internet bloqueados, sin OAuth, App, PAT ni deploy keys. **Negativo:** obligar a iniciar sesión externa.
- [ ] C30.2: Ejecutor y panel sólo necesitan almacenamiento propio; no hacen peticiones a API de GitHub. **Negativo:** añadir polling externo oculto.
- [ ] C30.3: Identidad por nodo se genera localmente; sólo material público se exporta para incorporación. **Negativo:** exportar clave privada.
- [ ] C30.4: Importar órdenes manualmente y devolver informe no requiere cuenta de repositorio. **Negativo:** exigir token para importar o exportar.
- [ ] C30.5: Separar autoridad de releases, aprobación de tareas y roles de nodos; enlace de descarga no confiere autorización. **Negativo:** confiar en URL o repositorio como firma.

### C31 · CORE — Contratos y versiones de módulos

- [ ] C31.1: Todos los módulos validan el mismo esquema versionado de tareas y resultados.
- [ ] C31.2: Campos desconocidos sensibles se rechazan; migración de esquemas está probada.
- [ ] C31.3: Dependencia incompatible se detecta antes de instalar.
- [ ] C31.4: Un módulo nuevo se agrega sin recompilar ISO ni romper los anteriores.
- [ ] C31.5: Inventario y manifiesto fijan versiones, dependencias, licencias y hashes.

### C32 · RELEASE — Construcción y verificación de releases locales

Fixture: fuente fijada, manifiesto y raíz local de laboratorio.

- [ ] C32.1: Compilar desde fuente archivada produce manifiesto reproducible o explica diferencias. **Negativo:** omitir dependencia o fuente reproducible.
- [ ] C32.2: Entregar huella de bootstrap por canal confiable; clave raíz local no se toma de contenido mutable descargado. **Negativo:** aceptar raíz nueva de misma descarga.
- [ ] C32.3: Verificar firma autorizada, versión y hashes antes de activar componentes. **Negativo:** activar paquete modificado.
- [ ] C32.4: Rotar/revocar clave de autoridad mediante aprobación local y recuperación probada. **Negativo:** rotar sin autoridad.
- [ ] C32.5: Escaneo de dependencias, licencias, secretos, rollback y evidencia bloquean promoción si fallan. **Negativo:** promover a estable con hallazgo crítico.

### C33 · BOOTSTRAP — Pendrive mínimo con recuperación offline

Fixture: ISO Debian auténtica y dos releases locales.

- [ ] C33.1: Verificar firma oficial Debian y hash del medio de origen antes de derivarlo. **Negativo:** usar ISO no autenticada.
- [ ] C33.2: Bootstrap admite sólo paquetes firmados compatibles desde USB o LAN. **Negativo:** instalar descarga sin firma.
- [ ] C33.3: Probar dos releases compatibles con exactamente el mismo medio, conservando copia offline. **Negativo:** exigir regrabar por cada release.
- [ ] C33.4: Pérdida de red o archivo corrupto mantiene versión conocida y permite fuente local alternativa. **Negativo:** activar archivo parcial.
- [ ] C33.5: Modo recuperar no solicita cuenta externa ni escribe discos sin confirmación. **Negativo:** borrar o formatear automáticamente.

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

### C39 · IDENTITY — Perfil personal exclusivamente local

Fixture: perfil Firefox ficticio, luego muestra real autorizada.

- [ ] C39.1: Exportar perfil cerrado a bóveda cifrada local; ningún archivo de sesión sale a terceros. **Negativo:** enviar cookies a servicio externo.
- [ ] C39.2: Restaurar en perfil separado preservando original. **Negativo:** sobrescribir perfil activo.
- [ ] C39.3: Marcadores, extensiones y preferencias coinciden en versiones compatibles. **Negativo:** declarar equivalencia sin comprobar.
- [ ] C39.4: Contraseñas y sesiones se comprueban localmente; reautenticación cuando haga falta. **Negativo:** exponer secretos o prometer sesión permanente.
- [ ] C39.5: Clave incorrecta o recuperación interrumpida no altera original. **Negativo:** escribir antes de descifrar y validar.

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

### C47 · ARTIFACTS — Artefactos, transporte local y ciclo de vida

Fixture: archivos sintéticos y almacén de cuota acotada.

- [ ] C47.1: Cada archivo registra ID, tipo, tamaño, hash, visibilidad y retención. **Negativo:** omitir hash o visibilidad.
- [ ] C47.2: Transferencia LAN/USB interrumpida reintenta o falla sin activar archivo incompleto. **Negativo:** publicar fragmento parcial.
- [ ] C47.3: Cuotas limitan uso de disco y red sin necesitar proveedor. **Negativo:** ignorar cuota.
- [ ] C47.4: ACK y TTL limpian únicamente objetos registrados con política válida. **Negativo:** borrar ruta no registrada.
- [ ] C47.5: Verificar copia posterior y límites de borrado de respaldos y exportaciones manuales. **Negativo:** afirmar eliminación de copias no controladas.

### C48 · PORTABILITY — Independencia y costos propios

Fixture: instalación local con red externa bloqueada.

- [ ] C48.1: Inventario incluye licencias, dependencias, almacenamiento, electricidad y red, sin suscripción obligatoria. **Negativo:** ocultar dependencia SaaS.
- [ ] C48.2: Bloquear GitHub y servicios externos no impide ejecutar, administrar ni recuperar desde copia local. **Negativo:** apagar núcleo por ausencia de GitHub.
- [ ] C48.3: Exportar cola, resultados, manifiestos y configuraciones en formatos abiertos. **Negativo:** exportar sólo formato propietario.
- [ ] C48.4: Recuperar con archivo local y LAN usando mismo contrato, sin cuenta de terceros. **Negativo:** necesitar API externa para reconstruir.
- [ ] C48.5: Documentar hardware, costos y limitaciones reales del entorno local; no prometer costo cero. **Negativo:** ocultar costos o dependencias.

### C49 · SOAK — Resistencia y mantenimiento local

Fixture: flota de laboratorio, 24 horas reales.

- [ ] C49.1: Ejecutar 24 h de cola sintética y medir duplicados, fallos y disponibilidad. **Negativo:** acortar soak y declararlo 24 h.
- [ ] C49.2: Inyectar reinicios, suspensión y LAN intermitente, sin dependencia de API externa. **Negativo:** ignorar interrupciones.
- [ ] C49.3: Medir CPU/RAM/disco en reposo y carga por perfil de equipo. **Negativo:** omitir presupuesto de recursos.
- [ ] C49.4: Rotación de logs y límites de espacio evitan crecimiento ilimitado. **Negativo:** dejar logs sin cuota.
- [ ] C49.5: Probar actualización local de dependencias, regresiones y recuperación de versión anterior. **Negativo:** promover actualización sin regresión.

### C50 · FINAL — Liberación y reconstrucción local completa

Fixture: VM, dos equipos físicos, copia externa y operador.

- [ ] C50.1: Puertas previas aprobadas con evidencia VM/hardware y revisión independiente, no sólo unit tests. **Negativo:** promover sólo por unit tests.
- [ ] C50.2: Respaldos reales verificados y muestra restaurada antes de cualquier borrado. **Negativo:** autorizar borrado sin restaurar.
- [ ] C50.3: Incorporar cada equipo con el mismo bootstrap compatible, sin reinstalar si innecesario; medir acciones. **Negativo:** forzar reinstalación para incorporar.
- [ ] C50.4: Ciclo manual ChatGPT→lote aprobado→ejecución LAN→informe revisado→copia a chat→ACK local se completa sin cuenta GitHub. **Negativo:** declarar entrega automática inexistente.
- [ ] C50.5: Entregar recuperación offline, inventario, versiones, limitaciones y aprobación final explícita. **Negativo:** ocultar límites o dependencia externa.

### C51 · TRUST — Raíz de confianza propia y segura

Fixture: CA, claves de release y roles separados.

- [ ] C51.1: Usar biblioteca criptográfica mantenida y protocolo estándar. **Negativo:** inventar criptografía.
- [ ] C51.2: Anclar confianza inicial por huella verificada; distinguir hash de descarga de firma de autoridad. **Negativo:** tomar raíz del contenido mutable.
- [ ] C51.3: Crear claves privadas localmente y copia cifrada recuperable bajo control del operador. **Negativo:** exportar clave privada sin cifrar.
- [ ] C51.4: Separar aprobación de tareas, firma de releases e identidad de nodos. **Negativo:** usar clave de worker como autoridad.
- [ ] C51.5: Rechazar paquete firmado por rol incorrecto incluso con firma criptográficamente válida. **Negativo:** aceptar cualquier firma válida.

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

### C55 · ENROLL — Incorporación de otro equipo desde red local

Fixture: nodo A administrador y B/C no aprobados.

- [ ] C55.1: A ofrece incorporar B mediante invitación local pública y comprobación de huella. **Negativo:** aceptar huella no confirmada.
- [ ] C55.2: B prueba posesión de clave y obtiene rol mínimo; descubrimiento no confiere confianza. **Negativo:** aprobar por nombre de red.
- [ ] C55.3: Worker sin rol administrativo no puede incorporar C. **Negativo:** permitir al worker aprobar.
- [ ] C55.4: Invitación de un solo uso, vencimiento y límite de intentos verificados. **Negativo:** reutilizar invitación.
- [ ] C55.5: B ejecuta primera tarea y conserva identidad tras reinicio sin cuenta, token ni permiso de repositorio. **Negativo:** exigir credencial externa para B.

### C56 · LAN — Transporte local autenticado

- [ ] C56.1: Autenticación mutua con identidades aprobadas sobre canal cifrado estándar.
- [ ] C56.2: Transferir tarea y resultado entre dos nodos sin Internet y validar hashes.
- [ ] C56.3: MITM, certificado extraño, replay y tráfico no autenticado rechazados.
- [ ] C56.4: Escuchar sólo en LAN autorizada y limitar firewall; no habilitar puertos públicos ni UPnP.
- [ ] C56.5: Desconectar y reconectar conserva cola sin duplicar efectos.

### C57 · EXCHANGE — Intercambio con ChatGPT mediante copiar y pegar

Fixture: texto JSON sintético, navegador local y chat manual.

- [ ] C57.1: Panel permite pegar paquete de tareas sin acceso a ChatGPT ni GitHub desde el programa. **Negativo:** requerir API o sesión externa.
- [ ] C57.2: Antes de confirmar, mostrar cantidad, operaciones, destino, límites y efectos; texto no se ejecuta. **Negativo:** admitir lote sin vista previa.
- [ ] C57.3: Confirmación local vincula hash exacto del lote y autoriza sólo operaciones acotadas. **Negativo:** alterar lote después de aprobar.
- [ ] C57.4: Informe resumido se previsualiza y copia explícitamente; ningún dato personal sale por defecto. **Negativo:** subir o copiar secreto sin revisión.
- [ ] C57.5: Con ChatGPT ausente la flota sigue funcionando; estado distingue preparado, aprobado, ejecutado, exportado y ACK. **Negativo:** bloquear ejecución local esperando chat.

### C58 · RETIRE — Retirar enlace externo R2/R3/R4a sin pérdida de datos

Fixture: HOME sintético con timers, claves R4 y repos ajenos.

- [ ] C58.1: Inventariar únicamente rutas, unidades y procesos identificados de Prometeo; no leer credenciales ajenas. **Negativo:** buscar o volcar tokens del usuario.
- [ ] C58.2: Deshabilitar sólo temporizadores/servicios obsoletos conocidos, con registro y rollback; no quitar Git normal. **Negativo:** deshabilitar servicio no relacionado.
- [ ] C58.3: Conservar claves R4 sin usarlas; ofrecer eliminación separada confirmada si corresponde; nunca enviar claves. **Negativo:** borrar o exportar claves automáticamente.
- [ ] C58.4: No crear, modificar ni borrar repositorios privados; estado local no depende de su existencia. **Negativo:** consultar o cambiar INBOX/RESULTS al iniciar.
- [ ] C58.5: Repetir migración sin duplicar servicios ni dañar V10, perfil, Sway o vault. **Negativo:** recrear agente antiguo o sobrescribir perfil.

### C59 · TRANSPORT — Transporte local de archivos, LAN y USB

Fixture: tres adaptadores locales y mismo contrato.

- [ ] C59.1: Mismo esquema de tarea/resultado funciona por archivo, texto y LAN autenticada. **Negativo:** usar IDs exclusivos de un adaptador.
- [ ] C59.2: Ejecutar pruebas comunes sobre cada adaptador sin cambiar ejecutor. **Negativo:** omitir controles en adaptador manual.
- [ ] C59.3: No depender de campos de API externa para leases, IDs o evidencias. **Negativo:** usar ID de GitHub como identidad.
- [ ] C59.4: Cambiar adaptador conserva pendientes, resultados y deduplicación. **Negativo:** perder cola al migrar.
- [ ] C59.5: Con LAN caída, modo archivo/USB sigue disponible y el panel informa estado verdadero. **Negativo:** mostrar conexión falsa.

### C60 · MAILBOX — Separación de confianza y admisión local

Fixture: propuesta no confiable, política local y claves por rol.

- [ ] C60.1: El área de importación es inerte; no puede modificar código, política ni raíz de confianza. **Negativo:** permitir overwrite de raíz por archivo importado.
- [ ] C60.2: Sólo tipos preautorizados, esquema estricto, límites, destino y expiración pasan validación. **Negativo:** aceptar parámetros arbitrarios.
- [ ] C60.3: Propuesta externa no puede transformarse en shell, instalación privilegiada o lectura de documentos. **Negativo:** ejecutar texto como comando.
- [ ] C60.4: Nodos verifican firma/identidad del coordinador local y registran hash y decisión de admisión. **Negativo:** aceptar propuesta directa de tercero.
- [ ] C60.5: Ampliación de permisos y releases requieren autorización separada; registrar riesgos residuales y límites. **Negativo:** ampliar alcance por texto pegado.

### C61 · LOCAL-FIRST — Trabajo local y reconciliación

- [ ] C61.1: Completar pipeline local con red externa bloqueada.
- [ ] C61.2: Crear cola local y persistir resultados en reinicio.
- [ ] C61.3: Reconectar y sincronizar pendientes sin cambiar sus identificadores.
- [ ] C61.4: Resolver conflictos y orden causal sin repetir tareas de efecto externo.
- [ ] C61.5: Probar relojes desfasados y evitar prometer consenso distribuido sin autoridad disponible.

### C62 · FAILOVER — Recuperar coordinador local

Fixture: coordinador A, reemplazo B y copia cifrada.

- [ ] C62.1: Respaldar estado, configuración y cola del coordinador sin clonar identidad de worker. **Negativo:** incluir clave de worker en copia compartida.
- [ ] C62.2: Apagar A: trabajo ya autorizado continúa cuando su política lo permite; estado se refleja honestamente. **Negativo:** declarar coordinación activa sin A.
- [ ] C62.3: Promover B mediante autorización y generación nueva; rechazar split-brain. **Negativo:** permitir dos autoridades activas.
- [ ] C62.4: Restaurar leases y recibos sin duplicar efectos; no repetir efectos inciertos a ciegas. **Negativo:** repetir operación no idempotente.
- [ ] C62.5: Medir tiempo y pérdida potencial al recuperar copia verificada sin proveedor externo. **Negativo:** recuperar sin medir datos perdidos.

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

### C65 · CACHE — Distribución local de paquetes y ahorro de recursos

Fixture: dos nodos, USB y cache LAN.

- [ ] C65.1: Paquetes verificados se archivan localmente y reutilizan sin descarga por nodo. **Negativo:** descargar por Internet desde cada nodo.
- [ ] C65.2: Nodo verifica firma y hash aunque reciba de otro equipo. **Negativo:** confiar en cache sin validar.
- [ ] C65.3: Interrumpir transferencia y reintentar sin activar fragmentos. **Negativo:** activar archivo parcial.
- [ ] C65.4: Cuotas y limpieza preservan paquete activo y copia de recuperación. **Negativo:** eliminar versión necesaria para rollback.
- [ ] C65.5: Medir bytes externos e internos y tiempo con dos nodos frente a descarga duplicada. **Negativo:** ocultar tráfico o ahorro no medido.

### C66 · DATA — Bóveda, identidad y datos separados de la flota

- [ ] C66.1: Ningún nodo recibe documentos ni sesiones al incorporarse sólo como worker.
- [ ] C66.2: Seleccionar carpetas autorizadas y cifrar respaldo con Restic; sincronización separada.
- [ ] C66.3: Restaurar entorno personal sólo en equipo expresamente elegido.
- [ ] C66.4: Revocar nodo detiene sincronización futura; documentar imposibilidad de borrar copias ya obtenidas.
- [ ] C66.5: Probar restauración cifrada, conflicto Syncthing y exclusión de perfiles activos con datos sintéticos antes de usar reales.

### C67 · PRIVACY — Privacidad de evidencias y exportación explícita

Fixture: informes sintéticos, señuelos y dos roles locales.

- [ ] C67.1: Canal local autenticado y cifrado protege evidencias en tránsito; almacenamiento sensible según política de cifrado. **Negativo:** enviar evidencia sensible por HTTP abierto.
- [ ] C67.2: Verificar destinatario y hash; rechazar evidencia alterada. **Negativo:** aceptar destinatario o hash distinto.
- [ ] C67.3: Credencial de worker no habilita lectura de evidencias ajenas ni de bóveda. **Negativo:** usar identidad de worker para leer vault.
- [ ] C67.4: Medir exposición local y en exportación al chat: tamaño, hora y contenido; no prometer anonimato. **Negativo:** ocultar metadatos visibles.
- [ ] C67.5: Exportación requiere vista previa y confirmación; una vez pegada en chat es compartida con ese servicio y no puede retirarse desde Prometeo. **Negativo:** afirmar que lo pegado sigue exclusivamente local.

### C68 · OPERATOR — Panel local sencillo en laptop y Android

Fixture: navegador localhost y Android real en LAN autorizada.

- [ ] C68.1: Panel funciona primero en localhost; Android sólo por acceso LAN autenticado con confianza TLS establecida, sin desactivar verificación. **Negativo:** abrir administración HTTP pública o ignorar certificado.
- [ ] C68.2: Mostrar equipos, trabajos, recursos y estado offline con última actividad real. **Negativo:** inventar progreso.
- [ ] C68.3: Aprobar lote, pausar, revocar e incorporar nodo con alcance visible y confirmación. **Negativo:** admitir operación sin permiso.
- [ ] C68.4: Tercero no autorizado no ve datos ni ejecuta acciones; probar CSRF, XSS y sesión vencida. **Negativo:** omitir CSRF o renderizar HTML pegado.
- [ ] C68.5: Sin acceso móvil seguro mantener panel local; no bloquear producto ni abrir Internet para solucionarlo. **Negativo:** hacer obligatorio exponer panel a Internet.

### C69 · FRICTION — Medición de fricción humana por lote

Fixture: registro de acciones y lote de veinte tareas.

- [ ] C69.1: Contar comandos, autorizaciones, contraseñas y cambios de pantalla de primera instalación; objetivo un comando más confirmaciones indispensables. **Negativo:** omitir pasos del conteo.
- [ ] C69.2: Incorporar segundo nodo con permiso local, sin cuenta, claves de repositorio ni token. **Negativo:** pedir deploy key por equipo.
- [ ] C69.3: Aprobar un lote de veinte tareas permitidas y completarlo sin intervención por tarea. **Negativo:** pedir confirmación para cada trabajo.
- [ ] C69.4: Importar dos actualizaciones autorizadas y recuperar una fallida sin repetir instalación; contar acciones reales. **Negativo:** requerir reinstalar por cambio de módulo.
- [ ] C69.5: Medir tiempo y acciones de copiar lote/exportar informe; nunca eliminar confirmación de datos o disco para mejorar métrica. **Negativo:** ocultar pasos o quitar confirmación destructiva.

### C70 · LOCAL-E2E — Demostración integral de soberanía local

Fixture: USB, dos laptops, chat manual y backup verificado.

- [ ] C70.1: Mismo USB incorpora nodo limpio y otro Linux compatible sin borrar datos existentes. **Negativo:** borrar Linux existente para incorporarlo.
- [ ] C70.2: Internet desconectado: ejecutar lote, QA, transferencia, verificación, ACK y restauración local. **Negativo:** necesitar Internet para pipeline.
- [ ] C70.3: Intercambiar lote e informe con chat por copia explícita, sin repositorios privados ni tokens. **Negativo:** declarar conexión automática sin retorno.
- [ ] C70.4: Cambiar transporte LAN a archivo/USB y recuperar coordinador cifrado sin pérdida silenciosa de estado. **Negativo:** perder pendientes o duplicar efectos.
- [ ] C70.5: Aprobar arranque, restauración real, seguridad, rendimiento, licencias y fricción antes de liberar. **Negativo:** liberar sin restauración y hardware.

### C71 · IMPORT — Formato compacto de lotes para copiar y pegar

Fixture: JSON UTF-8 con versión, 20 operaciones permitidas y errores.

- [ ] C71.1: Un único bloque JSON válido puede importarse completo; admitir envoltura de código sólo con parser estricto y sin ejecutar. **Negativo:** interpretar texto Markdown como código.
- [ ] C71.2: Validar esquema, tipos, límites, tamaño UTF-8 y claves duplicadas antes de mostrar vista previa. **Negativo:** aceptar claves duplicadas o JSON enorme.
- [ ] C71.3: Rechazar HTML, comandos, rutas arbitrarias, parámetros desconocidos y URL de red no autorizada. **Negativo:** ejecutar shell o seguir ruta importada.
- [ ] C71.4: Lote inválido es atómico: no agrega subconjunto silencioso; mostrar causa y línea/campo útil. **Negativo:** admitir parcialmente lote inválido.
- [ ] C71.5: Mismo lote normalizado tiene ID/hash estable y no duplica ejecución al pegarlo otra vez. **Negativo:** generar ID nuevo por reimportación.

### C72 · APPROVAL — Aprobación de lote vinculada al contenido

Fixture: operador, vista previa y dos sesiones distintas.

- [ ] C72.1: Mostrar operaciones, cantidades, nodos, recursos y efectos de cada lote antes de confirmar. **Negativo:** ocultar operación dentro de lote.
- [ ] C72.2: Confirmar lote exacto mediante hash y sesión; edición invalida confirmación. **Negativo:** aceptar cambio tras previsualizar.
- [ ] C72.3: Confirmación no concede permisos permanentes ni amplía tipos de operación. **Negativo:** convertir aprobar lote en permiso administrativo.
- [ ] C72.4: Cancelar, caducar sesión o cerrar panel no ejecuta lote pendiente. **Negativo:** ejecutar al cerrar diálogo.
- [ ] C72.5: Lote aprobado persiste con recibo local, fecha y operador; reintento no ejecuta dos veces. **Negativo:** perder recibo o duplicar tarea.

### C73 · EXPORT — Informe de retorno compacto y revisable

Fixture: 20 resultados y señuelos de privacidad.

- [ ] C73.1: Un botón prepara informe completo o resumen acotado con versión, IDs, estado y hashes. **Negativo:** omitir correlación de resultados.
- [ ] C73.2: Identificar truncamiento y fallos; no sustituir evidencia real por resumen inventado. **Negativo:** ocultar error para reportar éxito.
- [ ] C73.3: Excluir claves, cookies, tokens, documentos y contenido crudo no autorizado mediante esquema positivo. **Negativo:** incluir secreto sintético.
- [ ] C73.4: Vista previa y copia explícita; ofrecer archivo local si el portapapeles falla. **Negativo:** enviar por red al pulsar copiar.
- [ ] C73.5: Reimportar recibo/ACK exacto no borra otros resultados ni confunde copiado con recibido. **Negativo:** borrar por ACK de otro lote.

### C74 · MOBILE — Flujo móvil sin instalar aplicación externa

Fixture: Android real, navegador local y red privada.

- [ ] C74.1: Copiar un lote del chat y pegar en panel local desde Android en la misma red autorizada, si TLS de confianza está disponible. **Negativo:** exigir app GitHub o PAT.
- [ ] C74.2: Acceso inicial autentica dispositivo/operador; no permite omitir advertencia TLS como solución permanente. **Negativo:** aceptar certificado desconocido.
- [ ] C74.3: Mostrar vista previa, confirmar lote y copiar informe desde móvil con controles legibles a 360px. **Negativo:** ocultar botón o desbordar pantalla.
- [ ] C74.4: Al salir de LAN, cerrar sesión o vencer credencial, no queda acceso de administración abierto. **Negativo:** mantener sesión accesible públicamente.
- [ ] C74.5: Fallback desde localhost o archivo USB funciona sin móvil; registrar fricción real y pasos necesarios. **Negativo:** hacer obligatorio móvil o servicio externo.

### C75 · AIRGAP — Instalación y prueba sin cuentas ni Internet

Fixture: VM compatible con NIC externa desactivada y paquete completo.

- [ ] C75.1: Desde paquete offline instalar dependencias incluidas y verificadas o informar faltante antes de modificar. **Negativo:** intentar descargar dependencia en secreto.
- [ ] C75.2: Abrir panel, importar lote y ejecutar tarea sintética sin cuenta ni token. **Negativo:** exigir registro externo.
- [ ] C75.3: Transferir informe a otra máquina por LAN aislada o USB elegido. **Negativo:** subir resultado a proveedor.
- [ ] C75.4: Reiniciar y restaurar estado sin conexión externa. **Negativo:** perder cola al reiniciar offline.
- [ ] C75.5: Medir conexiones salientes: ninguna del núcleo a GitHub, telemetría o servicios externos durante prueba; no impedir uso web voluntario separado. **Negativo:** inyectar llamada saliente inadvertida.

### C76 · UPDATE-UX — Distribución por un comando o archivo sin cuenta

Fixture: release pública fijada y copia offline idéntica.

- [ ] C76.1: Página de descarga contiene un único comando vigente que verifica integridad antes de ejecutar como usuario normal. **Negativo:** ejecutar curl pipe shell sin verificación.
- [ ] C76.2: El mismo contenido puede copiarse por USB/LAN e instalarse sin GitHub; dependencias offline inventariadas. **Negativo:** usar URL como dependencia obligatoria.
- [ ] C76.3: Primera confianza se verifica explícitamente; releases siguientes requieren firma local autorizada, no sólo hash del mismo sitio. **Negativo:** confiar automáticamente en código nuevo del repositorio.
- [ ] C76.4: Repetir instalación conserva estado, muestra versión y recupera ante fallo; solicita sudo sólo para dependencias del sistema explícitas. **Negativo:** ejecutar todo como root o sobrescribir datos.
- [ ] C76.5: Modificar un byte, usar release incompatible o cortar descarga impide activar; versión anterior sigue accesible. **Negativo:** activar paquete corrupto.

### C77 · LICENSES — Software libre, inventario y reconstrucción

Fixture: fuentes, licencias SPDX y dependencias fijadas.

- [ ] C77.1: Inventariar núcleo, dependencias, herramientas y firmware opcional con licencia y origen; distinguir libre y no libre. **Negativo:** etiquetar todo como libre sin verificar.
- [ ] C77.2: Núcleo no necesita componente propietario ni SaaS para operaciones locales; ChatGPT es interlocutor opcional externo. **Negativo:** incluir SDK propietario obligatorio.
- [ ] C77.3: Entregar fuente editable, licencia definida para código propio autorizado y atribuciones de terceros. **Negativo:** omitir fuente o avisos de licencia.
- [ ] C77.4: Reconstruir paquete local desde fuente y dependencias archivadas; registrar hashes/diferencias reproducibles. **Negativo:** dependencia no fijada que impide reconstrucción.
- [ ] C77.5: Hardware que necesita firmware no libre se identifica y no se instala silenciosamente; ofrecer perfil compatible o bloqueo informado. **Negativo:** instalar firmware no libre sin informar.

### C78 · CLEAN-MIGRATION — Salida de R4a y recuperación de instalación actual

Fixture: VM con servicios históricos, archivos y configuración V10 sintéticos.

- [ ] C78.1: Detectar versiones R4/R4a, CLI gh y claves sin imprimir secretos; no considerar falta de gh un error. **Negativo:** exigir gh para instalar R5.
- [ ] C78.2: Plan de cambios previo distingue conservar, desactivar y opcionalmente retirar; no borrar datos ni repositorios. **Negativo:** eliminar claves o repositorios sin permiso.
- [ ] C78.3: Desactivar sólo servicios externos de Prometeo confirmados; verificar que no quedan consultas programadas a GitHub. **Negativo:** dejar polling R2 activo o tocar servicios ajenos.
- [ ] C78.4: Instalar R5 dos veces conserva identidad local y datos; rollback restaura configuración sin reactivar conexión externa sin permiso. **Negativo:** duplicar servicios o reactivar enlace antiguo.
- [ ] C78.5: Probar migración sobre ThinkPad real tras piloto; inventario, diagnóstico V10 acotado y panel local verificables. **Negativo:** declarar migración real por prueba en VM.

### C79 · LOCAL-LAB — Diagnóstico y pruebas de instalación desde panel

Fixture: VM desechable y registros V10 sintéticos, luego reales.

- [ ] C79.1: Obtener fase de V10 y resumen técnico acotado mediante operación local consentida; no exportar log crudo. **Negativo:** enviar archivo de log completo.
- [ ] C79.2: Iniciar laboratorio con disco virtual nuevo y sin acceso a disco físico. **Negativo:** pasar disco interno a VM.
- [ ] C79.3: Watchdog mide hitos de instalación, no crecimiento de bytes; guarda captura/serial ante bloqueo. **Negativo:** considerar bytes nuevos como progreso.
- [ ] C79.4: Primer arranque desde disco virtual comprueba cifrado, servicios y tarea de prueba; error de instalación no es éxito. **Negativo:** arrancar otra vez ISO y declarar instalado.
- [ ] C79.5: Mostrar diagnóstico, causa desconocida si no demostrada, tiempos y evidencia exportable revisada. **Negativo:** inventar causa raíz sin evidencia.

### C80 · AUTONOMY — Prueba final sin infraestructura ajena

Fixture: dos nodos físicos compatibles y copia offline verificada.

- [ ] C80.1: Después de descarga inicial, bloquear GitHub/Internet y operar panel, tareas, actualizaciones locales y respaldo. **Negativo:** hacer llamada externa imprescindible.
- [ ] C80.2: Incorporar tercer nodo virtual con mismo paquete sin nueva cuenta ni credencial de proveedor. **Negativo:** pedir cuenta para tercer nodo.
- [ ] C80.3: Un lote de veinte operaciones autorizadas corre y genera informe con una aprobación agrupada; medir número real de acciones. **Negativo:** pedir acción por operación.
- [ ] C80.4: Perder coordinador, reconstruir desde copia propia y recuperar cola, identidad y evidencias bajo autorización. **Negativo:** perder datos o duplicar efectos.
- [ ] C80.5: Operador puede administrar, exportar y reconstruir sin ChatGPT; ninguna función central queda bloqueada por ausencia del chat. **Negativo:** requerir chat para arrancar o recuperar.
