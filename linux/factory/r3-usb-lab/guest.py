#!/usr/bin/python3
"""Guest-only test of the historical R2 writer. No host devices mapped."""
import hashlib, importlib.util, json, os, sys, subprocess
from pathlib import Path
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def load():
    spec=importlib.util.spec_from_file_location('factory', '/root/factory-r2.py'); m=importlib.util.module_from_spec(spec); sys.modules[spec.name]=m; spec.loader.exec_module(m); return m
def refused(f):
    try: f()
    except RuntimeError as e: print('EXPECTED REFUSAL:',str(e),flush=True); return
    raise RuntimeError('unsafe request was accepted')
def main():
    require(os.geteuid()==0 and 'prometeo-usb-lab=' in Path('/proc/cmdline').read_text(),'must run inside disposable guest')
    mode=Path('/proc/cmdline').read_text().split('prometeo-usb-lab=',1)[1].split()[0]
    f=load()
    disks=f.disklist(); print('GUEST INVENTORY',json.dumps(disks),flush=True)
    usb=f.usb_disks(disks); source=Path('/root/source.bin'); expected=hashlib.sha512(source.read_bytes()).hexdigest()
    if mode=='two':
        require(len(usb)==2,'expected two virtual USBs')
        d=next(x for x in usb if 'STORE N GO' in (x.get('model') or ''))
        refused(lambda:f.writer(d['path'],d['serial'].strip(),f.seq(d),str(source),expected))
    elif mode=='unknown':
        require(len(usb)==1,'expected one unknown USB')
        d=usb[0]
        refused(lambda:f.writer(d['path'],d['serial'].strip(),f.seq(d),str(source),expected))
    elif mode=='valid':
        require(len(usb)==1,'expected one virtual Verbatim')
        d=f.choose_usb(disks); p=d['path']; serial=d['serial'].strip(); seq=f.seq(d)
        refused(lambda:f.writer(p,'WRONG-SERIAL',seq,str(source),expected))
        refused(lambda:f.writer(p,serial,seq+1,str(source),expected))
        refused(lambda:f.writer(p,serial,seq,str(source),'0'*128))
        f.writer(p,serial,seq,str(source),expected)
        with open(p,'rb') as s: require(hashlib.sha512(s.read(source.stat().st_size)).hexdigest()==expected,'guest readback mismatch')
        print('REAL VIRTUAL USB WRITE AND READBACK PASS',flush=True)
    else: raise RuntimeError('bad mode')
    os.sync(); print('PROMETEO_USB_LAB_OK '+mode,flush=True)
if __name__=='__main__': main()
