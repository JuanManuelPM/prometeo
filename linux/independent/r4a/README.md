# PROMETEO R4a — Continuar después del panel de los dos QR

**Si ya ejecutaste el piloto R4, no lo repitas.** No registrar aplicaciones, no crear tokens ni copiar QR. Este procedimiento intenta reutilizar la sesión GitHub CLI que ya exista en la ThinkPad; no abre una sesión nueva ni amplía permisos.

Ejecutar como usuario normal, no sudo:

```bash
wget --https-only -O ~/prometeo-enroll.py https://raw.githubusercontent.com/JuanManuelPM/prometeo/7e6450d9114e15baf0650261c3c05cc032b08e1e/linux/independent/r4a/enroll.py && printf '%s  %s\n' fc39241c66a6579461428a1c15623abb49304df3dd557ac1c86e8891302141a3 "$HOME/prometeo-enroll.py" | sha256sum -c - && python3 ~/prometeo-enroll.py
```

INBOX privado ya existe y su queue.json fue verificado. Si RESULTS no existe, el procedimiento lo crea privado; si existe, comprueba que esté dedicado. Autoriza las dos claves públicas R4 existentes con permisos separados, comprueba lectura con SSH y publica una primera respuesta vacía exclusivamente si RESULTS todavía no tiene rama main. No modifica otros repositorios, no toca discos ni habilita servicios. No envía claves privadas, no conserva credenciales administrativas nuevas ni usa la sesión de gh para el futuro agente. Si no existe gh o perdió la sesión al reinstalar Debian, se detiene: no solicita credenciales más amplias automáticamente. No repetir instrucciones de los QR hasta conocer el resultado.

## Evidencia y límites

10 pruebas locales aprobadas (API simulada, conservación de cola, creación faltante, repetibilidad, rechazo de cuenta incorrecta, repositorio público, claves ajenas o permisos incorrectos, error de autorización, archivos no exclusivos y validación de pares Ed25519 reales). Además, prueba con Git real y dos repositorios bare locales: inicialización de RESULTS y segunda ejecución sin cambios. No se pudo verificar SSH real ni sesión gh actual en ThinkPad. La autorización real y el puente persistente siguen pendientes. Si falla tras alguna escritura, las autorizaciones ya realizadas permanecen; reintentar es idempotente. No se declara conexión operativa hasta recibir una prueba real.
