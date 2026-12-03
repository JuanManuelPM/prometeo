#!/usr/bin/env python3
"""PROMETEO identity candidate: independent encrypted directories, no credential export.
No root, network listener, automation, physical device writes, or telemetry.
Browser profile separation is not a same-UID security boundary.
"""
import argparse, contextlib, fcntl, hashlib, os, re, stat, subprocess, tempfile, unittest
from pathlib import Path
SERVICES={'google':'https://accounts.google.com/','whatsapp':'https://web.whatsapp.com/','instagram':'https://www.instagram.com/','chatgpt':'https://chatgpt.com/'}
LABELS=('documents',*SERVICES)

def need(ok,msg):
    if not ok: raise ValueError(msg)

def directory(path,create=False,private=True):
    p=Path(path); need(p.is_absolute() and '..' not in p.parts,'normalized absolute path required')
    for d in reversed((p,*p.parents)):
        if not os.path.lexists(d):
            need(create,'missing directory'); d.mkdir(mode=0o700)
        s=d.lstat(); need(stat.S_ISDIR(s.st_mode),'symlink or non-directory refused')
    s=p.stat(); need(s.st_uid==os.getuid(),'owner mismatch')
    if private: need(not s.st_mode&0o077,'private 0700 directory required')
    return p

def mount_records(text=None):
    if text is None: text=Path('/proc/self/mountinfo').read_text()
    def unescape(s): return re.sub(r'\\([0-7]{3})',lambda m:chr(int(m[1],8)),s)
    rows={}
    for line in text.splitlines():
        fields=line.split(); sep=fields.index('-'); rows[unescape(fields[4])]=(fields[sep+1],unescape(fields[sep+2]),fields[5].split(','))
    return rows

def password_file(path,root):
    if path is None: return []
    p=Path(path); directory(p.parent,private=False)
    need(not p.is_relative_to(root),'key must be outside vault tree')
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        s=os.fstat(fd); need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==os.getuid() and not s.st_mode&0o077 and 0<s.st_size<=65536,'invalid private password file')
    finally: os.close(fd)
    return ['-passfile',str(p)]

class Vault:
    def __init__(self,root,label):
        need(label in LABELS,'unknown vault')
        self.root=directory(root,create=True); self.base=directory(self.root/label,create=True); self.cipher=directory(self.base/'cipher',create=True)
        self.mount=self.base/'open'; self.mount.mkdir(mode=0o700,exist_ok=True); directory(self.mount)
        self.name='prometeo-'+hashlib.sha256(str(self.base).encode()).hexdigest()[:20]
    @contextlib.contextmanager
    def locked(self):
        fd=os.open(self.base/'lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC,0o600)
        try:
            s=os.fstat(fd); need(stat.S_ISREG(s.st_mode) and s.st_uid==os.getuid() and s.st_nlink==1 and not s.st_mode&0o077,'unsafe lock')
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB); yield
        finally: os.close(fd)
    def mounted(self):
        rec=mount_records().get(str(self.mount))
        if rec is None: return False
        need(rec[0]=='fuse.gocryptfs' and rec[1]==self.name and {'nosuid','nodev','noexec'}.issubset(rec[2]),'foreign or unsafe mount; do not touch')
        return True
    def initialized(self):
        p=self.cipher/'gocryptfs.conf'
        return p.is_file() and not p.is_symlink()
    def init(self,key=None):
        with self.locked():
            need(not self.mounted() and not any(self.cipher.iterdir()),'vault already initialized or nonempty; no overwrite')
            subprocess.run(['/usr/bin/gocryptfs','-init','-nosyslog',*password_file(key,self.root),str(self.cipher)],check=True)
            need(self.initialized(),'missing cipher config')
    def unlock(self,key=None):
        with self.locked():
            need(self.initialized(),'initialize or restore encrypted directory first')
            need(not self.mounted() and not any(self.mount.iterdir()),'already open or mount directory not empty')
            subprocess.run(['/usr/bin/gocryptfs','-nosyslog','-noexec','-nodev','-nosuid','-fsname',self.name,*password_file(key,self.root),str(self.cipher),str(self.mount)],check=True)
            need(self.mounted(),'mount not independently verified')
    def close(self):
        with self.locked():
            if not self.mounted(): return False
            # Do not lazy-unmount: busy browser stays open and is reported to the user.
            subprocess.run(['/usr/bin/fusermount3','-u',str(self.mount)],check=True)
            need(not self.mounted(),'vault remains mounted'); return True
    def capsule(self,service):
        need(service in SERVICES and self.base.name==service,'invalid capsule service')
        with self.locked():
            need(self.mounted(),'unlock the corresponding vault first')
            profile=directory(self.mount/'profile',create=True)
            # No cookie extraction, no bypass of login, no automatic credentials.
            subprocess.run(['/usr/bin/firefox-esr','--no-remote','--profile',str(profile),SERVICES[service]],check=True)
    def status(self):
        return {'initialized':self.initialized(),'open':self.mounted(),'backup_only_cipher':str(self.cipher)}

class Tests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); self.p=Path(self.t.name); self.root=self.p/'private'; self.v=Vault(self.root,'documents')
    def test_labels(self):
        with self.assertRaises(ValueError): Vault(self.root,'../other')
        self.assertNotEqual(Vault(self.root,'google').cipher,Vault(self.root,'whatsapp').cipher)
    def test_permissions(self):
        self.assertEqual(stat.S_IMODE(self.root.stat().st_mode),0o700)
        self.root.chmod(0o755)
        with self.assertRaises(ValueError): Vault(self.root,'documents')
    def test_symlink(self):
        p=self.p/'redirect'; p.symlink_to(self.root)
        with self.assertRaises(ValueError): Vault(p,'documents')
    def test_mount_parser(self):
        records=mount_records('31 24 0:38 / /a\\040b rw,nosuid,nodev,noexec - fuse.gocryptfs prometeo-test rw\n')
        self.assertEqual(records['/a b'][1],'prometeo-test')
    def test_foreign_mount(self):
        from unittest.mock import patch
        with patch(__name__+'.mount_records',return_value={str(self.v.mount):('ext4','/dev/sda',['rw'])}):
            with self.assertRaises(ValueError): self.v.close()
    def test_no_overwrite(self):
        (self.v.cipher/'sentinel').write_text('keep')
        with self.assertRaises(ValueError): self.v.init()
        self.assertEqual((self.v.cipher/'sentinel').read_text(),'keep')
    def test_password(self):
        p=self.p/'pw'; p.write_text('test'); p.chmod(0o600); self.assertEqual(password_file(p,self.root),['-passfile',str(p)])
        p.chmod(0o644)
        with self.assertRaises(ValueError): password_file(p,self.root)
        p=self.v.cipher/'pw'; p.write_text('test'); p.chmod(0o600)
        with self.assertRaises(ValueError): password_file(p,self.root)
    def test_closed_browser(self):
        v=Vault(self.root,'google')
        with self.assertRaises(ValueError): v.capsule('google')
        with self.assertRaises(ValueError): v.capsule('chatgpt')
    def test_lock(self):
        with self.v.locked():
            with self.assertRaises(BlockingIOError): self.v.close()

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('action',choices=['test','init','open','close','status','browser']); p.add_argument('label',nargs='?',choices=LABELS); p.add_argument('--password-file',type=Path); a=p.parse_args()
    if a.action=='test': return 0 if unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    need(os.geteuid()!=0,'run without sudo'); need(a.label,'vault label required'); v=Vault(Path.home()/'.local/share/prometeo-private',a.label)
    if a.action=='init': v.init(a.password_file)
    elif a.action=='open': v.unlock(a.password_file)
    elif a.action=='close': print('Closed' if v.close() else 'Already closed')
    elif a.action=='browser': v.capsule(a.label)
    else: print(v.status())
    return 0
if __name__=='__main__': raise SystemExit(main())
