#!/bin/bash
# Black Mesa - permanent local entry point. No secrets or remote root service.
set -Eeuo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar sin sudo.'; exit 1; }
. /etc/os-release
[[ ${ID:-} == debian && ${VERSION_ID:-} == 13 ]] || { echo 'Requiere Debian 13.'; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/bm" <<'BM'
#!/bin/bash
set -Eeuo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'No ejecutar bm con sudo.'; exit 1; }
s="$HOME/.local/state/blackmesa"
mkdir -p "$s"
url=https://raw.githubusercontent.com/JuanManuelPM/prometeo
known=2bdf3b6c0c61098764b406efbc4a3363bc65bf5c
blob=8553939d488f2dcf9de59b2e5c18ef1e49bccf57
check() {
  local v
  v=$(wget -q --timeout=15 --tries=1 -O - "$url/main/blackmesa/channel.txt") || { echo 'Sin conexion al canal.'; return 1; }
  [[ "$v" =~ ^[0-9a-f]{40}$ ]] || { echo 'Canal invalido.'; return 1; }
  if [[ "$v" != "$known" ]]; then
    echo "Nueva revision disponible: $v. Requiere revision y aprobacion."
    if [[ ${1:-} == notify && "$(cat "$s/last-notified" 2>/dev/null || true)" != "$v" ]]; then
      if command -v notify-send >/dev/null && notify-send 'Black Mesa' 'Nueva revision disponible. Abrir BM.md en GitHub.'; then
        printf '%s\n' "$v" > "$s/last-notified"
      fi
    fi
  else
    echo 'Canal V8: sin novedades.'
  fi
}
case "${1:-apply}" in
  check) check ;;
  notify) check notify ;;
  apply)
    if [[ "$(cat "$s/applied-revision" 2>/dev/null || true)" == "$known" ]]; then
      echo 'V8 ya aplicada.'
      check || true
      exit 0
    fi
    d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
    wget --https-only --timeout=30 --tries=2 -O "$d/v8.sh" "$url/$known/blackmesa/v8.sh"
    python3 - "$d/v8.sh" "$blob" <<'PY'
import hashlib,sys,pathlib
b=pathlib.Path(sys.argv[1]).read_bytes()
h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
if h!=sys.argv[2]: raise SystemExit('Archivo no coincide con la revision aprobada')
PY
    bash -n "$d/v8.sh"
    bash "$d/v8.sh"
    printf '%s\n' "$known" > "$s/applied-revision"
    ;;
  *) echo 'Uso: bm | bm check'; exit 2 ;;
esac
BM
bash -n "$tmp/bm"
sudo install -o root -g root -m 755 "$tmp/bm" /usr/local/bin/bm
mkdir -p "$HOME/.config/systemd/user"
cat > "$HOME/.config/systemd/user/blackmesa-check.service" <<'UNIT'
[Unit]
Description=Black Mesa: detectar nuevas revisiones
[Service]
Type=oneshot
ExecStart=/usr/local/bin/bm notify
NoNewPrivileges=true
TimeoutStartSec=35
UNIT
cat > "$HOME/.config/systemd/user/blackmesa-check.timer" <<'UNIT'
[Unit]
Description=Black Mesa: consulta periodica
[Timer]
OnStartupSec=2min
OnUnitInactiveSec=15min
RandomizedDelaySec=60
[Install]
WantedBy=timers.target
UNIT
if systemctl --user daemon-reload && systemctl --user enable --now blackmesa-check.timer; then
  echo 'Avisos de actualizaciones activados.'
else
  echo 'Avisos automaticos pendientes; bm check funciona manualmente.'
fi
echo 'Comando bm instalado. Aplicando V8.'
/usr/local/bin/bm
