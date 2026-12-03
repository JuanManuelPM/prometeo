#!/bin/bash
# PROMETEO R1: explicitly approved, additive upgrade for a running V10 system.
set -Eeuo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar como usuario normal, sin sudo delante.'; exit 1; }
. /etc/os-release
[[ ${ID:-} == debian && ${VERSION_ID:-} == 13 ]] || { echo 'Requiere Debian 13.'; exit 1; }
if pgrep -u "$UID" -f '(^|[ /])bm-lab\.sh( |$)|(^|[ /])crear-iso\.py( |$)' >/dev/null; then echo 'Validacion activa: no se modifica nada.'; exit 2; fi
legacy="$HOME/.local/share/blackmesa"
[[ -f "$legacy/bm10.py" && -f "$legacy/core.py" ]] || { echo 'Falta la base V10/V9.'; exit 1; }
root="$HOME/.local/share/prometeo"; state="$HOME/.local/state/prometeo"
mkdir -p "$root" "$state" "$HOME/.local/bin" "$HOME/.config/systemd/user" "$HOME/.local/share/applications"
exec > >(tee "$state/install.log") 2>&1
exec 9>"$state/install.lock"; flock -n 9 || { echo 'Instalacion ya activa.'; exit 2; }
tmp=$(mktemp -d); trap 'rm -rf -- "$tmp"' EXIT
get(){ wget --https-only --timeout=30 --tries=3 -O "$2" "https://raw.githubusercontent.com/JuanManuelPM/prometeo/$1"; }
get dc76b6b24b145e48f8fb6a31ae9153b799c146cb/linux/r1/control.py.gz.b64 "$tmp/control.b64"
base64 -d "$tmp/control.b64" | gzip -d > "$tmp/control.py"
printf '%s  %s\n' 6839b611babad717e0fec1d65577e46ffbe748ff8f9a518dc1febb739bcb8ff9 "$tmp/control.py" | sha256sum -c -
get 3cf7f66960dc9a664b9c0a466d1b01a6ba5359be/blackmesa/integration/bm_report.py "$tmp/bm_report.py"
printf '%s  %s\n' d4855614ed58c132c85ec9dd7d1677fbcdfd4750fe874604f11ad07ce3132b56 "$tmp/bm_report.py" | sha256sum -c -
get dd7655d99b9e6fe2e53ceaae3854180292c5b82f/linux/r1/vision.py "$tmp/vision.py"
printf '%s  %s\n' f543cea3957b90ba68c76bf946ad2f8baeb69e2d15de34673806df9f2234f866 "$tmp/vision.py" | sha256sum -c -
python3 -m py_compile "$tmp/control.py" "$tmp/bm_report.py" "$tmp/vision.py"
sudo -v
# QA failure must not block the rest of the console or be called success.
qa=not-installed
if [[ ! -x "$HOME/.local/bin/bmqa" ]]; then
  if get 513ac6b5a9e3add547a05bb89bf54cd0f4c496cd/blackmesa/qa/install.sh "$tmp/qa.sh" && bash -n "$tmp/qa.sh" && bash "$tmp/qa.sh"; then qa=installed; else qa=installation-failed; fi
else qa=existing; fi
printf '%s\n' "$qa" > "$state/qa-install-status"
vision=unavailable
if sudo apt-get -o DPkg::Lock::Timeout=120 install -y --no-remove --no-install-recommends tesseract-ocr tesseract-ocr-spa tesseract-ocr-eng; then vision=available; fi
backup=$(mktemp -d "$state/rollback-XXXXXX")
for f in bm bm-control prometeo; do
 if [[ -f "$HOME/.local/bin/$f" ]]; then cp -p -- "$HOME/.local/bin/$f" "$backup/$f"; fi
done
for f in control.py bm_report.py vision.py; do
 if [[ -f "$root/$f" ]]; then cp -p -- "$root/$f" "$backup/$f"; fi
 install -m 600 "$tmp/$f" "$root/$f"
done
# Validate read-only status before changing shortcuts.
python3 "$root/control.py" estado > "$state/preflight-status.json"
if [[ "$vision" == available ]]; then
  cat > "$HOME/.local/bin/prometeo-vision" <<'VSH'
#!/bin/sh
exec /usr/bin/python3 "$HOME/.local/share/prometeo/vision.py" "$@"
VSH
  chmod 700 "$HOME/.local/bin/prometeo-vision"
fi
cat > "$tmp/wrapper" <<'EOF'
#!/bin/sh
exec /usr/bin/python3 "$HOME/.local/share/prometeo/control.py" "$@"
EOF
install -m 700 "$tmp/wrapper" "$HOME/.local/bin/prometeo"
install -m 700 "$tmp/wrapper" "$HOME/.local/bin/bm-control"
install -m 700 "$tmp/wrapper" "$HOME/.local/bin/bm"
sudo install -m 755 "$tmp/wrapper" /usr/local/bin/prometeo
# V10 /usr/local/bin/bm remains compatible by its original local wrapper only if it delegates;
# replace it explicitly, retaining original user scripts above.
sudo install -m 755 "$tmp/wrapper" /usr/local/bin/bm
cat > "$HOME/.local/share/applications/blackmesa-control.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Prometeo
Exec=/usr/local/bin/prometeo
Icon=preferences-system
Terminal=false
Categories=System;
EOF
cat > "$HOME/.config/systemd/user/prometeo-report.service" <<'EOF'
[Unit]
Description=Prometeo private technical summary
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 %h/.local/share/prometeo/control.py send
TimeoutStartSec=45
UMask=0077
EOF
cat > "$HOME/.config/systemd/user/prometeo-report.timer" <<'EOF'
[Unit]
Description=Prometeo private summary schedule
[Timer]
OnStartupSec=2min
OnUnitInactiveSec=15min
[Install]
WantedBy=timers.target
EOF
# Rebrand only our existing Waybar entry, preserving all other settings.
python3 - "$backup" <<'PYBAR'
import pathlib,json,sys,shutil,tempfile,os
p=pathlib.Path.home()/'.config/waybar/config'
if p.is_file() and not p.is_symlink():
    try:
        d=json.loads(p.read_text()); entry=d.get('custom/home')
        if isinstance(entry,dict) and 'BLACK MESA' in entry.get('format',''):
            shutil.copy2(p,pathlib.Path(sys.argv[1])/'waybar-config'); entry['format']=entry['format'].replace('BLACK MESA','PROMETEO'); entry['on-click']='~/.local/bin/prometeo apps'
            fd,t=tempfile.mkstemp(dir=p.parent)
            with os.fdopen(fd,'w') as f: json.dump(d,f,ensure_ascii=False,indent=2)
            os.replace(t,p)
    except (ValueError,OSError,AttributeError,TypeError): print('Waybar conservado')
PYBAR
systemctl --user daemon-reload
# Never enable private return or QA automatically. Existing authorizations unchanged.
/usr/local/bin/prometeo estado | tee "$state/initial-status.json"
echo "PROMETEO R1 instalado. QA: $qa. Vision: $vision. Copias de scripts: $backup"
echo 'Sin borrado de discos ni cambios de firmware. Abrir con Super+Espacio o prometeo o bm.'
# Show consolidated control once, without requiring a separate command.
if [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]]; then /usr/local/bin/prometeo || true; fi
