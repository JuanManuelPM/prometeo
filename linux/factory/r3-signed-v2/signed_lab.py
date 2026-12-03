#!/usr/bin/env python3
"""Real signature, update activation, rollback and PTY in disposable CI HOME."""
import datetime as dt, fcntl, hashlib, importlib.machinery, importlib.util, json, os, pty, select, struct, subprocess, sys, tempfile, termios, time
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
CANDIDATE=HERE.parent.parent/'launcher/r2-candidate/prometeo.py'
def load(path):
    spec=importlib.util.spec_from_file_location('candidate_signed_lab',path,loader=importlib.machinery.SourceFileLoader('candidate_signed_lab',str(path))); p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p); return p
def req(ok,msg):
    if not ok: raise RuntimeError(msg)
def terminal(path,home,cols,rows):
    master,slave=pty.openpty(); fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',rows,cols,0,0))
    env={**os.environ,'HOME':str(home),'TERM':'xterm-256color','PROMETEO_NO_ANIMATION':'1'}
    proc=subprocess.Popen([str(path)],stdin=slave,stdout=slave,stderr=slave,env=env,start_new_session=True); os.close(slave); out=bytearray()
    def until(marker,secs=10):
        end=time.monotonic()+secs
        while time.monotonic()<end:
            if select.select([master],[],[],.1)[0]:
                try: b=os.read(master,65536)
                except OSError: break
                out.extend(b)
                if marker in out: return
        raise RuntimeError('PTY marker absent: '+str(marker))
    try:
        until(b'P R O M E T E O')
        os.write(master,b'\x1bOB'); time.sleep(.12); os.write(master,b'\r')
        until(b'read-only; no acceptance certification')
        os.write(master,b'\r'); time.sleep(.4); os.write(master,b'q')
        req(proc.wait(timeout=10)==0,'PTY exit')
    finally:
        if proc.poll() is None: proc.kill(); proc.wait()
        os.close(master)
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'disposable runner only')
    p=load(CANDIDATE); live=p.fetch('main/linux/launcher/status.json'); req(p.news(live),'live catalog invalid')
    print('LIVE HTTPS CATALOG PASS')
    with tempfile.TemporaryDirectory(prefix='p-sign-lab-') as t:
        h=Path(t); g=h/'gpg'; g.mkdir(mode=0o700)
        cmd=['gpg','--batch','--homedir',str(g),'--pinentry-mode','loopback','--passphrase','']
        subprocess.run(cmd+['--quick-generate-key','PROMETEO disposable test <test@example.invalid>','ed25519','sign','1d'],check=True,capture_output=True)
        key=h/'public.gpg'; key.write_bytes(subprocess.check_output(cmd+['--export']))
        root=Path('/etc/prometeo'); req(not root.exists(),'unexpected trust path on runner')
        subprocess.run(['sudo','install','-d','-m','755','-o','root','-g','root',str(root)],check=True)
        subprocess.run(['sudo','install','-m','644','-o','root','-g','root',str(key),str(root/'release.gpg')],check=True)
        try:
            old=CANDIDATE.read_bytes(); d=p.install_v2(h,old,lambda:False); active=load(d)
            # Test default login profile's PATH logic in a clean HOME.
            (h/'.profile').write_bytes(Path('/etc/skel/.profile').read_bytes())
            env={**os.environ,'HOME':str(h),'PATH':'/usr/bin:/bin'}
            found=subprocess.check_output(['/bin/bash','--noprofile','--norc','-c','. "$HOME/.profile"; command -v prometeo'],env=env,text=True).strip()
            req(found==str(d),'PATH lookup failed')
            for cols,rows in ((90,34),(40,12)): terminal(d,h,cols,rows)
            print('REAL PTY PASS 90x34 + 40x12; default login profile PATH PASS')
            new=old.replace(b'VERSION = 2\n',b'VERSION = 3\n',1); req(new!=old,'version replacement failed')
            m={'schema':1,'version':3,'commit':'a'*40,'sha256':hashlib.sha256(new).hexdigest(),'expires':(dt.datetime.now(dt.timezone.utc)+dt.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%SZ')}
            manifest=json.dumps(m).encode(); mf=h/'manifest'; mf.write_bytes(manifest)
            subprocess.run(cmd+['--detach-sign',str(mf)],check=True,capture_output=True); sig=(h/'manifest.sig').read_bytes()
            def fetch(path,*args,**kw):
                return {'main/linux/launcher/status.json':live,'main/linux/launcher/release.json':manifest,'main/linux/launcher/release.sig':sig,'a'*40+'/linux/launcher/prometeo.py':new}[path]
            with patch.object(active,'fetch',side_effect=fetch),patch('builtins.input',return_value='s'):
                active.update(h)
            req(d.read_bytes()==new,'signed activation mismatch')
            print('REAL OPENPGP SIGNATURE + V2 TO V3 ACTIVATION PASS (transport fixture, lab key)')
            rescue=d.with_name('prometeo-rescate')
            subprocess.run([str(rescue),'rollback-launcher','--snapshot',hashlib.sha256(old).hexdigest()],env=env,input='s\n',text=True,check=True)
            req(d.read_bytes()==old,'independent rollback mismatch')
            active=load(d)
            with patch.object(active,'fetch',side_effect=fetch),patch('builtins.input',return_value='s'):
                try: active.update(h); raise RuntimeError('replayed version accepted')
                except ValueError: pass
            req(d.read_bytes()==old,'replay changed installed version')
            badsig=bytearray(sig); badsig[-1]^=1
            def bad(path,*args,**kw): return bytes(badsig) if path.endswith('release.sig') else fetch(path,*args,**kw)
            with patch.object(active,'fetch',side_effect=bad),patch('builtins.input',return_value='s'):
                try: active.update(h); raise RuntimeError('bad signature accepted')
                except ValueError: pass
            req(d.read_bytes()==old,'bad signature changed installed version')
            print('INDEPENDENT ROLLBACK + ANTI-REPLAY + ALTERED SIGNATURE REJECTION PASS')
        finally:
            subprocess.run(['sudo','rm','-f',str(root/'release.gpg')],check=True)
            subprocess.run(['sudo','rmdir',str(root)],check=True)
if __name__=='__main__': main()
