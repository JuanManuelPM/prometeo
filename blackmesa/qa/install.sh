#!/bin/bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar como usuario normal'; exit 1; }
. /etc/os-release
[[ ${ID:-} == debian && ${VERSION_ID:-} == 13 ]] || { echo 'Requiere Debian 13'; exit 1; }
if pgrep -u "$UID" -f '(^|/)bm-lab.sh( |$)|(^|/)crear-iso.py( |$)' >/dev/null; then echo 'Validacion V10 en curso: no instalar QA ahora.'; exit 1; fi
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
wget --https-only -O "$tmp/source.b64" https://raw.githubusercontent.com/JuanManuelPM/prometeo/50ba0369b6d10053597544e1dbae021a1ea993e9/blackmesa/qa/bmqa.py.gz.b64
base64 -d "$tmp/source.b64" | gzip -d > "$tmp/bmqa.py"
printf '%s  %s\n' 1f738731fa1ec3f5a39182e2a982e4671572f65a5abafbb8fb76b846f1f449bd "$tmp/bmqa.py" | sha256sum -c -
base="$HOME/.local/share/blackmesa/qa"
mkdir -p "$base" "$HOME/.local/bin" "$HOME/.config/systemd/user"
sudo apt-get -o DPkg::Lock::Timeout=120 install -y --no-remove --no-install-recommends chromium python3-venv
python3 -m venv "$base/venv"
"$base/venv/bin/python" -m pip install 'playwright==1.57.0'
install -m 600 "$tmp/bmqa.py" "$base/bmqa.py"
cat > "$HOME/.local/bin/bmqa" <<'EOF'
#!/bin/sh
exec "$HOME/.local/share/blackmesa/qa/venv/bin/python" "$HOME/.local/share/blackmesa/qa/bmqa.py" "$@"
EOF
chmod 700 "$HOME/.local/bin/bmqa"
cat > "$HOME/.config/systemd/user/blackmesa-qa.service" <<'EOF'
[Unit]
Description=Black Mesa QA synthetic queue
[Service]
Type=oneshot
ExecStart=%h/.local/bin/bmqa poll
ExecStartPost=%h/.local/bin/bmqa sync
TimeoutStartSec=240
MemoryMax=1536M
TasksMax=160
UMask=0077
EOF
cat > "$HOME/.config/systemd/user/blackmesa-qa.timer" <<'EOF'
[Unit]
Description=Black Mesa QA scheduler
[Timer]
OnStartupSec=60s
OnUnitInactiveSec=180s
AccuracySec=15s
[Install]
WantedBy=timers.target
EOF
"$HOME/.local/bin/bmqa" pipeline
systemctl --user daemon-reload
echo 'QA instalado. Temporizador desactivado por defecto; no hay envio privado sin autorizacion.'
