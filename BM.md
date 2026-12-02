# BLACK MESA

## Conectar esta computadora (una sola vez)

Copiar el bloque con el botón de copiar. Pegar en la terminal con Ctrl+Shift+V y pulsar Enter. Introducir la contraseña local cuando sudo la solicite.

```bash
wget -O bm-conectar.sh https://raw.githubusercontent.com/JuanManuelPM/prometeo/7ac869ca9ba52fcbef73154f7d402879baad6042/blackmesa/connect.sh && python3 -c "import hashlib,pathlib; b=pathlib.Path('bm-conectar.sh').read_bytes(); assert hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()=='d7eb7e59fc42ab625acdf9e8484198422219bae5'" && bash -n bm-conectar.sh && bash bm-conectar.sh
```

En adelante, `bm` aplica la versión aprobada si todavía falta; `bm check` consulta novedades. Un temporizador de usuario avisa de nuevas revisiones cada 15 minutos. No ejecuta código nuevo sin autorización. El instalador conserva GNOME y los datos personales. El respaldo externo y la identidad portátil aún no están configurados.

Fuente: [conector](blackmesa/connect.sh) · [V8](blackmesa/v8.sh)
