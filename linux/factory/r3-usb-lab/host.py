#!/usr/bin/env python3
"""Build a minimal official Debian guest and attach ONLY generated regular files.
The guest uses direct kernel boot for device-policy tests, NOT installer acceptance.
"""
import hashlib, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def run(*a,**kw): return subprocess.run(a,check=True,**kw)
def req(ok,msg):
    if not ok: raise RuntimeError(msg)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated hosted runner only')
    with tempfile.TemporaryDirectory(prefix='prometeo-usb-lab-') as d:
        t=Path(d); root=t/'root'; root.mkdir()
        try:
            run('sudo','debootstrap','--variant=minbase','--include=linux-image-amd64,python3,util-linux,udev,systemd-sysv,initramfs-tools,ca-certificates','trixie',str(root),'https://deb.debian.org/debian')
            run('sudo','install','-m','0600',str(HERE.parent/'r2/Prometeo.py'),str(root/'root/factory-r2.py'))
            run('sudo','install','-m','0700',str(HERE/'guest.py'),str(root/'root/guest.py'))
            src=t/'source.bin'; src.write_bytes((b'PROMETEO-GUEST-ONLY-ISO-FIXTURE\n'*70000)[:2097152].ljust(2097152,b'\0'))
            run('sudo','install','-m','0600',str(src),str(root/'root/source.bin'))
            init=t/'init.sh'; init.write_text('''#!/bin/sh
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
    ''')
            run('sudo','install','-m','0755',str(init),str(root/'root/lab-init'))
            kernels=sorted((root/'boot').glob('vmlinuz-*')); req(kernels,'kernel unavailable')
            kernel=kernels[-1]; initrd=root/'boot'/kernel.name.replace('vmlinuz','initrd.img'); req(initrd.is_file(),'initrd unavailable')
            # All image arguments below refer to regular files created by this test.
            os_image=t/'guest.ext4'
            with os_image.open('wb') as f: f.truncate(3*1024**3)
            run('sudo','mke2fs','-q','-F','-t','ext4','-d',str(root),str(os_image))
            os_image.chmod(0o600)
            accel='kvm' if os.access('/dev/kvm',os.R_OK|os.W_OK) else 'tcg'
            data=t/'internal.raw'; data.write_bytes(b'INTERNAL-CANARY'.ljust(8*1024**2,b'I')); internal=digest(data)
            for mode in ('two','unknown','valid'):
                target=t/(mode+'-target.raw'); backup=t/(mode+'-backup.raw')
                target.write_bytes(b'TARGET-CANARY'.ljust(8*1024**2,b'T')); backup.write_bytes(b'BACKUP-CANARY'.ljust(8*1024**2,b'B'))
                old_target=target.read_bytes(); old_backup=digest(backup)
                args=['qemu-system-x86_64','-machine','q35,accel='+accel,'-m','1024','-smp','2','-display','none','-serial','stdio','-monitor','none','-nic','none','-no-reboot','-kernel',str(kernel),'-initrd',str(initrd),'-append','root=/dev/vda ro rootflags=noload init=/root/lab-init console=ttyS0 prometeo-usb-lab='+mode,'-drive','file='+str(os_image)+',format=raw,if=virtio,readonly=on','-drive','file='+str(data)+',format=raw,if=virtio','-device','qemu-xhci,id=xhci']
                def usb(path,n,model,serial):
                    args.extend(['-drive','file='+str(path)+',format=raw,if=none,id=d'+n,'-device','usb-bot,id=b'+n+',bus=xhci.0','-device','scsi-hd,bus=b'+n+'.0,drive=d'+n+',vendor=LAB,product='+model+',serial='+serial])
                usb(target,'1','OTHER USB' if mode=='unknown' else 'STORE N GO','LAB-TARGET-01')
                if mode=='two': usb(backup,'2','STORE N GO','LAB-BACKUP-02')
                req(all(p.is_file() and not p.is_symlink() and p.parent==t for p in (os_image,data,target,backup)),'unexpected backing path')
                print('USB guest',mode,accel,flush=True)
                p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
                out=p.stdout.decode(errors='replace'); print(out[-18000:],flush=True)
                req(p.returncode==0 and 'PROMETEO_USB_LAB_OK '+mode in out,'guest failed: '+mode)
                req(digest(backup)==old_backup and digest(data)==internal,'non-target canary modified')
                if mode=='valid': req(target.read_bytes()==src.read_bytes()+old_target[src.stat().st_size:],'host independent readback mismatch')
                else: req(target.read_bytes()==old_target,'refusal modified target')
                print('HOST CANARIES VERIFIED',mode,flush=True)
            print('REAL VIRTUAL MEDIA WRITER PASS; physical USB not tested; source is synthetic, not a bootable ISO',flush=True)
        finally:
            # debootstrap owns part of the temporary tree as root. Refuse cleanup if
            # any filesystem is still mounted there; never follow an arbitrary path.
            req(root.parent==t and root.name=='root' and not root.is_symlink() and t.name.startswith('prometeo-usb-lab-'),'unsafe cleanup root')
            mounts=[line.split()[4] for line in Path('/proc/self/mountinfo').read_text().splitlines()]
            req(not any(x==str(root) or x.startswith(str(root)+'/') for x in mounts),'lab root still has mounted filesystems')
            if root.exists(): run('sudo','rm','-rf','--one-file-system','--',str(root))
if __name__=='__main__': main()
