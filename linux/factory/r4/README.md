# Factory R4 · corrección de revisión del 3 de diciembre

No certificado. No intervención física. El R3 se cerró con **0/3 instalaciones completas y reintento USB virtual PASS**.

## Cambios
- La consola serie del ensayo R3 limitaba idiomas a ASCII; Debian localechooser lo documenta en su código. R4 usa consola local normal, parámetros explícitos language=es country=AR locale=es_AR.UTF-8 keymap=latam y preseed temprano sin disco ni claves pregrabadas. Referencia: https://sources.debian.org/src/localechooser/2.103/localechooser/#L1021.
- Se eliminó el doble autoinicio: un solo .desktop LXDE, `prometeo --welcome` soportado, marca sólo al mostrar menú, bloqueo concurrente, no marca sin terminal. Animación compacta de entrega de fuego a 80×24.
- Respaldo/restauración e identidad accesibles desde el menú. Operaciones todavía candidatas, con datos de prueba, no certificación de migración.
- [5/5 pruebas de regresión R4](https://github.com/JuanManuelPM/prometeo/actions/runs/47187131566), incluyendo PTY real, primera/segunda bienvenida y menú manual. SHA256 candidato ensamblado: `62d705faf78b5af0afb4ef09a09567248901b382cf02c819089ae60fc8b607f7`. Fuente en commit `3d3b6714187c6443612ec393a948bebee9c72c7b`.
- [Primer recorrido exacto BIOS](https://github.com/JuanManuelPM/prometeo/actions/runs/47187744917): código arma ISO, usa escritor R2 dentro de una VM aislada, compara SHA512 de todo el medio, arranca por USB real emulado, detecta estado/pregunta visualmente. No inyecta respuestas en la ISO. Driver puede fallar por reconocimiento de diálogos, no se debe confundir con falla del instalador. No ampliar tiempo por texto de reloj.

## Límites
No hay instalación completa R4 confirmada todavía. La prueba de arranque es una sola BIOS online. Offline, Secure Boot, UEFI, documento persistente, restauración de segunda VM y aceptación física siguen pendientes. El medio generado no es release pública. El candidato no sustituye el lanzador V2 publicado hasta la aceptación.
