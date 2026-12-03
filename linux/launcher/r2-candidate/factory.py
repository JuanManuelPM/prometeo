#!/usr/bin/env python3
"""R3 derived netinst candidate. Only builds ISO files; cannot write block devices."""
import argparse, fcntl, hashlib, importlib.util, json, os, re, shutil, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load_r2():
    spec=importlib.util.spec_from_file_location('r2_factory',HERE/'factory-r2.py')
    r=importlib.util.module_from_spec(spec); sys.modules[spec.name]=r; spec.loader.exec_module(r); return r

FIRST_LOGIN='''#!/usr/bin/python3
import os, pathlib, shutil, subprocess, time
if os.geteuid()==0: raise SystemExit(0)
home=pathlib.Path.home(); state=home/'.local/state/prometeo-first-login'
try:
    state.mkdir(mode=0o700,parents=True,exist_ok=True)
    if state.is_symlink() or (state/'started').exists(): raise SystemExit(0)
    terminal=shutil.which('x-terminal-emulator')
    if terminal:
        proc=subprocess.Popen([terminal,'-e','/usr/local/bin/prometeo'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
        time.sleep(.5)
        if proc.poll() in (None,0): (state/'started').touch(mode=0o600,exist_ok=True)
except OSError: pass
'''
AUTOSTART='''[Desktop Entry]
Type=Application
Name=Prometeo primera sesión
Exec=/usr/local/bin/prometeo-first-login
Terminal=false
'''
def configure(r,launcher):
    launcher=Path(launcher)
    if not launcher.is_file() or launcher.is_symlink(): raise ValueError('launcher source not regular')
    data=launcher.read_bytes()
    compile(data,'candidate','exec')
    # Preserve R2's guided disk/password policy. Netinst still requires network.
    assert 'partman-auto/method string crypto' in r.PRESEED and 'partman-auto/disk' not in r.PRESEED
    assert 'passwd/user-password' not in r.PRESEED
    # Base remains LXDE, rather than choosing i3 before its real session is verified.
    start=r.LATE.index('# Set the X11 session')
    end=r.LATE.index('# Set firewall',start)
    late=r.LATE[:start]+r.LATE[end:]+'''
# Install packaged candidate after original base checks; preserve R2 as separate tool.
mv /target/usr/local/bin/prometeo /target/usr/local/bin/prometeo-factory-base
install -m 0755 "$src/launcher.py" /target/usr/local/bin/prometeo
install -m 0755 "$src/ops.py" /target/usr/local/bin/prometeo-rescate
install -m 0755 "$src/first-login.py" /target/usr/local/bin/prometeo-first-login
mkdir -p /target/etc/xdg/autostart
install -m 0644 "$src/first-login.desktop" /target/etc/xdg/autostart/prometeo-first-login.desktop
in-target /usr/local/bin/prometeo --healthcheck
'''
    # Original R2 payload verifier checks PAYLOAD.sha256 before any target copy.
    def payload(folder):
        files={'Prometeo.py':(HERE/'factory-r2.py').read_bytes(),'preseed.cfg':r.PRESEED.encode(),'late.sh':late.encode(),'prometeo.desktop':r.DESKTOP.encode(),'launcher.py':data,'ops.py':(HERE/'ops.py').read_bytes(),'first-login.py':FIRST_LOGIN.encode(),'first-login.desktop':AUTOSTART.encode()}
        files['PAYLOAD.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in files.items()).encode()
        for k,v in files.items(): (folder/k).write_bytes(v)
        return files
    r.payload=payload; r.VERSION='factory-r3-candidate'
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
            assert b'launcher.py' in files['late.sh'] and b'--healthcheck' in files['late.sh']
        return
    if os.geteuid()==0: raise ValueError('run without sudo')
    r.host_check(); r.dependencies()
    cache=r.private_dir(Path.home(),'.cache/prometeo-factory-r3')
    with os.fdopen(os.open(cache/'factory.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        original,expected=r.get_iso(cache); iso,digest=r.build(original,expected,cache)
        r.receipt(cache,iso,digest,original,expected)
    print('CANDIDATO LOCAL:',iso,'SHA512:',digest,'No USB written; installation not certified.')
if __name__=='__main__': main()
