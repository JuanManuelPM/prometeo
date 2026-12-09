# Debian + Prometeo · plan maestro de entrega
Fecha 2026-12-08 (Argentina). Extiende, no sustituye, [GATES.md](GATES.md) y [DESIGN-IDENTITY-20261208.md](DESIGN-IDENTITY-20261208.md). Todos los ítems nuevos son PENDIENTES hasta evidencia; PASS puntual no equivale a release. Conservar historial de R4. No escribir hardware ni acceder a datos reales sin autorización separada.

## Experiencia objetivo
Una URL pública permanente y corta, un archivo descargable apropiado para el host, una autorización explícita para preparar el USB; arrancar otro PC compatible, comprobar actualización, elegir inequívocamente disco, autorizar borrado, introducir y confirmar contraseña, instalar sin más preguntas evitables, retirar USB, reiniciar, desbloquear y entrar al escritorio. El comando prometeo ya está instalado, funciona offline. Debian sin branding ajeno; Prometeo sólo aplicación. Configuración pública, identidad privada. Soporte inicial x86_64 BIOS/UEFI/Secure Boot en equipos compatibles; ARM y hosts no Linux no se anuncian sin pruebas.

## Backlog ordenado (con criterio de aceptación)
### A · Recuperar el recorrido real (G01/G04/G05/G06)
- A01 Leer main, ledger y ejecuciones activas; no duplicar. Conservar commit, SHA256 launcher, SHA512 stock/ISO/USB, captura y evidencia.
- A02 Corregir el observador mediante replay de captura original, distinguir error/espera/trabajo y no teclear en pantalla desconocida.
- A03 Completar BIOS exacto, retirar USB, arranque real, LUKS2 de raíz, locale es_AR.UTF-8, latam, zona America/Argentina/Buenos_Aires.
- A04 Integrar guestproof y medio de prueba separado; demostrar sesión normal, primera bienvenida única, reapertura manual, documento único, hash esperado fuera del huésped, dos IDs de arranque y persistencia.
- A05 Repetir las modalidades críticas según G06; registrar fallos sin cambiar candidato activo.
### B · Entrada pública y bootstrap (G02/G03/G13/G14)
- B01 Mantener https://juanmanuelpm.github.io/prometeo/bm/ como entrada estable; explorar URL corta opcional, sólo publicar si control, destino y permanencia comprobados. No depender de acortador externo para autenticidad.
- B02 Publicar un archivo único por host admitido (primero Linux x86_64, evaluar Windows/macOS con paquetes nativos y pruebas reales); un solo punto de descarga que detecte/indique compatibilidad. No prometer ejecutable universal.
- B03 Bootstrap mínimo, auditable, clave pública de confianza incorporada y manifiesto firmado (versión, arquitectura, hashes, tamaños, compatibilidad, fecha, dependencias); proteger también el bootstrap inicial mediante fuente oficial verificada, hash/firma.
- B04 HTTPS, verificación de firma y hashes antes de ejecución, rechazo versión inferior sin rollback explícito autenticado, metadatos vencidos/incompatibles y redirecciones inseguras. Nunca ejecutar directamente main o curl|sh sin comprobación.
- B05 Descarga reanudable, caché, espacio, permisos mínimos, dependencias automáticas con autorización del sistema. Progreso por bytes medidos; ETA si estimable; diagnóstico y salida clara.
### C · Fabricar y mantener USB reutilizable (G03/G04/G05/G07/G12/G13)
- C01 Inventario físico seguro: tamaño, modelo, serie, tipo, montaje, disco del sistema, discos del respaldo; rechazar ambiguos, cambios tras selección, extraíbles no identificados. Confirmar un único destino antes de escritura.
- C02 Ensayar modelo de medio actualizable: base de arranque/recovery verificada + área escribible de releases o dos slots A/B. Comparar con ISO híbrida tradicional, no suponer que la ISO montada admite escritura. Compatibilidad firmware y firma de arranque obligatorias.
- C03 Capacidad mínima medida del bundle offline; no borrar última versión válida; actualización sólo si espacio suficiente, verificar staging antes de activar; corte de energía/red en cada transición, rollback, medio arrancable.
- C04 Flashear y releer medio completo o verificar particiones/manifiesto según arquitectura; canarios de discos vecinos; repetir con medio viejo, distinto tamaño, desconexión, sin permisos, medio lleno.
- C05 Arranque desde el USB realmente escrito: BIOS, UEFI, Secure Boot habilitado comprobado desde huésped, no desactivar Secure Boot como atajo.
- C06 Antes de instalar: consultar release firmada compatible si hay red, mostrar versión local/remota y cambios; sin red o actualización fallida usar versión local válida y mostrar antigüedad/estado. Congelar versión elegida durante instalación. No arrancar contenido no autenticado ni sobrescribir medio mientras se usa sin diseño seguro.
- C07 Reutilizar mismo USB en VM distinta y tras actualización; ninguna identidad o contraseña de instalación queda en USB; limpiar temporales sin tocar respaldo.
### D · Instalación mínima (G05/G06/G07/G12/G13)
- D01 Preseed configuración regional, usuario normal, paquetes, red, reloj, bootloader, esquemas; eliminar preguntas evitables. Disco elegido por identidad y autorización explícita; nunca pregrabar disco físico.
- D02 Una ceremonia de contraseña antes de LUKS2; no fijar clave en ISO ni logs. Login automático después de desbloquear disco como opción de comodidad, bloqueo de sesión y sudo autenticado; evaluar TPM2 con recuperación aparte, no combinar desbloqueo automático + sesión automática para datos privados.
- D03 Confirmación destructiva inequívoca, después ejecutar sólo sobre destino autorizado; verificar montaje raíz cifrado, /boot según firmware, GRUB en disco correcto, swap protegido; fallar cerrado.
- D04 Todos los paquetes requeridos en medio offline (incluyendo launcher, escritorios, identidad y respaldo; decidir si los seis perfiles completos están precargados o instalables desde bundle local). NIC ausente desde el inicio hasta escritorio.
- D05 Contar acciones humanas: objetivo elegir disco/autorizar, contraseña dos entradas, retirar/reiniciar; WiFi sólo si se opta por online. Registrar prompts reales; nada de progreso ficticio.
- D06 Repetir en VMs variadas, con varios discos, espacio insuficiente, interrupción, BIOS/UEFI/Secure Boot; no perder canarios ni importar datos antes de validar instalación.
### E · Escritorios ligeros sin marca (G08/G09)
- E01 Auditar referencias reales de r/unixporn/dotfiles, fijar revisión y licencia; adaptar sólo compatibilidad y seguridad Debian, no inventar marca/tema.
- E02 BASE recuperación; HACKER, MINIMAL, FRIENDLY, WORKSTATION (Plasma Wayland), LABORATORY (VM utilizable); validar cada sesión, invitado y vuelta a BASE. Elegir referencias por evidencia, no por mockups.
- E03 Red, audio, Bluetooth, batería, brillo, suspensión, explorador, launcher, bloqueo, teclado/ratón, multi-monitor, navegador y herramientas; hardware específico queda condicionado a soporte y prueba.
- E04 Capturas reales de misma tarea a 1080p y portátil, mediciones RAM/CPU idle y arranque; fijar umbrales tras baseline, evitar dependencias duplicadas. Limpieza de perfil preserva documentos, identidad y paquetes compartidos.
### F · Aplicación terminal permanente (G02/G03/G09)
- F01 prometeo en PATH, desde cualquier terminal/perfil, sin descarga ni instalación adicional; ASCII entrega fuego, 80x24, teclado simple, bienvenida una vez, reapertura manual offline.
- F02 Menú actualizar, USB, perfiles, inventario/apps, identidad, respaldar, recuperar, diagnóstico. Acciones reales con error legible, confirmaciones necesarias, progreso/ETA basado en bytes o medición; no fingir avance.
- F03 Update instalado por manifiesto firmado y staging, corte y rollback; conservar configuración usuario; no sustituir archivos ajenos. Actualizaciones Debian por repos oficiales; perfiles desde bundle autenticado, no ejecutar dotfiles remotos sin auditoría.
### G · Identidad y recuperación (G10/G11/G12/G13)
- G01 Bóveda local cifrada (KeePassXC evaluado), contraseña elegida por usuario, TOTP/passkeys compatibles y códigos de recuperación Google pre-registrados; no exigir teléfono cotidiano ni prometer que Google jamás pida otro factor. No desactivar 2FA.
- G02 Cápsulas Google, WhatsApp, Instagram, ChatGPT, documentos; aislamiento fixture, sesión oficial cuando se requiera; verificar invitado denegado; misma UID no es frontera de seguridad.
- G03 Respaldo cifrado independiente del disco y del mismo servicio Google; documentos, dotfiles, datos recuperables; restaurar en segunda VM vacía y comparar hashes, probar contraseña errónea y pérdida del disco. Contraseña sola no reconstruye bóveda perdida.
- G04 No secretos en GitHub, USB público, ISO, argumentos, capturas o logs; separar claves de disco y bóveda por defecto; explicación de riesgo al unificar factores. No usar cuentas/datos reales sin consentimiento.
### H · Certificación y entrega (G01–G15)
- H01 Mantener registro automático terminal + CONTINUATION.md con SHA, run, fase, causa, siguiente acción. Separar diseño, fixture, instalación y certificación; no hacer pasar mocks por VMs.
- H02 Congelar candidato y matriz regresión completa; si cambian ISO/launcher/manifiesto, repetir pruebas dependientes del cambio. Pruebas adversariales, red, permisos, firmas, interrupciones y recuperación.
- H03 Clave producción independiente, autorización específica, custodia y rotación/revocación; firmar sólo candidato aprobado. No publicar comandos destructivos no certificados.
- H04 Publicar URL corta controlada (si viable), descarga, versiones verificadas, guía de mínimo pasos, estado de compatibilidad y recuperación, enlaces de evidencia. Probar desde host limpio.
- H05 G15 prueba física explícitamente autorizada en medio y equipo descartables; nunca ThinkPad o respaldo privado sin permiso nuevo. Entrega sólo tras criterios aprobados o limitaciones específicas declaradas.

## Frontera de ejecución
Primero A, luego C/D (interdependientes con B y F), después E/G, luego H. B/C/F pueden diseñarse y probarse con fixtures independientes sin duplicar VM activa ni cambiar ISO en ensayo. No iniciar UEFI/offline integral antes de primer BIOS verde. Si se cambia arquitectura de medio, volver a demostrar escritura y arranque exactos. No hacer esperar al usuario por decisiones que pueden resolverse en laboratorio; intervención humana reservada a credenciales, clave producción y hardware autorizado.

## Contrato transversal obligatorio de experiencia y semilla
[UNIVERSAL-UX-AND-SEED.md](UNIVERSAL-UX-AND-SEED.md) amplía B/C/D/E/F/G/H con U01–U09: identidad Debian sin Black Mesa, atajos estables y ratón, ayuda offline, pruebas por perfil/teclado, fabricación desde Linux/Windows/macOS, menú de arranque seguro, respaldo nombrado previo al borrado y restauración selectiva, mantenimiento y migración. Prevalece sobre propuestas contradictorias. Es diseño pendiente, no una certificación. Los nuevos requisitos se incorporan antes de promover cualquier release.

## Confiabilidad y credenciales
[RELIABILITY-RELEASE-V1.md](RELIABILITY-RELEASE-V1.md): investigación pública, matriz de fallos/preventivos, umbral de release verificable y contraseña mnemónica privada. No equivale a certificación; 94% no sustituye puertas críticas.
