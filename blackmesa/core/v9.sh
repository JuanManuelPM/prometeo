#!/usr/bin/env bash
# Black Mesa V9: local control center, declarative updates, encrypted backup.
set -Eeuo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar como usuario normal.'; exit 1; }
. /etc/os-release
[[ "${ID:-}" == debian && "${VERSION_ID:-}" == 13 ]] || { echo 'Se necesita Debian 13.'; exit 1; }
systemctl --user disable --now blackmesa-link.timer blackmesa-link.service 2>/dev/null || true
sudo apt-get install -y --no-install-recommends restic zenity python3 ca-certificates
d="$HOME/.local/share/blackmesa"
st="$HOME/.local/state/blackmesa/core"
mkdir -p "$d" "$st" "$HOME/.config/systemd/user" "$HOME/.local/share/applications" "$HOME/.local/bin"
chmod 700 "$st"
cat > "$d/core.py.new" <<'PY'
import datetime, getpass, html, json, os, pathlib, re, subprocess, sys, tempfile, urllib.request
H=pathlib.Path.home()
D=H/'.local/share/blackmesa'
S=H/'.local/state/blackmesa/core'
URL='https://raw.githubusercontent.com/JuanManuelPM/prometeo/main/blackmesa/core/profile.json'
PAGE='https://github.com/JuanManuelPM/prometeo/tree/main/bm'
SITES={'chatgpt':('ChatGPT','https://chatgpt.com/'),'whatsapp':('WhatsApp','https://web.whatsapp.com/'),'instagram':('Instagram','https://www.instagram.com/'),'drive':('Google Drive','https://drive.google.com/'),'gmail':('Gmail','https://mail.google.com/'),'github':('GitHub','https://github.com/'),'youtube':('YouTube','https://www.youtube.com/')}
COLORS={'orange':'#ff9b42','amber':'#eab54b','white':'#e9e2d9','green':'#9dcc87'}
DEFAULT={'schema':1,'revision':1,'accent':'orange','title':'BLACK MESA','apps':list(SITES)}
os.umask(0o077)
S.mkdir(parents=True,exist_ok=True)
def atomic(p,s):
    fd,tmp=tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd,'w') as f: f.write(s)
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def run(*a,**kw):
    return subprocess.run(a,check=True,text=True,**kw)
def validate(x):
    if type(x)!=dict or set(x)!=set(DEFAULT) or type(x['schema'])!=int or x['schema']!=1 or type(x['revision'])!=int or not 1<=x['revision']<=1000000: raise ValueError('Esquema no permitido')
    if type(x['accent'])!=str or x['accent'] not in COLORS: raise ValueError('Color no permitido')
    if type(x['title'])!=str or not re.fullmatch('[A-Z0-9 -]{1,28}',x['title']): raise ValueError('Titulo no permitido')
    a=x['apps']
    if type(a)!=list or not 1<=len(a)<=len(SITES) or any(type(v)!=str or v not in SITES for v in a) or len(set(a))!=len(a): raise ValueError('Aplicaciones no permitidas')
    return x
def render(p):
    links=''.join('<a href="'+SITES[k][1]+'">'+html.escape(SITES[k][0])+'</a>' for k in p['apps'])
    return '<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Black Mesa</title><style>body{background:#101010;color:#eee;font:16px system-ui;margin:0;min-height:100vh;display:grid;place-items:center}main{width:min(700px,90vw)}h1{color:'+COLORS[p['accent']]+';letter-spacing:.18em}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}a{color:inherit;text-decoration:none;border:1px solid #4b4036;min-height:72px;display:grid;place-items:center;background:#171513}a:hover,a:focus-visible{outline:2px solid '+COLORS[p['accent']]+'}small{display:block;margin-top:24px;color:#999}</style><main><h1>'+html.escape(p['title'])+'</h1><nav>'+links+'</nav><small>BLACK MESA / CORE '+str(p['revision'])+'</small></main></html>'
def apply(p):
    validate(p)
    old=S/'profile.json'
    if old.exists():
        prev=validate(json.loads(old.read_text()))
        if p['revision']<prev['revision'] or (p['revision']==prev['revision'] and p!=prev): raise ValueError('Revision repetida o anterior')
    atomic(D/'home.html',render(p))
    atomic(old,json.dumps(p))
def poll():
    req=urllib.request.Request(URL,headers={'User-Agent':'BlackMesaCore/9'})
    with urllib.request.urlopen(req,timeout=15) as r:
        if r.geturl()!=URL: raise ValueError('Redireccion rechazada')
        data=r.read(8193)
    if len(data)>8192: raise ValueError('Perfil demasiado grande')
    apply(json.loads(data))
    atomic(S/'last-poll',datetime.datetime.now().isoformat(timespec='seconds'))
def zen(*args):
    p=subprocess.run(['/usr/bin/zenity',*args],text=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    if p.returncode: return None
    return p.stdout.rstrip('\n')
def mount_info(path):
    path=pathlib.Path(path).resolve(strict=True)
    roots=[pathlib.Path('/media')/getpass.getuser(),pathlib.Path('/run/media')/getpass.getuser()]
    if not any(path.parent==r for r in roots): raise ValueError('Seleccionar la raiz de un disco montado en /media/usuario, no una carpeta interna')
    a=json.loads(run('findmnt','-J','-o','TARGET,UUID','--mountpoint',str(path),stdout=subprocess.PIPE).stdout)['filesystems']
    if len(a)!=1 or pathlib.Path(a[0]['target']).resolve()!=path or not a[0].get('uuid'): raise ValueError('Disco externo no verificado')
    return {'mount':str(path),'uuid':a[0]['uuid']}
def repository(c):
    if mount_info(c['mount'])!=c: raise ValueError('No esta conectado el disco elegido')
    p=pathlib.Path(c['mount'])/'BLACK-MESA-VAULT'
    if p.is_symlink(): raise ValueError('Repositorio no permitido')
    return p
def restic(c,*args,key=None,**kw):
    return run('/usr/bin/restic','-r',str(repository(c)),'--password-file',str(key or S/'vault.key'),*args,**kw)
def configure():
    path=zen('--file-selection','--directory','--title=Elegir disco externo para respaldo','--filename=/media/'+getpass.getuser()+'/')
    if not path: return
    c=mount_info(path)
    if subprocess.run(['zenity','--question','--text=Se creara BLACK-MESA-VAULT sin borrar otros archivos. La clave quedara en tu usuario, protegido por el cifrado del disco. Guarda la clave fuera de la laptop.']).returncode: return
    pw=zen('--password','--title=Clave de recuperacion del respaldo')
    if not pw: return
    if len(pw)<12 or pw!=zen('--password','--title=Repetir clave del respaldo'): raise ValueError('Clave distinta o menor a 12 caracteres')
    fd,tmp=tempfile.mkstemp(dir=S)
    try:
        with os.fdopen(fd,'w') as f: f.write(pw+'\n')
        r=repository(c)
        if r.exists():
            if not (r/'config').is_file(): raise ValueError('La carpeta ya existe y no es un repositorio Restic')
            restic(c,'snapshots','--json',key=tmp,stdout=subprocess.DEVNULL)
        else:
            restic(c,'init',key=tmp)
        os.replace(tmp,S/'vault.key')
        atomic(S/'vault.json',json.dumps(c))
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def config():
    return json.loads((S/'vault.json').read_text())
def backup():
    if not (S/'vault.json').exists(): return
    c=config()
    try: repository(c)
    except (ValueError,OSError,subprocess.CalledProcessError): return
    docs=pathlib.Path(run('xdg-user-dir','DOCUMENTS',stdout=subprocess.PIPE).stdout.strip())
    paths=[H/'Proyectos',H/'.config/sway',H/'.config/waybar']
    if docs!=H and H in docs.parents: paths.append(docs)
    paths=[str(p) for p in paths if p.is_dir() and not p.is_symlink()]
    if paths: restic(c,'backup','--tag','files','--',*paths)
    firefox=H/'.mozilla/firefox'
    running=any(subprocess.run(['pgrep','-u',str(os.getuid()),'-x',p],stdout=subprocess.DEVNULL).returncode==0 for p in ('firefox','firefox-esr','firefox-bin'))
    if not running and firefox.is_dir() and not firefox.is_symlink():
        restic(c,'backup','--tag','firefox','--',str(firefox))
        atomic(S/'last-firefox',datetime.datetime.now().isoformat(timespec='seconds'))
    atomic(S/'last-backup',datetime.datetime.now().isoformat(timespec='seconds'))
def restore():
    c=config()
    target=pathlib.Path(tempfile.mkdtemp(prefix='BlackMesa-Recuperado-',dir=H))
    snaps=json.loads(restic(c,'snapshots','--json',stdout=subprocess.PIPE).stdout)
    for tag in ('files','firefox'):
        if any(tag in (s.get('tags') or []) for s in snaps):
            restic(c,'restore','latest','--tag',tag,'--target',str(target))
    zen('--info','--text=Archivos recuperados en '+str(target)+'. No se reemplazaron tus archivos actuales.')
def status():
    def read(name): return (S/name).read_text() if (S/name).exists() else 'pendiente'
    return 'Ultima consulta: '+read('last-poll')+'\nRespaldo externo: '+('configurado' if (S/'vault.json').exists() else 'sin configurar')+'\nUltima copia: '+read('last-backup')+'\nPerfil Firefox: '+read('last-firefox')+'\nKVM: '+('accesible' if os.access('/dev/kvm',os.R_OK|os.W_OK) else 'pendiente')+'\nSecure Boot: verificar en instalacion definitiva.\nSin envio de datos ni ejecucion remota de shell.'
def gui():
    choice=zen('--list','--title=BLACK MESA','--width=440','--height=390','--column=Accion','Aplicaciones','Actualizaciones','Estado','Configurar respaldo','Respaldar ahora','Verificar respaldo','Recuperar copia','Laboratorio','Sincronizacion')
    if choice=='Aplicaciones': subprocess.Popen(['firefox-esr','--new-tab',(D/'home.html').as_uri()])
    elif choice=='Actualizaciones': subprocess.Popen(['firefox-esr',PAGE])
    elif choice=='Estado': zen('--info','--text='+status())
    elif choice=='Configurar respaldo': configure(); backup()
    elif choice=='Respaldar ahora':
        if not (S/'vault.json').exists(): configure()
        backup(); zen('--info','--text='+status())
    elif choice=='Verificar respaldo':
        restic(config(),'check','--read-data'); zen('--info','--text=Verificacion Restic completa')
    elif choice=='Recuperar copia':
        if not (S/'vault.json').exists(): configure()
        if (S/'vault.json').exists(): restore()
    elif choice=='Laboratorio': subprocess.Popen(['virt-manager','--connect','qemu:///session'])
    elif choice=='Sincronizacion': zen('--info','--text=Syncthing instalado. Falta emparejar la segunda computadora. No se publican archivos.')
def selftest():
    assert validate(DEFAULT)==DEFAULT
    assert 'https://chatgpt.com/' in render(DEFAULT)
    bad=[dict(DEFAULT,script='id'),dict(DEFAULT,accent='red;'),dict(DEFAULT,title='<script>'),dict(DEFAULT,apps=['https://otro']),dict(DEFAULT,revision=True),dict(DEFAULT,apps=['gmail','gmail'])]
    for x in bad:
        try: validate(x)
        except ValueError: continue
        raise AssertionError('Perfil invalido aceptado')
    print('8 pruebas de validacion y render OK')
def main():
    a=sys.argv[1] if len(sys.argv)>1 else 'panel'
    if a=='selftest': selftest()
    elif a=='init':
        if not (S/'profile.json').exists(): apply(DEFAULT)
    elif a=='poll': poll()
    elif a=='backup': backup()
    elif a=='estado': print(status())
    elif a=='panel': gui()
    else: raise ValueError('Usar bm, bm estado')
if __name__=='__main__':
    try: main()
    except Exception as e:
        print('BLACK MESA:',str(e),file=sys.stderr)
        if len(sys.argv)==1 or sys.argv[1]=='panel': zen('--error','--text='+html.escape(str(e)))
        sys.exit(1)
PY
python3 -m py_compile "$d/core.py.new"
python3 "$d/core.py.new" selftest
mv "$d/core.py.new" "$d/core.py"
python3 "$d/core.py" init
cat > "$HOME/.local/bin/bm" <<'SH'
#!/bin/sh
exec /usr/bin/python3 "$HOME/.local/share/blackmesa/core.py" "$@"
SH
chmod 700 "$HOME/.local/bin/bm"
sudo install -m 755 "$HOME/.local/bin/bm" /usr/local/bin/bm
cat > "$HOME/.local/share/applications/blackmesa-update.desktop" <<'DESK'
[Desktop Entry]
Type=Application
Name=Black Mesa Control
Exec=/usr/local/bin/bm
Icon=preferences-system
Terminal=false
Categories=System;
DESK
for action in poll backup; do
cat > "$HOME/.config/systemd/user/blackmesa-core-$action.service" <<UNIT
[Unit]
Description=Black Mesa Core $action
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 %h/.local/share/blackmesa/core.py $action
TimeoutStartSec=2h
UMask=0077
UNIT
done
cat > "$HOME/.config/systemd/user/blackmesa-core-poll.timer" <<'UNIT'
[Unit]
Description=Black Mesa declarative profile
[Timer]
OnStartupSec=20s
OnUnitInactiveSec=120s
AccuracySec=10s
[Install]
WantedBy=timers.target
UNIT
cat > "$HOME/.config/systemd/user/blackmesa-core-backup.timer" <<'UNIT'
[Unit]
Description=Black Mesa local encrypted backup
[Timer]
OnStartupSec=3min
OnUnitInactiveSec=1h
[Install]
WantedBy=timers.target
UNIT
systemctl --user daemon-reload
systemctl --user enable --now blackmesa-core-poll.timer blackmesa-core-backup.timer
systemctl --user start blackmesa-core-poll.service || echo 'Sin perfil remoto; se conserva el local.'
echo 'BLACK MESA V9 LISTO. El comando bm abre el panel. No se guardan credenciales en GitHub.'
/usr/local/bin/bm estado
