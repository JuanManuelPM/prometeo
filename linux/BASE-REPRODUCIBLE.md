# PROMETEO — Base reproducible y perfiles personales

Estado: contrato de arquitectura, no instalador aprobado. Sustituye como prioridad de fabricación los intermediarios R2–R5; conserva su código histórico. No ampliar la infraestructura ni introducir agentes como prerrequisito.

## Objetivo
Un USB permite arrancar, instalar Debian base o recuperar un equipo compatible. El entorno público y la identidad privada se reconstruyen por separado. En una instalación Debian existente se aplican perfiles sin reinstalar. Ninguna cuenta externa es necesaria para instalar o restaurar el sistema base. GitHub público sólo distribuye código/configuración; copia offline equivalente.

## Cuatro capas
1. Base Debian: instalador automatizado, detección de hardware/arquitectura, particionado, LUKS, usuario, red, firmware compatible, APT y lanzador local de bienvenida. El USB no contiene contraseñas compartidas ni claves privadas. Instalación destructiva sólo tras comprobar destino y respaldo. Recoger en un único paso de entrada las decisiones y secretos imprescindibles, sin persistir secretos en preseed, logs ni repositorio. Desbloqueo automático por hardware es opcional y requiere evaluación de seguridad y recuperación. No afirmar compatibilidad HP hasta inventariar CPU/firmware.
2. Perfil público: manifiesto con paquetes, origen, versión/política de actualización, propósito, dependencias y propietario; dotfiles, escritorio, tema, fuentes, atajos, servicios y hardware. Un comando de descarga verificable o copia USB/LAN aplica perfil de manera idempotente. Mantener Debian como base; no exigir Nix, Codex ni ChatGPT. Evaluar Nix/Home Manager o NixOS sólo en laboratorio si aportan ventajas demostrables.
3. Identidad privada: bóveda cifrada controlada por usuario (Restic para archivos/perfiles, gestor de contraseñas local si elegido). Desbloquear localmente; restauración selectiva con copia previa. No credenciales en GitHub ni clave maestra en página pública. Sesiones web pueden caducar; respetar MFA, inicio de sesión oficial y límites de recuperación. Contraseña de bóveda independiente de cifrado y cuentas. Sincronización o almacenamiento remoto opcional, no confundido con respaldo.
4. Laboratorio: perfiles de escritorios y temas versionados, usuario/entorno de prueba separado, VM para otra distribución, cambios privilegiados sólo tras revisión. No borrar ni reinstalar Debian para cambiar aspecto.

## Estructura propuesta (todavía no implementada)
base/ (instalador y paquetes imprescindibles)
packages/ (catálogo y manifiestos)
desktops/ (sway, i3, KDE, GNOME; otros sólo si compatibles)
themes/ (cada tema contiene configuración, dependencias, licencia, captura y compatibilidad)
profiles/ (base, personal, light, lab)
scripts/ (plan, apply, inventory, reset, rollback, restore)
tests/ (fixtures, pruebas VM y aceptación)
releases/ (manifiestos firmados, hashes y versiones)
Identidad privada y respaldos quedan fuera del repositorio.

## Interfaz propuesta
prometeo inventory: diferencias entre estado esperado y real, paquetes APT manuales/automáticos, Flatpak/Nix/instalaciones locales si existen, tamaños y motivos conocidos o UNKNOWN.
prometeo plan <perfil>: vista previa de cambios y conflictos, espacio y compatibilidad.
prometeo apply <perfil>: aplicar sólo cambios del manifiesto, con respaldo de archivos afectados.
prometeo rollback: restaurar configuración anterior probada y versiones disponibles; no prometer reversión total de APT.
prometeo reset: volver a base gestionada, desinstalar añadidos registrados, conservar datos e identidad por defecto; plan antes de eliminación.
prometeo restore: restaurar identidad privada desde respaldo autorizado.
Estos nombres son contrato futuro, no comandos disponibles actualmente.

Reset de perfil no equivale a formatear. Para recuperar una raíz exacta usar imagen/snapshot verificado y datos separados; el particionado actual puede no tener espacio libre ni home separado, no redimensionar en sitio sin respaldo y plan. En el USB futuro se puede preparar separación de sistema/datos y espacio de recuperación. Otra distribución se prueba en VM o instalación separada, no sustituyendo Debian mediante un script de temas.

## Orden mínimo de fabricación
A. Reutilizar fuentes y configuración V10: corregir timeout con evidencia de fase; probar arranque limpio BIOS/UEFI y primer arranque desde disco virtual. Automatizar base sin secretos estáticos; conservar medio de respaldo separado.
B. Crear perfil reproducible sobre Debian actual sin reinstalar: inventario local, catálogo con motivos, plan/aplicación, dos perfiles visuales realmente distintos, rollback y limpieza limitada. Probar antes de tocar equipo real.
C. Integrar lanzador de bienvenida en base con enlace de descarga público y alternativa local. Integridad de descarga, autenticidad de releases y versión conocida recuperable; ninguna credencial externa.
D. Restaurar identidad privada desde respaldo verificado, sin publicar secretos. Comprobar recuperación de muestra y sesión por separado.
E. Probar USB completo en VM y hardware compatible, sólo formatear con respaldo restaurable y consentimiento. Entregar un único comando vigente para perfil en Debian existente; ningún intermediario ni pasos de QR.

## Puertas de aceptación
- Instalación desatendida salvo selección/consentimiento de disco, secretos imprescindibles y red si necesaria; sin prompts imprevistos. Disco señuelo/USB de respaldo intactos. Primer arranque desde disco, cifrado y login verificados.
- Paquete corrupto o firma incorrecta rechazados; descarga incompleta conserva versión activa; aplicar desde copia offline cuando dependencias estén disponibles.
- Ejecutar mismo perfil dos veces no duplica ni altera archivos ajenos. Inventario identifica software fuera del manifiesto sin inventar su motivo.
- Cambiar tema/escritorio, volver al anterior, probar login y escritorio alternativo. Revisar capturas y rendimiento real.
- Reset muestra plan, conserva documentos, claves y perfiles no gestionados; paquetes esenciales, cifrado y arranque protegidos. No eliminar desconocidos a ciegas. Fallo intermedio recuperable.
- Restauración de muestra real con hash verificado; contraseña incorrecta no revela datos; MFA de servicios permanece independiente.
- VM de otra distribución aislada del disco físico. HP sólo tras inventario y compatibilidad.
- No certificar con mocks ni confundir pruebas anteriores con aceptación completa. Medir tiempo y acciones humanas reales.

No ejecutar instaladores R4/R5 para este objetivo. No cambiar el sistema físico hasta que el candidato correspondiente esté probado. No se requiere aprobar lote R5 para fabricar este producto.
