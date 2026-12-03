#!/usr/bin/env python3
"""PROMETEO profile engine, development candidate. SPDX-License-Identifier: MIT"""
import argparse
import base64
import curses
import fcntl
import hashlib
import json
import os
import pathlib
import pwd
import shutil
import stat
import subprocess
import tempfile
import unittest

PF_ART = r'''                 .-""""-.
              .-'  _  _  `-.
             /    (o)(o)    \                    .
            |        /\      |                  / )   .
            |       .--.     /                 ( (   / )
             \      `--'    /                   ) \_/ (
              `-.___  ___.-'                    \     /
              ___/  \/  \___                     `-|-'
         ____/   \      /   \_____________         |
        /    \    `----'    /             `----.___|__
       /      \            /                     __)==)
      |   /|   \          /    .----------------'  |   .--.
      |   ||    `--------'    /                    |  /    \
      |   ||                 /                     `-/  o  |
      |   ||                /                       /  .__/ 
      \___/|               |                       /--'  |
           |      /\       |                      /     /|
           |     /  \      |                    _/     / |
          /     /    \     \                   /     /  |
         /_____/      \_____\                _/_____/  /_|
           P R O M E T E O    /    E L   F U E G O'''
PF_STATE = '.local/state/prometeo-profiles-v1'
PF_LIMIT = 2 * 1024 * 1024
PF_PROFILES = {
    'BASE': {'session': 'LXDE', 'session_file': '/usr/share/xsessions/LXDE.desktop',
             'purpose': 'Escritorio de rescate convencional, X11, bajo consumo',
             'packages': 'lxde-core lightdm lxterminal thunar x11-xserver-utils xdg-utils'.split(),
             'files': {'.config/lxsession/LXDE/autostart': '@lxpanel --profile LXDE\n@pcmanfm --desktop --profile LXDE\n@nm-applet\n@xscreensaver -no-splash\n',
                       '.config/gtk-3.0/settings.ini': '[Settings]\ngtk-theme-name=Adwaita\ngtk-icon-theme-name=Adwaita\ngtk-font-name=DejaVu Sans 10\n'}},
    'HACKER': {'session': 'i3', 'session_file': '/usr/share/xsessions/i3.desktop',
               'purpose': 'Mosaicos X11, teclado, terminal y bajo consumo',
               'packages': 'i3-wm i3status i3lock xss-lock xterm rofi xorg x11-xkb-utils x11-xserver-utils fonts-dejavu-core'.split(),
               'files': {'.config/i3/config': '''set $mod Mod4
font pango:DejaVu Sans Mono 10
floating_modifier $mod
default_border pixel 1
focus_follows_mouse no
bindsym $mod+Return exec xterm -bg '#111111' -fg '#c7e9b0'
bindsym $mod+d exec rofi -show drun
bindsym $mod+q kill
bindsym $mod+f fullscreen toggle
bindsym $mod+h split h
bindsym $mod+v split v
bindsym $mod+Shift+r restart
bindsym $mod+l exec i3lock -c 111111
exec --no-startup-id xsetroot -solid '#111111'
exec --no-startup-id setxkbmap latam
exec --no-startup-id xss-lock --transfer-sleep-lock -- i3lock --nofork -c 111111
client.focused #9fbc8f #111111 #c7e9b0 #9fbc8f #9fbc8f
bar {
 status_command i3status -c ~/.config/i3status/config
 position bottom
 colors {
  background #111111
  statusline #c7e9b0
 }
}
''', '.config/i3status/config': 'general {\n interval = 5\n colors = false\n}\norder += "tztime local"\ntztime local {\n format = "%H:%M"\n}\n'}},
    'MINIMAL': {'session': 'Sway', 'session_file': '/usr/share/wayland-sessions/sway.desktop',
                'purpose': 'Mosaicos Wayland, barra editorial y espacio negativo',
                'packages': 'sway swaybg swayidle swaylock waybar foot fuzzel mako-notifier fonts-dejavu-core xwayland'.split(),
                'files': {'.config/sway/config': '''set $mod Mod4
font pango:DejaVu Sans 10
floating_modifier $mod
default_border pixel 2
gaps inner 12
gaps outer 4
input type:keyboard xkb_layout latam
input type:touchpad tap enabled
output * bg #1e2529 solid_color
bindsym $mod+Return exec foot
bindsym $mod+d exec fuzzel
bindsym $mod+q kill
bindsym $mod+f fullscreen toggle
bindsym $mod+h splith
bindsym $mod+v splitv
bindsym $mod+Shift+r reload
bindsym $mod+l exec swaylock -f -c 1e2529
client.focused #d6c9a8 #1e2529 #e7e0d2 #d6c9a8 #d6c9a8
include /etc/sway/config.d/*
exec dbus-update-activation-environment --systemd WAYLAND_DISPLAY SWAYSOCK XDG_CURRENT_DESKTOP=sway
exec swayidle -w timeout 300 'swaylock -f -c 1e2529' before-sleep 'swaylock -f -c 1e2529'
exec mako
exec waybar
''', '.config/waybar/config': json.dumps({'layer':'top','position':'top','height':32,'margin-top':6,'margin-left':12,'margin-right':12,'modules-left':['sway/workspaces'],'modules-center':['clock'],'modules-right':['network','battery'],'clock':{'format':'{:%H:%M}'},'network':{'format-wifi':'{signalStrength}% WIFI','format-ethernet':'LAN','format-disconnected':'OFF'},'battery':{'format':'{capacity}%'}},indent=2)+'\n',
                '.config/waybar/style.css': '* {font-family: DejaVu Sans; font-size: 12px; border: none;}\nwindow#waybar {background: #293338; color: #e7e0d2;}\n#workspaces button {color: #e7e0d2; padding: 0 12px;}\n#workspaces button.focused {background: #d6c9a8; color: #1e2529;}\n#clock,#network,#battery {padding: 0 12px;}\n',
                '.config/foot/foot.ini': '[main]\nfont=DejaVu Sans Mono:size=11\n[colors]\nbackground=1e2529\nforeground=e7e0d2\n',
                '.config/fuzzel/fuzzel.ini': '[main]\nfont=DejaVu Sans:size=11\nterminal=foot\n[colors]\nbackground=293338ff\ntext=e7e0d2ff\nmatch=d6c9a8ff\nselection=1e2529ff\nselection-text=e7e0d2ff\nselection-match=d6c9a8ff\nborder=d6c9a8ff\n'}},
    'FRIENDLY': {'session': 'Xfce', 'session_file': '/usr/share/xsessions/xfce.desktop',
                 'purpose': 'Escritorio convencional de invitado; exige usuario sin administración',
                 'packages': 'xfce4 xfce4-goodies lightdm firefox-esr thunar adwaita-icon-theme fonts-dejavu-core'.split(),
                 'files': {'.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml': '<?xml version="1.0" encoding="UTF-8"?>\n<channel name="xsettings" version="1.0"><property name="Net" type="empty"><property name="ThemeName" type="string" value="Adwaita"/><property name="IconThemeName" type="string" value="Adwaita"/></property><property name="Gtk" type="empty"><property name="FontName" type="string" value="DejaVu Sans 11"/></property></channel>\n'}},
    'WORKSTATION': {'session': 'Plasma', 'session_file': '/usr/share/wayland-sessions/plasma.desktop',
                    'purpose': 'Producción, IDE/editor, terminal y herramientas de desarrollo',
                    'packages': 'kde-plasma-desktop konsole kate dolphin git build-essential python3-venv python3-pip'.split(),
                    'files': {'.config/kdeglobals': '[General]\nColorScheme=BreezeDark\nTerminalApplication=konsole\nfont=DejaVu Sans,10,-1,5,50,0,0,0,0,0\n[KDE]\nSingleClick=false\n[Icons]\nTheme=breeze-dark\n'}},
    'LABORATORY': {'session': 'QEMU aislado', 'session_file': None,
                   'purpose': 'VM desechable sin red, carpetas compartidas ni dispositivos físicos',
                   'packages': 'qemu-system-x86 qemu-system-gui qemu-utils'.split(),
                   'files': {'.config/prometeo/lab.json': '{"network":"none","disk":"ephemeral","memory_mib":2048,"vcpus":2}\n'}}
}
PF_PROFILES['BASE']['packages'] += ['network-manager-gnome','xscreensaver','fonts-dejavu-core','adwaita-icon-theme']
for name in ('HACKER','MINIMAL'):
    path = '.config/i3/config' if name == 'HACKER' else '.config/sway/config'
    cfg = PF_PROFILES[name]['files'][path]
    for direction in ('Left','Down','Up','Right'):
        cfg += f'bindsym $mod+{direction} focus {direction.lower()}\nbindsym $mod+Shift+{direction} move {direction.lower()}\n'
    for n in range(1,10):
        cfg += f'bindsym $mod+{n} workspace number {n}\nbindsym $mod+Shift+{n} move container to workspace number {n}\n'
    cfg += ('bindsym $mod+Shift+e exec i3-nagbar -t warning -m "Cerrar sesión?" -B Salir "i3-msg exit"\n' if name=='HACKER' else 'bindsym $mod+Shift+e exec swaynag -t warning -m "Cerrar sesión?" -b Salir "swaymsg exit"\n')
    PF_PROFILES[name]['files'][path] = cfg
PF_PATHS = {p for profile in PF_PROFILES.values() for p in profile['files']}


def pf_path(home, name, state=False):
    if name not in PF_PATHS and not (state and name in {PF_STATE+'/pending.json',PF_STATE+'/last.json',PF_STATE+'/lock'}):
        raise ValueError('Ruta no gestionada')
    home = pathlib.Path(home)
    if home.is_symlink() or not home.is_dir() or home.stat().st_uid != os.getuid():
        raise ValueError('HOME inseguro')
    p = home/name
    for q in [p, *[q for q in p.parents if q != home and home in q.parents]]:
        if q.is_symlink(): raise ValueError('Enlace simbólico rechazado')
    if p.exists() and (not p.is_file() or p.stat().st_uid != os.getuid() or p.stat().st_size > (32*PF_LIMIT if state else PF_LIMIT)):
        raise ValueError('Archivo no gestionable')
    return p


def pf_write(path, record):
    if record is None and not path.parent.exists(): return
    path.parent.mkdir(parents=True, exist_ok=True)
    if record is None:
        path.unlink(missing_ok=True)
    else:
        data = base64.b64decode(record['data'], validate=True)
        mode = record['mode']
        if not isinstance(mode,int) or mode < 0 or mode > 0o777 or mode & 0o022:
            raise ValueError('Permisos inseguros')
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            temp=pathlib.Path(f.name)
            try:
                os.fchmod(f.fileno(),mode); f.write(data); f.flush(); os.fsync(f.fileno()); os.replace(temp,path)
            finally: temp.unlink(missing_ok=True)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try: os.fsync(fd)
    finally: os.close(fd)


def pf_record(data, mode=0o600):
    return {'data':base64.b64encode(data).decode('ascii'),'mode':mode}


def pf_read(home, name):
    p=pf_path(home,name)
    if not p.exists(): return None
    mode=stat.S_IMODE(p.stat().st_mode)
    if mode & 0o7022: raise ValueError('Permisos originales inseguros; revisar manualmente')
    return pf_record(p.read_bytes(),mode)


def pf_validate_snapshot(snap):
    if not isinstance(snap,dict) or not snap or not set(snap)<=PF_PATHS: raise ValueError('Snapshot inválido')
    for record in snap.values():
        if record is None: continue
        if set(record)!={'data','mode'} or len(base64.b64decode(record['data'],validate=True))>PF_LIMIT: raise ValueError('Snapshot inválido')
        if type(record['mode']) is not int or not 0<=record['mode']<=0o777 or record['mode']&0o022: raise ValueError('Modo inválido')


def pf_recover(home, pending):
    if not pending.exists(): return
    tx=json.loads(pending.read_text()); before=tx['before']; after=tx['after']
    pf_validate_snapshot(before); pf_validate_snapshot(after)
    if set(before)!=set(after): raise ValueError('Journal inválido')
    if any(pf_read(home,k) not in (before[k],after[k]) for k in before): raise ValueError('Conflicto con cambios externos; no se restaura automáticamente')
    for k,v in before.items(): pf_write(pf_path(home,k),v)
    pf_write(pending,None)


def pf_apply(home, name=None, rollback=False):
    if (name is None)==(not rollback): raise ValueError('Elegir perfil o rollback')
    state=pathlib.Path(home)/PF_STATE
    for filename in ('pending.json','last.json','lock'): pf_path(home,PF_STATE+'/'+filename,True)
    state.mkdir(parents=True,exist_ok=True,mode=0o700)
    if state.stat().st_uid!=os.getuid() or stat.S_IMODE(state.stat().st_mode)&0o077: raise ValueError('Estado no privado')
    with os.fdopen(os.open(pf_path(home,PF_STATE+'/lock',True),os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        pending=pf_path(home,PF_STATE+'/pending.json',True); last=pf_path(home,PF_STATE+'/last.json',True)
        pf_recover(home,pending)
        if rollback:
            tx=json.loads(last.read_text()); before=tx['after']; after=tx['before']
            pf_validate_snapshot(before); pf_validate_snapshot(after)
            if set(before)!=set(after) or any(pf_read(home,k)!=v for k,v in before.items()): raise ValueError('Cambios externos; rollback cancelado')
        else:
            files=PF_PROFILES[name]['files']; before={k:pf_read(home,k) for k in files}; after={k:pf_record(v.encode()) for k,v in files.items()}
        if before==after: return False
        tx={'before':before,'after':after,'profile':name or 'ROLLBACK'}
        pf_write(pending,pf_record(json.dumps(tx,sort_keys=True).encode()))
        try:
            for k,v in after.items(): pf_write(pf_path(home,k),v)
            os.replace(pending,last)
            fd=os.open(state,os.O_RDONLY|os.O_DIRECTORY)
            try: os.fsync(fd)
            finally: os.close(fd)
        except BaseException:
            if pending.exists(): pf_recover(home,pending)
            raise
        return True


def pf_plan(name):
    p=PF_PROFILES[name]
    return {k:v for k,v in p.items() if k!='files'} | {'files':sorted(p['files']),'license':'MIT (original configurations)','origin':'Debian stable APT; verify configured repositories','version_policy':'APT candidate; exact versions not pinned','status':'development; graphical QA pending'}


def pf_step(index,key,count):
    if count<=0: return 0
    return (index+(-1 if key=='up' else 1 if key=='down' else 0))%count


def pf_choose(items):
    if not items: return None
    if not os.isatty(0) or not os.isatty(1) or os.environ.get('TERM') in (None,'dumb'):
        for i,item in enumerate(items,1): print(f'{i}. {item}')
        value=input('Número, Enter; 0 para salir: ').strip()
        return int(value)-1 if value.isdecimal() and 1<=int(value)<=len(items) else None
    def draw(screen):
        try: curses.curs_set(0)
        except curses.error: pass
        screen.keypad(True); index=0
        accent=0
        if curses.has_colors():
            try:
                curses.start_color(); curses.use_default_colors(); curses.init_pair(1,curses.COLOR_YELLOW,-1); accent=curses.color_pair(1)
            except curses.error: pass
        while True:
            screen.erase(); h,w=screen.getmaxyx()
            lines=PF_ART.splitlines() if h>=len(PF_ART.splitlines())+len(items)+5 and w>=max(map(len,PF_ART.splitlines()))+1 else ['P R O M E T E O']
            left=max(0,(w-max(map(len,lines)))//2)
            for y,line in enumerate(lines):
                if y<h-1: screen.addnstr(y,left,line,max(1,min(w-left-1,len(line))),accent)
            start=len(lines)+1; visible=max(1,h-start-2); offset=max(0,index-visible+1)
            for y,i in enumerate(range(offset,min(len(items),offset+visible)),start):
                if y<h-1: screen.addnstr(y,0,('> ' if i==index else '  ')+items[i],max(1,w-1),curses.A_REVERSE if i==index else 0)
            if h>1: screen.addnstr(h-2,0,'Flechas / Enter / Esc',max(1,w-1))
            screen.refresh(); k=screen.getch()
            if k in (10,13,curses.KEY_ENTER): return index
            if k in (27,ord('q')): return None
            index=pf_step(index,'up' if k==curses.KEY_UP else 'down' if k==curses.KEY_DOWN else '',len(items))
    return curses.wrapper(draw)


def pf_probe(args, timeout=30):
    try:
        p=subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        return {'status':'OK','stdout':p.stdout} if p.returncode==0 else {'status':'ERROR','exit':p.returncode}
    except (OSError,subprocess.TimeoutExpired): return {'status':'UNAVAILABLE'}


def pf_apt_rows(text, manual):
    rows=[]
    for line in text.splitlines():
        fields=line.split('\t')
        if len(fields)!=5 or fields[4]!='installed': continue
        name,arch,version,size,_=fields
        owners=[k for k,p in PF_PROFILES.items() if name.split(':')[0] in p['packages']]
        rows.append({'name':name,'arch':arch,'version':version,'installed_kib':int(size) if size.isdecimal() else None,
                     'manual':name in manual or name.split(':')[0] in manual,'profiles':owners,'reason':'profile dependency' if owners else 'UNKNOWN','origin':'UNKNOWN'})
    return rows


def pf_inventory():
    q=pf_probe(['/usr/bin/dpkg-query','-W','-f=${binary:Package}\t${Architecture}\t${Version}\t${Installed-Size}\t${db:Status-Status}\n']); m=pf_probe(['/usr/bin/apt-mark','showmanual'])
    apt={'status':q['status'],'manual_status':m['status'],'rows':pf_apt_rows(q.get('stdout',''),set(m.get('stdout','').splitlines()))}
    others={}
    for name,args in {'flatpak':['flatpak','list','--columns=application,version,origin,size,installation'],'nix':['nix','profile','list','--json'],'pip':['/usr/bin/python3','-m','pip','list','--format=json','--disable-pip-version-check']}.items():
        others[name]=pf_probe(args)
    return {'scope':'local read-only; pip only system interpreter; no automatic removal','apt':apt,'other_managers':others,'manual_portable':'NOT_IMPLEMENTED','origin_resolution':'UNKNOWN until repository evidence collected'}


def pf_vm_args(disk,iso,accelerator):
    if accelerator not in ('kvm','tcg'): raise ValueError('Acelerador inválido')
    # Both paths are generated in a private, comma-free /tmp directory, never /dev.
    for path in (disk,iso):
        if not str(path).startswith('/tmp/prometeo-lab-') or ',' in str(path): raise ValueError('Ruta VM no controlada')
    return ['/usr/bin/qemu-system-x86_64','-no-user-config','-machine','q35','-accel',accelerator,'-m','2048','-smp','2','-nic','none','-monitor','none','-serial','none','-drive',f'file={disk},format=qcow2,if=virtio','-drive',f'file={iso},media=cdrom,readonly=on,format=raw','-boot','order=d','-no-reboot']


def pf_copy_iso(source,dest,expected):
    if len(expected)!=128 or any(c not in '0123456789abcdef' for c in expected): raise ValueError('SHA512 inválido')
    fd=os.open(source,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,'rb') as src:
        st=os.fstat(src.fileno())
        if not stat.S_ISREG(st.st_mode) or not 0<st.st_size<=16*2**30: raise ValueError('ISO regular requerida')
        if shutil.disk_usage(dest.parent).free<st.st_size+3*2**30: raise ValueError('Espacio insuficiente')
        h=hashlib.sha512()
        with dest.open('xb') as target:
            while chunk:=src.read(1024*1024): h.update(chunk); target.write(chunk)
        if h.hexdigest()!=expected: raise ValueError('ISO no coincide con hash autenticado')


def pf_lab(source,expected):
    if not all(pathlib.Path(x).is_file() for x in ('/usr/bin/qemu-system-x86_64','/usr/bin/qemu-img')): raise ValueError('QEMU no instalado')
    if not (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')): raise ValueError('Requiere sesión gráfica')
    print('VM desechable sin red ni discos físicos. La virtualización no es una garantía absoluta de aislamiento.')
    if input('Iniciar VM con imagen autorizada [s/N]? ').strip().lower()!='s': return 1
    with tempfile.TemporaryDirectory(dir='/tmp',prefix='prometeo-lab-') as tmp:
        root=pathlib.Path(tmp); iso=root/'media.iso'; disk=root/'lab.qcow2'
        pf_copy_iso(source,iso,expected)
        subprocess.run(['/usr/bin/qemu-img','create','-f','qcow2',str(disk),'16G'],check=True)
        accel='kvm' if os.access('/dev/kvm',os.R_OK|os.W_OK) else 'tcg'
        return subprocess.run(pf_vm_args(disk,iso,accel),check=False).returncode


def pf_main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['list','plan','apply','rollback','test','inventory','lab'])
    parser.add_argument('profile',nargs='?',choices=sorted(PF_PROFILES)); parser.add_argument('--iso'); parser.add_argument('--sha512'); args=parser.parse_args(argv)
    if args.action=='test':
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(PFTests)); return 0 if result.wasSuccessful() else 1
    if args.action=='inventory': print(json.dumps(pf_inventory(),ensure_ascii=False,indent=2)); return 0
    if args.action=='list': print(json.dumps({k:pf_plan(k) for k in PF_PROFILES},ensure_ascii=False,indent=2)); return 0
    if args.action in ('plan','apply') and not args.profile: parser.error('Falta perfil')
    if args.action=='plan': print(json.dumps(pf_plan(args.profile),ensure_ascii=False,indent=2)); return 0
    if os.geteuid()==0: raise ValueError('No ejecutar perfiles como root')
    if args.action=='lab':
        if not args.iso or not args.sha512: parser.error('Se requiere --iso y --sha512 de origen autenticado')
        return pf_lab(pathlib.Path(args.iso),args.sha512)
    if args.action=='apply':
        plan=pf_plan(args.profile); print(json.dumps(plan,ensure_ascii=False,indent=2))
        if args.profile=='FRIENDLY':
            groups=subprocess.check_output(['/usr/bin/id','-Gn'],text=True).split()
            if pwd.getpwuid(os.getuid()).pw_name!='prometeo-guest' or any(g in groups for g in ('sudo','adm','wheel','docker','disk','lxd','libvirt')): raise ValueError('FRIENDLY requiere cuenta invitada separada sin privilegios')
        missing=[p for p in plan['packages'] if subprocess.run(['/usr/bin/dpkg-query','-W','-f=${db:Status-Status}',p],capture_output=True,text=True).stdout!='installed']
        if missing: raise ValueError('Dependencias pendientes: '+', '.join(missing))
        if plan['session_file'] and not pathlib.Path(plan['session_file']).is_file(): raise ValueError('Sesión no instalada')
    if input('Aplicar cambios de archivos listados con journal local [s/N]? ').strip().lower()!='s': return 1
    changed=pf_apply(pathlib.Path.home(),args.profile,rollback=args.action=='rollback'); print('Configuración escrita; no certifica sesión gráfica.' if changed else 'Sin cambios.'); return 0


class PFTests(unittest.TestCase):
    def test_profiles(self):
        self.assertEqual(len(PF_PROFILES),6); self.assertEqual(len({p['session'] for p in PF_PROFILES.values()}),6)
        for name in PF_PROFILES: self.assertTrue(pf_plan(name)['packages'])
    def test_apply_repeat_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            h=pathlib.Path(d); p=h/'.config/i3/config'; p.parent.mkdir(parents=True); p.write_text('old'); p.chmod(0o644)
            (h/'document.txt').write_text('keep'); self.assertTrue(pf_apply(h,'HACKER')); self.assertFalse(pf_apply(h,'HACKER'))
            self.assertTrue(pf_apply(h,rollback=True)); self.assertEqual(p.read_text(),'old'); self.assertEqual(stat.S_IMODE(p.stat().st_mode),0o644); self.assertEqual((h/'document.txt').read_text(),'keep')
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            h=pathlib.Path(d); (h/'.config').symlink_to('/tmp')
            with self.assertRaises(ValueError): pf_apply(h,'HACKER')
    def test_external_edit(self):
        with tempfile.TemporaryDirectory() as d:
            h=pathlib.Path(d); pf_apply(h,'HACKER'); p=h/'.config/i3/config'; p.write_text('user edit')
            with self.assertRaises(ValueError): pf_apply(h,rollback=True)
            self.assertEqual(p.read_text(),'user edit')
    def test_recover(self):
        with tempfile.TemporaryDirectory() as d:
            h=pathlib.Path(d); k='.config/i3/config'; before={k:None}; after={k:pf_record(b'new')}; p=h/PF_STATE/'pending.json'; p.parent.mkdir(parents=True,mode=0o700)
            pf_write(p,pf_record(json.dumps({'before':before,'after':after}).encode())); pf_write(pf_path(h,k),after[k]); pf_recover(h,p); self.assertFalse((h/k).exists()); self.assertFalse(p.exists())
    def test_invalid_snapshot(self):
        with self.assertRaises(ValueError): pf_validate_snapshot({'../../secret':None})
    def test_configs(self):
        import xml.etree.ElementTree as et
        json.loads(PF_PROFILES['MINIMAL']['files']['.config/waybar/config']); et.fromstring(PF_PROFILES['FRIENDLY']['files']['.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml']); self.assertEqual(json.loads(PF_PROFILES['LABORATORY']['files']['.config/prometeo/lab.json'])['network'],'none')
    def test_keys(self):
        self.assertEqual(pf_step(0,'up',3),2); self.assertEqual(pf_step(2,'down',3),0); self.assertEqual(pf_step(1,'other',3),1)
    def test_ascii(self):
        self.assertLessEqual(max(map(len,PF_ART.splitlines())),72); self.assertTrue(PF_ART.isascii())

    def test_inventory(self):
        rows=pf_apt_rows('i3-wm\tamd64\t1\t100\tinstalled\nother\tall\t2\t3\tconfig-files\n',{'i3-wm'})
        self.assertEqual(len(rows),1); self.assertEqual(rows[0]['profiles'],['HACKER']); self.assertEqual(rows[0]['installed_kib'],100)
    def test_vm_args(self):
        args=pf_vm_args('/tmp/prometeo-lab-x/disk','/tmp/prometeo-lab-x/iso','tcg'); self.assertIn('none',args); self.assertIn('readonly=on',args[args.index('-drive',args.index('-drive')+1)+1]); self.assertNotIn('/dev/', ' '.join(args))
        with self.assertRaises(ValueError): pf_vm_args('/dev/sda','/tmp/prometeo-lab-x/iso','tcg')
    def test_iso_hash(self):
        with tempfile.TemporaryDirectory() as d:
            h=pathlib.Path(d); p=h/'source'; p.write_bytes(b'test'); pf_copy_iso(p,h/'copy',hashlib.sha512(b'test').hexdigest()); self.assertEqual((h/'copy').read_bytes(),b'test')
            with self.assertRaises(ValueError): pf_copy_iso(p,h/'bad','0'*128)
    def test_all_profiles_apply(self):
        with tempfile.TemporaryDirectory() as d:
            h=pathlib.Path(d)
            for name in PF_PROFILES:
                self.assertTrue(pf_apply(h,name)); self.assertFalse(pf_apply(h,name)); self.assertTrue(pf_apply(h,rollback=True))
    def test_mode(self):
        with self.assertRaises(ValueError): pf_validate_snapshot({'.config/i3/config':{'data':'','mode':0o666}})


if __name__=='__main__':
    raise SystemExit(pf_main())
