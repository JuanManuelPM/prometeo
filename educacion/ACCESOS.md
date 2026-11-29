# ALUMNOS · Accesos provisionales (2026-11-29)

La URL pública única es `https://juanmanuelpm.github.io/prometeo/educacion/`.

## Estado de autenticación
- Dos alias configurados en `educacion/portal-config.json`: `jose` (alumno) y `colorinche` (docente).
- Ambos usan la contraseña acordada con el propietario del proyecto, **no escribir su texto en GitHub**.
- `portal-config.json` contiene un **verificador PBKDF2 público**. Sirve únicamente para un prototipo con datos locales: alguien con conocimientos técnicos puede realizar pruebas de contraseñas sin conexión. No es protección real.
- Tras ingresar correctamente se crea un perfil cifrado AES-GCM en el navegador, sin registro manual.
- Cada navegador mantiene sus propios datos; los perfiles y cobros NO se sincronizan.
- La contraseña compartida permite que ambas personas entren en el perfil docente **si utilizan el mismo dispositivo**. No usar este prototipo como registro sensible o como sistema de acceso seguro.
- La función Supabase Edge `alumnos-local-login-v1` fue desplegada con verificación server-side, pero el proyecto existente responde HTTP 402 a invocaciones de funciones, también a servicios anteriores; por lo tanto no se utiliza para el login público. No anunciar validación remota.
- Nunca colocar contraseñas en HTML/JS/README o datos personales en el repositorio público.

## Modificar cuentas más adelante
1. Auditar proveedor de autenticación, disponibilidad y costos antes de actualizar esta función.
2. Crear identidades reales con secretos individuales, sesiones y RLS/ACL por usuario; tratar la contraseña compartida como provisional.
3. Ofrecer migración segura de perfiles cifrados existentes. Un cambio de contraseña sin migración no descifra localStorage anterior.
4. Conservar el contrato `educacion/manifest.json`, UI única y `/educacion/planificador/` ya publicado.

La creación manual de usuarios en pantalla está desactivada en esta etapa.
