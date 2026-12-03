#!/usr/bin/env python3
"""R4 lab: use the recovered real USB writer on the exact candidate ISO.
No host block devices are passed to the VM. All disks are fresh regular files.
"""
import hashlib,os,shutil,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def req(ok,msg):
    if not ok: raise RuntimeError(msg)
def run(*args,**kw): return subprocess.run(args,check=True,**kw)
def sha(path,kind='sha512'):
    h=hashlib.new(kind)
    with path.open('rb') as f:
        while b:=f.read(1024*1024): h.update(b)
    return h.hexdigest()
GUEST='''#!/usr/bin/python3
import importlib.util,sys,os
from pathlib import Path
assert os.geteuid()==0 and 'prometeo-r4-writer=1' in Path('/proc/cmdline').read_text()
spec=importlib.util.spec_from_file_location('factory','/root/factory-r2.py'); f=importlib.util.module_from_spec(spec); sys.modules[spec.name]=f; spec.loader.exec_module(f)
src=Path('/root/source.iso')
expected=Path('/root/source.sha512').read_text().strip()
assert f.verify_file(src,expected)
d=f.choose_usb(f.disklist())
f.writer(d['path'],d['serial'].strip(),f.seq(d),str(src),expected)
print('PROMETEO_R4_EXACT_WRITER_OK '+expected,flush=True)
os.sync()
'''
INIT='''#!/bin/sh
set -eu
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
mountpoint -q /proc || mount -t proc proc /proc
mountpoint -q /sys || mount -t sysfs sysfs /sys
mountpoint -q /dev || mount -t devtmpfs devtmpfs /dev
mountpoint -q /run || mount -t tmpfs tmpfs /run
mkdir -p /run/udev
modprobe xhci_pci || :
modprobe usb_storage || :
modprobe uas || :
modprobe sd_mod || :
/usr/lib/systemd/systemd-udevd --daemon
udevadm trigger --action=add
udevadm settle --timeout=30
sleep 2
/usr/bin/python3 /root/guest.py
poweroff -f
'''
def write_media(iso,target,expected):
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated hosted runner only')
    req(iso.is_file() and not iso.is_symlink() and sha(iso)==expected,'wrong ISO hash')
    req(not target.exists() and target.parent.is_dir() and target.parent.name.startswith('prometeo-r4-'),'target must be a new lab file')
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-writer-') as d:
        t=Path(d); root=t/'root'; root.mkdir()
        try:
            run('sudo','debootstrap','--variant=minbase','--include=linux-image-amd64,python3,util-linux,udev,systemd-sysv,initramfs-tools,ca-certificates','trixie',str(root),'https://deb.debian.org/debian')
            for name,data in [('guest.py',GUEST),('lab-init',INIT),('source.sha512',expected+'\n')]:
                p=t/name; p.write_text(data); run('sudo','install','-m','0700' if name=='lab-init' else '0600',str(p),str(root/'root'/name))
            run('sudo','install','-m','0600',str(HERE.parent/'r2/Prometeo.py'),str(root/'root/factory-r2.py'))
            run('sudo','install','-m','0600',str(iso),str(root/'root/source.iso'))
            kernel=sorted((root/'boot').glob('vmlinuz-*'))[-1]; initrd=root/'boot'/kernel.name.replace('vmlinuz','initrd.img')
            system=t/'writer.ext4'
            with system.open('wb') as f: f.truncate(4*1024**3+iso.stat().st_size)
            run('sudo','mke2fs','-q','-F','-t','ext4','-d',str(root),str(system))
            internal=t/'canary.raw'; internal.write_bytes(b'INTERNAL-CANARY'.ljust(8*1024**2,b'I')); before=sha(internal)
            with target.open('xb') as f: f.truncate(iso.stat().st_size)
            accel='kvm' if os.access('/dev/kvm',os.R_OK|os.W_OK) else 'tcg'
            args=['qemu-system-x86_64','-machine','q35,accel='+accel,'-m','2048','-smp','2','-display','none','-serial','stdio','-monitor','none','-nic','none','-no-reboot','-kernel',str(kernel),'-initrd',str(initrd),'-append','root=/dev/vda ro rootflags=noload init=/root/lab-init console=ttyS0 prometeo-r4-writer=1','-drive','file='+str(system)+',format=raw,if=virtio,readonly=on','-drive','file='+str(internal)+',format=raw,if=virtio','-device','qemu-xhci,id=xhci','-drive','file='+str(target)+',format=raw,if=none,id=usbmedia','-device','usb-bot,id=bot,bus=xhci.0','-device','scsi-hd,bus=bot.0,drive=usbmedia,vendor=LAB,product=STORE N GO,serial=R4-LAB']
            p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=360); out=p.stdout.decode(errors='replace'); print(out[-18000:],flush=True)
            req(p.returncode==0 and ('PROMETEO_R4_EXACT_WRITER_OK '+expected) in out,'writer guest failed')
            req(sha(target)==expected and sha(iso)==expected,'independent whole medium hash mismatch')
            req(sha(internal)==before,'internal canary changed')
            print('EXACT ISO -> REAL VIRTUAL USB WRITER -> WHOLE MEDIUM HASH PASS '+expected,flush=True)
        finally:
            req(root.parent==t and not root.is_symlink() and t.name.startswith('prometeo-r4-writer-'),'unsafe cleanup root')
            mounts=[line.split()[4] for line in Path('/proc/self/mountinfo').read_text().splitlines()]
            req(not any(x==str(root) or x.startswith(str(root)+'/') for x in mounts),'rootfs mounted')
            if root.exists(): run('sudo','rm','-rf','--one-file-system','--',str(root))
