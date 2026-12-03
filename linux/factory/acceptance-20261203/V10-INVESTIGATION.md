# Investigación del timeout V10

Estado: causa raíz BLOCKED; no aumentar timeout como solución.

Se recuperó y descomprimió el código público de blackmesa/v10/validar.sh.gz.b64 (193 líneas), crear-iso.py.gz.b64 (427 líneas) y bm10.py.gz.b64 (204 líneas). V10 histórica hacía pruebas BIOS/UEFI con QMP y captura (líneas 76–114), luego una instalación separada con kernel/initrd directos y disco qcow2 desechable (117–190). La ruta de instalación no usa el arranque real del ISO para esa fase. Usa -display none, -monitor none, -serial file, -no-reboot; el bucle sólo reporta tiempo transcurrido y tamaño del serial, y corta a 90 minutos (177–179). Un aumento de bytes no demuestra avance de fase. No hay evidencia local de los logs del intento en ThinkPad. El marcador late de V10 verifica crypttab y hashes del payload, pero no certifica primer arranque desde disco.

Hipótesis separadas: prompt inesperado, red/espejo, instalación de paquetes, particionado, ejecución de late_command, o QEMU detenido. No atribuir causa sin registro. La prueba anterior informó ISO construida e instalación virtual agotada. La evidencia de VM real no se recuperó en esta sesión.

Herramienta nueva: prometeo-qa.py clasifica indicios de fase y categorías de errores desde logs históricos, sin emitir texto crudo. 12 tests locales de la herramienta PASS; la causa raíz permanece BLOCKED. Próxima aceptación: comparar serial + QMP/screenshot + progreso real del disco y del instalador, capturar prompt visible, registrar última fase y razón de cierre; repetir desde BIOS y UEFI con ISO real y primer boot sin ISO. No promocionar candidato hasta resolver.
