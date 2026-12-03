# PROMETEO · FACTORY R1

**Único candidato vigente para fabricar el pendrive.** No usar R4/R4a/R5, QR, GitHub CLI ni panel web para este objetivo. Este programa es un archivo Python autocontenido, con menú de terminal y perfiles incorporados.

## Un solo comando

En Debian 13 amd64, usuario normal, sin sudo al iniciar:

```bash
d=$(mktemp -d) && wget --https-only -O "$d/Prometeo.py" https://raw.githubusercontent.com/JuanManuelPM/prometeo/b890058a710f5a9bf16fc1fd10939d66a9c74c89/linux/factory/r1/Prometeo.py && printf '%s  %s\n' 535de9641ea2f21046bbce2708233d1dd96b29a00a799b822759e2338f5a36b0 "$d/Prometeo.py" | sha256sum -c - && python3 "$d/Prometeo.py"
```

El comando descarga **un archivo** y verifica el hash antes de abrir el menú. No escribe discos al abrirse. GitHub es distribución pública únicamente: una vez descargado, el programa no consulta GitHub ni necesita una cuenta. La fabricación e instalación por netinst sí requieren acceso a los repositorios oficiales de Debian para descargar paquetes.

## Uso y límites

- Opción 2: construir ISO candidata en disco local sin grabar ningún dispositivo. Autentica el manifiesto SHA-512 de Debian con las huellas de claves oficiales fijadas; integra preseed y el propio programa; comprueba entradas BIOS/UEFI y archivos extraídos mediante xorriso. Estas comprobaciones no prueban que arranque.
- Opción 1: prepara la imagen y ofrece grabar **únicamente el USB instalador Verbatim/STORE N GO** seleccionado. Desconectar físicamente el respaldo PS3 y cualquier otro USB de almacenamiento. Comprueba identidad, serial, diskseq, tamaño y montajes; sólo escribe tras confirmación explícita y permisos sudo. Relee y verifica SHA-512. La opción está incluida para ensayo de medios; no utilizar la ISO para reinstalar discos físicos hasta completar la prueba integral en VM y verificar un respaldo restaurable.
- El instalador añade una entrada explícita PROMETEO, conserva las originales. Preconfigura idioma, usuario, repositorios, particionado LVM cifrado, aplicaciones y perfiles; no fija disco ni contraseñas ni elimina las confirmaciones de borrado. Red y secretos indispensables se introducen en el instalador. El final de Debian copia el mismo archivo a /usr/local/bin/prometeo, configura dotfiles y acceso de aplicación sin descarga adicional de GitHub.
- Opciones 3–5: tres temas (carbon, amber, paper) para i3/Sway, copia anterior y restauración de dotfiles originales. Son configuraciones iniciales; no se han renderizado los escritorios reales en laboratorio.
- Opción 6: inventario APT, clasificación y motivos conocidos, sin desinstalar paquetes.
- Opción 7: abre KeePassXC local si está instalado. No restaura sesiones de cuentas ni crea bóveda automáticamente.
- Opción 8: acceso local al programa; conserva copia de ejecutable anterior si el usuario autoriza sustituirlo.
- Opción 9: pruebas internas.
- Opción 10: aplicar catálogo completo y perfil sobre Debian existente sin reinstalar, después de mostrar cambios y pedir aprobación. No elimina paquetes.

Toda la configuración pública está incorporada en el archivo fuente (CATALOG, THEMES, PRESEED, profile()). No hay secretos, código remoto ejecutado automáticamente, servidores, tokens ni cuenta externa en el núcleo. Las versiones se distribuyen con commit y hash fijados. El hash de este mismo canal no equivale a una firma de release con raíz independiente.

## Estado

17 pruebas internas aprobadas y controles adicionales de firma real sintética, menú sin privilegios y siembra repetida. No se construyó ISO real ni se arrancó VM en este entorno: faltan xorriso, QEMU y conectividad de terminal. El candidato no certifica instalación física, restauración de datos ni funcionamiento totalmente offline. No borrar discos internos. Consultar [evidencia y puertas pendientes](https://github.com/JuanManuelPM/prometeo/blob/a111bce2ed044df38faeff7257007d11f0e5afee/linux/factory/r1/TESTS.md).

[Código fuente exacto](https://github.com/JuanManuelPM/prometeo/blob/b890058a710f5a9bf16fc1fd10939d66a9c74c89/linux/factory/r1/Prometeo.py).
