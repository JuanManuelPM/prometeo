# PROMETEO · referencias visuales e identidad recuperable
Fecha: 2026-12-08. Requisitos adicionales de usuario, diseño pendiente de validación. No cambia la ISO ni el candidato en ensayo.

## Visual
Referencia principal: captura de Sway/CachyOS aportada por el usuario: fondo gris carbón, geometría lineal marfil, terminales oscuras, barra inferior discreta, tipografía monoespaciada. Conservar Debian. No importar scripts de instalación de terceros sin revisión, ni copiar arte sin licencia.
- https://www.reddit.com/r/unixporn/comments/1nqvd68 (Black Mesa: Sway/Waybar/Kitty, Arch y Debian según publicación)
- https://www.reddit.com/r/unixporn/comments/1rhl5pd/sway_minimalist_dark_debian_setup/ (Debian, Sway, Waybar, Fuzzel, Thunar, Kitty)
- https://codeberg.org/mubin-thinks/minimal-wm-config (monocromo, referencia)
- https://github.com/tmpstpdwn/.dotfiles (VOID, referencia)
- https://gallery.archcraft.io/pages/wcs/sway.html (galería)
Propuesta no aprobada todavía: BASE LXDE limpio, HACKER Sway geométrico retro, MINIMAL Sway monocromático, FRIENDLY escritorio convencional cálido, WORKSTATION Plasma Wayland, LABORATORY instrumentación. Paleta tentativa #1c2222, #0c0e0e, #e9e3c7, #95b6b7, #d5a573; JetBrains Mono o alternativa libre. Diseñar fondos originales.
Aceptación G08: capturas reales de misma tarea a 1080p y tamaño de portátil, legibilidad, teclado y ratón, contraste, barra y atajos coherentes, red/batería/volumen, diálogo de error y retorno BASE. Validar licencia y dependencias de cada dotfile adoptado. No instalar Arch ni cambiar firmware.

## Google sin dependencia cotidiana de otro dispositivo
Objetivo del usuario: desbloquear acceso local con una contraseña maestra elegida exclusivamente por él; poder iniciar sesión en su propia cuenta Google desde una instalación nueva sin teléfono, si Google ofrece el método previamente registrado. No pedir secretos en chat, no guardar en repo, logs, ISO, argumentos de shell ni servidores Prometeo. No desactivar 2FA como requisito, no eludir decisiones del servicio.
Candidato existente: r3-identity/identity.py implementa cápsula de Firefox dentro de gocryptfs; no registra autenticadores ni garantiza recuperación de cuenta.
Propuesta: KeePassXC local (KDBX cifrada, contraseña maestra del usuario) con passkey registrada oficialmente si versión/navegador/servicio compatibles; alternativa TOTP estándar previamente registrado y códigos de respaldo de un solo uso de Google. Preferir separación de factores (contraseña Google memorizada u otra bóveda), explicar pérdida de independencia si ambos factores comparten bóveda. Copias cifradas independientes del disco y copia de recuperación offline. Una contraseña sin la base cifrada no puede recuperar la clave privada ni el secreto TOTP. No depender del mismo Google para recuperar el único respaldo.
Fuentes: https://keepassxc.org/docs/KeePassXC_UserGuide y https://support.google.com/accounts/answer/185839 y https://support.google.com/accounts/answer/185834.
Aceptación G10/G11/G12/G13: datos sintéticos, servicio de prueba WebAuthn/TOTP, respaldo/restore KDBX a VM vacía y sin móvil, reloj correcto, contraseña errónea denegada, invitado denegado, ausencia de secretos en logs, verificación real de passkey/TOTP en servicio de prueba; prueba Google real sólo por usuario con autorización separada. Restaurar perfil no garantiza sesión válida. No prometer eliminar verificaciones adicionales de Google. Antes de retirar un método existente, verificar métodos nuevos y recuperación desde sesión separada.
