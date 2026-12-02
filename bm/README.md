# BLACK MESA · V8

Copiar el bloque con el icono de copiar de GitHub. Pegar en la terminal con Ctrl+Shift+V y Enter.

```bash
mkdir -p ~/.local/bin ~/.local/share/applications && printf '#!/bin/sh\nexec firefox-esr https://github.com/JuanManuelPM/prometeo/tree/main/bm\n' > ~/.local/bin/bm && chmod 700 ~/.local/bin/bm && printf '[Desktop Entry]\nType=Application\nName=Black Mesa Actualizaciones\nExec=%s/.local/bin/bm\nIcon=system-software-update\nTerminal=false\n' "$HOME" > ~/.local/share/applications/blackmesa-update.desktop && wget -O "$HOME/bm8.sh" https://raw.githubusercontent.com/JuanManuelPM/prometeo/2bdf3b6c0c61098764b406efbc4a3363bc65bf5c/blackmesa/v8.sh && bash -n "$HOME/bm8.sh" && bash "$HOME/bm8.sh"
```

Conserva GNOME y los archivos. Requiere Debian 13 y configuración V5. Crea un acceso Black Mesa Actualizaciones al menú y guarda la configuración anterior antes de cambiar el tema. El instalador todavía no se ha probado en la ThinkPad. No se habilita ejecución automática remota.
