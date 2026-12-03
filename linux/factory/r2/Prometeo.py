#!/usr/bin/python3
"""PROMETEO Factory R1. Single-file Debian 13 amd64 installer and profiles.
No external account; no arbitrary remote commands. Candidate: VM/physical gates pending.
"""
import argparse, array, base64, fcntl, gzip, hashlib, json, os, pathlib, pwd, re, shutil, stat, subprocess, sys, tempfile, time, datetime, platform, unittest
from pathlib import Path
VERSION = 'factory-r1.0.0'
BASE = 'https://cdimage.debian.org/debian-cd/current/amd64/iso-cd/'
KEYS = {'DF9B9C49EAA9298432589D76DA87E80D6294BE9B':'DA87E80D6294BE9B','10460DAD76165AD81FBC0CE9988021A964E6EA7D':'988021A964E6EA7D'}
CHUNK = 4*1024*1024
LOG = None
BLKGETDISKSEQ = 0x80081280
BLKGETSIZE64 = 0x80081272
BLKFLSBUF = 0x1261
def say(s):
    print(s, flush=True)
    if LOG is not None:
        with LOG.open('a', encoding='utf-8') as f:
            f.write(datetime.datetime.now().isoformat(timespec='seconds') + ' ' + s + '\n')

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def run(*args, capture=False):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE if capture else None).stdout

def retry(label, action, attempts=4):
    for i in range(attempts):
        try:
            return action()
        except (subprocess.CalledProcessError, OSError) as exc:
            if i == attempts - 1:
                raise RuntimeError(label + ': no pudo completarse después de varios intentos.') from exc
            delay = (3, 8, 20, 45, 60)[min(i, 4)]
            say(f'{label}: intento {i+1} falló. Reintentando en {delay} s.')
            time.sleep(delay)

def fetch(url, target, resume=False):
    def attempt():
        args = ['curl', '-q', '--fail', '--location', '--proto', '=https', '--proto-redir', '=https',
                '--connect-timeout', '20', '--max-time', '7200', '--speed-time', '90', '--speed-limit', '1024',
                '--progress-bar', '--output', str(target)]
        if resume and target.exists() and target.stat().st_size:
            args += ['--continue-at', '-']
        try:
            run(*args, url)
        except subprocess.CalledProcessError as e:
            if resume and e.returncode in (22, 33, 36) and target.exists():
                target.unlink(missing_ok=True)
            raise
    retry('Descarga', attempt, 5)

def verify_file(path, expected):
    with path.open('rb') as f:
        return digest_stream(f) == expected

def signed_image(directory):
    rows = []
    for line in (directory / 'SHA512SUMS').read_text(encoding='ascii').splitlines():
        m = re.fullmatch(r'([0-9a-fA-F]{128})[ \t]+\*?(debian-13\.\d+\.\d+-amd64-netinst\.iso)', line)
        if m:
            rows.append((m[2], m[1].lower()))
    require(len(rows) == 1, 'No hay exactamente una imagen Debian 13 netinst amd64 en la lista firmada.')
    name, digest = rows[0]
    version = tuple(map(int, name.split("-")[1].split(".")))
    require(version >= (13, 8, 0), "Imagen anterior al mínimo de esta versión (Debian 13.8).")
    return name, digest

def verify_manifest(directory):
    home = directory / 'gnupg'
    home.mkdir(mode=0o700)
    common = ('gpg', '--no-options', '--batch', '--homedir', str(home))
    for fingerprint, keyid in KEYS.items():
        path = directory / ('key-' + keyid + '.txt')
        fetch('https://www.debian.org/CD/key-' + keyid + '.txt', path)
        info = run(*common, '--with-colons', '--show-keys', str(path), capture=True)
        primary = []
        waiting = False
        for line in info.splitlines():
            fields = line.split(':')
            if fields[0] == 'pub':
                waiting = True
            elif fields[0] == 'fpr' and waiting:
                primary.append(fields[9]); waiting = False
        require(primary == [fingerprint], 'Huella de clave Debian inesperada.')
        run(*common, '--import', str(path))
    status = run(*common, '--status-fd', '1', '--verify', str(directory / 'SHA512SUMS.sign'),
                 str(directory / 'SHA512SUMS'), capture=True)
    lines = [line.split()[1:] for line in status.splitlines() if line.startswith('[GNUPG:] ')]
    bad = {'BADSIG', 'ERRSIG', 'REVKEYSIG', 'EXPKEYSIG', 'EXPSIG', 'KEYREVOKED', 'KEYEXPIRED', 'SIGEXPIRED', 'NO_PUBKEY'}
    require(not any(x[0] in bad for x in lines), 'Firma no válida, vencida o revocada.')
    require(any(x[0] == 'VALIDSIG' and (x[1] in KEYS or x[-1] in KEYS) for x in lines),
            'No hay firma válida de una clave oficial fijada.')

def get_iso(cache):
    # Siempre obtener y autenticar un manifiesto actual. Nunca confiar en un hash guardado sin firma.
    with tempfile.TemporaryDirectory(prefix='manifest-', dir=cache) as tmp:
        directory = Path(tmp)
        for name in ('SHA512SUMS', 'SHA512SUMS.sign'):
            fetch(BASE + name, directory / name)
        verify_manifest(directory)
        name, expected = signed_image(directory)
    floor = cache / 'highest-version'
    version = tuple(map(int, name.split('-')[1].split('.')))
    if floor.exists():
        previous = tuple(map(int, floor.read_text().strip().split('.')))
        require(version >= previous, 'El manifiesto ofrece una versión anterior a la ya autenticada.')
    with tempfile.NamedTemporaryFile(mode='w', dir=cache, delete=False) as f:
        f.write('.'.join(map(str, version)) + '\n'); pending = Path(f.name)
    pending.replace(floor)
    iso = cache / name
    part = cache / (name + '.partial')
    if iso.exists() and verify_file(iso, expected):
        say('ISO existente: firma del manifiesto y hash comprobados nuevamente.')
        return iso, expected
    if iso.exists():
        iso.unlink()
    if part.exists() and verify_file(part, expected):
        part.replace(iso)
        return iso, expected
    require(shutil.disk_usage(cache).free >= 3*1024**3, 'Liberá al menos 3 GiB y ejecutá nuevamente el mismo comando.')
    say('Descargando ' + name + ' (la descarga se conserva si se interrumpe).')
    fetch(BASE + name, part, resume=True)
    say('Comprobando SHA-512...')
    if not verify_file(part, expected):
        say('Hash incorrecto. Se elimina solo la descarga parcial y se intenta una descarga limpia.')
        part.unlink()
        fetch(BASE + name, part, resume=True)
        if not verify_file(part, expected):
            part.unlink()
            raise RuntimeError('La ISO no coincide con el manifiesto firmado. No se grabará nada.')
    part.replace(iso)
    return iso, expected

def digest_stream(f, length=None, progress=None):
    h = hashlib.sha512(); total = 0; last = 0
    while length is None or total < length:
        data = f.read(CHUNK if length is None else min(CHUNK, length - total))
        if not data:
            break
        h.update(data); total += len(data)
        if progress and (time.monotonic() - last >= 1 or total == length):
            progress(total); last = time.monotonic()
    if length is not None:
        require(total == length, 'Lectura incompleta.')
    return h.hexdigest()

def newc(files):
    result = bytearray()
    for idx, (name, data) in enumerate(list(files.items()) + [('TRAILER!!!', b'')], 1):
        n = name.encode() + b'\0'
        fields = [idx, 0o100644 if name != 'TRAILER!!!' else 0, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(n), 0]
        result.extend(b'070701' + ''.join(f'{v:08x}' for v in fields).encode())
        result.extend(n); result.extend(b'\0' * (-len(result) % 4))
        result.extend(data); result.extend(b'\0' * (-len(result) % 4))
    result.extend(b'\0' * (-len(result) % 512))
    return bytes(result)

def seeded_initrd(original, target, preseed):
    # Concatenated gzip member containing independent newc archive; Linux initramfs supports this format.
    raw = original.read_bytes()
    archive = newc({'preseed.cfg': preseed})
    with target.open('wb') as f:
        f.write(raw); f.write(gzip.compress(archive, mtime=0))
    with gzip.open(target, 'rb') as f:
        tail = b''
        while chunk := f.read(1024*1024): tail = (tail+chunk)[-len(archive):]
    require(tail == archive, 'No se pudo verificar el preseed temprano.')

def iso_extract(iso, path, target):
    run('xorriso','-osirrox','on','-indev',str(iso),'-extract',path,str(target))
    require(target.is_file(), 'No se encontro ' + path)
    target.chmod(stat.S_IMODE(target.stat().st_mode) | stat.S_IWUSR)

def boot_report(iso):
    result=subprocess.run(['xorriso','-indev',str(iso),'-report_el_torito','plain','-report_system_area','plain'],check=True,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT).stdout
    require(re.search(r'El Torito boot img\s*:.*\bBIOS\b',result) and re.search(r'El Torito boot img\s*:.*\bUEFI\b',result), 'No se confirman arranque BIOS y UEFI; no se grabara.')
    return result

def xorriso_preflight(cache):
    # Exercise actual installed xorriso with the same variable-length command
    # delimiter and map/overwrite operations, before any USB selection.
    with tempfile.TemporaryDirectory(prefix='prometeo-preflight-', dir=cache) as tmp:
        folder=Path(tmp)
        a=folder/'a'; b=folder/'b'; a.write_bytes(b'original\n'); b.write_bytes(b'replacement\n')
        base=folder/'base.iso'; out=folder/'out.iso'
        run('xorriso','-outdev',str(base),'-mkdir','/prometeo','--','-map',str(a),'/prometeo/a','-commit','-end')
        run('xorriso','-indev',str(base),'-outdev',str(out),'-overwrite','on','-map',str(b),'/prometeo/a','-mkdir','/extra','--','-map',str(a),'/extra/b','-commit','-end')
        for name, expected in [('/prometeo/a',b.read_bytes()),('/extra/b',a.read_bytes())]:
            recovered=folder/('read-'+Path(name).name)
            iso_extract(out,name,recovered)
            require(recovered.read_bytes()==expected,'La prueba local de xorriso no coincide: '+name)
    say('Prueba local xorriso: creación, delimitador, reemplazo y lectura OK.')

def build(original, expected, cache):
    require(shutil.disk_usage(cache).free >= 3*1024**3, 'Liberá al menos 3 GiB de espacio local.')
    xorriso_preflight(cache)
    boot_report(original)
    with tempfile.TemporaryDirectory(prefix='prometeo-build-',dir=cache) as tmp:
        folder=Path(tmp)
        files=payload(folder)
        mappings={'/prometeo/'+k:folder/k for k in files}
        stock_initrd=folder/'stock-initrd.gz'
        iso_extract(original,'/install.amd/initrd.gz',stock_initrd)
        seeded=folder/'initrd.gz'
        seeded_initrd(stock_initrd,seeded,files['preseed.cfg'])
        mappings['/prometeo/initrd.gz']=seeded
        for path,entry in [('/boot/grub/grub.cfg',GRUB_ENTRY),('/isolinux/txt.cfg',BIOS_ENTRY)]:
            target=folder/Path(path).name
            iso_extract(original,path,target)
            old=target.read_text()
            require('prometeo' not in old.lower(), 'La imagen de entrada no parece original.')
            target.write_text(entry+old if path.endswith('txt.cfg') else old+entry)
            mappings[path]=target
        sums=folder/'md5sum.txt'
        iso_extract(original,'/md5sum.txt',sums)
        rows=sums.read_text().splitlines()
        # Keep the original media-check list except for files that we changed.
        names={p.lstrip('/') for p in mappings}
        kept=[]
        for row in rows:
            m=re.match(r'^[0-9a-fA-F]{32}\s+\*?(?:\./)?(.*)$',row)
            if not m or m[1] not in names:
                kept.append(row)
        for p, f in sorted(mappings.items()):
            kept.append(hashlib.md5(f.read_bytes(),usedforsecurity=False).hexdigest()+'  .'+p)
        sums.write_text('\n'.join(kept)+'\n')
        mappings['/md5sum.txt']=sums
        output=folder/'prometeo.iso'
        args=['xorriso','-indev',str(original),'-outdev',str(output),'-overwrite','on','-mkdir','/prometeo','--']
        for p,f in mappings.items(): args.extend(['-map',str(f),p])
        args.extend(['-boot_image','any','replay','-commit','-end'])
        run(*args)
        boot_report(output)
        for i,(p,f) in enumerate(mappings.items()):
            check=folder/('check-'+str(i))
            iso_extract(output,p,check)
            require(check.read_bytes()==f.read_bytes(),'La ISO derivada no contiene el archivo esperado: '+p)
        require(verify_file(original, expected), 'La ISO oficial cambió durante la preparación.')
        require(output.stat().st_size % 512 == 0, 'Tamaño ISO inválido.')
        with output.open('rb') as stream: derived=digest_stream(stream)
        dest=cache/'prometeo-factory.iso'
        output.replace(dest)
        return dest,derived

# Explicit, public package catalog. Personal credentials and documents never enter it.
CATALOG = {
 'sudo':'administración explícita', 'python3':'núcleo de Prometeo', 'ca-certificates':'HTTPS',
 'curl':'descargas verificadas', 'git':'versionado local', 'gnupg':'verificar Debian',
 'xorriso':'construir ISO', 'udisks2':'desmontar USB seleccionado',
 'firefox-esr':'navegación', 'thunar':'archivos', 'network-manager':'red',
 'network-manager-gnome':'control de red', 'fonts-dejavu-core':'tipografía',
 'i3-wm':'escritorio X11 ligero', 'i3status':'estado X11', 'i3lock':'bloqueo X11',
 'xss-lock':'bloqueo automático X11', 'xterm':'terminal de recuperación', 'rofi':'lanzador X11',
 'sway':'escritorio Wayland', 'swaybg':'fondo Wayland', 'swaylock':'bloqueo Wayland',
 'swayidle':'bloqueo automático Wayland', 'waybar':'estado Wayland', 'foot':'terminal Wayland',
 'fuzzel':'lanzador Wayland', 'mako-notifier':'notificaciones', 'xwayland':'compatibilidad X11',
 'brightnessctl':'brillo', 'pavucontrol':'audio', 'pulseaudio-utils':'control de audio',
 'mate-polkit':'autorizaciones de sesión', 'dbus-user-session':'sesión local',
 'apparmor':'confinamiento', 'ufw':'firewall', 'unattended-upgrades':'seguridad APT',
 'restic':'respaldo cifrado', 'keepassxc':'bóveda local', 'xdg-utils':'integración escritorio',
 'dunst':'notificaciones X11', 'x11-xserver-utils':'configuración X11', 'x11-xkb-utils':'teclado X11',
 'xdg-desktop-portal-wlr':'portal Wayland', 'xdg-desktop-portal-gtk':'portal GTK',
}
THEMES={'carbon':('17191d','e5e7eb','90b7c4','30353d'), 'amber':('171513','ded4c7','e99543','383431'), 'paper':('f0e9da','2d2925','a34c30','d9d1c1')}
PRESEED = '''# PROMETEO. No claves, disco fijo ni confirmaciones destructivas pregrabadas.
d-i debian-installer/locale string es_AR.UTF-8
d-i debian-installer/country string AR
d-i keyboard-configuration/xkb-keymap select latam
d-i netcfg/get_hostname string prometeo
d-i netcfg/get_domain string
d-i mirror/country string manual
d-i mirror/http/hostname string deb.debian.org
d-i mirror/http/directory string /debian
d-i mirror/http/proxy string
d-i mirror/suite string trixie
d-i clock-setup/utc boolean true
d-i time/zone string America/Argentina/Buenos_Aires
d-i partman-auto/method string crypto
d-i partman-auto/choose_recipe select atomic
d-i partman-auto-lvm/guided_size string max
d-i passwd/root-login boolean false
d-i passwd/user-fullname string Usuario
d-i passwd/username string usuario
d-i apt-setup/disable-cdrom-entries boolean true
d-i apt-setup/use_mirror boolean true
d-i apt-setup/services-select multiselect security, updates
tasksel tasksel/first multiselect standard, desktop, lxde-desktop
d-i pkgsel/run_tasksel boolean true
d-i pkgsel/include string ''' + ' '.join(CATALOG) + '''
d-i pkgsel/upgrade select none
popularity-contest popularity-contest/participate boolean false
d-i preseed/late_command string sh /cdrom/prometeo/late.sh
'''
# Keep stock boot entries. Only the explicitly chosen Prometeo entry has preseed.
BOOT_ARGS = 'auto=true priority=high locale=es_AR.UTF-8 keymap=latam'
GRUB_ENTRY = "\nmenuentry 'PROMETEO - Debian cifrado (instalacion guiada)' {\n    linux /install.amd/vmlinuz "+BOOT_ARGS+" ---\n    initrd /prometeo/initrd.gz\n}\n"
BIOS_ENTRY = "\nlabel prometeo\n    menu label ^PROMETEO - Debian cifrado\n    kernel /install.amd/vmlinuz\n    append initrd=/prometeo/initrd.gz "+BOOT_ARGS+" ---\n"
DESKTOP = '''[Desktop Entry]
Type=Application
Name=Prometeo
Comment=Configuracion, perfiles y preparacion USB
Exec=prometeo
Terminal=true
Categories=System;
'''
LATE = '''#!/bin/sh
set -eu
src=/cdrom/prometeo
(cd "$src" && sha256sum -c PAYLOAD.sha256)
mkdir -p /target/usr/local/bin /target/usr/share/applications
cp "$src/Prometeo.py" /target/usr/local/bin/prometeo
chmod 755 /target/usr/local/bin/prometeo
cp "$src/prometeo.desktop" /target/usr/share/applications/prometeo.desktop
chmod 644 /target/usr/share/applications/prometeo.desktop
# No iniciar servicios de red o firewall dentro del instalador.
mkdir -p /target/etc/apt/apt.conf.d /target/var/lib/prometeo
printf '%s\\n' 'APT::Periodic::Update-Package-Lists "1";' 'APT::Periodic::Unattended-Upgrade "1";' > /target/etc/apt/apt.conf.d/52prometeo-periodic
in-target /usr/local/bin/prometeo --check-base
in-target runuser -u usuario -- env HOME=/home/usuario /usr/local/bin/prometeo --seed
# Set the X11 session only if its real config validator passes. LXDE stays available.
if [ -f /target/usr/share/xsessions/i3.desktop ] && [ -d /target/etc/lightdm ] && in-target runuser -u usuario -- i3 -C -c /home/usuario/.config/i3/config; then
    mkdir -p /target/etc/lightdm/lightdm.conf.d
    printf '%s\\n' '[Seat:*]' 'user-session=i3' > /target/etc/lightdm/lightdm.conf.d/60-prometeo.conf
else
    printf '%s\\n' 'fallback session retained; i3 not validated' > /target/var/lib/prometeo/desktop-warning
fi
# Set firewall for next boot, not in the installer network namespace.
test -f /target/etc/ufw/ufw.conf
sed -i 's/^ENABLED=.*/ENABLED=yes/' /target/etc/ufw/ufw.conf
grep -qx 'ENABLED=yes' /target/etc/ufw/ufw.conf
in-target systemctl enable ufw.service
printf '%s\\n' 'payload-and-packages-installed; boot-and-security-not-yet-verified' > /target/var/lib/prometeo/base-stage
'''

def payload(folder):
    files={'Prometeo.py':Path(__file__).read_bytes(),'preseed.cfg':PRESEED.encode(),'late.sh':LATE.encode(),'prometeo.desktop':DESKTOP.encode()}
    files['PAYLOAD.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in files.items()).encode()
    for k,v in files.items(): (folder/k).write_bytes(v)
    return files

def profile(theme):
    bg,fg,accent,dim=THEMES[theme]
    common=f'''set $mod Mod4
font pango:DejaVu Sans Mono 10
floating_modifier $mod
focus_follows_mouse no
default_border pixel 2
gaps inner 8
gaps outer 3
client.focused #{accent} #{accent} #{bg} #{accent} #{accent}
client.unfocused #{dim} #{bg} #{fg} #{dim} #{dim}
bindsym $mod+Return exec firefox-esr
bindsym $mod+b exec thunar
bindsym $mod+n exec nm-connection-editor
bindsym $mod+p exec pavucontrol
bindsym $mod+q kill
bindsym $mod+f fullscreen toggle
'''
    for k in ('Left','Down','Up','Right'):
        common+=f'bindsym $mod+{k} focus {k.lower()}\nbindsym $mod+Shift+{k} move {k.lower()}\n'
    for i in range(1,10): common+=f'bindsym $mod+{i} workspace number {i}\nbindsym $mod+Shift+{i} move container to workspace number {i}\n'
    common+='bindsym XF86AudioRaiseVolume exec pactl set-sink-volume @DEFAULT_SINK@ +5%\nbindsym XF86AudioLowerVolume exec pactl set-sink-volume @DEFAULT_SINK@ -5%\nbindsym XF86AudioMute exec pactl set-sink-mute @DEFAULT_SINK@ toggle\nbindsym XF86MonBrightnessUp exec brightnessctl set +5%\nbindsym XF86MonBrightnessDown exec brightnessctl set 5%-\n'
    sway=common+f'''input type:keyboard xkb_layout latam
input type:touchpad tap enabled
output * bg #{bg} solid_color
bindsym $mod+Shift+Return exec foot
bindsym $mod+space exec foot -e prometeo
bindsym $mod+d exec fuzzel
bindsym $mod+l exec swaylock -f -c {bg}
bindsym $mod+h splith
bindsym $mod+v splitv
bindsym $mod+e layout toggle split
bindsym $mod+s layout stacking
bindsym $mod+w layout tabbed
bindsym $mod+Shift+space floating toggle
bindsym $mod+Shift+r reload
bindsym $mod+Shift+e exec swaynag -t warning -m 'Cerrar sesión?' -b 'Salir' 'swaymsg exit'
include /etc/sway/config.d/*
exec dbus-update-activation-environment --systemd WAYLAND_DISPLAY SWAYSOCK XDG_CURRENT_DESKTOP=sway
exec swayidle -w timeout 300 'swaylock -f -c {bg}' before-sleep 'swaylock -f -c {bg}' lock 'swaylock -f -c {bg}'
exec mako
exec nm-applet --indicator
exec /usr/libexec/polkit-mate-authentication-agent-1
exec waybar
'''
    i3=common+f'''bindsym $mod+Shift+Return exec xterm
bindsym $mod+space exec xterm -e prometeo
bindsym $mod+d exec rofi -show drun
bindsym $mod+l exec i3lock -c {bg}
bindsym $mod+h split h
bindsym $mod+v split v
bindsym $mod+e layout toggle split
bindsym $mod+s layout stacking
bindsym $mod+w layout tabbed
bindsym $mod+Shift+space floating toggle
bindsym $mod+Shift+r restart
bindsym $mod+Shift+e exec i3-nagbar -t warning -m 'Cerrar sesión?' -B 'Salir' 'i3-msg exit'
exec --no-startup-id xsetroot -solid '#{bg}'
exec --no-startup-id setxkbmap latam
exec --no-startup-id xset s 300 300
exec --no-startup-id xss-lock --transfer-sleep-lock -- i3lock --nofork -c {bg}
exec --no-startup-id nm-applet
exec --no-startup-id dunst
bar {{
 position top
 status_command i3status -c ~/.config/i3status/config
 colors {{
 background #{bg}
 statusline #{fg}
 focused_workspace #{accent} #{accent} #{bg}
 inactive_workspace #{bg} #{bg} #{fg}
 }}
}}
'''
    bar={'layer':'top','position':'top','height':30,'spacing':8,'modules-left':['sway/workspaces'],'modules-center':['clock'],'modules-right':['pulseaudio','network','battery','tray'],'clock':{'format':'{:%H:%M}'},'network':{'format-wifi':'WIFI {signalStrength}%','format-ethernet':'LAN','format-disconnected':'OFFLINE'},'pulseaudio':{'format':'VOL {volume}%','format-muted':'MUTE'},'battery':{'format':'{capacity}%'}}
    return {'.config/sway/config':sway,'.config/i3/config':i3,'.config/i3status/config':'general {\n interval = 5\n colors = false\n}\norder += "battery all"\norder += "tztime local"\nbattery all {\n format = "%status %percentage"\n format_down = ""\n}\ntztime local {\n format = "%H:%M"\n}\n', '.config/waybar/config':json.dumps(bar,indent=2)+'\n','.config/waybar/style.css':f'* {{font-family: DejaVu Sans Mono; font-size: 12px; border: none; border-radius: 0;}}\nwindow#waybar {{background: #{bg}; color: #{fg};}}\n#workspaces button {{color: #{fg}; padding: 0 10px;}}\n#workspaces button.focused {{background: #{accent}; color: #{bg};}}\n#clock,#battery,#network,#pulseaudio,#tray {{padding: 0 8px;}}\n', '.config/foot/foot.ini':f'[main]\nfont=DejaVu Sans Mono:size=11\n[colors]\nbackground={bg}\nforeground={fg}\n', '.config/fuzzel/fuzzel.ini':f'[main]\nfont=DejaVu Sans Mono:size=11\nterminal=foot\nwidth=38\nlines=10\n[colors]\nbackground={bg}ff\ntext={fg}ff\nmatch={accent}ff\nselection={dim}ff\nselection-text={fg}ff\nselection-match={accent}ff\nborder={accent}ff\n[border]\nwidth=2\nradius=0\n','.config/mako/config':f'font=DejaVu Sans Mono 10\nbackground-color=#{bg}\ntext-color=#{fg}\nborder-color=#{accent}\nborder-size=2\ndefault-timeout=5000\n'}

def safe_path(home,relative):
    p=Path(relative)
    require(not p.is_absolute() and '..' not in p.parts,'Ruta fuera del perfil.')
    dest=home/p
    for x in (dest,*[q for q in dest.parents if q!=home and home in q.parents]):
        require(not x.is_symlink(),'Enlace simbólico no gestionado: '+str(x))
    require(not dest.exists() or dest.is_file(),'No es archivo regular: '+str(dest))
    if dest.exists(): require(dest.stat().st_size <= (32*1024*1024 if relative.startswith('.local/state/') else 2*1024*1024),'Archivo de configuración excede el límite.')
    return dest

def private_dir(home,relative):
    p=home/relative
    for x in (p,*[q for q in p.parents if q!=home and home in q.parents]): require(not x.is_symlink(),'Ruta de estado insegura.')
    p.mkdir(parents=True,mode=0o700,exist_ok=True)
    require(p.is_dir() and p.stat().st_uid==os.getuid() and not p.stat().st_mode&0o077,'Directorio de estado no privado.')
    return p

def atomic_write(path,data,mode=0o600):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            os.fchmod(f.fileno(),mode); f.write(data); f.flush(); os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True); raise
    try: os.replace(tmp,path)
    finally: tmp.unlink(missing_ok=True)

def read_snapshot(home,paths):
    return {k:(base64.b64encode(p.read_bytes()).decode() if p.exists() else None) for k,p in ((k,safe_path(home,k)) for k in paths)}

def restore_snapshot(home,snap):
    require(isinstance(snap,dict) and set(snap)==set(profile('carbon')),'Snapshot no corresponde al perfil.')
    for k in snap: safe_path(home,k)
    for k,v in snap.items():
        p=safe_path(home,k)
        if v is None: p.unlink(missing_ok=True)
        else: atomic_write(p,base64.b64decode(v,validate=True))

def _profile_change(home,theme):
    data=profile(theme); state=private_dir(home,'.local/state/prometeo-factory')
    pending=safe_path(home,'.local/state/prometeo-factory/pending.json')
    if pending.exists(): restore_snapshot(home,json.loads(pending.read_text())); pending.unlink()
    before=read_snapshot(home,data)
    if all(before[k]==base64.b64encode(v.encode()).decode() for k,v in data.items()): return False
    snap=json.dumps(before,sort_keys=True).encode()
    original=safe_path(home,'.local/state/prometeo-factory/original.json')
    if not original.exists(): atomic_write(original,snap)
    atomic_write(pending,snap)
    try:
        for k,v in data.items(): atomic_write(safe_path(home,k),v.encode())
        atomic_write(safe_path(home,'.local/state/prometeo-factory/previous.json'),snap)
        atomic_write(safe_path(home,'.local/state/prometeo-factory/theme'),theme.encode())
        pending.unlink()
    except BaseException:
        restore_snapshot(home,before); pending.unlink(missing_ok=True); raise
    return True

def _rollback(home,original=False):
    state=private_dir(home,'.local/state/prometeo-factory'); pending=state/'pending.json'
    require(not pending.is_symlink(),'Estado inseguro.')
    if pending.exists(): restore_snapshot(home,json.loads(pending.read_text())); pending.unlink()
    source=safe_path(home,'.local/state/prometeo-factory/'+('original.json' if original else 'previous.json'))
    require(source.is_file(),'No hay copia de ese perfil.')
    snap=json.loads(source.read_text()); before=read_snapshot(home,profile('carbon'))
    atomic_write(pending,json.dumps(before).encode())
    try:
        restore_snapshot(home,snap); atomic_write(state/'previous.json',json.dumps(before).encode()); pending.unlink()
    except BaseException:
        restore_snapshot(home,before); pending.unlink(missing_ok=True); raise
    (state/'theme').unlink(missing_ok=True)

def profile_change(home,theme):
    state=private_dir(home,'.local/state/prometeo-factory')
    with os.fdopen(os.open(state/'profile.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB); return _profile_change(home,theme)

def rollback(home,original=False):
    state=private_dir(home,'.local/state/prometeo-factory')
    with os.fdopen(os.open(state/'profile.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB); return _rollback(home,original)

def installed():
    r=subprocess.run(['/usr/bin/dpkg-query','-W','-f=${Package}\t${db:Status-Status}\n'],check=True,text=True,stdout=subprocess.PIPE)
    return {line.split('\t')[0] for line in r.stdout.splitlines() if line.endswith('\tinstalled')}

def inventory(home):
    present=installed(); manual=set(run('/usr/bin/apt-mark','showmanual',capture=True).splitlines())
    rows=[{'package':p,'manual':p in manual,'reason':CATALOG.get(p,'NO CLASIFICADO'),'managed':p in CATALOG} for p in sorted(present)]
    state=private_dir(home,'.local/state/prometeo-factory')
    out=state/'inventory.json'; atomic_write(out,json.dumps({'scope':'APT only','packages':rows},ensure_ascii=False,indent=2).encode())
    print(f'APT: {len(present)} instalados, {len(manual)} manuales, {len(present & set(CATALOG))} del catálogo.\nInventario local: {out}\nNo se eliminan paquetes automáticamente.')

def host_check():
    require(os.geteuid()!=0,'Ejecutar sin sudo. El programa pide privilegios sólo al necesitarlos.')
    release=Path('/etc/os-release').read_text().splitlines()
    require('ID=debian' in release and 'VERSION_ID="13"' in release,'Este candidato admite Debian 13 como sistema anfitrión.')
    require(platform.machine()=='x86_64','Este candidato fabrica imágenes amd64. Otra arquitectura requiere validación.')

APT_OPTIONS=['-o','Acquire::Check-Valid-Until=true','-o','Acquire::Check-Date=true','-o','APT::Get::AllowUnauthenticated=false','-o','Acquire::AllowInsecureRepositories=false','-o','Acquire::AllowDowngradeToInsecureRepositories=false','-o','Acquire::Retries=3','-o','DPkg::Lock::Timeout=120']

def apt_install(packages):
    require(all(p in CATALOG or p=='util-linux' for p in packages),'Paquete no autorizado por catálogo.')
    if packages:
        run('sudo','/usr/bin/apt-get',*APT_OPTIONS,'-o','APT::Update::Error-Mode=any','update')
        run('sudo','/usr/bin/apt-get',*APT_OPTIONS,'--no-remove','-y','install',*packages)

def dependencies():
    needed={'curl':'curl','gpg':'gnupg','xorriso':'xorriso','udisksctl':'udisks2','lsblk':'util-linux'}
    missing=sorted({p for c,p in needed.items() if not shutil.which(c)})
    if missing:
        print('Instalación necesaria de paquetes oficiales: '+', '.join(missing))
        require(input('¿Autorizar APT? [s/N] ').strip().lower()=='s','Cancelado.')
        apt_install(missing)
    require(all(shutil.which(x) for x in needed),'Dependencias incompletas.')

def receipt(cache,iso,digest,original,expected):
    data={'version':VERSION,'iso':iso.name,'sha512':digest,'source':original.name,'source_sha512':expected,'structural':True,'vm_install':False,'usb_readback':False}
    atomic_write(cache/'image.json',json.dumps(data,indent=2).encode()); return data

def prepare():
    host_check(); dependencies(); cache=private_dir(Path.home(),'.cache/prometeo-factory')
    with os.fdopen(os.open(cache/'factory.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        say('[1/3] Autenticar ISO oficial Debian'); original,expected=get_iso(cache)
        say('[2/3] Construir imagen y verificar contenido'); iso,digest=build(original,expected,cache)
        receipt(cache,iso,digest,original,expected)
    say('[3/3] Imagen local verificada estructuralmente: '+str(iso))
    say('CANDIDATO: no validado todavía en instalación integral VM. No se escribió ningún dispositivo.')
    return iso,digest

def disklist():
    return json.loads(run('/usr/bin/lsblk','--json','--bytes','--output','NAME,PATH,TYPE,TRAN,RM,RO,SIZE,MODEL,SERIAL,MOUNTPOINTS',capture=True))['blockdevices']

def usb_disks(disks):
    return [d for d in disks if d.get('type')=='disk' and d.get('tran')=='usb']

def choose_usb(disks):
    # First release deliberately restricted to the known installer brand, not the backup.
    all_usb=usb_disks(disks); require(len(all_usb)==1,'Conectá únicamente el USB instalador; el respaldo debe estar desconectado.')
    d=all_usb[0]; model=(d.get('model') or '').strip(); serial=(d.get('serial') or '').strip()
    require(re.fullmatch(r'/dev/sd[a-z]+',d.get('path','')) and not d.get('ro') and serial,'Identidad USB incompleta.')
    require(re.search(r'VERBATIM|STORE\s*N\s*GO',model,re.I) is not None,'R1 sólo admite el instalador Verbatim/STORE N GO conocido; no se toca otro disco.')
    return d

def nodes(d):
    yield d
    for child in d.get('children',[]): yield from nodes(child)

def mounts(d): return [x for x in (d.get('mountpoints') or []) if x]

def check_tree(d,allowed=()):
    for n in nodes(d):
        require(n['type'] in ('disk','part'),'Dispositivo ocupado por otra capa.')
        h=Path('/sys/class/block')/n['name']/'holders'; require(h.is_dir() and not any(h.iterdir()),'Dispositivo con holders activos.')
        require(all(any(m.startswith(a) for a in allowed) for m in mounts(n)),'Montaje activo no autorizado.')
        for line in Path('/proc/swaps').read_text().splitlines()[1:]: require(os.path.realpath(line.split()[0])!=os.path.realpath(n['path']),'Dispositivo usado como swap.')

def seq(d): return int((Path('/sys/class/block')/d['name']/'diskseq').read_text())

def same_usb(path,serial,sequence):
    d=choose_usb(disklist()); require(d['path']==path and (d['serial'] or '').strip()==serial and seq(d)==sequence,'Cambió la identidad del USB.'); return d

def ioctl_u64(fd,cmd):
    a=array.array('Q',[0]); fcntl.ioctl(fd,cmd,a,True); return a[0]

def writer(path,serial,sequence,source,expected):
    require(os.geteuid()==0 and re.fullmatch(r'[0-9a-f]{128}',expected),'Operación privilegiada inválida.')
    d=same_usb(path,serial,sequence); check_tree(d)
    with os.fdopen(os.open(source,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),'rb') as src:
        st=os.fstat(src.fileno()); size=st.st_size
        require(stat.S_ISREG(st.st_mode) and size>0 and size%512==0 and digest_stream(src)==expected,'Imagen alterada o inválida.')
        src.seek(0); check_tree(same_usb(path,serial,sequence))
        fd=os.open(path,os.O_RDWR|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:
            require(stat.S_ISBLK(os.fstat(fd).st_mode) and ioctl_u64(fd,BLKGETDISKSEQ)==sequence and ioctl_u64(fd,BLKGETSIZE64)>=size,'Destino no coincide o es pequeño.')
            total=0; h=hashlib.sha512(); last=0; started=time.monotonic()
            while total<size:
                b=src.read(min(CHUNK,size-total)); require(b,'Imagen truncada.'); h.update(b); view=memoryview(b)
                while view:
                    n=os.write(fd,view); require(n>0,'Escritura incompleta.'); view=view[n:]
                total+=len(b)
                if time.monotonic()-last>=1 or total==size: say(transfer_status('Grabación',total,size,started)); last=time.monotonic()
            require(h.hexdigest()==expected,'Imagen cambió durante escritura. NO usar USB.')
            os.fsync(fd); fcntl.ioctl(fd,BLKFLSBUF,0); os.lseek(fd,0,os.SEEK_SET)
            started=time.monotonic()
            with os.fdopen(os.dup(fd),'rb',buffering=0) as dst: require(digest_stream(dst,size,lambda n:say(transfer_status('Lectura',n,size,started)))==expected,'Lectura no coincide. NO usar USB.')
        finally: os.close(fd)

def write_usb(selected=None):
    host_check(); cache=private_dir(Path.home(),'.cache/prometeo-factory')
    r=json.loads((cache/'image.json').read_text()); require(r.get('version')==VERSION and r.get('iso')=='prometeo-factory.iso' and r.get('structural') is True,'Primero preparar imagen.')
    iso=cache/r['iso']; require(verify_file(iso,r['sha512']),'Imagen alterada.')
    d=choose_usb(disklist()); s=(d['serial'] or '').strip(); sequence=seq(d); path=d['path']
    require(selected is None or selected == (path,s,sequence),'Cambió el USB seleccionado. Volvé a seleccionar.')
    print(f'USB: {path} | {d["model"]} | {int(d["size"])/1e9:.2f} GB | serial {s}\nSe borrará únicamente este USB. Desconectá todo respaldo.\nLa imagen es candidata; falta la prueba integral de arranque e instalación.')
    require(int(d['size'])>=iso.stat().st_size,'USB demasiado pequeño.')
    require(input('Para autorizar este USB candidato, escribí BORRAR '+path+': ').strip()=='BORRAR '+path,'Cancelado.')
    user=pwd.getpwuid(os.getuid()).pw_name; allowed=(f'/media/{user}/',f'/run/media/{user}/')
    check_tree(same_usb(path,s,sequence),allowed)
    for n in reversed(list(nodes(d))):
        if mounts(n): run('udisksctl','unmount','-b',n['path'])
    check_tree(same_usb(path,s,sequence)); run('sudo','-v')
    subprocess.run(['sudo','/usr/bin/python3','-I','-','--root-write',path,s,str(sequence),str(iso),r['sha512']],input=Path(__file__).read_bytes(),check=True)
    r['usb_readback']=True; atomic_write(cache/'image.json',json.dumps(r,indent=2).encode()); print('USB grabado y lectura verificada. No equivale a instalación VM aprobada.')

def menu():
    home=Path.home()
    while True:
        if sys.stdout.isatty(): print('\033[2J\033[H',end='')
        print('\n  /\\   P R O M E T E O\n /__\\  SYSTEM FACTORY  |  '+VERSION+'\n'+'='*48)
        print('1  Preparar pendrive completo (candidato)\n2  Construir ISO solamente / sin grabar\n3  Cambiar tema / dotfiles (copia de seguridad)\n4  Volver al perfil anterior\n5  Restaurar dotfiles originales\n6  Inventario de programas APT\n7  Bóveda local KeePassXC\n8  Instalar acceso local a Prometeo\n9  Pruebas internas\n10 Aplicar perfil completo y aplicaciones\n0  Salir\n')
        choice=input('PROMETEO > ').strip()
        if choice=='0': return
        try:
            if choice=='1': prepare(); write_usb()
            elif choice=='2': prepare()
            elif choice=='3':
                print('Temas: '+', '.join(THEMES)); theme=input('Tema: ').strip(); require(theme in THEMES,'Tema desconocido.')
                print('Modifica sólo: '+', '.join(profile(theme)))
                require(input('Aplicar y guardar copia [s/N]? ').lower()=='s','Cancelado.')
                missing=sorted(set(CATALOG)-installed()); print('Paquetes del catálogo ausentes: '+(', '.join(missing) or 'ninguno'))
                profile_change(home,theme); print('Perfil escrito; cerrá y reabrí la sesión o recargá el escritorio. No se instalaron paquetes en este paso.')
            elif choice in ('4','5'):
                require(input('Restaurar archivos gestionados [s/N]? ').lower()=='s','Cancelado.'); rollback(home,choice=='5'); print('Configuración restaurada.')
            elif choice=='6': inventory(home)
            elif choice=='7': require(shutil.which('keepassxc'),'KeePassXC no instalado.'); subprocess.Popen(['keepassxc'],start_new_session=True)
            elif choice=='8':
                dest=safe_path(home,'.local/bin/prometeo'); desktop=safe_path(home,'.local/share/applications/prometeo-factory.desktop')
                if dest.exists() and dest.read_bytes()!=Path(__file__).read_bytes(): require(input('Existe otro Prometeo. Guardar copia y sustituir [s/N]? ').lower()=='s','Cancelado.'); state=private_dir(home,'.local/state/prometeo-factory'); atomic_write(state/('previous-program-'+hashlib.sha256(dest.read_bytes()).hexdigest()),dest.read_bytes(),0o700)
                atomic_write(dest,Path(__file__).read_bytes(),0o700); atomic_write(desktop,DESKTOP.replace('Exec=prometeo','Exec='+str(dest)).encode(),0o600); print('Acceso instalado. Conserva otros servicios y datos.')
            elif choice=='9': selftest()
            elif choice=='10':
                host_check(); theme=input('Tema (carbon / amber / paper): ').strip(); require(theme in THEMES,'Tema desconocido.')
                missing=sorted(set(CATALOG)-installed()); print('Paquetes a instalar: '+(', '.join(missing) or 'ninguno'))
                print('Archivos a gestionar: '+', '.join(profile(theme)))
                require(input('Aplicar paquetes y perfil [s/N]? ').lower()=='s','Cancelado.')
                apt_install(missing); require(not set(CATALOG)-installed(),'Catálogo incompleto.'); profile_change(home,theme); inventory(home)
            else: print('Opción desconocida.')
        except (Exception,KeyboardInterrupt) as e: print('\nDETENIDO: '+str(e or 'cancelado')+'\nNo se declara éxito. Si empezó una grabación interrumpida, no uses ese USB.')
        input('\nEnter para volver al menú. ')

def selftest():
    class Tests(unittest.TestCase):
        def test_preseed_guards(self):
            self.assertIn('partman-auto/method string crypto',PRESEED)
            for field in ('partman-auto/disk','partman/confirm','partman-lvm/confirm','partman-partitioning/confirm','device_remove_lvm','device_remove_md','passwd/user-password','passphrase','preseed/early_command'):
                self.assertNotIn(field,PRESEED)
        def test_payload(self):
            with tempfile.TemporaryDirectory() as t:
                p=Path(t); files=payload(p)
                self.assertEqual((p/'Prometeo.py').read_bytes(),Path(__file__).read_bytes())
                subprocess.run(['sha256sum','-c','PAYLOAD.sha256'],cwd=p,check=True,stdout=subprocess.DEVNULL)
                subprocess.run(['sh','-n',str(p/'late.sh')],check=True)
                self.assertNotIn('github',LATE.lower()); self.assertNotIn('curl',LATE.lower())
        def test_initrd(self):
            with tempfile.TemporaryDirectory() as t:
                a=Path(t)/'original'; b=Path(t)/'derived'; a.write_bytes(gzip.compress(newc({'original':b'abc'}),mtime=0)); seeded_initrd(a,b,PRESEED.encode()); self.assertTrue(gzip.decompress(b.read_bytes()).endswith(newc({'preseed.cfg':PRESEED.encode()})))
        def test_profiles(self):
            for t in THEMES:
                data=profile(t); self.assertEqual(set(data),set(profile('amber'))); self.assertEqual(len(data),8); json.loads(data['.config/waybar/config']); self.assertIn('swayidle',data['.config/sway/config']); self.assertIn('prometeo',data['.config/i3/config'])
            self.assertNotEqual(profile('amber'),profile('paper'))
        def test_rollback(self):
            with tempfile.TemporaryDirectory() as t:
                home=Path(t); p=home/'.config/sway/config'; p.parent.mkdir(parents=True); p.write_text('old'); (home/'document').write_text('keep'); self.assertTrue(profile_change(home,'carbon')); self.assertFalse(profile_change(home,'carbon')); profile_change(home,'paper'); rollback(home); self.assertEqual(p.read_text(),profile('carbon')['.config/sway/config']); rollback(home,True); self.assertEqual(p.read_text(),'old'); self.assertFalse((home/'.config/foot/foot.ini').exists()); self.assertEqual((home/'document').read_text(),'keep')
        def test_symlink(self):
            with tempfile.TemporaryDirectory() as t:
                home=Path(t); (home/'.config').symlink_to('/tmp'); self.assertRaises(RuntimeError,profile_change,home,'carbon')
        def test_pending(self):
            with tempfile.TemporaryDirectory() as t:
                h=Path(t); profile_change(h,'carbon'); state=h/'.local/state/prometeo-factory'; atomic_write(state/'pending.json',json.dumps(read_snapshot(h,profile('carbon'))).encode()); (h/'.config/sway/config').write_text('interrupted'); self.assertFalse(profile_change(h,'carbon')); self.assertEqual((h/'.config/sway/config').read_text(),profile('carbon')['.config/sway/config'])
        def test_usb(self):
            good={'type':'disk','tran':'usb','path':'/dev/sdb','serial':'123','model':'STORE N GO','ro':False}; self.assertEqual(choose_usb([good]),good)
            for bad in ([],[good,good],[dict(good,model='PS3')],[dict(good,ro=True)],[dict(good,serial='')],[dict(good,tran='nvme')],[dict(good,path='/dev/nvme0n1')]): self.assertRaises(RuntimeError,choose_usb,bad)
        def test_manifest(self):
            with tempfile.TemporaryDirectory() as t:
                p=Path(t); (p/'SHA512SUMS').write_text('a'*128+'  debian-13.8.0-amd64-netinst.iso\n'); self.assertEqual(signed_image(p)[1],'a'*128); (p/'SHA512SUMS').write_text('a'*128+'  debian-12.0.0-amd64-netinst.iso\n'); self.assertRaises(RuntimeError,signed_image,p)
        def test_cpio_real(self):
            if not shutil.which('cpio'): self.skipTest('cpio no disponible')
            with tempfile.TemporaryDirectory() as t:
                data=b'preseed\n'; r=subprocess.run(['cpio','-id','--quiet','--no-absolute-filenames'],cwd=t,input=newc({'preseed.cfg':data}),capture_output=True,check=True); self.assertEqual((Path(t)/'preseed.cfg').read_bytes(),data)
        def test_write_guard(self):
            from unittest.mock import patch
            with patch(__name__+'.same_usb',side_effect=RuntimeError('cambio de identidad')), patch(__name__+'.os.geteuid',return_value=0), patch(__name__+'.os.open') as op:
                self.assertRaises(RuntimeError,writer,'/dev/sdb','serial',1,'/tmp/iso','a'*128); op.assert_not_called()
        def test_profile_lock(self):
            with tempfile.TemporaryDirectory() as t:
                home=Path(t); state=private_dir(home,'.local/state/prometeo-factory')
                with open(state/'profile.lock','a') as f:
                    fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); self.assertRaises(BlockingIOError,profile_change,home,'carbon')
        def test_failed_transaction(self):
            from unittest.mock import patch
            with tempfile.TemporaryDirectory() as t:
                home=Path(t); profile_change(home,'amber'); before=read_snapshot(home,profile('amber')); write=atomic_write; failed=False
                def injected(path,data,mode=0o600):
                    nonlocal failed
                    if path.name=='foot.ini' and not failed: failed=True; raise OSError('synthetic disk failure')
                    return write(path,data,mode)
                with patch(__name__+'.atomic_write',side_effect=injected): self.assertRaises(OSError,profile_change,home,'paper')
                self.assertEqual(before,read_snapshot(home,profile('amber')))
        def test_no_remote_execution(self):
            self.assertNotIn('github',PRESEED.lower()); self.assertNotIn('github',LATE.lower())
            self.assertIn('pkgsel/include string '+' '.join(CATALOG),PRESEED)
            self.assertIn('in-target /usr/local/bin/prometeo --check-base',LATE)
        def test_invalid_snapshot(self):
            with tempfile.TemporaryDirectory() as t: self.assertRaises(RuntimeError,restore_snapshot,Path(t),{'../../secret':None})
        def test_corrupt_image(self):
            with tempfile.TemporaryDirectory() as t:
                p=Path(t)/'test.iso'; p.write_bytes(b'original'); expected=hashlib.sha512(p.read_bytes()).hexdigest(); self.assertTrue(verify_file(p,expected)); p.write_bytes(b'changed'); self.assertFalse(verify_file(p,expected))
        def test_short_read(self):
            import io
            self.assertRaises(RuntimeError,digest_stream,io.BytesIO(b'abc'),5)
            self.assertEqual(digest_stream(io.BytesIO(b'abc')),hashlib.sha512(b'abc').hexdigest())
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)); require(result.wasSuccessful(),'Pruebas fallidas.')

def main():
    if len(sys.argv)==7 and sys.argv[1]=='--root-write': writer(sys.argv[2],sys.argv[3],int(sys.argv[4]),sys.argv[5],sys.argv[6]); return
    if sys.argv[1:]==['--self-test']: selftest(); return
    if sys.argv[1:]==['--check-base']:
        missing=sorted(set(CATALOG)-installed()); require(not missing,'Paquetes base faltantes: '+', '.join(missing)); return
    require(os.geteuid()!=0,'No ejecutar menú como root.')
    if sys.argv[1:]==['--seed']: profile_change(Path.home(),'carbon'); return
    if sys.argv[1:]==[]: menu(); return
    raise RuntimeError('Argumento no admitido.')

# R2: two stage UI, no external account or browser.
VERSION = 'factory-r2.0.0'


def factory_targets(disks):
    """List all visible USBs; only the previously designated installer is eligible."""
    candidates = usb_disks(disks)
    result = []
    for d in candidates:
        try:
            choose_usb([d])
            reason = '' if len(candidates) == 1 else 'Desconectar los otros USB, incluido el respaldo.'
        except RuntimeError as exc:
            reason = str(exc)
        result.append((d, reason))
    return result


def stage_mode(source, base_marker):
    return 'desktop' if Path(source).resolve() == Path('/usr/local/bin/prometeo') and base_marker else 'factory'


def transfer_status(label,done,total,started):
    elapsed=max(time.monotonic()-started,0.001)
    rate=done/elapsed
    eta=(total-done)/rate if rate else None
    count=min(24,done*24//max(total,1))
    bar='#'*count+'.'*(24-count)
    return f'{label} [{bar}] {done*100//max(total,1)}% | {rate/1048576:.1f} MiB/s | {elapsed:.0f}s | ETA '+(f'{eta:.0f}s' if eta is not None else '?')


def banner(stage):
    if sys.stdout.isatty():
        print('\033[2J\033[H\033[38;5;114m', end='')
    print('       (  )\n      (    )\n       )  (\n      /____\\    P R O M E T E O\n        ||      '+stage+' / '+VERSION+'\n'+'='*48)
    if sys.stdout.isatty(): print('\033[0m', end='')


def factory_menu():
    host_check()
    while True:
        banner('USB FACTORY')
        rows = factory_targets(disklist())
        print('Dispositivos USB detectados. Disco interno excluido.\n')
        for i, (d, reason) in enumerate(rows, 1):
            # Avoid printing control characters from device-provided metadata.
            model = ''.join(c for c in str(d.get('model') or 'USB') if c.isprintable())
            print(f'{i:2}  {model} | {int(d.get("size") or 0)/1e9:.2f} GB | {d.get("path")}'+(' [BLOQUEADO: '+reason+']' if reason else ' [INSTALADOR]'))
        print('\nR Actualizar lista   Q Salir')
        choice = input('Seleccionar USB (número + Enter): ').strip().lower()
        if choice == 'q': return
        if choice == 'r' or not choice: continue
        try:
            require(choice.isdecimal() and 1 <= int(choice) <= len(rows), 'Selección inválida.')
            selected, reason = rows[int(choice)-1]
            require(not reason, reason)
            path=selected['path']; serial=selected['serial'].strip(); sequence=seq(selected)
            # Read-only construction first. The writer still needs explicit exact-disk consent.
            start=time.monotonic()
            say('Construcción y verificación. La velocidad de descarga depende de tu conexión; ETA global todavía desconocida.')
            prepare()
            same_usb(path,serial,sequence)
            write_usb((path,serial,sequence))
            say(f'Proceso de fabricación: {(time.monotonic()-start)/60:.1f} min. USB candidato, no instalación integral certificada.')
            return
        except (Exception, KeyboardInterrupt) as exc:
            print('DETENIDO: '+str(exc or 'cancelado')+'\nSi la grabación se interrumpió, no arrancar desde ese medio.')
            input('Enter para volver a detectar USB. ')


# The same program is installed from the ISO. i3/Sway are distinct sessions;
# conventional LXDE is a fallback, not an isolated guest account.
_DESKTOPS = {
    '1': ('HACKER / ligero', 'i3', 'amber', '/usr/share/xsessions/i3.desktop'),
    '2': ('STUDIO / mosaicos', 'Sway', 'carbon', '/usr/share/wayland-sessions/sway.desktop'),
    '3': ('CLASICO / escritorio convencional', 'LXDE', None, '/usr/share/xsessions/LXDE.desktop'),
}


def desktop_menu():
    home=Path.home()
    while True:
        banner('DESKTOPS')
        for k,(name, session, theme, path) in _DESKTOPS.items():
            print(k+'  '+name+'  ['+('disponible' if Path(path).is_file() else 'no verificado')+']')
        print('4  PAPER / tema claro para i3 o Sway\n0  Salir')
        choice=input('PROMETEO > ').strip()
        if choice=='0': return
        try:
            if choice=='4':
                require(input('Aplicar tema claro con copia de seguridad [s/N]? ').lower()=='s','Cancelado.')
                profile_change(home,'paper'); print('Tema aplicado. Recargá el escritorio o volvé a iniciar sesión.')
            else:
                require(choice in _DESKTOPS,'Opción inválida.')
                name, session, theme, path=_DESKTOPS[choice]
                require(Path(path).is_file(),'Sesión no instalada o no verificada. No se modificó nada.')
                if theme:
                    require(input('Aplicar perfil con copia de seguridad [s/N]? ').lower()=='s','Cancelado.')
                    profile_change(home,theme)
                print('Perfil preparado: '+session+'. Si querés cambiar de entorno, cerrá la sesión y elegí '+session+' en el selector de inicio de sesión. No requiere reinstalar Debian.')
                if session=='LXDE': print('No es una cuenta de invitado: tus archivos siguen accesibles. Usá otra cuenta sin privilegios para prestar el equipo.')
        except (Exception,KeyboardInterrupt) as exc: print('DETENIDO: '+str(exc or 'cancelado'))
        input('Enter para volver. ')


_r1_profile=profile

def profile(theme):
    result=_r1_profile(theme)
    result['.config/i3/config'] += '\nexec --no-startup-id xterm -e /usr/local/bin/prometeo --welcome\n'
    result['.config/sway/config'] += '\nexec foot -e /usr/local/bin/prometeo --welcome\n'
    return result


LATE += '''
mkdir -p /target/etc/xdg/autostart
cat > /target/etc/xdg/autostart/prometeo-welcome.desktop <<'EOF'
[Desktop Entry]
Type=Application
Name=Prometeo
Exec=/usr/local/bin/prometeo --welcome
Terminal=true
OnlyShowIn=LXDE;
EOF
'''


def welcome():
    # First login only. A failed launch before the marker write remains retryable.
    require(os.geteuid()!=0,'Abrir como usuario normal.')
    if stage_mode(__file__,Path('/var/lib/prometeo/base-stage').is_file())!='desktop': return
    state=private_dir(Path.home(),'.local/state/prometeo-factory')
    flag=state/'welcome-r2'
    if flag.exists(): return
    atomic_write(flag,b'opened\n')
    desktop_menu()


_r1_main=main

def main():
    if sys.argv[1:]==['--welcome']: return welcome()
    if sys.argv[1:]==['--factory']: return factory_menu()
    if sys.argv[1:]==[]:
        require(os.geteuid()!=0,'No ejecutar como root.')
        return desktop_menu() if stage_mode(__file__,Path('/var/lib/prometeo/base-stage').is_file())=='desktop' else factory_menu()
    return _r1_main()


if __name__=='__main__':
    try: main()
    except (Exception,KeyboardInterrupt) as exc: print('DETENIDO: '+str(exc or 'cancelado'),file=sys.stderr); sys.exit(1)
