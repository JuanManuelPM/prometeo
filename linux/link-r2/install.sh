#!/bin/bash
set -Eeuo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar sin sudo'; exit 1; }
. /etc/os-release
[[ ${ID:-} == debian && ${VERSION_ID:-} == 13 ]] || { echo 'Requiere Debian 13'; exit 1; }
d="$HOME/.local/share/prometeo/link"; st="$HOME/.local/state/prometeo/link"
mkdir -p "$d" "$st" "$HOME/.local/bin" "$HOME/.config/systemd/user"
tmp=$(mktemp -d); trap 'rm -rf -- "$tmp"' EXIT
wget --https-only -O "$tmp/link.b64" https://raw.githubusercontent.com/JuanManuelPM/prometeo/a438cfcdaf43c101aaa2f8f1150403baa877b9d9/linux/link-r2/link.py.gz.b64
base64 -d "$tmp/link.b64" | gzip -d > "$tmp/link.py"
printf '%s  %s\n' 77de5d03138616fd235062e56583f57ffc86edd2f5e69ecabcd7ce924c79c6e9 "$tmp/link.py" | sha256sum -c -
python3 -m py_compile "$tmp/link.py"
for p in zenity bwrap; do command -v "$p" >/dev/null || { echo "Falta $p; no se activa Link"; exit 1; }; done
install -m 600 "$tmp/link.py" "$d/link.py"
cat > "$HOME/.local/bin/prometeo-link" <<'SH'
#!/bin/sh
exec /usr/bin/python3 "$HOME/.local/share/prometeo/link/link.py" "$@"
SH
chmod 700 "$HOME/.local/bin/prometeo-link"
cat > "$HOME/.config/systemd/user/prometeo-link.service" <<'UNIT'
[Unit]
Description=Prometeo authenticated private jobs
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 %h/.local/share/prometeo/link/link.py poll
TimeoutStartSec=180
MemoryMax=256M
TasksMax=48
CPUQuota=50%
UMask=0077
UNIT
cat > "$HOME/.config/systemd/user/prometeo-link.timer" <<'UNIT'
[Unit]
Description=Prometeo Link polling
[Timer]
OnStartupSec=10s
OnUnitInactiveSec=60s
AccuracySec=5s
[Install]
WantedBy=timers.target
UNIT
systemctl --user daemon-reload
if "$HOME/.local/bin/prometeo-link" authorize; then
  systemctl --user enable --now prometeo-link.timer
  systemctl --user start prometeo-link.service
  echo 'PROMETEO LINK activo. La primera orden publicada se procesa automaticamente.'
else
  echo 'LINK NO AUTORIZADO. No se activa el temporizador.'
  exit 1
fi
