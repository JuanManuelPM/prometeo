#!/usr/bin/env python3
"""PROMETEO R3 safety primitives. No device writer, no network execution."""
import argparse, contextlib, datetime as dt, fcntl, hashlib, json, os, re, shutil, stat, subprocess, tempfile, unicodedata, unittest
from pathlib import Path
LIMIT = 1024 * 1024

def require(ok, msg):
    if not ok: raise ValueError(msg)

def digest(data): return hashlib.sha256(data).hexdigest()

def strict_json(data, max_bytes=262144):
    require(isinstance(data, bytes) and len(data) <= max_bytes, 'JSON size')
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, 'duplicate key'); result[k] = v
        return result
    def constant(s): raise ValueError('nonfinite number')
    try: obj=json.loads(data.decode('utf-8', errors='strict'), object_pairs_hook=pairs, parse_constant=constant)
    except RecursionError as e: raise ValueError('JSON depth') from e
    pending=[(obj,0)]
    while pending:
        node,depth=pending.pop(); require(depth<=32,'JSON depth')
        if type(node) is dict: pending.extend((v,depth+1) for v in node.values())
        elif type(node) is list: pending.extend((v,depth+1) for v in node)
    return obj

def visible(value):
    return ''.join(c for c in str(value) if c.isprintable() and not unicodedata.category(c).startswith('C'))[:180]

def news(data):
    o = strict_json(data)
    require(type(o) is dict and type(o.get('schema')) is int and o['schema']==1, 'invalid catalog')
    require(type(o.get('status')) is str and type(o.get('pending')) is list, 'invalid fields')
    require(len(o['pending']) <= 128 and all(type(x) is str and len(x)<=2048 for x in o['pending']), 'invalid pending')
    return ['AVISO ONLINE (datos, no comandos)',visible(o['status']),*['- '+visible(x) for x in o['pending'][:12]]]

def manifest(data, now, current):
    o = strict_json(data, 65536)
    require(type(o) is dict and set(o)=={'schema','version','commit','sha256','expires'}, 'invalid release fields')
    require(type(o['schema']) is int and o['schema']==1 and type(o['version']) is int and current < o['version'] <= 2**31-1, 'invalid version')
    require(type(o['commit']) is str and re.fullmatch('[0-9a-f]{40}',o['commit']), 'invalid commit')
    require(type(o['sha256']) is str and re.fullmatch('[0-9a-f]{64}',o['sha256']), 'invalid hash')
    require(type(o['expires']) is str and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',o['expires']), 'invalid expiry')
    expiry=dt.datetime.strptime(o['expires'],'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc)
    require(now < expiry <= now+dt.timedelta(days=90), 'expired or too far in future')
    return o

def safe_directory(path, *, owner=None, private=False):
    p=Path(path); require(p.is_absolute() and '..' not in p.parts, 'absolute normalized path required')
    for x in reversed((p,*p.parents)):
        s=x.lstat(); require(stat.S_ISDIR(s.st_mode), 'unsafe directory: '+str(x))
    s=p.stat(); require(owner is None or s.st_uid==owner, 'wrong directory owner')
    if private: require(not s.st_mode & 0o077, 'directory must be private (0700)')
    return p

def regular(path, limit=LIMIT, private=False):
    p=Path(path); safe_directory(p.parent)
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    with os.fdopen(fd,'rb') as f:
        s=os.fstat(f.fileno()); require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==os.getuid() and s.st_size<=limit, 'unsafe file')
        require(not private or not s.st_mode & 0o077, 'private file required')
        data=f.read(limit+1); require(len(data)<=limit, 'file size')
    return data

def atomic(path,data,mode=0o600):
    p=Path(path); safe_directory(p.parent,owner=os.getuid())
    if os.path.lexists(p): regular(p)
    fd,tmp=tempfile.mkstemp(prefix='.prometeo-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            os.fchmod(f.fileno(),mode); f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,p); syncdir(p.parent)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def syncdir(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try: os.fsync(fd)
    finally: os.close(fd)

class Store:
    """Transaction over one user executable. Journal is recoverable by independent rescue."""
    def __init__(self,dest,state):
        self.dest=Path(dest); self.state=safe_directory(state,owner=os.getuid(),private=True)
        safe_directory(self.dest.parent,owner=os.getuid()); self.journal=self.state/'pending.json'
    @contextlib.contextmanager
    def locked(self):
        fd=os.open(self.state/'lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK,0o600)
        try:
            s=os.fstat(fd); require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==os.getuid() and not s.st_mode&0o077,'unsafe lock')
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB); yield
        finally: os.close(fd)
    def backup(self,data):
        p=self.state/('previous-'+digest(data)+'.py')
        if p.exists(): require(regular(p,private=True)==data,'backup hash mismatch')
        else: atomic(p,data)
        return p
    def _recover(self):
        if not os.path.lexists(self.journal): return False
        j=strict_json(regular(self.journal,private=True))
        require(type(j) is dict and set(j)=={'old','new'} and all(type(v) is str and re.fullmatch('[0-9a-f]{64}',v) for v in j.values()),'bad journal')
        current=regular(self.dest); old=regular(self.state/('previous-'+j['old']+'.py'),private=True)
        require(digest(old)==j['old'] and digest(current) in (j['old'],j['new']),'external change; manual recovery needed')
        if digest(current)==j['new']: atomic(self.dest,old,0o700)
        self.journal.unlink(); syncdir(self.state); return True
    def recover(self):
        with self.locked(): return self._recover()
    def activate(self,candidate,expected_current,health,consent,checkpoint=lambda _:None):
        require(type(candidate) is bytes and len(candidate)<=LIMIT,'invalid candidate')
        with self.locked():
            require(not os.path.lexists(self.journal),'pending transaction; recover first')
            old=regular(self.dest); require(digest(old)==expected_current,'active version changed')
            require(consent(),'cancelled')
            require(health(candidate),'candidate healthcheck failed')
            if old==candidate: return False
            self.backup(old); atomic(self.journal,json.dumps({'old':digest(old),'new':digest(candidate)}).encode())
            checkpoint('journal')
            atomic(self.dest,candidate,0o700); checkpoint('activated')
            require(regular(self.dest)==candidate,'readback mismatch')
            self.journal.unlink(); syncdir(self.state); return True
    def rollback(self,sha,consent):
        require(re.fullmatch('[0-9a-f]{64}',sha),'invalid backup id')
        with self.locked():
            require(not os.path.lexists(self.journal),'recover pending transaction first')
            old=regular(self.dest); data=regular(self.state/('previous-'+sha+'.py'),private=True)
            require(digest(data)==sha,'backup hash mismatch'); require(consent(),'cancelled')
            self.backup(old); atomic(self.journal,json.dumps({'old':digest(old),'new':sha}).encode())
            atomic(self.dest,data,0o700); require(regular(self.dest)==data,'readback mismatch'); self.journal.unlink(); syncdir(self.state)

def restic_command(action,repo,password,source=None,dest=None,snapshot=None):
    """Only local paths. Password via 0600 file, no URL or shell, restore into a new private empty directory."""
    require(action in ('init','backup','check','snapshots','restore'),'unknown action')
    repo=safe_directory(repo,owner=os.getuid(),private=True); password=Path(password)
    regular(password,limit=65536,private=True)
    require(not password.is_relative_to(repo),'password file must not be stored in repo')
    args=['restic','--no-cache','--repo',str(repo),'--password-file',str(password)]
    if action=='init': require(not any(repo.iterdir()),'repository directory not empty'); return args+['init']
    require((repo/'config').is_file() and not (repo/'config').is_symlink(),'not an initialized restic repository')
    if action=='backup':
        source=safe_directory(source,owner=os.getuid()); home=Path.home().resolve()
        require(source!=home and source.is_relative_to(home),'select a specific directory inside HOME')
        require(not (source.is_relative_to(repo) or repo.is_relative_to(source) or password.is_relative_to(source)),'source overlaps repo or key')
        return args+['backup','--one-file-system','--',str(source)]
    if action=='restore':
        dest=safe_directory(dest,owner=os.getuid(),private=True)
        require(dest!=Path.home().resolve() and dest.is_relative_to(Path.home().resolve()),'restore only into a new directory inside HOME')
        require(not any(dest.iterdir()) and not dest.is_relative_to(repo) and not repo.is_relative_to(dest),'destination must be empty and separate')
        require(type(snapshot) is str and re.fullmatch('[0-9a-f]{64}',snapshot),'choose full snapshot ID')
        return args+['restore',snapshot,'--target',str(dest),'--verify']
    return args+(['check','--read-data'] if action=='check' else ['snapshots','--json'])

def restic_run(args):
    exe='/usr/bin/restic'; require(os.path.isfile(exe) and os.access(exe,os.X_OK),'restic not installed')
    env={k:v for k,v in os.environ.items() if not k.startswith('RESTIC_')}
    return subprocess.run([exe,*args[1:]],env=env,check=True,stdin=subprocess.DEVNULL)

class Tests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); self.p=Path(self.t.name); self.state=self.p/'state'; self.state.mkdir(mode=0o700); self.dest=self.p/'prometeo'; self.dest.write_bytes(b'old'); self.s=Store(self.dest,self.state)
    def activate(self,**kw):
        opts=dict(candidate=b'new',expected_current=digest(b'old'),health=lambda _:True,consent=lambda:True); opts.update(kw); return self.s.activate(**opts)
    def test_duplicate(self):
        with self.assertRaises(ValueError): strict_json(b'{"a":1,"a":2}')
    def test_constant(self):
        with self.assertRaises(ValueError): strict_json(b'NaN')
    def test_size(self):
        with self.assertRaises(ValueError): strict_json(b' '*262145)
    def test_depth(self):
        with self.assertRaises(ValueError): strict_json(b'['*3000+b']'*3000)
    def test_terminal(self): self.assertEqual(visible('a\x1b\x07\u202e\x00b'),'ab')
    def test_news(self): self.assertEqual(news(b'{"schema":1,"status":"ok","pending":["rm -rf /"]}')[-1],'- rm -rf /')
    def test_schema_bool(self):
        with self.assertRaises(ValueError): news(b'{"schema":true,"status":"ok","pending":[]}')
    def test_manifest(self):
        now=dt.datetime(2026,12,3,tzinfo=dt.timezone.utc); m=dict(schema=1,version=2,commit='a'*40,sha256='b'*64,expires='2026-12-04T00:00:00Z'); self.assertEqual(manifest(json.dumps(m).encode(),now,1),m)
        for change in (dict(version=1),dict(version=True),dict(commit='https://bad'),dict(expires='2026-12-02T00:00:00Z')):
            with self.assertRaises(ValueError): manifest(json.dumps(m|change).encode(),now,1)
    def test_activate_rollback(self): self.assertTrue(self.activate()); self.assertEqual(self.dest.read_bytes(),b'new'); self.s.rollback(digest(b'old'),lambda:True); self.assertEqual(self.dest.read_bytes(),b'old')
    def test_health(self):
        with self.assertRaises(ValueError): self.activate(health=lambda _:False)
        self.assertEqual(self.dest.read_bytes(),b'old'); self.assertFalse(self.s.journal.exists())
    def test_cancel(self):
        with self.assertRaises(ValueError): self.activate(consent=lambda:False,health=lambda _:self.fail('health ran without consent'))
        self.assertEqual(self.dest.read_bytes(),b'old')
    def test_external(self):
        self.dest.write_bytes(b'external')
        with self.assertRaises(ValueError): self.activate()
        self.assertEqual(self.dest.read_bytes(),b'external')
    def test_interrupt(self):
        for stage in ('journal','activated'):
            def fail(s):
                if s==stage: raise RuntimeError('cut')
            with self.assertRaises(RuntimeError): self.activate(checkpoint=fail)
            self.assertTrue(self.s.recover()); self.assertEqual(self.dest.read_bytes(),b'old'); self.assertFalse(self.s.recover())
    def test_conflict_after_interrupt(self):
        with self.assertRaises(RuntimeError): self.activate(checkpoint=lambda s: (_ for _ in ()).throw(RuntimeError()) if s=='activated' else None)
        self.dest.write_bytes(b'edit')
        with self.assertRaises(ValueError): self.s.recover()
        self.assertEqual(self.dest.read_bytes(),b'edit')
    def test_lock(self):
        with self.s.locked():
            with self.assertRaises(BlockingIOError): self.activate()
    def test_hardlink(self):
        os.link(self.dest,self.p/'other')
        with self.assertRaises(ValueError): self.activate()
    def test_symlink(self):
        other=self.p/'other'; self.dest.rename(other); self.dest.symlink_to(other)
        with self.assertRaises(OSError): self.activate()
        self.assertEqual(other.read_bytes(),b'old')
    def test_private_mode(self):
        self.state.chmod(0o755)
        with self.assertRaises(ValueError): Store(self.dest,self.state)
    def test_corrupt_backup(self):
        self.activate(); (self.state/('previous-'+digest(b'old')+'.py')).write_bytes(b'bad')
        with self.assertRaises(ValueError): self.s.rollback(digest(b'old'),lambda:True)
        self.assertEqual(self.dest.read_bytes(),b'new')
    def test_restic_args(self):
        from unittest.mock import patch
        repo=self.p/'repo'; repo.mkdir(mode=0o700); key=self.p/'key'; key.write_bytes(b'fixture'); key.chmod(0o600); source=self.p/'source'; source.mkdir(); dest=self.p/'restore'; dest.mkdir(mode=0o700)
        self.assertEqual(restic_command('init',repo,key)[-1],'init'); (repo/'config').write_text('fixture')
        with patch.object(Path,'home',return_value=self.p):
            self.assertIn('--one-file-system',restic_command('backup',repo,key,source=source)); self.assertIn('--verify',restic_command('restore',repo,key,dest=dest,snapshot='a'*64))
            with self.assertRaises(ValueError): restic_command('backup',repo,key,source=self.p)
            (dest/'existing').write_text('keep')
            with self.assertRaises(ValueError): restic_command('restore',repo,key,dest=dest,snapshot='a'*64)
        key.chmod(0o644)
        with self.assertRaises(ValueError): restic_command('check',repo,key)

def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['test','init','backup','check','snapshots','restore','recover-launcher','rollback-launcher','versions']); p.add_argument('--repo'); p.add_argument('--password-file'); p.add_argument('--source'); p.add_argument('--dest'); p.add_argument('--snapshot'); a=p.parse_args()
    if a.action=='test': return 0 if unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    require(os.geteuid()!=0,'run without sudo')
    if a.action in ('recover-launcher','rollback-launcher','versions'):
        store=Store(Path.home()/'.local/bin/prometeo',Path.home()/'.local/state/prometeo-launcher')
        if a.action=='recover-launcher': print('Recovered' if store.recover() else 'No pending transaction'); return 0
        if a.action=='versions':
            for item in sorted(store.state.glob('previous-*.py')):
                if re.fullmatch(r'previous-[0-9a-f]{64}\.py',item.name): print(item.name[9:-3], 'OK' if digest(regular(item,private=True))==item.name[9:-3] else 'CORRUPT')
            return 0
        require(a.snapshot,'backup hash required via --snapshot'); store.rollback(a.snapshot,lambda:input('Restore local version [s/N]? ').lower()=='s'); return 0
    require(a.repo and a.password_file,'repo and password file required'); args=restic_command(a.action,a.repo,a.password_file,a.source,a.dest,a.snapshot); restic_run(args); return 0
if __name__=='__main__': raise SystemExit(main())
