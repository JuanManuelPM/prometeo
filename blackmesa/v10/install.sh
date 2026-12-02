#!/bin/bash
# Black Mesa V10: explicit update from exact tested source; no disk changes.
set -Eeuo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar como usuario normal'; exit 1; }
. /etc/os-release
[[ ${ID:-} == debian && ${VERSION_ID:-} == 13 ]] || { echo 'Requiere Debian 13'; exit 1; }
[[ -f "$HOME/.local/share/blackmesa/core.py" ]] || { echo 'Falta Black Mesa V9'; exit 1; }
d="$(mktemp -d)"
trap 'rm -rf -- "$d"' EXIT
wget --https-only -O "$d/core.b64" 'https://raw.githubusercontent.com/JuanManuelPM/prometeo/6f46110737a349dac4a970b8a87ab005432fd9cf/blackmesa/v10/bm10.py.gz.b64'
base64 -d "$d/core.b64" | gzip -d > "$d/bm10.py"
printf '%s  %s\n' 'e5811d4c8475f75d8097dcc1ef489916c4df263a66f201d3ab44713e6f665aed' "$d/bm10.py" | sha256sum -c -
python3 -m py_compile "$d/bm10.py"
sudo -v
python3 "$d/bm10.py" install
sudo install -m 755 -- "$HOME/.local/bin/bm-control" /usr/local/bin/bm
echo 'BLACK MESA V10 instalado. Super+Espacio o bm. Respaldo y estado privado requieren autorizacion.'
/usr/local/bin/bm estado
