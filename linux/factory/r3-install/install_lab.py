#!/usr/bin/env python3
"""Disposable full-install experiment. NEVER builds a distributable installer.
Only one newly created qcow2 guest disk; no host disks, USB, credentials or shares.
Synthetic preseed overrides exist only in the temporary laboratory ISO.
"""
import hashlib, importlib.util, json, os, re, secrets, select, shutil, socket, subprocess, sys, tempfile, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
LINUX=HERE.parent.parent
sys.path.insert(0,str(HERE.parent/'r3'))
from lab import qmp
OUT=HERE/'install-evidence'
def req(ok,msg):
    if not ok: raise RuntimeError(msg)
def load(path):
    spec=importlib.util.spec_from_file_location('candidate_factory',path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def lab_iso(temp,mode,password):
    candidate=LINUX/'launcher/r2-candidate/prometeo.py'; bundle=temp/'bundle'; bundle.mkdir()
    spec=importlib.util.spec_from_file_location('launcher_lab',candidate); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); mod.verify_bundle()
    for name,data in mod.BUNDLE.items(): (bundle/name).write_text(data)
    a=load(bundle/'factory.py'); r=a.configure(a.load_r2(),candidate)
    r.PRESEED+=f'''
# LAB ONLY: synthetic credentials and a fresh QEMU virtio disk.
d-i netcfg/choose_interface select auto
d-i passwd/user-password password {password}
d-i passwd/user-password-again password {password}
d-i partman-auto/disk string /dev/vda
d-i partman-auto-crypto/erase_disks boolean false
d-i partman-crypto/passphrase password {password}
d-i partman-crypto/passphrase-again password {password}
d-i partman-partitioning/confirm_write_new_label boolean true
d-i partman-lvm/device_remove_lvm boolean true
d-i partman-md/device_remove_md boolean true
d-i partman-lvm/confirm boolean true
d-i partman-lvm/confirm_nooverwrite boolean true
d-i partman/choose_partition select finish
d-i partman/confirm boolean true
d-i partman/confirm_nooverwrite boolean true
d-i grub-installer/only_debian boolean true
d-i grub-installer/bootdev string /dev/vda
d-i finish-install/reboot_in_progress note
d-i debian-installer/exit/poweroff boolean true
'''
    # Select real ISO boot entry, not direct kernel boot. Serial is an observation channel.
    old='auto=true priority=high'
    r.GRUB_ENTRY=r.GRUB_ENTRY.replace(old,old+' console=ttyS0,115200n8 DEBIAN_FRONTEND=text')
    r.BIOS_ENTRY=r.BIOS_ENTRY.replace(old,old+' console=ttyS0,115200n8 DEBIAN_FRONTEND=text')
    original_payload=r.payload
    def payload(folder):
        files=original_payload(folder)
        late=r'''
# LAB ONLY. On-disk postboot verification. No private data.
mkdir -p /target/usr/local/lib/prometeo-lab /target/etc/systemd/system
cat > /target/usr/local/lib/prometeo-lab/verify.sh <<'PQLAB'
#!/bin/sh
set -eu
exec >/dev/ttyS0 2>&1
test -f /var/lib/prometeo/base-stage
test -s /etc/crypttab
lsblk -nr -o TYPE | grep -qx crypt
p=$(lsblk -nr -o PATH,FSTYPE | awk '$2=="crypto_LUKS"{print $1;exit}')
test -n "$p"
cryptsetup luksDump "$p" | grep -E '^Version:[[:space:]]+2$'
test "$(timedatectl show -p Timezone --value)" = America/Argentina/Buenos_Aires
test -x /usr/local/bin/prometeo
test -x /usr/local/bin/prometeo-rescate
runuser -u usuario -- env HOME=/home/usuario /usr/local/bin/prometeo --healthcheck
runuser -u usuario -- env HOME=/home/usuario /usr/local/bin/prometeo diagnostico
echo PROMETEO_LAB_BOOT_OK
systemctl poweroff --no-block
PQLAB
chmod 0755 /target/usr/local/lib/prometeo-lab/verify.sh
cat > /target/etc/systemd/system/prometeo-lab-verify.service <<'PQLAB'
[Unit]
Description=Prometeo disposable VM verification
After=multi-user.target
[Service]
Type=oneshot
ExecStart=/usr/local/lib/prometeo-lab/verify.sh
[Install]
WantedBy=multi-user.target
PQLAB
mkdir -p /target/etc/default/grub.d
printf '%s\n' 'GRUB_CMDLINE_LINUX="console=ttyS0,115200n8"' > /target/etc/default/grub.d/99-prometeo-lab.cfg
in-target update-grub
in-target systemctl enable prometeo-lab-verify.service
echo PROMETEO_LAB_LATE_OK >/dev/ttyS0
'''
        files['late.sh']+=late.encode()
        files['PAYLOAD.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in files.items() if k!='PAYLOAD.sha256').encode()
        for k,v in files.items(): (folder/k).write_bytes(v)
        subprocess.run(['sh','-n',str(folder/'late.sh')],check=True)
        return files
    r.payload=payload
    cache=temp/'iso'; cache.mkdir(); stock,expected=r.get_iso(cache); iso,digest=r.build(stock,expected,cache)
    (OUT/'receipt.json').write_text(json.dumps({'scope':'synthetic lab ISO only; never distribute','mode':mode,'stock_sha512':expected,'lab_iso_sha512':digest,'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest()},indent=2))
    return iso
def vm(temp,disk,iso,mode,stage,password,budget):
    req(disk.is_file() and not disk.is_symlink() and disk.parent==temp,'not disposable guest disk')
    qpath=temp/('qmp-'+stage); accel='kvm' if os.access('/dev/kvm',os.R_OK|os.W_OK) else 'tcg'
    args=['qemu-system-x86_64','-machine','q35,accel='+accel,'-m','4096','-smp','2','-device','virtio-blk-pci,drive=guest','-drive','if=none,format=qcow2,file='+str(disk)+',id=guest','-display','none','-serial','stdio','-monitor','none','-qmp','unix:'+str(qpath)+',server=on,wait=off','-no-reboot','-nic','user,model=virtio-net-pci']
    if iso: args+=['-cdrom',str(iso),'-boot','order=d']
    else: args+=['-boot','order=c']
    if mode!='bios':
        fw=Path('/usr/share/OVMF'); code=fw/('OVMF_CODE_4M.secboot.fd' if mode=='secureboot' else 'OVMF_CODE_4M.fd'); var=fw/('OVMF_VARS_4M.ms.fd' if mode=='secureboot' else 'OVMF_VARS_4M.fd')
        local=temp/'vars.fd'
        if not local.exists(): shutil.copyfile(var,local)
        args+=['-drive','if=pflash,format=raw,unit=0,readonly=on,file='+str(code),'-drive','if=pflash,format=raw,unit=1,file='+str(local)]
        if mode=='secureboot': args[2]+=',smm=on'; args+=['-global','driver=cfi.pflash01,property=secure,value=on']
    print('VM',stage,mode,'accelerator',accel,flush=True)
    proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    buf=bytearray(); seen=False; sent=False; last_data=time.monotonic(); start=last_data; last_capture=0; next_report=0
    def collect():
        nonlocal last_data
        while select.select([proc.stdout],[],[],0)[0]:
            data=os.read(proc.stdout.fileno(),65536)
            if not data: break
            buf.extend(data); last_data=time.monotonic()
            if len(buf)>8*1024*1024: del buf[:-4*1024*1024]
    try:
        for _ in range(200):
            if qpath.exists(): break
            if proc.poll() is not None: raise RuntimeError('VM exited before QMP')
            time.sleep(.1)
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(15); s.connect(str(qpath))
            with s.makefile('rwb') as f:
                req('QMP' in json.loads(f.readline()),'QMP handshake'); qmp(f,'qmp_capabilities')
                if iso:
                    time.sleep(12); collect()
                    qmp(f,'screendump',{'filename':str(OUT/(stage+'-menu.ppm'))})
                    # Known R2/R3 menu order from captured ISO; BIOS second item, UEFI last.
                    qmp(f,'human-monitor-command',{'command-line':'sendkey '+('down' if mode=='bios' else 'end')})
                    time.sleep(.5); qmp(f,'screendump',{'filename':str(OUT/(stage+'-selected.ppm'))})
                    qmp(f,'human-monitor-command',{'command-line':'sendkey ret'})
                while time.monotonic()-start<budget:
                    collect(); now=time.monotonic(); tail=bytes(buf[-65536:])
                    marker=b'PROMETEO_LAB_LATE_OK' if iso else b'PROMETEO_LAB_BOOT_OK'
                    if marker in tail or marker in buf: seen=True
                    if not iso and not sent and re.search(rb'(unlock disk|passphrase|cryptsetup:.*password|desbloquear|frase de paso|contrase.a)',tail,re.I):
                        proc.stdin.write(password.encode()+b'\n'); proc.stdin.flush(); sent=True
                    if proc.poll() is not None: collect(); break
                    if now-start>=next_report:
                        clean=re.sub(rb'\x1b\[[0-?]*[ -/]*[@-~]',b'',tail)
                        hints=[x.decode('ascii') for x in [b'partman',b'debootstrap',b'pkgsel',b'grub-installer',b'finish-install'] if x in clean]
                        print(stage,'elapsed',int(now-start),'serial bytes',len(buf),'phase hints',hints,'marker',seen,flush=True)
                        next_report+=60
                    if now-last_capture>=60:
                        qmp(f,'screendump',{'filename':str(OUT/(stage+'-latest.ppm'))}); last_capture=now
                    if not seen and now-last_data>480: raise RuntimeError(stage+': serial inactivity 480s, inspect capture')
                    time.sleep(.25)
                collect()
                if proc.poll() is None: raise RuntimeError(stage+': elapsed budget exceeded')
        req(seen or marker in buf,stage+' marker missing')
        req(proc.returncode==0,stage+' QEMU nonzero exit')
    finally:
        if proc.poll() is None: proc.terminate()
        try: proc.wait(timeout=10)
        except subprocess.TimeoutExpired: proc.kill(); proc.wait()
        collect()
        # Only synthetic credential; redact even that before preserving evidence.
        (OUT/(stage+'-serial.log')).write_bytes(bytes(buf).replace(password.encode(),b'[REDACTED-LAB]'))
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'authorized isolated CI runner only')
    mode=sys.argv[1]; req(mode in ('bios','uefi','secureboot'),'mode'); OUT.mkdir(exist_ok=True)
    password='Lab'+secrets.token_hex(10)
    with tempfile.TemporaryDirectory(prefix='plab-') as d:
        temp=Path(d); disk=temp/'guest.qcow2'
        subprocess.run(['qemu-img','create','-f','qcow2',str(disk),'24G'],check=True)
        iso=lab_iso(temp,mode,password); vm(temp,disk,iso,mode,'install',password,1500)
        vm(temp,disk,None,mode,'firstboot',password,300)
        (OUT/'result.json').write_text(json.dumps({'mode':mode,'lab_install':'PASS','firstboot':'PASS','physical':'NOT_RUN','production_exact_iso':'NOT_RUN','gui_login':'NOT_RUN'},indent=2))
        print('LAB INSTALL + FIRST BOOT PASS; synthetic overrides, not production gate.')
if __name__=='__main__': main()
