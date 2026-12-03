#!/bin/bash
# PROMETEO INDEPENDENT R4: non-destructive pilot, no services activated.
set -Eeuo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar como usuario normal, sin sudo delante.'; exit 1; }
expected=ef4cb9262e705f4f7dc1a0c34267a2baff9c8c6a9ea587910565945619d8bfef
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
if [[ $# == 2 && $1 == --archive ]]; then
  cp -- "$2" "$scratch/source.tar.gz"
elif [[ $# == 0 ]]; then
  wget --https-only --timeout=30 --tries=3 -O "$scratch/source.b64" 'https://raw.githubusercontent.com/JuanManuelPM/prometeo/8b2e6f19719d349779badb9f9d907af7ebcb0d62/linux/independent/r4/source.tar.gz.b64'
  base64 -d "$scratch/source.b64" > "$scratch/source.tar.gz"
else
  echo 'Argumentos no permitidos.'; exit 1
fi
printf '%s  %s\n' "$expected" "$scratch/source.tar.gz" | sha256sum -c -
if ! python3 -c 'import cryptography, qrcode, PIL; from cryptography import x509; assert hasattr(x509.Certificate,"not_valid_before_utc")' 2>/dev/null; then
  echo 'Faltan dependencias oficiales de Debian para el piloto.'
  . /etc/os-release
  [[ ${ID:-} == debian && ${VERSION_ID:-} == 13 ]] || { echo 'Sistema no validado; no se instala nada.'; exit 1; }
  read -r -p 'Autorizar instalación de python3-cryptography, python3-qrcode y python3-pil? [s/N] ' answer
  [[ $answer == s || $answer == S ]] || exit 1
  sudo apt-get -o DPkg::Lock::Timeout=120 install --no-remove --no-install-recommends python3-cryptography python3-qrcode python3-pil
  python3 -c 'import cryptography, qrcode, PIL; from cryptography import x509; assert hasattr(x509.Certificate,"not_valid_before_utc")'
fi
release="$HOME/.local/share/prometeo-independent/releases/r4"
mkdir -p -- "$(dirname -- "$release")"
if [[ -e "$release" || -L "$release" ]]; then
  [[ -d "$release" && ! -L "$release" && -f "$release/source.tar.gz" ]] || { echo 'Estado previo incompatible; se conserva.'; exit 1; }
  printf '%s  %s\n' "$expected" "$release/source.tar.gz" | sha256sum -c -
else
  stage=$(mktemp -d "$(dirname -- "$release")/.r4-XXXXXX")
  cp -- "$scratch/source.tar.gz" "$stage/source.tar.gz"
  mv -T -- "$stage" "$release"
fi
mkdir "$scratch/code"
tar -xzf "$scratch/source.tar.gz" --no-same-owner --no-same-permissions -C "$scratch/code"
args=(--prepare)
if [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]] && command -v xdg-open >/dev/null; then args+=(--open); fi
python3 "$scratch/code/pilot.py" "${args[@]}"
echo 'Piloto local completo. No se han activado servicios, no se han enviado datos, no se han modificado discos.'
