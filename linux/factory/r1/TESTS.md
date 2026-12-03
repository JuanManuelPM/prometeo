# PROMETEO Factory R1 · evidencia de fabricación

Estado: CANDIDATO FUNCIONAL DE TERMINAL; NO CERTIFICADO PARA REINSTALAR EQUIPOS.

## Pruebas ejecutadas sobre el archivo exacto

Archivo: Prometeo.py, 46.809 bytes. SHA-256: 535de9641ea2f21046bbce2708233d1dd96b29a00a799b822759e2338f5a36b0. Blob Git: 356d5e6d8d27edd19c5cfdb47d43382aba8155d6.

17 tests automatizados internos: 17 PASS, 0 FAIL, 0 SKIP (0,121 s).
- test_corrupt_image: rechaza archivo modificado.
- test_cpio_real: extrae preseed con el binario cpio.
- test_failed_transaction: restaura los archivos ante fallo inyectado.
- test_initrd: gzip/newc concatenado, verificación de contenido.
- test_invalid_snapshot: rechaza rutas fuera del perfil.
- test_manifest: selector de ISO Debian 13 amd64.
- test_no_remote_execution: preseed y late_command sin descarga de GitHub.
- test_payload: manifiesto SHA-256 verificado y late.sh validado con sh -n.
- test_pending: recuperación de una aplicación interrumpida simulada.
- test_preseed_guards: no hay contraseñas ni confirmaciones destructivas pregrabadas.
- test_profile_lock: impide dos transacciones simultáneas.
- test_profiles: tres temas, ocho archivos por perfil, JSON válido.
- test_rollback: aplicación repetida, reversión y conservación de documento ajeno.
- test_short_read: rechaza lectura truncada.
- test_symlink: rechaza configuración enlazada.
- test_usb: acepta fixture Verbatim; rechaza siete destinos/estados no autorizados.
- test_write_guard: cambio de identidad detiene antes de abrir dispositivo.

Controles adicionales ejecutados:
- Firma OpenPGP real con clave sintética local: manifiesto válido aceptado; manifiesto alterado rechazado.
- Compilación Python.
- Menú real, ejecución de pruebas e inventario APT como usuario sin privilegios (nobody, HOME temporal).
- Sembrado de perfil dos veces en el mismo HOME temporal; archivos i3 y Sway presentes.
- Relectura del archivo publicado en GitHub, igualdad exacta con el blob del archivo local probado.

## Pruebas todavía pendientes
- Descarga y firma de la ISO oficial real de la versión actual: el entorno de fabricación no tiene acceso de red desde terminal.
- Construcción real xorriso: binario no disponible aquí.
- Arranque BIOS, UEFI y Secure Boot reales; instalación VM cifrada hasta primer arranque; fallo V10 anterior no diagnosticado.
- Instalación real de todo el catálogo Debian, validación real de i3/Sway, escritorio gráfico, firewall activo y cifrado en primer arranque.
- Grabación y lectura de USB físico. La verificación de selección se hizo con fixtures, no con dispositivos reales.
- Hardware HP: arquitectura y firmware todavía no inventariados.
- Restauración de identidad, backups verificados, recuperación integral, paquetes fuera de APT, reset de paquetes, paquete offline completo y firma de releases con raíz independiente.
- Prueba integral de los requisitos aplicables del PLAN-400: no se marca aprobada a partir de estos tests parciales.

No se cambió la ThinkPad, la HP, el pendrive ni los repositorios privados. El comando abre el menú y no escribe discos automáticamente. No confundir una imagen estructuralmente válida con una instalación real validada.
