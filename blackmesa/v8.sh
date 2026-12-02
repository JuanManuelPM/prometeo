#!/usr/bin/env bash
# Black Mesa V8 - laboratory update. No formatting, credentials or remote execution.
set -Eeuo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar como usuario normal, sin sudo delante.'; exit 1; }
. /etc/os-release
[[ ${ID:-} == debian && ${VERSION_ID:-} == 13 ]] || { echo 'Esta version requiere Debian 13.'; exit 1; }
[[ -f "$HOME/.config/sway/config" && -f "$HOME/.config/waybar/config" ]] || { echo 'Falta la configuracion base de Sway V5.'; exit 1; }
base="$HOME/.local/share/blackmesa"
state="$HOME/.local/state/blackmesa"
mkdir -p "$base" "$state" "$HOME/.local/bin" "$HOME/.local/share/applications"
exec > >(tee "$state/v8-last.log") 2>&1
echo 'BLACK MESA V8 | 1/4 Programas'
sudo sh -c 'apt-get update && DEBIAN_FRONTEND=noninteractive apt-get -y --no-remove --no-install-recommends install git curl ca-certificates restic syncthing wireguard-tools qemu-system-x86 qemu-system-gui qemu-utils ovmf virt-manager libvirt-daemon libvirt-daemon-driver-qemu libvirt-daemon-driver-storage libvirt-clients python3-pil fonts-dejavu-core'
echo 'BLACK MESA V8 | 2/4 Escritorio y accesos'
export BM_BASE="$base" BM_STATE="$state"
python3 - <<'PY'
import os, json, pathlib, re, shutil, tempfile, datetime, subprocess, html
from PIL import Image, ImageDraw, ImageFont
home=pathlib.Path.home()
base=pathlib.Path(os.environ['BM_BASE'])
state=pathlib.Path(os.environ['BM_STATE'])
backup=pathlib.Path(tempfile.mkdtemp(prefix='v8-backup-',dir=state))
files={}
def add(p,s,mode=0o600):
    files[home/p]=(s.encode() if isinstance(s,str) else s,mode)
def path(s): return home/s
cfg=path('.config/sway/config').read_text()
if not re.search(r'^output \* bg ',cfg,re.M): raise SystemExit('No se encontro el fondo original; no se modifica Sway.')
cfg=re.sub(r'^output \* bg .*$', 'output * bg ~/.local/share/blackmesa/wallpaper.png fill',cfg,flags=re.M)
cfg=re.sub(r'^gaps inner .*$', 'gaps inner 9',cfg,flags=re.M)
cfg=re.sub(r'^gaps outer .*$', 'gaps outer 5',cfg,flags=re.M)
cfg=re.sub(r'^exec env MOZ_ENABLE_WAYLAND=1 firefox-esr\s*$', 'exec ~/.local/bin/blackmesa-home',cfg,flags=re.M)
if not re.search(r'^bindsym \$mod\+space\s',cfg,re.M):
    cfg+='\nbindsym $mod+space exec ~/.local/bin/blackmesa-home\n'
add('.config/sway/config',cfg)
bar=json.loads(path('.config/waybar/config').read_text())
if not isinstance(bar,dict): raise SystemExit('Waybar no coincide con el perfil V5.')
bar['height']=36
bar['spacing']=8
bar['modules-left']=['custom/home','sway/workspaces','sway/mode']
bar['custom/home']={'format':'◉  BLACK MESA','tooltip':False,'on-click':'~/.local/bin/blackmesa-home'}
bar['clock']={'format':'{:%H:%M}','tooltip-format':'{:%d/%m/%Y}'}
add('.config/waybar/config',json.dumps(bar,indent=2,ensure_ascii=False)+'\n')
add('.config/waybar/style.css','''* { font-family: "DejaVu Sans"; font-size: 12px; min-height: 0; border: none; border-radius: 0; }
window#waybar { background: #101010; color: #ddd6ce; border-bottom: 1px solid #34271c; }
#custom-home { color: #ff9b42; font-weight: bold; padding: 0 15px; }
#workspaces button { color: #99928c; background: transparent; padding: 0 12px; }
#workspaces button.focused, #workspaces button.active { color: #101010; background: #ff9b42; }
#workspaces button.urgent { color: white; background: #a94330; }
#clock { color: #ff9b42; font-weight: bold; padding: 0 10px; }
#pulseaudio, #network, #battery, #tray, #mode { padding: 0 7px; }
#battery.warning { color: #ff9b42; } #battery.critical { color: #ff8060; }
''')
sites=[('ChatGPT','https://chatgpt.com/','chatgpt'),('WhatsApp','https://web.whatsapp.com/','whatsapp'),('Instagram','https://www.instagram.com/','instagram'),('Google Drive','https://drive.google.com/','drive'),('Gmail','https://mail.google.com/','gmail'),('GitHub','https://github.com/','github'),('YouTube','https://www.youtube.com/','youtube')]
cards=''.join('<a href="'+html.escape(url,quote=True)+'">'+html.escape(name)+'</a>' for name,url,_ in sites)
add('.local/share/blackmesa/home.html','''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Black Mesa</title><style>
*{box-sizing:border-box}body{margin:0;background:#101010;color:#eee6dc;font:16px system-ui;min-height:100vh;display:grid;place-items:center}main{width:min(720px,90vw)}header{color:#ff9b42;letter-spacing:.25em;font-weight:700;font-size:clamp(24px,5vw,45px);margin-bottom:36px}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}a{display:grid;place-items:center;min-height:72px;text-decoration:none;color:inherit;border:1px solid #48372a;background:#181614}a:hover,a:focus-visible{background:#ff9b42;color:#101010;outline:2px solid #ff9b42}footer{margin-top:28px;color:#aaa;font-size:12px;letter-spacing:.15em}
</style><main><header>◉ BLACK MESA</header><nav>'''+cards+'''</nav><footer>LOCAL / V8</footer></main></html>''')
add('.local/bin/blackmesa-home','#!/bin/sh\nexec firefox-esr --new-tab "file://$HOME/.local/share/blackmesa/home.html"\n',0o700)
for name,url,slug in sites:
    add('.local/share/applications/blackmesa-'+slug+'.desktop','[Desktop Entry]\nType=Application\nName='+name+'\nExec=firefox-esr '+url+'\nIcon=firefox-esr\nTerminal=false\nCategories=Network;\n',0o644)
add('.local/share/applications/blackmesa-home.desktop','[Desktop Entry]\nType=Application\nName=Black Mesa\nExec='+str(home/'.local/bin/blackmesa-home')+'\nIcon=applications-other\nTerminal=false\n',0o644)
add('.local/share/applications/blackmesa-lab.desktop','[Desktop Entry]\nType=Application\nName=Black Mesa LAB\nExec=virt-manager --connect qemu:///session\nIcon=virt-manager\nTerminal=false\nCategories=System;\n',0o644)
# Original locally generated wallpaper; no network images.
from io import BytesIO
im=Image.new('RGB',(1920,1080),'#101010')
d=ImageDraw.Draw(im)
orange='#ff9b42'
for x in range(72,1850,64):
    for y in range(72,1020,64): d.point((x,y),fill='#383028')
d.line((72,86,1848,86),fill='#35281e',width=2)
d.line((72,994,1848,994),fill='#35281e',width=2)
d.arc((870,325,1050,505),210,510,fill=orange,width=11)
d.line((901,461,953,395,977,429,1019,370),fill=orange,width=11,joint='curve')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
d.text((960,565),'B L A C K   M E S A',font=ImageFont.truetype(font,40),fill=orange,anchor='mm')
d.text((960,619),'L A B O R A T O R Y   /   0 8',font=ImageFont.truetype(font,14),fill='#9b9085',anchor='mm')
d.rectangle((72,1008,148,1013),fill=orange)
buf=BytesIO(); im.save(buf,format='PNG')
add('.local/share/blackmesa/wallpaper.png',buf.getvalue())
# Restore exact pre-update files or remove newly created ones, without touching other files.
manifest=[]
for p in files:
    if p.is_symlink() or (p.exists() and not p.is_file()):
        raise SystemExit('Ruta no regular; se conserva: '+str(p))
    rel=str(p.relative_to(home))
    existed=p.exists()
    if existed:
        dst=backup/'files'/rel; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dst)
    manifest.append({'path':rel,'existed':existed})
(backup/'manifest.json').write_text(json.dumps(manifest))
restore='''import json,pathlib,shutil
b=pathlib.Path(__file__).resolve().parent
h=pathlib.Path.home()
for item in json.loads((b/'manifest.json').read_text()):
 p=h/item['path']
 if item['existed']:
  p.parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(b/'files'/item['path'],p)
 elif p.is_file() or p.is_symlink(): p.unlink()
print('Configuracion anterior recuperada. Cerrar sesion y volver a entrar.')
'''
(backup/'restore.py').write_text(restore)
def write(p,data,mode):
    p.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.bm-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(data); os.fchmod(f.fileno(),mode)
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
try:
    # Wallpaper exists before Sway validates its configuration.
    for p,(data,mode) in files.items(): write(p,data,mode)
    if os.environ.get('SWAYSOCK'):
        subprocess.run(['sway','-C','-c',str(path('.config/sway/config'))],check=True)
except BaseException:
    subprocess.run(['python3',str(backup/'restore.py')],check=False)
    raise
(state/'last-backup').write_text(str(backup)+'\n')
print('Copia de configuraciones:',backup)
PY
echo 'BLACK MESA V8 | 3/4 Archivos y laboratorio'
docs="$(xdg-user-dir DOCUMENTS 2>/dev/null || true)"
[[ "$docs" == "$HOME/"* && "$docs" != "$HOME/" ]] || docs="$HOME/Documentos"
mkdir -p "$docs" "$HOME/Proyectos" "$HOME/Laboratorio" "$HOME/Descargas" "$HOME/.local/share/blackmesa/identidad"
cat > "$base/LEEME.txt" <<'EOF'
Documentos: archivos importantes. Proyectos: codigo y trabajo.
Laboratorio: experimentos. Descargas: temporal, no se borra automaticamente.
LAB: virt-manager con qemu:///session. Las VM requieren imagen y configuracion.
Restic instalado, pero todavia sin destino ni clave: NO existe respaldo externo.
Syncthing y WireGuard instalados, sin emparejar ni abrir puertos.
Firefox no se modifica ni se copian cookies. Inicia sesion personalmente.
No hay ejecucion remota habilitada. No subir identidad o credenciales a GitHub.
EOF
echo 'BLACK MESA V8 | 4/4 Aplicando'
if [[ -n ${SWAYSOCK:-} ]]; then
    swaymsg reload || echo 'Cerrar sesion para aplicar el tema.'
    pkill -u "$UID" -x waybar || true
    swaymsg exec waybar || echo 'Waybar se recupera al cerrar sesion.'
fi
echo '---'
echo 'LISTO V8 | Win+Espacio: panel | Win+D: aplicaciones | Black Mesa LAB: maquinas virtuales'
echo "KVM: $(if [[ -r /dev/kvm && -w /dev/kvm ]]; then echo accesible; else echo pendiente-de-verificacion; fi)"
echo 'Pendientes: respaldo externo, identidad portatil, emparejamiento y prueba real de VM.'
echo "Registro: $state/v8-last.log"
echo "Restaurar tema: python3 \"$(cat "$state/last-backup")/restore.py\""
