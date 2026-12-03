#!/usr/bin/env python3
"""Real FUSE mount experiment with ephemeral data only."""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import identity
def req(ok,msg):
    if not ok: raise RuntimeError(msg)
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'disposable CI only')
    if not os.access('/dev/fuse',os.R_OK|os.W_OK):
        print('BLOCKED: /dev/fuse inaccessible'); return 2
    with tempfile.TemporaryDirectory(prefix='prometeo-identity-') as t:
        p=Path(t); key=p/'key'; key.write_text('synthetic-lab-only-password\n'); key.chmod(0o600)
        wrong=p/'wrong'; wrong.write_text('incorrect synthetic password\n'); wrong.chmod(0o600)
        root=p/'vaults'; a=identity.Vault(root,'google'); b=identity.Vault(root,'whatsapp'); restored=identity.Vault(p/'restored','google')
        # Never print even synthetic gocryptfs master key.
        for v in (a,b):
            subprocess.run(['/usr/bin/gocryptfs','-init','-nosyslog','-passfile',str(key),str(v.cipher)],check=True,capture_output=True)
        canary=b'PROMETEO_SYNTHETIC_PRIVATE_CANARY_72'
        try:
            a.unlock(key); b.unlock(key)
            (a.mount/'marker.txt').write_bytes(canary)
            req(not (b.mount/'marker.txt').exists(),'capsules not independent')
            req(subprocess.run(['sudo','-u','nobody','cat',str(a.mount/'marker.txt')],capture_output=True).returncode!=0,'guest read unexpectedly succeeded')
            expected=hashlib.sha256(canary).hexdigest()
            req(a.close() and b.close(),'unmount did not complete')
            req(not (a.mount/'marker.txt').exists(),'plaintext after close')
            req(all(canary not in f.read_bytes() for f in a.cipher.rglob('*') if f.is_file()),'plaintext canary found in cipher')
            try: a.unlock(wrong)
            except subprocess.CalledProcessError: pass
            else: raise RuntimeError('wrong password accepted')
            req(not a.mounted(),'wrong password mounted vault')
            shutil.copytree(a.cipher,restored.cipher,dirs_exist_ok=True)
            restored.unlock(key)
            req(hashlib.sha256((restored.mount/'marker.txt').read_bytes()).hexdigest()==expected,'portable restore hash mismatch')
            req(restored.close(),'restored close failed')
            print('REAL GOCRYPTFS PASS: two separate mounts, guest denied, no plaintext canary in cipher, wrong key rejected, restored ciphertext copy verified by SHA256')
            print('SCOPE: two synthetic vaults in one host; browser login and second physical host not tested')
        finally:
            for v in (a,b,restored):
                if v.mounted(): v.close()
    return 0
if __name__=='__main__': raise SystemExit(main())
