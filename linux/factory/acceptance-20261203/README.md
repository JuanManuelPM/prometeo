# PROMETEO — continuación de Factory R1/R2 — 2026-12-03

Estado: FABRICACIÓN PARCIAL, NO CERTIFICADO. Se conserva la infraestructura anterior; no se exige cuenta, token, Firefox ni servicios de comunicación. No se modificó hardware del usuario.

## Artefactos nuevos

- prometeo-qa.py: diagnóstico local no privilegiado, sin transmisión de registros; 12 pruebas unitarias locales PASS.
- profiles/prometeo-profiles.py: seis manifiestos, dotfiles originales, selector curses, planificación de dependencias, inventario APT y detección parcial de otros gestores, aplicación transaccional local, recuperación y reversión conservadora, preparación de laboratorio QEMU. 14 pruebas de fixture PASS. Dos pruebas PTY del selector. Captura real Xterm con dispositivos ficticios: evidencia y reproducción en evidence/; la imagen PNG se entrega aparte y no está incluida en Git.
- matrix/: 80 criterios, 400 casos, 2.000 controles A–E, 100 adversariales. El catálogo anterior permanece intacto. Cruce selectivo de criterios anteriores, no equivalencia exhaustiva. Algunos procedimientos son de aceptación manual o parametrizados, no scripts ejecutables completos.
- V10-INVESTIGATION.md: investigación de fuente histórica, no causa raíz certificada.

## Resultados

26 PASS unitarios/fixture nuevos, 2 comprobaciones PTY adicionales. No son aprobación del producto. R2 documenta 25 pruebas históricas no reejecutadas en esta ronda. En la matriz nueva: 230 BLOCKED / 170 NOT_RUN principales; 1.150 BLOCKED / 850 NOT_RUN controles; 100 adversariales NOT_RUN. Sin PASS integral.

## Puertas pendientes

G1: firma Debian real, xorriso, escritura y readback del instalador, pruebas de exclusión y cambios de identidad de discos. G2: BIOS, UEFI, Secure Boot e instalación cifrada real en VM, arranque desde disco, primera sesión. G3: seis sesiones gráficas reales, validación de dotfiles, rendimiento y separación invitado. G4: actualización firmada con raíz de confianza independiente, rollback y copia offline. G5: identidad privada, Restic/KeePassXC/gocryptfs, cápsulas y restauración integral con hashes. G6: aceptación física en equipos compatibles autorizados, sin reinstalar ThinkPad.

QEMU, xorriso y KVM no disponibles; descarga de dependencias y git desde terminal fallaron por red/DNS. No se sustituyen por mocks como prueba integral. La publicación se hizo por el conector GitHub, no como dependencia del producto.

No se recuperaron exhaustivamente V5–V7, Linux Kit ni los dotfiles históricos; no se completó la integración del módulo nuevo con el instalador R2. La bóveda, la actualización firmada, recuperación integral, paquete offline y cápsulas de servicios no están implementadas como producto validado. La estética gráfica aún no fue capturada en sesiones reales.

## Primera acción imprescindible

Ver ../../../../bm/README.md: un comando no destructivo para recuperar indicios de V10 y capacidad local. No se solicita que el usuario ejecute las 2.500 pruebas. No autoriza formatear.
