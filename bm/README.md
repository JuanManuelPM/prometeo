# PROMETEO · entrada permanente

**Lanzador v1 publicado y probado en laboratorio.** Factory (instalador USB y Debian) todavía NO certificado. No instalar ni borrar discos.

## Instalación del lanzador (una sola vez)

Cuando se autorice la prueba en la laptop, copiar el bloque completo con el botón de GitHub y pegarlo en la terminal, sin sudo.

```bash
d=$(mktemp -d) && wget --https-only -O "$d/prometeo.py" https://raw.githubusercontent.com/JuanManuelPM/prometeo/48c7ea591b96f424799b8816d6cfc61fcfc5bdfa/linux/launcher/prometeo.py && printf '%s  %s\n' 585a0487edbdafabd2d62f914b6951fa9e7f4e68a5a5933b9976ef7d5d8f9b16 "$d/prometeo.py" | sha256sum -c - && python3 "$d/prometeo.py" --install && export PATH="$HOME/.local/bin:$PATH" && hash -r && "$HOME/.local/bin/prometeo"
```

Después, escribir simplemente `prometeo`. Abre el menú local con animación ASCII y flechas/Enter. También existen `prometeo actualizar` y `prometeo diagnostico`. No se requiere red para abrirlo. No toca particiones, instala sólo el lanzador de usuario. Si hay una versión de usuario anterior, pide permiso y conserva una copia; el ejecutable del sistema no se modifica. La ruta se añade al PATH de la terminal actual; Debian normalmente añade ~/.local/bin al iniciar sesión. No modifica archivos de configuración del shell.

**Actualizar:** consulta el catálogo público de novedades y pendientes. No ejecuta comandos publicados como texto. La sustitución de código exige una release firmada con clave independiente, hash, versión superior y consentimiento. La firma real de producción aún no está disponible; la actualización de código queda bloqueada. El hash fijo del comando inicial verifica integridad, no equivale a una firma independiente.

- [Lanzador y pruebas](../linux/launcher/)
- [Pendientes públicos](../linux/launcher/status.json)
- [Estado acumulativo de Factory](../linux/factory/acceptance-20261203/)
- [Investigación V10](../linux/factory/acceptance-20261203/V10-INVESTIGATION.md)
- [Factory R1 histórico](../linux/factory/r1/)
- [Entrada anterior conservada](https://github.com/JuanManuelPM/prometeo/tree/b8ee48ce784fdf5ceac1c14587952cdf61fb9200/bm)

No conectar el USB ni el respaldo para probar el lanzador. No hace falta repetir la descarga inicial para consultar novedades.

## Plan de fabricación vigente

- [Plan maestro V2: 200 metas, 1.000 controles nuevos y 15 puertas integrales](../linux/factory/plan-v2/README.md). Diseño pendiente de ejecución; no es autorización para instalar o borrar discos.
