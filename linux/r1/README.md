# PROMETEO R1 · Candidato integrado

Prometeo es el nombre del producto; las rutas blackmesa son interfaces de compatibilidad. No se borra ni se reinstala la ThinkPad. No se modifican discos físicos, firmware ni credenciales. No se envían datos automáticamente sin autorización local. Sin Supabase. GitHub es un transporte reemplazable; su gratuidad futura no está garantizada.

## Estado de los 15 frentes

| Módulo | Entrega | Pendiente |
|---|---|---|
| CORE | Consola R1, integridad SHA-256, accesos compatibles | Validación de instalación real |
| BOOT | Constructor V10 con netinst oficial autenticada y laboratorio | Resultado VM, primer arranque, bootstrap universal con clave de producción |
| DESIGN | Panel y launcher con identidad Prometeo, vistas Chromium verificadas | Plymouth, pantalla de login, validación estética real |
| DESKTOP | Sway/i3 y Waybar heredados, cambio de nombre localizado | Pruebas de hardware, audio, suspensión, Bluetooth |
| IDENTITY | Restauración Firefox V10 y vault Restic | Copia real externa, sesiones de servicios |
| VAULT | Respaldo cifrado y restauración preparados | Destino físico, recuperación real y sincronización entre laptops |
| LINK | Resúmenes privados R1 sobre canal V10, opt-in | Credencial local y prueba extremo a extremo |
| EXEC | Agente limitado firmado V7 archivado y cola QA declarativa | Clave de producción y autorización; no shell remoto |
| VISION | Capturas, DOM y OCR local con cajas y zonas | Capturas remotas privadas y pruebas en páginas reales |
| INTELLIGENCE | OCR Tesseract spa+eng probado | VLM semántico, benchmark en hardware real |
| QA | Motor Chromium, auditoría y retención | Instalación y sandbox en ThinkPad, sitios autorizados |
| PIPELINE | Dependencias y etapas deterministas QA | Orquestación entre dispositivos y agentes independientes |
| OBSERVATORY | Panel local, capturas verificadas, estado de laboratorio, retorno privado opcional | Visor móvil remoto y recepción privada de archivos |
| LAB | Constructor ISO y prueba virtual existentes | Leer resultados de máquina real; primer arranque no verificado |
| SECURITY | Cifrado, firewall y AppArmor previos, límites y hashes | Secure Boot, firma de producción, revisión integral |

## Evidencia
50 pruebas unitarias heredadas y nuevas ejecutadas en entorno de fabricación (9 V7, 19 V10, 12 QA, 10 R1), más dos pruebas de tamaño de pantalla y tres comprobaciones OCR (lectura, rechazo de alteración, rechazo de ruta). El OCR de tres imágenes sintéticas devolvió 60 palabras en 1048 ms en ese entorno. No extrapolar rendimiento a la ThinkPad. La vista previa utiliza estado sintético. No se probó la instalación R1 en Debian físico. No declarar un PASS de instalación a partir de una captura BIOS o de un marcador de instalador. El resultado local se muestra como parcial y no se aprueba borrar discos.

## Distribución
Instalador exacto: commit 3cd2b583f643c5a5fc245d22f66fd5754056d466, SHA256 e446119b4ebcddbbc620060fb23b8884a9af1dd4781b4d155297271a9b23803c. Descargas del control y OCR fijadas a commits y comprobadas. El instalador conserva la base V10, instala QA si falta, intenta instalar OCR, prepara el menú único y guarda un informe. Si la validación V10 sigue activa, sale sin modificar nada. Los módulos de automatización y envío no se habilitan sin consentimiento. No se publican archivos privados ni cookies.

## Próxima puerta
Ejecutar el comando único de la carpeta bm cuando la prueba de laboratorio haya terminado. Revisar desde el panel resultante; para retorno privado se necesita autorización y token fine-grained local, no compartido con la IA. No reinstalar hasta comprobar respaldo externo, arranque y criterio de liberación. Las futuras versiones deben mantener módulos desacoplados y una raíz de confianza separada del repositorio público.
