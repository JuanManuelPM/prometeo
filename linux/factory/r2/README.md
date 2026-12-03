# PROMETEO Factory R2 · candidato de dos etapas

Un único archivo. Sin cuentas, tokens, QR, Firefox ni servidores propios obligatorios. GitHub sólo distribuye código y configuraciones públicos. No contiene contraseña personal ni credencial de GitHub.

## Preparación
```bash
d=$(mktemp -d) && wget --https-only -O "$d/Prometeo.py" https://raw.githubusercontent.com/JuanManuelPM/prometeo/a4553285a2ec1b79d49fe5cfabdaf0b9cada01c3/linux/factory/r2/Prometeo.py && printf '%s  %s\n' 997da983850673bdce42578dff0b31760adde8ec67fb219dcb525e7536b056cb "$d/Prometeo.py" | sha256sum -c - && python3 "$d/Prometeo.py"
```
Al iniciar en Debian 13 amd64 como usuario normal, muestra los dispositivos USB detectados. Elegir por número + Enter; para este piloto se admite únicamente el Verbatim STORE N GO reconocido, con los otros dispositivos de almacenamiento USB desconectados (incluido el respaldo PS3). El disco interno no se ofrece. Construye la ISO, vuelve a verificar la identidad del medio y solicita consentimiento explícito antes de escribir. La descarga muestra progreso de curl, y la grabación/lectura muestran barra, bytes procesados, velocidad y ETA por fase. No inventa una ETA de toda la fabricación. ASCII estático y barra dinámica; navegación por flechas y animación elaborada pendientes.

## Instalación
Arrancar el USB compatible y seleccionar la entrada PROMETEO. La imagen incluye preseed de Debian, particionado cifrado guiado, catálogo, perfiles y el mismo ejecutable. No contiene contraseñas estáticas ni confirmaciones destructivas pregrabadas. Red y secretos imprescindibles se introducen localmente. El proceso de instalación netinst requiere repositorios Debian accesibles; no es todavía una instalación completa offline. El USB se graba sólo tras confirmación y comprobaciones de identidad. No reinstalar físicamente hasta validar instalación en VM y verificar respaldo restaurable.

## Después de instalar
El instalador coloca el programa en /usr/local/bin/prometeo. La copia instalada, con marcador de etapa, abre el selector de escritorios en lugar del fabricante USB. Primer inicio gráfico: hooks para i3, Sway y LXDE previstos, no probados en un arranque real. El comando prometeo vuelve a abrir el selector. --factory permite volver al modo USB.
- HACKER: i3 con tema amber.
- STUDIO: Sway con tema carbon.
- CLASICO: LXDE convencional.
- PAPER: tema claro para i3/Sway.
La configuración de temas utiliza copia de seguridad. Para cambiar de sesión gráfica, actualmente cerrar sesión y elegir entorno en el gestor de inicio de sesión; no hay conmutación automática. LXDE no es una cuenta invitada aislada. Para prestar la computadora, crear un usuario separado sin privilegios y sin acceso a datos privados.

## Pruebas
17 pruebas R1 reejecutadas y aprobadas; 8 nuevas aprobadas: lista de instaladores, exclusión de respaldo, identificación de etapa, configuración de autoinicio, rechazo de cambio de identidad antes de solicitar consentimiento/escritura, ETA de fase, cancelación sin efectos, conservación de la identidad elegida. Total 25 PASS. Código publicado coincide con blob de la fuente probada b71dd7859cfc3d0af2765071298dc1be3c5a07a7, SHA256 997da983850673bdce42578dff0b31760adde8ec67fb219dcb525e7536b056cb. Los tests de menú/discos emplean fixtures y mocks; no se grabó un USB ni se inició una VM. Sin QEMU/xorriso en este entorno.

## Pendientes del mismo producto
1. Validar ISO real, BIOS/UEFI, Debian instalado en disco virtual con cifrado y primer login; corregir timeout V10 con evidencia.
2. Probar arranque físico e instalación sólo con respaldo verificado; inventariar arquitectura/firmware HP.
3. Refinar estética ASCII, animaciones y navegación por flechas; comprobar escritorio real y sesión de invitado separada.
4. Actualizaciones: publicar catálogo de releases y perfiles con manifiestos firmados y hashes, anclar clave pública de confianza en el USB, comprobar versión y compatibilidad, respaldar y activar de forma atómica, permitir rollback seguro. Leer versión pública sin autenticación; jamás ejecutar código mutable automáticamente por tener una contraseña. Firma independiente y pruebas todavía pendientes; R2 no se autoactualiza.
5. Paquete offline y restauración de identidad privada. No depende de ello el menú básico.
6. Inventario y restauración reproducible según BASE-REPRODUCIBLE.md.

No cambiar el alcance a agentes, workers o enlaces de ChatGPT. No modificar otros repositorios ni medios. No se declara instalador definitivo.
