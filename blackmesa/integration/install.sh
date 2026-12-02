#!/usr/bin/env bash
# One accumulated upgrade for V10 after local installer validation has stopped.
set -Eeuo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar como usuario normal'; exit 1; }
if pgrep -u "$UID" -f '(^|[ /])bm-lab\.sh( |$)|(^|[ /])crear-iso\.py( |$)' >/dev/null; then
  echo 'La validacion sigue en curso. No se modifica nada.'
  exit 2
fi
[[ -f "$HOME/.local/share/blackmesa/bm10.py" ]] || { echo 'Se requiere V10'; exit 1; }
dir=$(mktemp -d)
trap 'rm -rf -- "$dir"' EXIT
wget --https-only -O "$dir/report.py" https://raw.githubusercontent.com/JuanManuelPM/prometeo/3cf7f66960dc9a664b9c0a466d1b01a6ba5359be/blackmesa/integration/bm_report.py
printf '%s  %s\n' d4855614ed58c132c85ec9dd7d1677fbcdfd4750fe874604f11ad07ce3132b56 "$dir/report.py" | sha256sum -c -
python3 -m py_compile "$dir/report.py"
if [[ ! -x "$HOME/.local/bin/bmqa" ]]; then
  wget --https-only -O "$dir/qa.sh" https://raw.githubusercontent.com/JuanManuelPM/prometeo/513ac6b5a9e3add547a05bb89bf54cd0f4c496cd/blackmesa/qa/install.sh
  bash -n "$dir/qa.sh"
  bash "$dir/qa.sh"
fi
mkdir -p "$HOME/.local/bin"
install -m 700 "$dir/report.py" "$HOME/.local/bin/bm-report"
"$HOME/.local/bin/bm-report"
echo 'Integracion lista. No se habilito envio de datos ni ejecucion remota de shell.'
