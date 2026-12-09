# Contrato permanente de uso · Debian + aplicación prometeo
Fecha 2026-12-08/09 (Argentina). Requisito ampliado del usuario. Estado: DISEÑO, no implementado/certificado. Extiende DELIVERY-MASTER-20261208.md, DESIGN-IDENTITY-20261208.md y GATES.md. Prevalece sobre propuestas estéticas/atajos contradictorias anteriores; historial conservado. No cambiar el candidato/ISO mientras su prueba está activa.

## U01 · Identidad y simplicidad
- Sistema se llama Debian. Retirar Black Mesa y branding ajeno de las configuraciones que entreguemos, también hostname/labels si contienen la marca; no tocar instalación actual. Prometeo sólo app terminal y documentación de producto. No inventar temas; usar referencias reales r/unixporn con revisión/licencia/compatibilidad Debian.
- Los perfiles pueden mostrar nombres descriptivos de sesión (BASE, HACKER, MINIMAL, FRIENDLY, WORKSTATION, LABORATORY); no tienen que decorar el escritorio. Perfil base recuperable, acceso ratón y teclado. HACKER/MINIMAL no implican que haya que memorizar teclas para todo.
- Stack a evaluar para Wayland: Sway + Waybar + Kitty + Fuzzel + Thunar; no fijar si dependencia no compatible/licencia no clara. Alternativas Foot/Alacritty si justificadas por benchmark, no instalar duplicados por capricho. Aplicaciones y configuraciones comunes independientes del gestor de ventanas.

## U02 · Contrato de acciones comunes v1
Propuesta de defaults para validación, no confirmados en Black Mesa. Super=Windows/Meta. Usar nombres semánticos, no números de keycode fijos; probar es_AR/latam, US, teclado compacto, teclado Apple/Meta, teclas multimedia, num row. Mantener defaults tras reinstalar y perfil, permitir personalización local exportable/restaurable; versión del contrato, migración reversible, detectar duplicados/conflictos con apps/compositor/IME. Evitar usar AltGr, atajos de edición estándar y teclas de función ocupadas sin alternativa. No registrar pulsaciones fuera de acciones configuradas.

| Acción | Atajo propuesto | Alternativa |
|---|---|---|
| aplicaciones | Super+Space | botón launcher, búsqueda |
| terminal | Super+Return | menú |
| archivos | Super+E | menú |
| navegador predeterminado | Super+B | menú |
| siguiente ventana MRU | Alt+Tab | lista/selector y clic |
| anterior ventana MRU | Alt+Shift+Tab | lista/selector y clic |
| cerrar | Alt+F4 | botón X/menu |
| pantalla completa | Super+F | menú ventana |
| alternar flotante | Super+V | menú ventana en mosaico |
| enfocar dirección | Super+arrows | clic; sin mover ventana |
| mover dirección | Super+Shift+arrows | arrastrar |
| escritorio n | Super+1..9 | panel clic |
| enviar ventana a n | Super+Shift+1..9 | menú ventana |
| ventanas abiertas | Super+Tab | botón lista |
| bloquear | Super+L | menú sesión |
| ayuda/atajos | Super+F1 | menú y prometeo ayuda |
| screenshot | Print | menú captura |
| maximizar/restaurar | evaluar Super+M | botón de título / menú |
| sonido, brillo | XF86 hardware | control clic en panel |
| acción segura | Esc cancelar; Enter confirmar no destructivo | botones |

Semántica: en escritorio tradicional las ventanas ya flotan: Super+V debe alternar modo de organización sólo cuando exista un equivalente útil; si no, ayuda lo marca no aplicable y ofrece mover/restaurar, nunca cierra/minimiza inesperadamente. Super+Shift+arrows puede mover geometría/monitor según implementación, documentarlo y validar efecto equivalente. En Sway usar floating toggle, focus/move, floating_modifier, tiling_drag; no confundir focus mode_toggle con Alt-Tab MRU. Evaluar selector MRU existente en Debian (o helper pequeño auditado si necesario); probar hold/release/reverse, ciclos entre workspaces y minimizadas donde aplique. Super+Space puede colisionar con selección de método de entrada; resolver con detección/alternativa visible. Super+F1 puede no existir físicamente: acceso menú siempre disponible. 
Fuentes: https://github.com/swaywm/sway/blob/master/config.in ; https://manpages.debian.org/trixie/sway/sway.5.en.html ; https://help.gnome.org/gnome-help/shell-keyboard-shortcuts.html ; https://docs.kde.org/stable_kf6/en/khelpcenter/fundamentals/kbd.html . Son referencias, no certificación de configuración propia.

## U03 · Ratón y touchpad primero
- Clic enfoca, clic en panel cambia workspace y muestra ventanas; titlebar/borde visible cuando haga falta, botones cerrar/maximizar/restaurar o menú equivalente; arrastrar y redimensionar desde borde en flotantes; en Sway Super+izquierdo arrastrar y Super+derecho redimensionar, con alternativa borde/título y teclado. Mosaicos movibles por arrastre cuando compositor lo permita, feedback visual.
- Touchpad tap-to-click configurable, dos dedos scroll y click secundario, aceleración/natural scroll opción usuario, sin gestos obligatorios. Pantalla escalada HiDPI, teclado sin Windows, ratón sin botón derecho, accesibilidad, tamaño texto configurable. Nunca ocultar controles imprescindibles por estética.
- Ayuda offline: lista buscable, tecla real del perfil, captura o instrucciones precisas y prueba práctica voluntaria (abrir 2 ventanas, alternar, flotar, mover, redimensionar, devolver a mosaico, cerrar); disponible desde menú, panel y prometeo ayuda. Primer uso no bloqueante; se puede saltar. No overlays recurrentes.
- Deshacer configuración, perfil BASE accesible desde login o TTY, retorno sin red; preservar documentos. No aplicar config rota, validar con herramientas nativas antes de activar. Actualizar sólo capa gestionada, guardar cambios locales y resolver conflictos explícitos.

## U04 · Pruebas UX por perfil (G02/G08/G09)
Matriz: BASE LXDE, HACKER (gestor final por evaluación), MINIMAL Sway, FRIENDLY Xfce invitado, WORKSTATION Plasma Wayland, LABORATORY (sesión anfitriona y VM aislada por separado; las apps de huésped tienen sus atajos propios). No afirmar equivalencia de función inexistente.
Por cada perfil y 2 layouts latam/US:
1. arranque/login, abrir 2 apps, Alt+Tab a anterior, reverse, cerrar correcta; Super+E/B/Return/Space abren acciones;
2. mover/enfocar en 4 direcciones, pasar a flotante/restaurar cuando aplique, arrastrar por ratón, resize, fullscreen, workspace 1/2 y enviar, overview/lista;
3. bloquear/desbloquear, captura local, audio/brillo, ayuda offline, touchpad y recuperación de teclado;
4. misma tarea real con 1080p y pantalla portátil, comprobar foco, contraste, bordes y botones, sin texto ilegible ni marca; medir RAM/CPU/latencia idle y arranque, registrar baseline y umbral aprobado;
5. guardar documento único, cambiar perfil, volver a BASE, limpiar perfil sin eliminar dependencias compartidas; reinstalar en VM limpia y repetir atajos; update, personalizar atajo, conservar personalización o mostrar conflicto, rollback;
6. probar ausencia tecla Super, colisión de atajo, 2 monitores, ventana modal, fullscreen, fallo compositor, sesión sin Internet. Registrar input aplicado + resultado observable (estado compositor/captura/app), no sólo config parseada. Hardware touchpad/monitores específicos sólo con prueba autorizada. FRIENDLY no puede leer bóveda ni datos de usuario principal. No usar criterio de seis nombres como evidencia de seis sesiones.

## U05 · Semilla universal: anfitrión != equipo destino
Una URL corta permanente (mantener /bm/ mientras no exista dominio/alias verificado), descarga única apropiada por host, verificación de fuente inicial y firma; no exigir cuenta, terminal, Python o dependencias manuales para ruta normal. Evaluar un flasher multiplataforma existente y auditado, p.ej. Etcher, antes de reinventar escritura raw; opción de imagen + flasher oficial como fallback transparente si no se consigue un archivo único. Paquetes nativos firmados/notarizados según plataforma, no pedir desactivar protecciones. Linux/Windows/macOS se prueban independientemente (x86_64, Apple Silicon como host si compatible); navegador no puede prometer acceso raw USB universal. Administrador/UAC/política de empresa/USB físico son restricciones reales. 
Destino inicial: PC Intel/AMD x86_64 compatible BIOS/UEFI/Secure Boot. Mac ARM no arranca este USB PC convencional; Chromebook/ARM/firmware bloqueado/T2 no garantizados. Detectar incompatibilidad antes de borrar. Separar matriz de host fabricante y matriz destino; no prometer todos los dispositivos por disponer de USB.
Fuentes: https://www.debian.org/releases/trixie/amd64/index.en.html ; https://www.debian.org/CD/faq/ ; https://etcher-docs.balena.io/ ; https://asahilinux.org/docs/project/faq/ .
Pruebas: host limpio sin dependencias, selección inequívoca con 2 USB y disco interno canario, UAC/permiso cancelado, espacio insuficiente, desconexión, readback/hash, arranque real desde mismo medio, actualizaciones del medio en slots/recuperación verificados según DELIVERY. Sin ejecución de código mutable desde main; TLS y firma separada, downgrade rechazado y rollback autenticado.

## U06 · Menú del pendrive y decisiones destructivas
- Arrancar por USB nunca implica autorización de borrar. Pantalla inicial mínima: 1 Instalar Debian (borrar disco seleccionado), 2 Respaldar y luego instalar, 3 Recuperar/explorar archivos sin instalar, 4 Actualizar pendrive (si compatible/online), 5 Salir/reiniciar. Opción predeterminada segura/menú sin timeout destructivo; no hacer dual boot por defecto. 
- Destino identificado modelo/serie/capacidad, bus, estado; mostrar explícitamente qué se borra, excluir USB propio y destino de backup; una confirmación humana final ligada a identidad revalidada inmediatamente antes de ejecutar. Si hay duda de identidad, varios candidatos, cambios hotplug o equipo no compatible, bloquear.
- Configuración regional/usuario/particionado LUKS2/paquetes/etc ya decididos; contraseña elegida localmente antes de cifrar, sin contraseña fija, resto desatendido; no borrar antes de backup verificado cuando se eligió respaldo. Progreso real con etapa y ETA medido, cancelación segura antes de commit, recuperación ante corte; no declarar 100% hasta comprobación de arranque.
- Comprobar update firmado antes de instalar si hay red, mantener última versión válida offline, no bloquear por caída de servidor. Congelar release elegida; si actualización nueva no validada/compatible no activarla. Opción para recovery no ejecuta instalador ni monta origen RW.

## U07 · Respaldo antes de formatear
- Arrancar entorno recovery, detectar discos/FS y abrir fuentes en modo sólo lectura cuando sea posible; para LUKS/BitLocker/FileVault solicitar claves legítimas, no bypass. No modificar Windows hibernado, filesystem dañado o disco ambiguo; informar no legibles y conservar datos originales. No confundir archivos online-only con copia local.
- Elegir destino independiente (segundo USB/disco externo o repositorio remoto explícito cifrado) y comprobar capacidad, identidad y escritura. Si sólo existe disco a borrar, bloquear modo respaldo+instalar; USB semilla no es respaldo por defecto. Evitar depender de Google para recuperar la única copia.
- Mostrar categorías con tamaño/archivos y selección: Documentos, Escritorio, Descargas, fotos/videos/música, proyectos, configuraciones seleccionadas, bóveda y cápsulas compatibles; incluir carpetas personalizadas. Permitir explorar archivos, seleccionar/deseleccionar; no incluir caches, secretos fuera de bóveda o configuraciones completas automáticamente. Mostrar excluidos, errores y estimación. Nombre sugerido fecha/equipo (editable, único), guardar ID de snapshot y manifiesto cifrado, sin nombres personales en registro público.
- Restic es candidato existente; consultar versión instalada, backup cifrado, check de integridad y restauración de prueba antes de autorizar borrado. Si omite datos o fuente cambia, no declarar éxito; reintentar o decisión explícita documentada de no incluir, nunca silenciosa. Guardar hash esperado fuera del disco a borrar, verificar restauración real de archivos seleccionados. Prueba de backup no sustituye recuperación completa.
- Después de reinstalar: detectar repositorios locales autorizados, elegir copia por nombre/fecha/equipo, desbloquear, elegir qué recuperar con preview y tamaño, restaurar a staging nuevo (no sobreescribir sin consentimiento), comprobar hashes y propietarios, mapear rutas por OS, resolver conflictos y validar apps. No borrar copia por deseleccionar archivos: descartes en restauración son lógicos, eliminación de snapshots es función separada con confirmación. Identidad compatible se restaura; servicios remotos pueden exigir login oficial.
Fuentes: https://restic.readthedocs.io/en/stable/040_backup.html ; https://restic.readthedocs.io/en/stable/050_restore.html .
Pruebas: 2 VM, datos únicos con Unicode, archivos grandes, symlinks/ACL, Windows/NTFS y Linux/LUKS fixtures, clave mala, disco fuente ilegible, destino lleno/desconectado, corte y reinicio, cancelación, restauración parcial/total y conflicto; canario en discos no elegidos. No publicar nombres/hash personales ni tocar backup privado. G10/G12/G13.

## U08 · Durabilidad y mantenimiento
- Contrato versionado de UX + esquemas de configuración pública + política de migración; una única fuente de verdad consumida por generadores de perfiles y ayuda, no documentación manual divergente. Mantener compatibilidad con instalación anterior, default reversible y personalizaciones locales.
- CI por cambio: validar binds, conflictos, dependencias y licencias, prueba real de sesión y flujo USB/instalación/backup según cambios; manifiestos firmados, SBOM/versions, changelog y rollback. No auto promover. Actualizar Debian por APT oficial, parches de seguridad, transición de stable con prueba/migración, no suponer versión 13 eterna.
- Entrada pública, mirrors y recuperación de clave/rotación/revocación probada; no prometer que URL/hosting/firmware nunca cambiarán. Mantener instrucciones offline y release anterior.
- G15 consentimiento separado para hardware y clave real. Requisitos del usuario no constituyen autorización para borrar su equipo ahora.

## U09 · Estado y siguiente paso
Antes de integrar cambios de producto, terminar/revisar ensayo BIOS activo 48216806386 y el ledger. Candidato actual aún no certificado. Nueva especificación no equivale a implementación. No iniciar múltiples recorridos concurrentes. Tras primer BIOS completo, integrar flujo mínimo/semilla, pruebas de escritorio y recuperación, repetir gates relevantes cuando cambie artefacto.
