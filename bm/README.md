# BLACK MESA · LINK

**Para la ThinkPad con V8 instalado: copiar este único comando.** Pegar en terminal (Ctrl+Shift+V) y Enter.

```bash
wget -O ~/bm-link.sh https://raw.githubusercontent.com/JuanManuelPM/prometeo/bea052d3d2c97106040bccd09968439ce64ac06b/blackmesa/link/install.sh && bash -n ~/bm-link.sh && bash ~/bm-link.sh
```

Comprueba la cola de GitHub cada 2 minutos durante la sesión. Ejecuta tareas únicamente en un sandbox sin red ni archivos personales; si no puede aislarlas, falla sin ejecutarlas en el host. Sin sudo para las tareas. No envía resultados ni credenciales. El primer trabajo es link-test-001. El aislamiento aún debe verificarse en Debian.

`bm estado` consulta resultados; `bm pausa` detiene el agente; `bm seguir` lo activa. Si el comando no está en PATH: `~/.local/bin/bm estado`.

[Instalador exacto](../blackmesa/link/install.sh) · [Cola pública](../blackmesa/link/queue.json)

---

# BLACK MESA · V8

Copiar el bloque con el icono de copiar de GitHub. Pegar en la terminal con Ctrl+Shift+V y Enter.

```bash
mkdir -p ~/.local/bin ~/.local/share/applications && printf '#!/bin/sh\nexec firefox-esr https://github.com/JuanManuelPM/prometeo/tree/main/bm\n' > ~/.local/bin/bm && chmod 700 ~/.local/bin/bm && printf '[Desktop Entry]\nType=Application\nName=Black Mesa Actualizaciones\nExec=%s/.local/bin/bm\nIcon=system-software-update\nTerminal=false\n' "$HOME" > ~/.local/share/applications/blackmesa-update.desktop && wget -O "$HOME/bm8.sh" https://raw.githubusercontent.com/JuanManuelPM/prometeo/2bdf3b6c0c61098764b406efbc4a3363bc65bf5c/blackmesa/v8.sh && bash -n "$HOME/bm8.sh" && bash "$HOME/bm8.sh"
```

Conserva GNOME y los archivos. Requiere Debian 13 y configuración V5. Crea un acceso Black Mesa Actualizaciones al menú y guarda la configuración anterior antes de cambiar el tema. El instalador todavía no se ha probado en la ThinkPad. No se habilita ejecución automática remota.
