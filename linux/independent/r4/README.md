# PROMETEO INDEPENDENT R4 · Piloto local no destructivo

**Esta versión no es una instalación final de Prometeo.** El piloto verifica el entorno, crea las dos claves de transporte en la computadora y muestra sus claves públicas y QR. No abre puertos públicos, no activa servicios, no modifica el pendrive, no instala Debian ni sube datos. No registrar GitHub App, no crear PAT. Si faltan librerías Python oficiales, pregunta antes de instalar sólo esas dependencias desde Debian.

## Primera intervención disponible, agrupada

En la ThinkPad, como usuario normal, copiar un único bloque:

```bash
wget --https-only -O ~/prometeo-r4.sh https://raw.githubusercontent.com/JuanManuelPM/prometeo/35b27ba583151c4423256397c88713a869d39185/linux/independent/r4/pilot.sh && printf '%s  %s\n' 1ec9f64aae43e79705fdac75d126673540115ca3d17dffeab575f28e8c5db5f5 "$HOME/prometeo-r4.sh" | sha256sum -c - && bash -n ~/prometeo-r4.sh && bash ~/prometeo-r4.sh
```

El archivo y la fuente están fijados a commits y SHA-256. El piloto se probó dos veces como usuario sin privilegios con HOME desechable y archivo local exacto. La descarga desde la laptop y el lanzamiento gráfico real aún requieren comprobación. Si el navegador no abre, el panel queda en `~/.local/state/prometeo-independent/enrollment.html`. Estado esperado: PASS_LOCAL y WAITING_EXTERNAL_AUTHORIZATION. No equivale a LINK activo.

Desde el teléfono, si se desea el puente ChatGPT, crear dos repositorios **privados exclusivos** en la cuenta: `prometeo-inbox` (puede inicializarse con README; el controlador añadirá queue.json) y `prometeo-results` (vacío, sin README, para impedir sobrescribir archivos ajenos). Autorizar las claves públicas del panel como Deploy Keys, inbox sólo lectura y results con escritura. La clave privada nunca sale de la ThinkPad. No autorizar esas claves en los repositorios de proyectos. Si el conector ChatGPT no ve los repositorios, habilitar únicamente acceso a esos dos repositorios. No usar tokens personales. El QR contiene una clave pública, no una autorización automática. La lectura y copia desde Android real queda por comprobar. No habilitar servicios o tareas remotas hasta comprobar permisos y retorno real.

## Pruebas realizadas

82 tests de R4, 158 tests anteriores reejecutados (97 R3 y 61 históricos), 12 mutaciones detectadas por aserción. Dos vistas sintéticas Chromium sin overflow y cuatro QR decodificados. Dos procesos worker con TLS mutuo completaron 20 tareas de hash, con detención y recuperación del coordinador. Git local con dos repositorios bare transfirió propuestas y resultados, sin acceso externo. Los controles de laboratorio no constituyen auditoría de seguridad integral ni validación de hardware.

- [Fuente comprimida exacta](https://github.com/JuanManuelPM/prometeo/blob/8b2e6f19719d349779badb9f9d907af7ebcb0d62/linux/independent/r4/source.tar.gz.b64), SHA-256 del tar.gz decodificado `ef4cb9262e705f4f7dc1a0c34267a2baff9c8c6a9ea587910565945619d8bfef`.
- [PLAN-350](https://github.com/JuanManuelPM/prometeo/blob/4098f972d6c6761f7d8c2a3bf7002b8b7499ae26/linux/plan/INDEPENDENT_350.json).
- [1.750 especificaciones de controles](https://github.com/JuanManuelPM/prometeo/blob/49cb44f10fa8de2b135327dee7bf2a2467e288e7/linux/plan/independent-test-design/INDEX.json).
- [Ledger de aceptación](https://github.com/JuanManuelPM/prometeo/blob/6610492b751322f4f08c9bd5be2dd990030dc1ff/linux/independent/r4/ACCEPTANCE_LEDGER.json): 72 requisitos relacionados con pruebas nuevas, 0 certificaciones integrales. No confundir casos definidos con ejecutados.

## Límites y siguientes puertas

El núcleo R4 incluye TLS mutuo, identidad y aprobación por huellas, invitaciones públicas por archivo con vencimiento y cancelación, cola SQLite, leases, dependencias y dos operaciones limitadas (digest de texto de prueba, diagnóstico técnico acotado de V10). No shell remoto, no acceso arbitrario a HOME. El adapter Git local está probado; SSH real a GitHub no. El permiso de resultados es amplio dentro de ese repositorio, de ahí su aislamiento. Sólo el coordinador necesita deploy keys; los workers no.

Todavía faltan integración persistente segura, descubrimiento LAN y flujo completo de aprobación móvil, rotación y revocación real, watchdog de hardware/servicios, enlace QA y evidencia privada, raíz de firma de producción/TUF, respaldo real, restauración, pendrive live y primer arranque virtual, HP y prueba de 24 horas. Los módulos anteriores se conservan, no se declaran integrados por pasar sus tests separados. El entorno no tiene QEMU/KVM/xorriso/Restic ni acceso a la red doméstica. No reinstalar ni formatear. El conector GitHub no ofrece crear repositorios ni registrar deploy keys. La sesión del chat tampoco es una autoridad de firma independiente. Ninguna operación sensible se habilitará por comentarios o contenido mutable del repositorio.

Referencias oficiales: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys ; https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints ; https://packages.debian.org/trixie/python3-cryptography .
