#!/usr/bin/env python3
"""Bounded laboratory. Never attaches or opens host block devices. No product release promotion."""
import hashlib, importlib.util, json, os, pathlib, re, shutil, socket, subprocess, sys, tempfile, time
from pathlib import Path
import ops
HERE=Path(__file__).resolve().parent
FACTORY=HERE.parent
def run(args, **kwargs):
    print('RUN',args[0],args[1] if len(args)>1 else '',flush=True)
    return subprocess.run(args,check=True,**kwargs)
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m); return m
def structure():
    p=FACTORY/'plan-v2'; index=json.loads((p/'INDEX.json').read_text())
    goals=[]; controls=[]
    for g in index['groups']:
        s=(p/g['file']).read_text()
        goals+=re.findall(r'^## (M\d{3}) · ',s,re.M); controls+=re.findall(r'^- (M\d{3}\.[A-E]) — ',s,re.M)
    expected=['M%03d'%i for i in range(1,201)]
    assert goals==expected and controls==[i+'.'+c for i in expected for c in 'ABCDE']
    old=FACTORY/'acceptance-20261203/matrix'; idx=json.loads((old/'INDEX.json').read_text()); assert idx['main']==400 and idx['controls']==2000
    assert len(re.findall(r'^## G\d{2} · ',(p/'GATES.md').read_text(),re.M))==15
    print('STRUCTURAL PASS only: 200 goals, 1000 controls, 15 gates; historical manifest intact.')
def storage():
    # All inputs synthetic, inside fresh HOME-owned temporary folder. Never user data.
    assert os.geteuid()!=0
    with tempfile.TemporaryDirectory(prefix='prometeo-storage-',dir=Path.home()) as t:
        root=Path(t); repo=root/'repo'; repo.mkdir(mode=0o700); pw=root/'pw'; pw.write_text('synthetic-restic-fixture-only\n'); pw.chmod(0o600)
        source=root/'documents'; source.mkdir(); dest=root/'restored'; dest.mkdir(mode=0o700)
        (source/'fixture.txt').write_bytes(b'first version\n'); original=(source/'fixture.txt').read_bytes()
        (source/'binary').write_bytes(bytes(range(256))*4096)
        def rest(action,**kwargs):
            a=ops.restic_command(action,repo,pw,**kwargs)
            if action=='snapshots': return run(a,capture_output=True,text=True).stdout
            return ops.restic_run(a)
        rest('init'); rest('backup',source=source)
        snap=json.loads(rest('snapshots'))[0]['id']; (source/'fixture.txt').write_text('second version\n'); rest('backup',source=source)
        rest('check'); rest('restore',dest=dest,snapshot=snap)
        restored=dest/str(source).lstrip('/')
        assert (restored/'fixture.txt').read_bytes()==original
        assert hashlib.sha256((restored/'binary').read_bytes()).digest()==hashlib.sha256((source/'binary').read_bytes()).digest()
        wrong=root/'wrong'; wrong.write_text('wrong-fixture\n'); wrong.chmod(0o600)
        a=ops.restic_command('snapshots',repo,wrong); assert subprocess.run(a,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode!=0
        try: rest('restore',dest=dest,snapshot=snap); raise AssertionError('overwrote nonempty target')
        except ValueError: pass
        print('RESTIC PASS: init, two snapshots, read-data check, restore+hash, wrong password, refusal nonempty target.')
        # LUKS2 container regular file; no kernel mapper, no block device.
        img=root/'luks-test.img'
        with img.open('wb') as f: f.truncate(64*1024*1024)
        run(['cryptsetup','luksFormat','--type','luks2','--batch-mode','--pbkdf','pbkdf2','--iter-time','100','--key-file',str(pw),str(img)])
        run(['cryptsetup','isLuks','--type','luks2',str(img)])
        run(['cryptsetup','open','--test-passphrase','--key-file',str(pw),str(img)])
        assert subprocess.run(['cryptsetup','open','--test-passphrase','--key-file',str(wrong),str(img)],capture_output=True).returncode!=0
        print('LUKS2 PASS on regular synthetic file: correct key, wrong key rejected. Not installed Debian.')
        # KeePass database synthetic; only validate creation and opening; no actual credentials.
        db=root/'test.kdbx'; passbytes=b'synthetic-vault-password\n'
        run(['keepassxc-cli','db-create','-p',str(db)],input=passbytes+passbytes,capture_output=True)
        run(['keepassxc-cli','ls',str(db)],input=passbytes,capture_output=True)
        assert subprocess.run(['keepassxc-cli','ls',str(db)],input=b'wrong\n',capture_output=True).returncode!=0
        print('KDBX PASS: creation and opening, wrong key rejected. Not migration of private identity.')
        enc=root/'encrypted'; enc.mkdir(); run(['gocryptfs','-init','-passfile',str(pw),str(enc)],capture_output=True)
        assert (enc/'gocryptfs.conf').is_file()
        print('GOCRYPTFS PARTIAL: initialization only; mount/read/restore not tested (FUSE required).')
def qmp(sock,cmd,args=None):
    request={'execute':cmd}
    if args is not None: request['arguments']=args
    sock.write((json.dumps(request)+'\n').encode()); sock.flush()
    while True:
        line=sock.readline()
        if not line: raise RuntimeError('QMP disconnected')
        data=json.loads(line)
        if 'error' in data: raise RuntimeError(str(data['error']))
        if 'return' in data: return data['return']
def capture(iso,out,mode):
    # Real VM, ISO attached read-only, no guest disk and no NIC. Boot observation only.
    with tempfile.TemporaryDirectory(prefix='pboot-') as temp:
        t=Path(temp); qpath=t/'qmp'; args=['qemu-system-x86_64','-machine','q35,accel=tcg','-m','2048','-smp','2','-nodefaults','-device','VGA','-device','ich9-ahci,id=sata','-drive','file='+str(iso)+',if=none,media=cdrom,readonly=on,id=iso','-device','ide-cd,drive=iso,bus=sata.0','-boot','order=d','-nic','none','-display','none','-serial','file:'+str(out/(mode+'-serial.log')),'-qmp','unix:'+str(qpath)+',server=on,wait=off','-no-reboot']
        if mode!='bios':
            fw=Path('/usr/share/OVMF')
            code=fw/('OVMF_CODE_4M.secboot.fd' if mode=='secureboot' else 'OVMF_CODE_4M.fd')
            var=fw/('OVMF_VARS_4M.ms.fd' if mode=='secureboot' else 'OVMF_VARS_4M.fd')
            assert code.is_file() and var.is_file(),'OVMF pair unavailable'
            local=t/'vars.fd'; shutil.copyfile(var,local)
            args+=['-drive','if=pflash,format=raw,unit=0,readonly=on,file='+str(code),'-drive','if=pflash,format=raw,unit=1,file='+str(local)]
            if mode=='secureboot': args[2]='q35,accel=tcg,smm=on'; args+=['-global','driver=cfi.pflash01,property=secure,value=on']
        with (out/(mode+'-qemu.log')).open('wb') as log:
            proc=subprocess.Popen(args,stdout=log,stderr=log)
            try:
                for _ in range(100):
                    if qpath.exists(): break
                    if proc.poll() is not None: raise RuntimeError('QEMU exited')
                    time.sleep(.1)
                with socket.socket(socket.AF_UNIX) as s:
                    s.settimeout(15); s.connect(str(qpath))
                    with s.makefile('rwb') as f:
                        assert 'QMP' in json.loads(f.readline()); qmp(f,'qmp_capabilities')
                        for n,delay in enumerate((8,15,15)):
                            time.sleep(delay); status=qmp(f,'query-status'); assert status['running'],status
                            path=out/(mode+'-%d.ppm'%n)
                            qmp(f,'screendump',{'filename':str(path)}); assert path.stat().st_size>100
                        qmp(f,'quit')
                proc.wait(timeout=15)
            finally:
                if proc.poll() is None: proc.kill(); proc.wait()
    print('VM capture produced:',mode,'NOT a boot PASS until inspected; no disk, no installation.')
def iso():
    assert os.geteuid()!=0
    out=HERE/'boot-evidence'; out.mkdir(exist_ok=True)
    r=load('factory_r2',FACTORY/'r2/Prometeo.py')
    with tempfile.TemporaryDirectory(prefix='prometeo-iso-') as d:
        cache=Path(d); stock,expected=r.get_iso(cache)
        derived,digest=r.build(stock,expected,cache)
        assert r.verify_file(derived,digest)
        (out/'iso-receipt.json').write_text(json.dumps({'stock':stock.name,'stock_sha512':expected,'derived_sha512':digest,'structural':'PASS','boot':'NOT_REVIEWED','installed':'NOT_RUN'},indent=2))
        for mode in ('bios','uefi','secureboot'): capture(derived,out,mode)
if __name__=='__main__':
    action=sys.argv[1]; {'structure':structure,'storage':storage,'iso':iso}[action]()
