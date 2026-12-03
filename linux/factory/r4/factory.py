#!/usr/bin/env python3
"""R4 guided candidate, normal local VGA/keyboard. No lab passwords or disk names."""
import argparse,fcntl,hashlib,importlib.util,os,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load_r2():
    spec=importlib.util.spec_from_file_location('r2_factory',HERE/'factory-r2.py')
    r=importlib.util.module_from_spec(spec); sys.modules[spec.name]=r; spec.loader.exec_module(r); return r
AUTOSTART='''[Desktop Entry]
Type=Application
Name=Prometeo primera sesión
Exec=/usr/local/bin/prometeo --welcome
Terminal=true
OnlyShowIn=LXDE;
'''
def configure(r,launcher):
    data=Path(launcher).read_bytes(); compile(data,'candidate','exec')
    assert 'partman-auto/method string crypto' in r.PRESEED
    # Full explicit regional parameters early, on the real console; no serial UI.
    r.PRESEED=r.PRESEED.replace('d-i debian-installer/locale string es_AR.UTF-8','d-i debian-installer/language string es\nd-i debian-installer/locale string es_AR.UTF-8')
    r.PRESEED=r.PRESEED.replace('d-i netcfg/get_hostname','d-i netcfg/choose_interface select auto\nd-i netcfg/get_hostname')
    old=r.BOOT_ARGS; r.BOOT_ARGS='auto=true priority=high language=es country=AR locale=es_AR.UTF-8 keymap=latam'
    r.GRUB_ENTRY=r.GRUB_ENTRY.replace(old,r.BOOT_ARGS); r.BIOS_ENTRY=r.BIOS_ENTRY.replace(old,r.BOOT_ARGS)
    assert 'console=ttyS0' not in r.GRUB_ENTRY+r.BIOS_ENTRY and 'DEBIAN_FRONTEND=text' not in r.GRUB_ENTRY+r.BIOS_ENTRY
    # No default disk, password or destructive confirmation; real guided UI only.
    for forbidden in ('partman-auto/disk','passwd/user-password','partman-crypto/passphrase','partman/confirm','partman-lvm/confirm'):
        assert forbidden not in r.PRESEED
    start=r.LATE.index('# Set the X11 session'); end=r.LATE.index('# Set firewall',start)
    late=r.LATE[:start]+r.LATE[end:]
    late=late.split("mkdir -p /target/etc/xdg/autostart\ncat > /target/etc/xdg/autostart/prometeo-welcome.desktop",1)[0]
    late=late.replace('in-target runuser -u usuario -- env HOME=/home/usuario /usr/local/bin/prometeo --seed\n','')
    late+='''
# Exactly one first-login mechanism; no legacy shell or i3/Sway autostarts.
mv /target/usr/local/bin/prometeo /target/usr/local/bin/prometeo-factory-base
install -m 0755 "$src/launcher.py" /target/usr/local/bin/prometeo
install -m 0755 "$src/ops.py" /target/usr/local/bin/prometeo-rescate
mkdir -p /target/etc/xdg/autostart
install -m 0644 "$src/welcome.desktop" /target/etc/xdg/autostart/prometeo-welcome.desktop
in-target /usr/local/bin/prometeo --healthcheck
'''
    def payload(folder):
        files={'Prometeo.py':(HERE/'factory-r2.py').read_bytes(),'preseed.cfg':r.PRESEED.encode(),'late.sh':late.encode(),'prometeo.desktop':r.DESKTOP.encode(),'launcher.py':data,'ops.py':(HERE/'ops.py').read_bytes(),'welcome.desktop':AUTOSTART.encode()}
        files['PAYLOAD.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in files.items()).encode()
        for k,v in files.items(): (folder/k).write_bytes(v)
        return files
    r.payload=payload; r.VERSION='factory-r4-candidate'
    return r
def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['prepare','payload-test']); p.add_argument('--launcher',required=True); a=p.parse_args()
    r=configure(load_r2(),a.launcher)
    if a.action=='payload-test':
        import tempfile,subprocess
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d); files=r.payload(folder)
            subprocess.run(['sha256sum','-c','PAYLOAD.sha256'],cwd=folder,check=True)
            subprocess.run(['sh','-n',str(folder/'late.sh')],check=True)
            assert files['late.sh'].count(b'/target/etc/xdg/autostart/prometeo-welcome.desktop')==1
            assert b'--welcome' in files['welcome.desktop'] and b'--seed' not in files['late.sh']
        return
    if os.geteuid()==0: raise ValueError('run without sudo')
    r.host_check(); r.dependencies()
    cache=r.private_dir(Path.home(),'.cache/prometeo-factory-r4')
    with os.fdopen(os.open(cache/'factory.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        original,expected=r.get_iso(cache); iso,digest=r.build(original,expected,cache)
        r.receipt(cache,iso,digest,original,expected)
    print('CANDIDATO LOCAL:',iso,'SHA512:',digest,'USB bloqueado; no certificado.')
if __name__=='__main__': main()
