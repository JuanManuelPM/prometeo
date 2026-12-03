#!/usr/bin/env python3
"""Lab-only FAT exchange medium, attached after desktop boot, never an install target.
No network, physical block device, shared host directory, or expected document hash.
"""
import json, os, subprocess, tempfile
from pathlib import Path

WRAPPER = '''import json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
from guestproof import collect
here = Path(__file__).resolve().parent
out = here / 'proof.json'
if out.exists(): raise RuntimeError('proof already exists')
result = collect(Path.home() / 'documento')
with (here / 'proof.tmp').open('x') as f:
    json.dump(result, f, indent=2); f.flush(); os.fsync(f.fileno())
os.replace(here / 'proof.tmp', out)
os.sync()
print('Proof written; verify independently on host.')
'''


def require(ok, reason):
    if not ok: raise ValueError(reason)


def checked(image, temp, exists):
    image, temp = Path(image), Path(temp)
    require(temp.is_dir() and not temp.is_symlink() and temp.name.startswith('prometeo-r4-'), 'lab directory')
    require(image.parent == temp and image.name in ('proof-first.raw','proof-second.raw'), 'lab proof image only')
    require(not image.is_symlink() and image.exists() == exists, 'unexpected proof image state')
    if exists: require(image.is_file(), 'not a regular image')
    return image


def prepare(image, temp, collector, run=subprocess.run):
    image = checked(image, temp, False)
    collector = Path(collector)
    require(collector.is_file(), 'collector missing')
    compile(collector.read_text(), str(collector), 'exec'); compile(WRAPPER, 'collect.py', 'exec')
    with image.open('xb') as f: f.truncate(16*1024*1024)
    run(['mformat','-i',str(image),'-v','PRMLAB','::'],check=True,timeout=30)
    with tempfile.TemporaryDirectory(dir=temp) as d:
        wrapper = Path(d)/'collect.py'; wrapper.write_text(WRAPPER)
        run(['mcopy','-i',str(image),str(collector),'::guestproof.py'],check=True,timeout=30)
        run(['mcopy','-i',str(image),str(wrapper),'::collect.py'],check=True,timeout=30)
    return image


def attach(vm, image, qmp):
    """Caller must have already observed an installed desktop; xhci exists, USB absent."""
    image = checked(image, vm.temp, True)
    require(vm.usb is None, 'never attach proof medium during install')
    qmp(vm.f,'blockdev-add',{'driver':'raw','node-name':'proofmedia','file':{'driver':'file','filename':str(image)}})
    qmp(vm.f,'device_add',{'driver':'usb-storage','drive':'proofmedia','bus':'xhci.0','id':'proofusb'})


def extract(image, temp, output, vm_stopped, run=subprocess.run):
    image = checked(image, temp, True)
    require(vm_stopped is True, 'do not read while guest is writing')
    output = Path(output)
    require(not output.exists() and not output.is_symlink(), 'fresh evidence output required')
    run(['mcopy','-i',str(image),'::proof.json',str(output)],check=True,timeout=30)
    require(output.is_file() and 0 < output.stat().st_size <= 65536, 'invalid evidence size')
    data=json.loads(output.read_text())
    require(isinstance(data,dict) and data.get('schema')==1,'invalid evidence schema')
    return data


def selftest():
    from types import SimpleNamespace
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-') as d:
        t=Path(d); image=t/'proof-first.raw'; collector=Path(__file__).with_name('guestproof.py')
        commands=[]
        def fake_run(args, **kw):
            commands.append(args)
            if args[0]=='mcopy' and args[3]=='::proof.json': Path(args[4]).write_text('{"schema":1}')
        prepare(image,t,collector,fake_run)
        assert image.stat().st_size==16*1024*1024 and len(commands)==3
        vm=SimpleNamespace(temp=t,usb=None,f=None); calls=[]
        attach(vm,image,lambda *a:calls.append(a)); assert len(calls)==2
        for fn in (lambda:checked(t/'foreign.raw',t,False),lambda:attach(SimpleNamespace(temp=t,usb='installer',f=None),image,lambda *a:None),lambda:extract(image,t,t/'out.json',False,fake_run)):
            try: fn()
            except ValueError: pass
            else: raise AssertionError('unsafe action accepted')
        assert extract(image,t,t/'out.json',True,fake_run)=={'schema':1}
    print('PASS mocked exchange commands and safety guards; FAT/QEMU not exercised')


if __name__=='__main__': selftest()
