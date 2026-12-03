#!/usr/bin/env python3
"""PROMETEO: read-only diagnostic and historical V10 phase classifier.
No sudo, no network, no block-device access, no raw log export.
SPDX-License-Identifier: MIT
"""
import argparse
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

PHASES = (
    ('complete', r'installation complete|installation finished|install finished'),
    ('late-command', r'late_command|late\.sh|finish-install'),
    ('packages', r'pkgsel|apt-get|installing software|tasksel'),
    ('base-system', r'base-installer|debootstrap'),
    ('partition', r'partman|cryptsetup|luks'),
    ('network', r'netcfg|dhcp|choose-mirror'),
    ('installer', r'debian-installer|anna-install|main-menu'),
    ('boot', r'linux version|booting|grub|seabios|ovmf'),
)
ERRORS = (
    ('space', r'no space left|enospc'),
    ('xorriso', r'xorriso.*(?:failure|fatal|error)'),
    ('network', r'temporary failure resolving|network is unreachable|connection timed out'),
    ('packages', r'unable to locate package|unmet dependencies|failed to fetch'),
    ('panic', r'kernel panic|unable to mount root'),
    ('timeout', r'timed out|timeout|tiempo.*agotado'),
)


def classify(data):
    phase = 'unknown'
    errors = set()
    changes = 0
    for line in data.splitlines():
        for name, pattern in ERRORS:
            if re.search(pattern, line, re.I):
                errors.add(name)
        for name, pattern in PHASES:
            if re.search(pattern, line, re.I):
                if phase != name:
                    changes += 1
                phase = name
                break
    return {'last_phase_hint': phase, 'phase_changes': changes,
            'error_categories': sorted(errors), 'completion_certified': False}


def safe_tail(path, limit=262144):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        st = os.fstat(stream.fileno())
        if not stat.S_ISREG(st.st_mode):
            raise ValueError('not a regular file')
        stream.seek(max(0, st.st_size - limit))
        return stream.read(limit).decode('utf-8', 'replace')


def historical(home):
    rows = []
    # Bounded patterns, no recursive search through personal documents.
    for path in sorted(home.glob('Lab*/black*/prueba-*/*serial.log'))[:32]:
        try:
            path.resolve().relative_to(home.resolve())
            if path.is_symlink():
                continue
            rows.append(classify(safe_tail(path)))
        except (OSError, ValueError):
            rows.append({'status': 'BLOCKED', 'reason': 'log inaccessible'})
    return rows


def command_probe(args):
    try:
        result = subprocess.run(args, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                timeout=10, check=False)
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def report(home):
    tools = {name: bool(shutil.which(name)) for name in (
        'qemu-system-x86_64', 'qemu-img', 'xorriso', 'gpg', 'cpio', 'restic',
        'cryptsetup', 'keepassxc', 'gocryptfs', 'sway', 'i3', 'Xvfb')}
    logs = historical(home)
    return {'scope': 'read-only; no acceptance certification',
            'architecture': platform.machine(), 'free_gib': round(shutil.disk_usage(home).free / 2**30, 1),
            'uefi': Path('/sys/firmware/efi').is_dir(),
            'kvm_access': os.access('/dev/kvm', os.R_OK | os.W_OK),
            'tools': tools, 'dpkg_available': command_probe(['dpkg-query', '--version']),
            'v10_logs': logs, 'v10_status': 'NOT_RUN' if logs else 'BLOCKED',
            'v10_reason': 'phase hints only, not a reproduced installation' if logs else 'historical serial log not found',
            'acceptance': {'bios': 'NOT_RUN', 'uefi': 'NOT_RUN', 'secure_boot': 'NOT_RUN',
                           'install': 'NOT_RUN', 'restore': 'NOT_RUN'}}


class Tests(unittest.TestCase):
    def test_phase(self):
        self.assertEqual(classify('Linux version 6\nnetcfg\npartman\npkgsel')['last_phase_hint'], 'packages')
    def test_failure(self):
        self.assertEqual(classify('xorriso FAILURE\nNo space left on device')['error_categories'], ['space', 'xorriso'])
    def test_timeout_not_success(self):
        self.assertFalse(classify('installation complete\ntimeout')['completion_certified'])
    def test_unknown(self):
        self.assertEqual(classify('random output')['last_phase_hint'], 'unknown')
    def test_no_secret_output(self):
        self.assertNotIn('SECRET-SENTINEL', json.dumps(classify('netcfg password SECRET-SENTINEL')))
    def test_tail(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / 'log'; p.write_bytes(b'0' * 300000 + b'pkgsel')
            self.assertEqual(len(safe_tail(p)), 262144)
            self.assertTrue(safe_tail(p).endswith('pkgsel'))
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / 'link'; p.symlink_to('/etc/passwd')
            with self.assertRaises(OSError): safe_tail(p)
    def test_fifo(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / 'fifo'; os.mkfifo(p)
            with self.assertRaises(ValueError): safe_tail(p)
    def test_history(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp); p = home / 'Lab1/blackmesa/prueba-1/serial.log'
            p.parent.mkdir(parents=True); p.write_text('partman\nSECRET-SENTINEL')
            rows = historical(home)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['last_phase_hint'], 'partition')
            self.assertNotIn('SECRET-SENTINEL', json.dumps(rows))
    def test_missing_history(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(historical(Path(temp)), [])
    def test_missing_command(self):
        self.assertFalse(command_probe(['/nonexistent/prometeo-qa']))
    def test_no_acceptance_inference(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(set(report(Path(temp))['acceptance'].values()), {'NOT_RUN'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
        raise SystemExit(not result.wasSuccessful())
    print(json.dumps(report(Path.home()), ensure_ascii=False, indent=2))


# Permanent launcher. Original ASCII and code; MIT.
import curses
import sys
import ast
import hashlib
import time
import urllib.request
import datetime
import fcntl

VERSION = 2
CHANNEL = 'https://raw.githubusercontent.com/JuanManuelPM/prometeo/'
PATH = 'linux/launcher'
TRUST = Path('/etc/prometeo/release.gpg')
ART = r'''
                 .       .
                    /\
              .    /  \    .
                  / /\ \
                 (  \/  )
                  `-||-'
             __     ||
            /  \   /||
           | () |_/ ||       __
            \__/    ||      /  \
           /|  |\           |..|
          / |  | \      ___/\__/\
         /  |  |  \____/   /    \
            |  |           |    |
           /    \          /    \
          /______\        /______\
'''.strip('\n').splitlines()


def safe_dir(home, rel):
    p = home
    for part in Path(rel).parts:
        p = p / part
        p.mkdir(mode=0o700, exist_ok=True)
        s = p.lstat()
        if not stat.S_ISDIR(s.st_mode) or s.st_uid != os.getuid() or s.st_mode & 0o022:
            raise ValueError('Directorio no seguro: ' + str(p))
    return p


def atomic(path, data, mode=0o600):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError('Destino no regular')
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.prometeo-')
    try:
        with os.fdopen(fd, 'wb') as f:
            os.fchmod(f.fileno(), mode); f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(name, path)
        fd2 = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try: os.fsync(fd2)
        finally: os.close(fd2)
    finally:
        if os.path.exists(name): os.unlink(name)


def location(home):
    return safe_dir(home, '.local/bin') / 'prometeo'


def install(home, data, consent):
    dest = location(home)
    if dest.is_symlink() or (dest.exists() and not dest.is_file()):
        raise ValueError('Destino no regular; no se modifica')
    if dest.exists():
        old = dest.read_bytes()
        if old == data: return dest
        if not consent(): raise ValueError('Cancelado; versión existente intacta')
        state = safe_dir(home, '.local/state/prometeo-launcher')
        atomic(state / ('previous-' + hashlib.sha256(old).hexdigest() + '.py'), old)
    atomic(dest, data, 0o700)
    return dest


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('Redirección rechazada')


def fetch(path, limit=131072):
    if not re.fullmatch(r'(main|[0-9a-f]{40})/linux/launcher/[a-zA-Z0-9_.-]+', path):
        raise ValueError('Ruta fuera del canal')
    url = CHANNEL + path
    with urllib.request.build_opener(NoRedirect()).open(url, timeout=8) as response:
        data = response.read(limit + 1)
    if len(data) > limit: raise ValueError('Archivo demasiado grande')
    return data


def visible(s):
    return ''.join(c for c in str(s) if c.isprintable())[:180]


def news(data):
    obj = json.loads(data)
    if not isinstance(obj, dict) or obj.get('schema') != 1: raise ValueError('Catálogo inválido')
    tasks = obj.get('pending', [])
    if not isinstance(tasks, list) or any(not isinstance(t, str) for t in tasks): raise ValueError('Pendientes inválidos')
    return ['AVISO ONLINE (informativo, no ejecutable)', visible(obj.get('status', '')), *['- '+visible(t) for t in tasks[:12]]]


def manifest(data, now, current=VERSION):
    m = json.loads(data)
    if not isinstance(m, dict) or set(m) != {'schema','version','commit','sha256','expires'}: raise ValueError('Manifiesto inválido')
    if m['schema'] != 1 or type(m['version']) is not int or m['version'] <= current: raise ValueError('Versión no superior')
    if not isinstance(m['commit'], str) or not re.fullmatch('[0-9a-f]{40}', m['commit']): raise ValueError('Commit inválido')
    if not isinstance(m['sha256'], str) or not re.fullmatch('[0-9a-f]{64}', m['sha256']): raise ValueError('Hash inválido')
    expires = datetime.datetime.strptime(m['expires'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
    if not now < expires <= now + datetime.timedelta(days=90): raise ValueError('Caducidad inválida')
    return m


def verify_signature(data, sig, keyring):
    with tempfile.TemporaryDirectory() as t:
        p = Path(t); (p/'release.json').write_bytes(data); (p/'release.sig').write_bytes(sig)
        result = subprocess.run(['/usr/bin/gpgv','--keyring',str(keyring),str(p/'release.sig'),str(p/'release.json')], stdin=subprocess.DEVNULL, capture_output=True, timeout=15, check=False)
        if result.returncode: raise ValueError('Firma inválida')


def trusted_keyring(path=TRUST):
    # Independent local trust root, never downloaded by this launcher.
    for p in (path, *path.parents):
        s = p.lstat()
        if stat.S_ISLNK(s.st_mode) or s.st_uid != 0 or s.st_mode & 0o022: raise ValueError('Raíz de confianza insegura')
    if not path.is_file(): raise ValueError('Keyring inválido')
    return path


def update(home):
    print('\n'.join(news(fetch('main/'+PATH+'/status.json'))))
    if not TRUST.exists():
        print('\nActualización de código bloqueada: falta clave de publicación independiente. Tu versión local sigue disponible.'); return
    key = trusted_keyring()
    raw = fetch('main/'+PATH+'/release.json'); sig = fetch('main/'+PATH+'/release.sig', 65536)
    verify_signature(raw, sig, key)
    m = manifest(raw, datetime.datetime.now(datetime.timezone.utc))
    data = fetch(m['commit']+'/'+PATH+'/prometeo.py', 1048576)
    if hashlib.sha256(data).hexdigest() != m['sha256']: raise ValueError('Hash de release incorrecto')
    tree = ast.parse(data, '<release>')
    versions = [node.value.value for node in tree.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'VERSION' for t in node.targets) and isinstance(node.value, ast.Constant)]
    if versions != [m['version']]: raise ValueError('Versión interna no coincide')
    compile(tree, '<release>', 'exec')
    state = safe_dir(home, '.local/state/prometeo-launcher')
    with os.fdopen(os.open(state/'update.lock', os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW, 0o600), 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
        dest = location(home)
        if dest.is_symlink() or not dest.is_file() or dest.read_bytes() != Path(__file__).read_bytes(): raise ValueError('La copia activa cambió; reiniciá PROMETEO')
        if input('Instalar versión firmada '+str(m['version'])+' [s/N]? ').strip().lower() != 's': return
        install(home, data, lambda: True)
    print('Actualización instalada. Volvé a abrir prometeo. No se ejecutó código nuevo en esta sesión.')


def frame(i):
    lines = ART.copy()
    lines[0] = ['                 .       .','                   *     .','                .    *','                     .   *'][i%4]
    lines[2] = ['              .    /  \\    .','                  /  \\  *','             *    /  \\','                  /  \\    .'][i%4]
    return lines


def choose(screen, options):
    try: curses.curs_set(0)
    except curses.error: pass
    screen.keypad(True); screen.timeout(75)
    if curses.has_colors():
        curses.start_color(); curses.use_default_colors(); curses.init_pair(1,curses.COLOR_YELLOW,-1)
    color = curses.color_pair(1) if curses.has_colors() else curses.A_BOLD
    def line(y, s, attr=0):
        h,w=screen.getmaxyx()
        if 0<=y<h-1 and w>2:
            s=s[:w-2]; x=max(1,(w-len(s))//2)
            try: screen.addstr(y,x,s,attr)
            except curses.error: pass
    def draw(i, selection):
        screen.erase(); h,w=screen.getmaxyx(); art=frame(i) if h>=28 and w>=38 else ['  /\\  ', ' (__) ', '   ||  ']
        if h<12: art=[]
        if h<10 or w<20:
            line(1,'Ampliar terminal'); screen.refresh(); return
        y=1
        for s in art: line(y,s,color); y+=1
        line(y,'P R O M E T E O',curses.A_BOLD); y+=1
        line(y,'NUCLEO LOCAL / v'+str(VERSION)); y+=2
        for j,opt in enumerate(options):
            line(y+j,('> ' if j==selection else '  ')+opt,curses.A_REVERSE if j==selection else 0)
        line(h-2,'Flechas / Enter / Q salir'); screen.refresh()
    selected=0
    for i in range(10):
        draw(i,selected); key=screen.getch()
        if key!=-1: break
    screen.timeout(-1)
    k=key
    while True:
        draw(0,selected)
        if k==-1: k=screen.getch()
        if k in (ord('q'),27): return len(options)-1
        if k in (10,13,curses.KEY_ENTER) and screen.getmaxyx()[0]>=10 and screen.getmaxyx()[1]>=20: return selected
        if k==curses.KEY_UP: selected=(selected-1)%len(options)
        if k==curses.KEY_DOWN: selected=(selected+1)%len(options)
        k=-1


def menu():
    options=['Actualizar / ver pendientes','Diagnostico local','Salir']
    while True:
        if os.isatty(0) and os.isatty(1) and os.environ.get('TERM') not in ('','dumb',None):
            try: n=curses.wrapper(choose,options)
            except curses.error: n=-1
        else: n=-1
        if n==-1:
            print('PROMETEO\n1 Actualizar / ver pendientes\n2 Diagnostico local\n3 Salir')
            try: n=int(input('> '))-1
            except (EOFError,ValueError): return
        if n==2: return
        if n not in (0,1): continue
        try:
            if n==0: update(Path.home())
            else: print(json.dumps(report(Path.home()),ensure_ascii=False,indent=2))
        except Exception as e: print('No completado: '+visible(e)+'\nVersión local conservada.')
        try: input('\nEnter para volver. ')
        except EOFError: return


def launcher_main():
    arg = sys.argv[1:]
    if arg==['--self-test']: return main()
    if os.geteuid()==0: raise ValueError('Ejecutar sin sudo')
    if arg==['--install']:
        path=install(Path.home(),Path(__file__).read_bytes(),lambda: input('Guardar copia y sustituir lanzador existente [s/N]? ').lower()=='s')
        print('Instalado:',path); print('Escribí prometeo'); return
    if arg==['diagnostico']: print(json.dumps(report(Path.home()),ensure_ascii=False,indent=2)); return
    if arg==['actualizar']: return update(Path.home())
    if arg: raise ValueError('Uso: prometeo [actualizar|diagnostico]')
    menu()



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

BUNDLE = {"ops.py":"#!/usr/bin/env python3\n\"\"\"PROMETEO R3 safety primitives. No device writer, no network execution.\"\"\"\nimport argparse, contextlib, datetime as dt, fcntl, hashlib, json, os, re, shutil, stat, subprocess, tempfile, unicodedata, unittest\nfrom pathlib import Path\nLIMIT = 1024 * 1024\n\ndef require(ok, msg):\n    if not ok: raise ValueError(msg)\n\ndef digest(data): return hashlib.sha256(data).hexdigest()\n\ndef strict_json(data, max_bytes=262144):\n    require(isinstance(data, bytes) and len(data) <= max_bytes, 'JSON size')\n    def pairs(items):\n        result = {}\n        for k, v in items:\n            require(k not in result, 'duplicate key'); result[k] = v\n        return result\n    def constant(s): raise ValueError('nonfinite number')\n    try: obj=json.loads(data.decode('utf-8', errors='strict'), object_pairs_hook=pairs, parse_constant=constant)\n    except RecursionError as e: raise ValueError('JSON depth') from e\n    pending=[(obj,0)]\n    while pending:\n        node,depth=pending.pop(); require(depth<=32,'JSON depth')\n        if type(node) is dict: pending.extend((v,depth+1) for v in node.values())\n        elif type(node) is list: pending.extend((v,depth+1) for v in node)\n    return obj\n\ndef visible(value):\n    return ''.join(c for c in str(value) if c.isprintable() and not unicodedata.category(c).startswith('C'))[:180]\n\ndef news(data):\n    o = strict_json(data)\n    require(type(o) is dict and type(o.get('schema')) is int and o['schema']==1, 'invalid catalog')\n    require(type(o.get('status')) is str and type(o.get('pending')) is list, 'invalid fields')\n    require(len(o['pending']) <= 128 and all(type(x) is str and len(x)<=2048 for x in o['pending']), 'invalid pending')\n    return ['AVISO ONLINE (datos, no comandos)',visible(o['status']),*['- '+visible(x) for x in o['pending'][:12]]]\n\ndef manifest(data, now, current):\n    o = strict_json(data, 65536)\n    require(type(o) is dict and set(o)=={'schema','version','commit','sha256','expires'}, 'invalid release fields')\n    require(type(o['schema']) is int and o['schema']==1 and type(o['version']) is int and current < o['version'] <= 2**31-1, 'invalid version')\n    require(type(o['commit']) is str and re.fullmatch('[0-9a-f]{40}',o['commit']), 'invalid commit')\n    require(type(o['sha256']) is str and re.fullmatch('[0-9a-f]{64}',o['sha256']), 'invalid hash')\n    require(type(o['expires']) is str and re.fullmatch(r'\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}Z',o['expires']), 'invalid expiry')\n    expiry=dt.datetime.strptime(o['expires'],'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc)\n    require(now < expiry <= now+dt.timedelta(days=90), 'expired or too far in future')\n    return o\n\ndef safe_directory(path, *, owner=None, private=False):\n    p=Path(path); require(p.is_absolute() and '..' not in p.parts, 'absolute normalized path required')\n    for x in reversed((p,*p.parents)):\n        s=x.lstat(); require(stat.S_ISDIR(s.st_mode), 'unsafe directory: '+str(x))\n    s=p.stat(); require(owner is None or s.st_uid==owner, 'wrong directory owner')\n    if private: require(not s.st_mode & 0o077, 'directory must be private (0700)')\n    return p\n\ndef regular(path, limit=LIMIT, private=False):\n    p=Path(path); safe_directory(p.parent)\n    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)\n    with os.fdopen(fd,'rb') as f:\n        s=os.fstat(f.fileno()); require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==os.getuid() and s.st_size<=limit, 'unsafe file')\n        require(not private or not s.st_mode & 0o077, 'private file required')\n        data=f.read(limit+1); require(len(data)<=limit, 'file size')\n    return data\n\ndef atomic(path,data,mode=0o600):\n    p=Path(path); safe_directory(p.parent,owner=os.getuid())\n    if os.path.lexists(p): regular(p)\n    fd,tmp=tempfile.mkstemp(prefix='.prometeo-',dir=p.parent)\n    try:\n        with os.fdopen(fd,'wb') as f:\n            os.fchmod(f.fileno(),mode); f.write(data); f.flush(); os.fsync(f.fileno())\n        os.replace(tmp,p); syncdir(p.parent)\n    finally:\n        if os.path.exists(tmp): os.unlink(tmp)\n\ndef syncdir(path):\n    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)\n    try: os.fsync(fd)\n    finally: os.close(fd)\n\nclass Store:\n    \"\"\"Transaction over one user executable. Journal is recoverable by independent rescue.\"\"\"\n    def __init__(self,dest,state):\n        self.dest=Path(dest); self.state=safe_directory(state,owner=os.getuid(),private=True)\n        safe_directory(self.dest.parent,owner=os.getuid()); self.journal=self.state/'pending.json'\n    @contextlib.contextmanager\n    def locked(self):\n        fd=os.open(self.state/'lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK,0o600)\n        try:\n            s=os.fstat(fd); require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==os.getuid() and not s.st_mode&0o077,'unsafe lock')\n            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB); yield\n        finally: os.close(fd)\n    def backup(self,data):\n        p=self.state/('previous-'+digest(data)+'.py')\n        if p.exists(): require(regular(p,private=True)==data,'backup hash mismatch')\n        else: atomic(p,data)\n        return p\n    def _recover(self):\n        if not os.path.lexists(self.journal): return False\n        j=strict_json(regular(self.journal,private=True))\n        require(type(j) is dict and set(j)=={'old','new'} and all(type(v) is str and re.fullmatch('[0-9a-f]{64}',v) for v in j.values()),'bad journal')\n        current=regular(self.dest); old=regular(self.state/('previous-'+j['old']+'.py'),private=True)\n        require(digest(old)==j['old'] and digest(current) in (j['old'],j['new']),'external change; manual recovery needed')\n        if digest(current)==j['new']: atomic(self.dest,old,0o700)\n        self.journal.unlink(); syncdir(self.state); return True\n    def recover(self):\n        with self.locked(): return self._recover()\n    def activate(self,candidate,expected_current,health,consent,checkpoint=lambda _:None):\n        require(type(candidate) is bytes and len(candidate)<=LIMIT,'invalid candidate')\n        with self.locked():\n            require(not os.path.lexists(self.journal),'pending transaction; recover first')\n            old=regular(self.dest); require(digest(old)==expected_current,'active version changed')\n            require(consent(),'cancelled')\n            require(health(candidate),'candidate healthcheck failed')\n            if old==candidate: return False\n            self.backup(old); atomic(self.journal,json.dumps({'old':digest(old),'new':digest(candidate)}).encode())\n            checkpoint('journal')\n            atomic(self.dest,candidate,0o700); checkpoint('activated')\n            require(regular(self.dest)==candidate,'readback mismatch')\n            self.journal.unlink(); syncdir(self.state); return True\n    def rollback(self,sha,consent):\n        require(re.fullmatch('[0-9a-f]{64}',sha),'invalid backup id')\n        with self.locked():\n            require(not os.path.lexists(self.journal),'recover pending transaction first')\n            old=regular(self.dest); data=regular(self.state/('previous-'+sha+'.py'),private=True)\n            require(digest(data)==sha,'backup hash mismatch'); require(consent(),'cancelled')\n            self.backup(old); atomic(self.journal,json.dumps({'old':digest(old),'new':sha}).encode())\n            atomic(self.dest,data,0o700); require(regular(self.dest)==data,'readback mismatch'); self.journal.unlink(); syncdir(self.state)\n\ndef restic_command(action,repo,password,source=None,dest=None,snapshot=None):\n    \"\"\"Only local paths. Password via 0600 file, no URL or shell, restore into a new private empty directory.\"\"\"\n    require(action in ('init','backup','check','snapshots','restore'),'unknown action')\n    repo=safe_directory(repo,owner=os.getuid(),private=True); password=Path(password)\n    regular(password,limit=65536,private=True)\n    require(not password.is_relative_to(repo),'password file must not be stored in repo')\n    args=['restic','--no-cache','--repo',str(repo),'--password-file',str(password)]\n    if action=='init': require(not any(repo.iterdir()),'repository directory not empty'); return args+['init']\n    require((repo/'config').is_file() and not (repo/'config').is_symlink(),'not an initialized restic repository')\n    if action=='backup':\n        source=safe_directory(source,owner=os.getuid()); home=Path.home().resolve()\n        require(source!=home and source.is_relative_to(home),'select a specific directory inside HOME')\n        require(not (source.is_relative_to(repo) or repo.is_relative_to(source) or password.is_relative_to(source)),'source overlaps repo or key')\n        return args+['backup','--one-file-system','--',str(source)]\n    if action=='restore':\n        dest=safe_directory(dest,owner=os.getuid(),private=True)\n        require(dest!=Path.home().resolve() and dest.is_relative_to(Path.home().resolve()),'restore only into a new directory inside HOME')\n        require(not any(dest.iterdir()) and not dest.is_relative_to(repo) and not repo.is_relative_to(dest),'destination must be empty and separate')\n        require(type(snapshot) is str and re.fullmatch('[0-9a-f]{64}',snapshot),'choose full snapshot ID')\n        return args+['restore',snapshot,'--target',str(dest),'--verify']\n    return args+(['check','--read-data'] if action=='check' else ['snapshots','--json'])\n\ndef restic_run(args):\n    exe='/usr/bin/restic'; require(os.path.isfile(exe) and os.access(exe,os.X_OK),'restic not installed')\n    env={k:v for k,v in os.environ.items() if not k.startswith('RESTIC_')}\n    return subprocess.run([exe,*args[1:]],env=env,check=True,stdin=subprocess.DEVNULL)\n\nclass Tests(unittest.TestCase):\n    def setUp(self):\n        self.t=tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); self.p=Path(self.t.name); self.state=self.p/'state'; self.state.mkdir(mode=0o700); self.dest=self.p/'prometeo'; self.dest.write_bytes(b'old'); self.s=Store(self.dest,self.state)\n    def activate(self,**kw):\n        opts=dict(candidate=b'new',expected_current=digest(b'old'),health=lambda _:True,consent=lambda:True); opts.update(kw); return self.s.activate(**opts)\n    def test_duplicate(self):\n        with self.assertRaises(ValueError): strict_json(b'{\"a\":1,\"a\":2}')\n    def test_constant(self):\n        with self.assertRaises(ValueError): strict_json(b'NaN')\n    def test_size(self):\n        with self.assertRaises(ValueError): strict_json(b' '*262145)\n    def test_depth(self):\n        with self.assertRaises(ValueError): strict_json(b'['*3000+b']'*3000)\n    def test_terminal(self): self.assertEqual(visible('a\\x1b\\x07\\u202e\\x00b'),'ab')\n    def test_news(self): self.assertEqual(news(b'{\"schema\":1,\"status\":\"ok\",\"pending\":[\"rm -rf /\"]}')[-1],'- rm -rf /')\n    def test_schema_bool(self):\n        with self.assertRaises(ValueError): news(b'{\"schema\":true,\"status\":\"ok\",\"pending\":[]}')\n    def test_manifest(self):\n        now=dt.datetime(2026,12,3,tzinfo=dt.timezone.utc); m=dict(schema=1,version=2,commit='a'*40,sha256='b'*64,expires='2026-12-04T00:00:00Z'); self.assertEqual(manifest(json.dumps(m).encode(),now,1),m)\n        for change in (dict(version=1),dict(version=True),dict(commit='https://bad'),dict(expires='2026-12-02T00:00:00Z')):\n            with self.assertRaises(ValueError): manifest(json.dumps(m|change).encode(),now,1)\n    def test_activate_rollback(self): self.assertTrue(self.activate()); self.assertEqual(self.dest.read_bytes(),b'new'); self.s.rollback(digest(b'old'),lambda:True); self.assertEqual(self.dest.read_bytes(),b'old')\n    def test_health(self):\n        with self.assertRaises(ValueError): self.activate(health=lambda _:False)\n        self.assertEqual(self.dest.read_bytes(),b'old'); self.assertFalse(self.s.journal.exists())\n    def test_cancel(self):\n        with self.assertRaises(ValueError): self.activate(consent=lambda:False,health=lambda _:self.fail('health ran without consent'))\n        self.assertEqual(self.dest.read_bytes(),b'old')\n    def test_external(self):\n        self.dest.write_bytes(b'external')\n        with self.assertRaises(ValueError): self.activate()\n        self.assertEqual(self.dest.read_bytes(),b'external')\n    def test_interrupt(self):\n        for stage in ('journal','activated'):\n            def fail(s):\n                if s==stage: raise RuntimeError('cut')\n            with self.assertRaises(RuntimeError): self.activate(checkpoint=fail)\n            self.assertTrue(self.s.recover()); self.assertEqual(self.dest.read_bytes(),b'old'); self.assertFalse(self.s.recover())\n    def test_conflict_after_interrupt(self):\n        with self.assertRaises(RuntimeError): self.activate(checkpoint=lambda s: (_ for _ in ()).throw(RuntimeError()) if s=='activated' else None)\n        self.dest.write_bytes(b'edit')\n        with self.assertRaises(ValueError): self.s.recover()\n        self.assertEqual(self.dest.read_bytes(),b'edit')\n    def test_lock(self):\n        with self.s.locked():\n            with self.assertRaises(BlockingIOError): self.activate()\n    def test_hardlink(self):\n        os.link(self.dest,self.p/'other')\n        with self.assertRaises(ValueError): self.activate()\n    def test_symlink(self):\n        other=self.p/'other'; self.dest.rename(other); self.dest.symlink_to(other)\n        with self.assertRaises(OSError): self.activate()\n        self.assertEqual(other.read_bytes(),b'old')\n    def test_private_mode(self):\n        self.state.chmod(0o755)\n        with self.assertRaises(ValueError): Store(self.dest,self.state)\n    def test_corrupt_backup(self):\n        self.activate(); (self.state/('previous-'+digest(b'old')+'.py')).write_bytes(b'bad')\n        with self.assertRaises(ValueError): self.s.rollback(digest(b'old'),lambda:True)\n        self.assertEqual(self.dest.read_bytes(),b'new')\n    def test_restic_args(self):\n        from unittest.mock import patch\n        repo=self.p/'repo'; repo.mkdir(mode=0o700); key=self.p/'key'; key.write_bytes(b'fixture'); key.chmod(0o600); source=self.p/'source'; source.mkdir(); dest=self.p/'restore'; dest.mkdir(mode=0o700)\n        self.assertEqual(restic_command('init',repo,key)[-1],'init'); (repo/'config').write_text('fixture')\n        with patch.object(Path,'home',return_value=self.p):\n            self.assertIn('--one-file-system',restic_command('backup',repo,key,source=source)); self.assertIn('--verify',restic_command('restore',repo,key,dest=dest,snapshot='a'*64))\n            with self.assertRaises(ValueError): restic_command('backup',repo,key,source=self.p)\n            (dest/'existing').write_text('keep')\n            with self.assertRaises(ValueError): restic_command('restore',repo,key,dest=dest,snapshot='a'*64)\n        key.chmod(0o644)\n        with self.assertRaises(ValueError): restic_command('check',repo,key)\n\ndef main():\n    p=argparse.ArgumentParser(); p.add_argument('action',choices=['test','init','backup','check','snapshots','restore','recover-launcher','rollback-launcher','versions']); p.add_argument('--repo'); p.add_argument('--password-file'); p.add_argument('--source'); p.add_argument('--dest'); p.add_argument('--snapshot'); a=p.parse_args()\n    if a.action=='test': return 0 if unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1\n    require(os.geteuid()!=0,'run without sudo')\n    if a.action in ('recover-launcher','rollback-launcher','versions'):\n        store=Store(Path.home()/'.local/bin/prometeo',Path.home()/'.local/state/prometeo-launcher')\n        if a.action=='recover-launcher': print('Recovered' if store.recover() else 'No pending transaction'); return 0\n        if a.action=='versions':\n            for item in sorted(store.state.glob('previous-*.py')):\n                if re.fullmatch(r'previous-[0-9a-f]{64}\\.py',item.name): print(item.name[9:-3], 'OK' if digest(regular(item,private=True))==item.name[9:-3] else 'CORRUPT')\n            return 0\n        require(a.snapshot,'backup hash required via --snapshot'); store.rollback(a.snapshot,lambda:input('Restore local version [s/N]? ').lower()=='s'); return 0\n    require(a.repo and a.password_file,'repo and password file required'); args=restic_command(a.action,a.repo,a.password_file,a.source,a.dest,a.snapshot); restic_run(args); return 0\nif __name__=='__main__': raise SystemExit(main())\n","profiles.py":"#!/usr/bin/env python3\n\"\"\"PROMETEO profile engine, development candidate. SPDX-License-Identifier: MIT\"\"\"\nimport argparse\nimport base64\nimport curses\nimport fcntl\nimport hashlib\nimport json\nimport os\nimport pathlib\nimport pwd\nimport shutil\nimport stat\nimport subprocess\nimport tempfile\nimport unittest\n\nPF_ART = r'''                 .-\"\"\"\"-.\n              .-'  _  _  `-.\n             /    (o)(o)    \\                    .\n            |        /\\      |                  / )   .\n            |       .--.     /                 ( (   / )\n             \\      `--'    /                   ) \\_/ (\n              `-.___  ___.-'                    \\     /\n              ___/  \\/  \\___                     `-|-'\n         ____/   \\      /   \\_____________         |\n        /    \\    `----'    /             `----.___|__\n       /      \\            /                     __)==)\n      |   /|   \\          /    .----------------'  |   .--.\n      |   ||    `--------'    /                    |  /    \\\n      |   ||                 /                     `-/  o  |\n      |   ||                /                       /  .__/ \n      \\___/|               |                       /--'  |\n           |      /\\       |                      /     /|\n           |     /  \\      |                    _/     / |\n          /     /    \\     \\                   /     /  |\n         /_____/      \\_____\\                _/_____/  /_|\n           P R O M E T E O    /    E L   F U E G O'''\nPF_STATE = '.local/state/prometeo-profiles-v1'\nPF_LIMIT = 2 * 1024 * 1024\nPF_PROFILES = {\n    'BASE': {'session': 'LXDE', 'session_file': '/usr/share/xsessions/LXDE.desktop',\n             'purpose': 'Escritorio de rescate convencional, X11, bajo consumo',\n             'packages': 'lxde-core lightdm lxterminal thunar x11-xserver-utils xdg-utils'.split(),\n             'files': {'.config/lxsession/LXDE/autostart': '@lxpanel --profile LXDE\\n@pcmanfm --desktop --profile LXDE\\n@nm-applet\\n@xscreensaver -no-splash\\n',\n                       '.config/gtk-3.0/settings.ini': '[Settings]\\ngtk-theme-name=Adwaita\\ngtk-icon-theme-name=Adwaita\\ngtk-font-name=DejaVu Sans 10\\n'}},\n    'HACKER': {'session': 'i3', 'session_file': '/usr/share/xsessions/i3.desktop',\n               'purpose': 'Mosaicos X11, teclado, terminal y bajo consumo',\n               'packages': 'i3-wm i3status i3lock xss-lock xterm rofi xorg x11-xkb-utils x11-xserver-utils fonts-dejavu-core'.split(),\n               'files': {'.config/i3/config': '''set $mod Mod4\nfont pango:DejaVu Sans Mono 10\nfloating_modifier $mod\ndefault_border pixel 1\nfocus_follows_mouse no\nbindsym $mod+Return exec xterm -bg '#111111' -fg '#c7e9b0'\nbindsym $mod+d exec rofi -show drun\nbindsym $mod+q kill\nbindsym $mod+f fullscreen toggle\nbindsym $mod+h split h\nbindsym $mod+v split v\nbindsym $mod+Shift+r restart\nbindsym $mod+l exec i3lock -c 111111\nexec --no-startup-id xsetroot -solid '#111111'\nexec --no-startup-id setxkbmap latam\nexec --no-startup-id xss-lock --transfer-sleep-lock -- i3lock --nofork -c 111111\nclient.focused #9fbc8f #111111 #c7e9b0 #9fbc8f #9fbc8f\nbar {\n status_command i3status -c ~/.config/i3status/config\n position bottom\n colors {\n  background #111111\n  statusline #c7e9b0\n }\n}\n''', '.config/i3status/config': 'general {\\n interval = 5\\n colors = false\\n}\\norder += \"tztime local\"\\ntztime local {\\n format = \"%H:%M\"\\n}\\n'}},\n    'MINIMAL': {'session': 'Sway', 'session_file': '/usr/share/wayland-sessions/sway.desktop',\n                'purpose': 'Mosaicos Wayland, barra editorial y espacio negativo',\n                'packages': 'sway swaybg swayidle swaylock waybar foot fuzzel mako-notifier fonts-dejavu-core xwayland'.split(),\n                'files': {'.config/sway/config': '''set $mod Mod4\nfont pango:DejaVu Sans 10\nfloating_modifier $mod\ndefault_border pixel 2\ngaps inner 12\ngaps outer 4\ninput type:keyboard xkb_layout latam\ninput type:touchpad tap enabled\noutput * bg #1e2529 solid_color\nbindsym $mod+Return exec foot\nbindsym $mod+d exec fuzzel\nbindsym $mod+q kill\nbindsym $mod+f fullscreen toggle\nbindsym $mod+h splith\nbindsym $mod+v splitv\nbindsym $mod+Shift+r reload\nbindsym $mod+l exec swaylock -f -c 1e2529\nclient.focused #d6c9a8 #1e2529 #e7e0d2 #d6c9a8 #d6c9a8\ninclude /etc/sway/config.d/*\nexec dbus-update-activation-environment --systemd WAYLAND_DISPLAY SWAYSOCK XDG_CURRENT_DESKTOP=sway\nexec swayidle -w timeout 300 'swaylock -f -c 1e2529' before-sleep 'swaylock -f -c 1e2529'\nexec mako\nexec waybar\n''', '.config/waybar/config': json.dumps({'layer':'top','position':'top','height':32,'margin-top':6,'margin-left':12,'margin-right':12,'modules-left':['sway/workspaces'],'modules-center':['clock'],'modules-right':['network','battery'],'clock':{'format':'{:%H:%M}'},'network':{'format-wifi':'{signalStrength}% WIFI','format-ethernet':'LAN','format-disconnected':'OFF'},'battery':{'format':'{capacity}%'}},indent=2)+'\\n',\n                '.config/waybar/style.css': '* {font-family: DejaVu Sans; font-size: 12px; border: none;}\\nwindow#waybar {background: #293338; color: #e7e0d2;}\\n#workspaces button {color: #e7e0d2; padding: 0 12px;}\\n#workspaces button.focused {background: #d6c9a8; color: #1e2529;}\\n#clock,#network,#battery {padding: 0 12px;}\\n',\n                '.config/foot/foot.ini': '[main]\\nfont=DejaVu Sans Mono:size=11\\n[colors]\\nbackground=1e2529\\nforeground=e7e0d2\\n',\n                '.config/fuzzel/fuzzel.ini': '[main]\\nfont=DejaVu Sans:size=11\\nterminal=foot\\n[colors]\\nbackground=293338ff\\ntext=e7e0d2ff\\nmatch=d6c9a8ff\\nselection=1e2529ff\\nselection-text=e7e0d2ff\\nselection-match=d6c9a8ff\\nborder=d6c9a8ff\\n'}},\n    'FRIENDLY': {'session': 'Xfce', 'session_file': '/usr/share/xsessions/xfce.desktop',\n                 'purpose': 'Escritorio convencional de invitado; exige usuario sin administración',\n                 'packages': 'xfce4 xfce4-goodies lightdm firefox-esr thunar adwaita-icon-theme fonts-dejavu-core'.split(),\n                 'files': {'.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml': '<?xml version=\"1.0\" encoding=\"UTF-8\"?>\\n<channel name=\"xsettings\" version=\"1.0\"><property name=\"Net\" type=\"empty\"><property name=\"ThemeName\" type=\"string\" value=\"Adwaita\"/><property name=\"IconThemeName\" type=\"string\" value=\"Adwaita\"/></property><property name=\"Gtk\" type=\"empty\"><property name=\"FontName\" type=\"string\" value=\"DejaVu Sans 11\"/></property></channel>\\n'}},\n    'WORKSTATION': {'session': 'Plasma', 'session_file': '/usr/share/wayland-sessions/plasma.desktop',\n                    'purpose': 'Producción, IDE/editor, terminal y herramientas de desarrollo',\n                    'packages': 'kde-plasma-desktop konsole kate dolphin git build-essential python3-venv python3-pip'.split(),\n                    'files': {'.config/kdeglobals': '[General]\\nColorScheme=BreezeDark\\nTerminalApplication=konsole\\nfont=DejaVu Sans,10,-1,5,50,0,0,0,0,0\\n[KDE]\\nSingleClick=false\\n[Icons]\\nTheme=breeze-dark\\n'}},\n    'LABORATORY': {'session': 'QEMU aislado', 'session_file': None,\n                   'purpose': 'VM desechable sin red, carpetas compartidas ni dispositivos físicos',\n                   'packages': 'qemu-system-x86 qemu-system-gui qemu-utils'.split(),\n                   'files': {'.config/prometeo/lab.json': '{\"network\":\"none\",\"disk\":\"ephemeral\",\"memory_mib\":2048,\"vcpus\":2}\\n'}}\n}\nPF_PROFILES['BASE']['packages'] += ['network-manager-gnome','xscreensaver','fonts-dejavu-core','adwaita-icon-theme']\nfor name in ('HACKER','MINIMAL'):\n    path = '.config/i3/config' if name == 'HACKER' else '.config/sway/config'\n    cfg = PF_PROFILES[name]['files'][path]\n    for direction in ('Left','Down','Up','Right'):\n        cfg += f'bindsym $mod+{direction} focus {direction.lower()}\\nbindsym $mod+Shift+{direction} move {direction.lower()}\\n'\n    for n in range(1,10):\n        cfg += f'bindsym $mod+{n} workspace number {n}\\nbindsym $mod+Shift+{n} move container to workspace number {n}\\n'\n    cfg += ('bindsym $mod+Shift+e exec i3-nagbar -t warning -m \"Cerrar sesión?\" -B Salir \"i3-msg exit\"\\n' if name=='HACKER' else 'bindsym $mod+Shift+e exec swaynag -t warning -m \"Cerrar sesión?\" -b Salir \"swaymsg exit\"\\n')\n    PF_PROFILES[name]['files'][path] = cfg\nPF_PATHS = {p for profile in PF_PROFILES.values() for p in profile['files']}\n\n\ndef pf_path(home, name, state=False):\n    if name not in PF_PATHS and not (state and name in {PF_STATE+'/pending.json',PF_STATE+'/last.json',PF_STATE+'/lock'}):\n        raise ValueError('Ruta no gestionada')\n    home = pathlib.Path(home)\n    if home.is_symlink() or not home.is_dir() or home.stat().st_uid != os.getuid():\n        raise ValueError('HOME inseguro')\n    p = home/name\n    for q in [p, *[q for q in p.parents if q != home and home in q.parents]]:\n        if q.is_symlink(): raise ValueError('Enlace simbólico rechazado')\n    if p.exists() and (not p.is_file() or p.stat().st_uid != os.getuid() or p.stat().st_size > (32*PF_LIMIT if state else PF_LIMIT)):\n        raise ValueError('Archivo no gestionable')\n    return p\n\n\ndef pf_write(path, record):\n    if record is None and not path.parent.exists(): return\n    path.parent.mkdir(parents=True, exist_ok=True)\n    if record is None:\n        path.unlink(missing_ok=True)\n    else:\n        data = base64.b64decode(record['data'], validate=True)\n        mode = record['mode']\n        if not isinstance(mode,int) or mode < 0 or mode > 0o777 or mode & 0o022:\n            raise ValueError('Permisos inseguros')\n        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:\n            temp=pathlib.Path(f.name)\n            try:\n                os.fchmod(f.fileno(),mode); f.write(data); f.flush(); os.fsync(f.fileno()); os.replace(temp,path)\n            finally: temp.unlink(missing_ok=True)\n    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)\n    try: os.fsync(fd)\n    finally: os.close(fd)\n\n\ndef pf_record(data, mode=0o600):\n    return {'data':base64.b64encode(data).decode('ascii'),'mode':mode}\n\n\ndef pf_read(home, name):\n    p=pf_path(home,name)\n    if not p.exists(): return None\n    mode=stat.S_IMODE(p.stat().st_mode)\n    if mode & 0o7022: raise ValueError('Permisos originales inseguros; revisar manualmente')\n    return pf_record(p.read_bytes(),mode)\n\n\ndef pf_validate_snapshot(snap):\n    if not isinstance(snap,dict) or not snap or not set(snap)<=PF_PATHS: raise ValueError('Snapshot inválido')\n    for record in snap.values():\n        if record is None: continue\n        if set(record)!={'data','mode'} or len(base64.b64decode(record['data'],validate=True))>PF_LIMIT: raise ValueError('Snapshot inválido')\n        if type(record['mode']) is not int or not 0<=record['mode']<=0o777 or record['mode']&0o022: raise ValueError('Modo inválido')\n\n\ndef pf_recover(home, pending):\n    if not pending.exists(): return\n    tx=json.loads(pending.read_text()); before=tx['before']; after=tx['after']\n    pf_validate_snapshot(before); pf_validate_snapshot(after)\n    if set(before)!=set(after): raise ValueError('Journal inválido')\n    if any(pf_read(home,k) not in (before[k],after[k]) for k in before): raise ValueError('Conflicto con cambios externos; no se restaura automáticamente')\n    for k,v in before.items(): pf_write(pf_path(home,k),v)\n    pf_write(pending,None)\n\n\ndef pf_apply(home, name=None, rollback=False):\n    if (name is None)==(not rollback): raise ValueError('Elegir perfil o rollback')\n    state=pathlib.Path(home)/PF_STATE\n    for filename in ('pending.json','last.json','lock'): pf_path(home,PF_STATE+'/'+filename,True)\n    state.mkdir(parents=True,exist_ok=True,mode=0o700)\n    if state.stat().st_uid!=os.getuid() or stat.S_IMODE(state.stat().st_mode)&0o077: raise ValueError('Estado no privado')\n    with os.fdopen(os.open(pf_path(home,PF_STATE+'/lock',True),os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:\n        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)\n        pending=pf_path(home,PF_STATE+'/pending.json',True); last=pf_path(home,PF_STATE+'/last.json',True)\n        pf_recover(home,pending)\n        if rollback:\n            tx=json.loads(last.read_text()); before=tx['after']; after=tx['before']\n            pf_validate_snapshot(before); pf_validate_snapshot(after)\n            if set(before)!=set(after) or any(pf_read(home,k)!=v for k,v in before.items()): raise ValueError('Cambios externos; rollback cancelado')\n        else:\n            files=PF_PROFILES[name]['files']; before={k:pf_read(home,k) for k in files}; after={k:pf_record(v.encode()) for k,v in files.items()}\n        if before==after: return False\n        tx={'before':before,'after':after,'profile':name or 'ROLLBACK'}\n        pf_write(pending,pf_record(json.dumps(tx,sort_keys=True).encode()))\n        try:\n            for k,v in after.items(): pf_write(pf_path(home,k),v)\n            os.replace(pending,last)\n            fd=os.open(state,os.O_RDONLY|os.O_DIRECTORY)\n            try: os.fsync(fd)\n            finally: os.close(fd)\n        except BaseException:\n            if pending.exists(): pf_recover(home,pending)\n            raise\n        return True\n\n\ndef pf_plan(name):\n    p=PF_PROFILES[name]\n    return {k:v for k,v in p.items() if k!='files'} | {'files':sorted(p['files']),'license':'MIT (original configurations)','origin':'Debian stable APT; verify configured repositories','version_policy':'APT candidate; exact versions not pinned','status':'development; graphical QA pending'}\n\n\ndef pf_step(index,key,count):\n    if count<=0: return 0\n    return (index+(-1 if key=='up' else 1 if key=='down' else 0))%count\n\n\ndef pf_choose(items):\n    if not items: return None\n    if not os.isatty(0) or not os.isatty(1) or os.environ.get('TERM') in (None,'dumb'):\n        for i,item in enumerate(items,1): print(f'{i}. {item}')\n        value=input('Número, Enter; 0 para salir: ').strip()\n        return int(value)-1 if value.isdecimal() and 1<=int(value)<=len(items) else None\n    def draw(screen):\n        try: curses.curs_set(0)\n        except curses.error: pass\n        screen.keypad(True); index=0\n        accent=0\n        if curses.has_colors():\n            try:\n                curses.start_color(); curses.use_default_colors(); curses.init_pair(1,curses.COLOR_YELLOW,-1); accent=curses.color_pair(1)\n            except curses.error: pass\n        while True:\n            screen.erase(); h,w=screen.getmaxyx()\n            lines=PF_ART.splitlines() if h>=len(PF_ART.splitlines())+len(items)+5 and w>=max(map(len,PF_ART.splitlines()))+1 else ['P R O M E T E O']\n            left=max(0,(w-max(map(len,lines)))//2)\n            for y,line in enumerate(lines):\n                if y<h-1: screen.addnstr(y,left,line,max(1,min(w-left-1,len(line))),accent)\n            start=len(lines)+1; visible=max(1,h-start-2); offset=max(0,index-visible+1)\n            for y,i in enumerate(range(offset,min(len(items),offset+visible)),start):\n                if y<h-1: screen.addnstr(y,0,('> ' if i==index else '  ')+items[i],max(1,w-1),curses.A_REVERSE if i==index else 0)\n            if h>1: screen.addnstr(h-2,0,'Flechas / Enter / Esc',max(1,w-1))\n            screen.refresh(); k=screen.getch()\n            if k in (10,13,curses.KEY_ENTER): return index\n            if k in (27,ord('q')): return None\n            index=pf_step(index,'up' if k==curses.KEY_UP else 'down' if k==curses.KEY_DOWN else '',len(items))\n    return curses.wrapper(draw)\n\n\ndef pf_probe(args, timeout=30):\n    try:\n        p=subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)\n        return {'status':'OK','stdout':p.stdout} if p.returncode==0 else {'status':'ERROR','exit':p.returncode}\n    except (OSError,subprocess.TimeoutExpired): return {'status':'UNAVAILABLE'}\n\n\ndef pf_apt_rows(text, manual):\n    rows=[]\n    for line in text.splitlines():\n        fields=line.split('\\t')\n        if len(fields)!=5 or fields[4]!='installed': continue\n        name,arch,version,size,_=fields\n        owners=[k for k,p in PF_PROFILES.items() if name.split(':')[0] in p['packages']]\n        rows.append({'name':name,'arch':arch,'version':version,'installed_kib':int(size) if size.isdecimal() else None,\n                     'manual':name in manual or name.split(':')[0] in manual,'profiles':owners,'reason':'profile dependency' if owners else 'UNKNOWN','origin':'UNKNOWN'})\n    return rows\n\n\ndef pf_inventory():\n    q=pf_probe(['/usr/bin/dpkg-query','-W','-f=${binary:Package}\\t${Architecture}\\t${Version}\\t${Installed-Size}\\t${db:Status-Status}\\n']); m=pf_probe(['/usr/bin/apt-mark','showmanual'])\n    apt={'status':q['status'],'manual_status':m['status'],'rows':pf_apt_rows(q.get('stdout',''),set(m.get('stdout','').splitlines()))}\n    others={}\n    for name,args in {'flatpak':['flatpak','list','--columns=application,version,origin,size,installation'],'nix':['nix','profile','list','--json'],'pip':['/usr/bin/python3','-m','pip','list','--format=json','--disable-pip-version-check']}.items():\n        others[name]=pf_probe(args)\n    return {'scope':'local read-only; pip only system interpreter; no automatic removal','apt':apt,'other_managers':others,'manual_portable':'NOT_IMPLEMENTED','origin_resolution':'UNKNOWN until repository evidence collected'}\n\n\ndef pf_vm_args(disk,iso,accelerator):\n    if accelerator not in ('kvm','tcg'): raise ValueError('Acelerador inválido')\n    # Both paths are generated in a private, comma-free /tmp directory, never /dev.\n    for path in (disk,iso):\n        if not str(path).startswith('/tmp/prometeo-lab-') or ',' in str(path): raise ValueError('Ruta VM no controlada')\n    return ['/usr/bin/qemu-system-x86_64','-no-user-config','-machine','q35','-accel',accelerator,'-m','2048','-smp','2','-nic','none','-monitor','none','-serial','none','-drive',f'file={disk},format=qcow2,if=virtio','-drive',f'file={iso},media=cdrom,readonly=on,format=raw','-boot','order=d','-no-reboot']\n\n\ndef pf_copy_iso(source,dest,expected):\n    if len(expected)!=128 or any(c not in '0123456789abcdef' for c in expected): raise ValueError('SHA512 inválido')\n    fd=os.open(source,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)\n    with os.fdopen(fd,'rb') as src:\n        st=os.fstat(src.fileno())\n        if not stat.S_ISREG(st.st_mode) or not 0<st.st_size<=16*2**30: raise ValueError('ISO regular requerida')\n        if shutil.disk_usage(dest.parent).free<st.st_size+3*2**30: raise ValueError('Espacio insuficiente')\n        h=hashlib.sha512()\n        with dest.open('xb') as target:\n            while chunk:=src.read(1024*1024): h.update(chunk); target.write(chunk)\n        if h.hexdigest()!=expected: raise ValueError('ISO no coincide con hash autenticado')\n\n\ndef pf_lab(source,expected):\n    if not all(pathlib.Path(x).is_file() for x in ('/usr/bin/qemu-system-x86_64','/usr/bin/qemu-img')): raise ValueError('QEMU no instalado')\n    if not (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')): raise ValueError('Requiere sesión gráfica')\n    print('VM desechable sin red ni discos físicos. La virtualización no es una garantía absoluta de aislamiento.')\n    if input('Iniciar VM con imagen autorizada [s/N]? ').strip().lower()!='s': return 1\n    with tempfile.TemporaryDirectory(dir='/tmp',prefix='prometeo-lab-') as tmp:\n        root=pathlib.Path(tmp); iso=root/'media.iso'; disk=root/'lab.qcow2'\n        pf_copy_iso(source,iso,expected)\n        subprocess.run(['/usr/bin/qemu-img','create','-f','qcow2',str(disk),'16G'],check=True)\n        accel='kvm' if os.access('/dev/kvm',os.R_OK|os.W_OK) else 'tcg'\n        return subprocess.run(pf_vm_args(disk,iso,accel),check=False).returncode\n\n\ndef pf_main(argv=None):\n    parser=argparse.ArgumentParser(description=__doc__)\n    parser.add_argument('action',choices=['list','plan','apply','rollback','test','inventory','lab'])\n    parser.add_argument('profile',nargs='?',choices=sorted(PF_PROFILES)); parser.add_argument('--iso'); parser.add_argument('--sha512'); args=parser.parse_args(argv)\n    if args.action=='test':\n        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(PFTests)); return 0 if result.wasSuccessful() else 1\n    if args.action=='inventory': print(json.dumps(pf_inventory(),ensure_ascii=False,indent=2)); return 0\n    if args.action=='list': print(json.dumps({k:pf_plan(k) for k in PF_PROFILES},ensure_ascii=False,indent=2)); return 0\n    if args.action in ('plan','apply') and not args.profile: parser.error('Falta perfil')\n    if args.action=='plan': print(json.dumps(pf_plan(args.profile),ensure_ascii=False,indent=2)); return 0\n    if os.geteuid()==0: raise ValueError('No ejecutar perfiles como root')\n    if args.action=='lab':\n        if not args.iso or not args.sha512: parser.error('Se requiere --iso y --sha512 de origen autenticado')\n        return pf_lab(pathlib.Path(args.iso),args.sha512)\n    if args.action=='apply':\n        plan=pf_plan(args.profile); print(json.dumps(plan,ensure_ascii=False,indent=2))\n        if args.profile=='FRIENDLY':\n            groups=subprocess.check_output(['/usr/bin/id','-Gn'],text=True).split()\n            if pwd.getpwuid(os.getuid()).pw_name!='prometeo-guest' or any(g in groups for g in ('sudo','adm','wheel','docker','disk','lxd','libvirt')): raise ValueError('FRIENDLY requiere cuenta invitada separada sin privilegios')\n        missing=[p for p in plan['packages'] if subprocess.run(['/usr/bin/dpkg-query','-W','-f=${db:Status-Status}',p],capture_output=True,text=True).stdout!='installed']\n        if missing: raise ValueError('Dependencias pendientes: '+', '.join(missing))\n        if plan['session_file'] and not pathlib.Path(plan['session_file']).is_file(): raise ValueError('Sesión no instalada')\n    if input('Aplicar cambios de archivos listados con journal local [s/N]? ').strip().lower()!='s': return 1\n    changed=pf_apply(pathlib.Path.home(),args.profile,rollback=args.action=='rollback'); print('Configuración escrita; no certifica sesión gráfica.' if changed else 'Sin cambios.'); return 0\n\n\nclass PFTests(unittest.TestCase):\n    def test_profiles(self):\n        self.assertEqual(len(PF_PROFILES),6); self.assertEqual(len({p['session'] for p in PF_PROFILES.values()}),6)\n        for name in PF_PROFILES: self.assertTrue(pf_plan(name)['packages'])\n    def test_apply_repeat_rollback(self):\n        with tempfile.TemporaryDirectory() as d:\n            h=pathlib.Path(d); p=h/'.config/i3/config'; p.parent.mkdir(parents=True); p.write_text('old'); p.chmod(0o644)\n            (h/'document.txt').write_text('keep'); self.assertTrue(pf_apply(h,'HACKER')); self.assertFalse(pf_apply(h,'HACKER'))\n            self.assertTrue(pf_apply(h,rollback=True)); self.assertEqual(p.read_text(),'old'); self.assertEqual(stat.S_IMODE(p.stat().st_mode),0o644); self.assertEqual((h/'document.txt').read_text(),'keep')\n    def test_symlink(self):\n        with tempfile.TemporaryDirectory() as d:\n            h=pathlib.Path(d); (h/'.config').symlink_to('/tmp')\n            with self.assertRaises(ValueError): pf_apply(h,'HACKER')\n    def test_external_edit(self):\n        with tempfile.TemporaryDirectory() as d:\n            h=pathlib.Path(d); pf_apply(h,'HACKER'); p=h/'.config/i3/config'; p.write_text('user edit')\n            with self.assertRaises(ValueError): pf_apply(h,rollback=True)\n            self.assertEqual(p.read_text(),'user edit')\n    def test_recover(self):\n        with tempfile.TemporaryDirectory() as d:\n            h=pathlib.Path(d); k='.config/i3/config'; before={k:None}; after={k:pf_record(b'new')}; p=h/PF_STATE/'pending.json'; p.parent.mkdir(parents=True,mode=0o700)\n            pf_write(p,pf_record(json.dumps({'before':before,'after':after}).encode())); pf_write(pf_path(h,k),after[k]); pf_recover(h,p); self.assertFalse((h/k).exists()); self.assertFalse(p.exists())\n    def test_invalid_snapshot(self):\n        with self.assertRaises(ValueError): pf_validate_snapshot({'../../secret':None})\n    def test_configs(self):\n        import xml.etree.ElementTree as et\n        json.loads(PF_PROFILES['MINIMAL']['files']['.config/waybar/config']); et.fromstring(PF_PROFILES['FRIENDLY']['files']['.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml']); self.assertEqual(json.loads(PF_PROFILES['LABORATORY']['files']['.config/prometeo/lab.json'])['network'],'none')\n    def test_keys(self):\n        self.assertEqual(pf_step(0,'up',3),2); self.assertEqual(pf_step(2,'down',3),0); self.assertEqual(pf_step(1,'other',3),1)\n    def test_ascii(self):\n        self.assertLessEqual(max(map(len,PF_ART.splitlines())),72); self.assertTrue(PF_ART.isascii())\n\n    def test_inventory(self):\n        rows=pf_apt_rows('i3-wm\\tamd64\\t1\\t100\\tinstalled\\nother\\tall\\t2\\t3\\tconfig-files\\n',{'i3-wm'})\n        self.assertEqual(len(rows),1); self.assertEqual(rows[0]['profiles'],['HACKER']); self.assertEqual(rows[0]['installed_kib'],100)\n    def test_vm_args(self):\n        args=pf_vm_args('/tmp/prometeo-lab-x/disk','/tmp/prometeo-lab-x/iso','tcg'); self.assertIn('none',args); self.assertIn('readonly=on',args[args.index('-drive',args.index('-drive')+1)+1]); self.assertNotIn('/dev/', ' '.join(args))\n        with self.assertRaises(ValueError): pf_vm_args('/dev/sda','/tmp/prometeo-lab-x/iso','tcg')\n    def test_iso_hash(self):\n        with tempfile.TemporaryDirectory() as d:\n            h=pathlib.Path(d); p=h/'source'; p.write_bytes(b'test'); pf_copy_iso(p,h/'copy',hashlib.sha512(b'test').hexdigest()); self.assertEqual((h/'copy').read_bytes(),b'test')\n            with self.assertRaises(ValueError): pf_copy_iso(p,h/'bad','0'*128)\n    def test_all_profiles_apply(self):\n        with tempfile.TemporaryDirectory() as d:\n            h=pathlib.Path(d)\n            for name in PF_PROFILES:\n                self.assertTrue(pf_apply(h,name)); self.assertFalse(pf_apply(h,name)); self.assertTrue(pf_apply(h,rollback=True))\n    def test_mode(self):\n        with self.assertRaises(ValueError): pf_validate_snapshot({'.config/i3/config':{'data':'','mode':0o666}})\n\n\nif __name__=='__main__':\n    raise SystemExit(pf_main())\n","factory-r2.py":"#!/usr/bin/python3\n\"\"\"PROMETEO Factory R1. Single-file Debian 13 amd64 installer and profiles.\nNo external account; no arbitrary remote commands. Candidate: VM/physical gates pending.\n\"\"\"\nimport argparse, array, base64, fcntl, gzip, hashlib, json, os, pathlib, pwd, re, shutil, stat, subprocess, sys, tempfile, time, datetime, platform, unittest\nfrom pathlib import Path\nVERSION = 'factory-r1.0.0'\nBASE = 'https://cdimage.debian.org/debian-cd/current/amd64/iso-cd/'\nKEYS = {'DF9B9C49EAA9298432589D76DA87E80D6294BE9B':'DA87E80D6294BE9B','10460DAD76165AD81FBC0CE9988021A964E6EA7D':'988021A964E6EA7D'}\nCHUNK = 4*1024*1024\nLOG = None\nBLKGETDISKSEQ = 0x80081280\nBLKGETSIZE64 = 0x80081272\nBLKFLSBUF = 0x1261\ndef say(s):\n    print(s, flush=True)\n    if LOG is not None:\n        with LOG.open('a', encoding='utf-8') as f:\n            f.write(datetime.datetime.now().isoformat(timespec='seconds') + ' ' + s + '\\n')\n\ndef require(ok, message):\n    if not ok:\n        raise RuntimeError(message)\n\ndef run(*args, capture=False):\n    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE if capture else None).stdout\n\ndef retry(label, action, attempts=4):\n    for i in range(attempts):\n        try:\n            return action()\n        except (subprocess.CalledProcessError, OSError) as exc:\n            if i == attempts - 1:\n                raise RuntimeError(label + ': no pudo completarse después de varios intentos.') from exc\n            delay = (3, 8, 20, 45, 60)[min(i, 4)]\n            say(f'{label}: intento {i+1} falló. Reintentando en {delay} s.')\n            time.sleep(delay)\n\ndef fetch(url, target, resume=False):\n    def attempt():\n        args = ['curl', '-q', '--fail', '--location', '--proto', '=https', '--proto-redir', '=https',\n                '--connect-timeout', '20', '--max-time', '7200', '--speed-time', '90', '--speed-limit', '1024',\n                '--progress-bar', '--output', str(target)]\n        if resume and target.exists() and target.stat().st_size:\n            args += ['--continue-at', '-']\n        try:\n            run(*args, url)\n        except subprocess.CalledProcessError as e:\n            if resume and e.returncode in (22, 33, 36) and target.exists():\n                target.unlink(missing_ok=True)\n            raise\n    retry('Descarga', attempt, 5)\n\ndef verify_file(path, expected):\n    with path.open('rb') as f:\n        return digest_stream(f) == expected\n\ndef signed_image(directory):\n    rows = []\n    for line in (directory / 'SHA512SUMS').read_text(encoding='ascii').splitlines():\n        m = re.fullmatch(r'([0-9a-fA-F]{128})[ \\t]+\\*?(debian-13\\.\\d+\\.\\d+-amd64-netinst\\.iso)', line)\n        if m:\n            rows.append((m[2], m[1].lower()))\n    require(len(rows) == 1, 'No hay exactamente una imagen Debian 13 netinst amd64 en la lista firmada.')\n    name, digest = rows[0]\n    version = tuple(map(int, name.split(\"-\")[1].split(\".\")))\n    require(version >= (13, 8, 0), \"Imagen anterior al mínimo de esta versión (Debian 13.8).\")\n    return name, digest\n\ndef verify_manifest(directory):\n    home = directory / 'gnupg'\n    home.mkdir(mode=0o700)\n    common = ('gpg', '--no-options', '--batch', '--homedir', str(home))\n    for fingerprint, keyid in KEYS.items():\n        path = directory / ('key-' + keyid + '.txt')\n        fetch('https://www.debian.org/CD/key-' + keyid + '.txt', path)\n        info = run(*common, '--with-colons', '--show-keys', str(path), capture=True)\n        primary = []\n        waiting = False\n        for line in info.splitlines():\n            fields = line.split(':')\n            if fields[0] == 'pub':\n                waiting = True\n            elif fields[0] == 'fpr' and waiting:\n                primary.append(fields[9]); waiting = False\n        require(primary == [fingerprint], 'Huella de clave Debian inesperada.')\n        run(*common, '--import', str(path))\n    status = run(*common, '--status-fd', '1', '--verify', str(directory / 'SHA512SUMS.sign'),\n                 str(directory / 'SHA512SUMS'), capture=True)\n    lines = [line.split()[1:] for line in status.splitlines() if line.startswith('[GNUPG:] ')]\n    bad = {'BADSIG', 'ERRSIG', 'REVKEYSIG', 'EXPKEYSIG', 'EXPSIG', 'KEYREVOKED', 'KEYEXPIRED', 'SIGEXPIRED', 'NO_PUBKEY'}\n    require(not any(x[0] in bad for x in lines), 'Firma no válida, vencida o revocada.')\n    require(any(x[0] == 'VALIDSIG' and (x[1] in KEYS or x[-1] in KEYS) for x in lines),\n            'No hay firma válida de una clave oficial fijada.')\n\ndef get_iso(cache):\n    # Siempre obtener y autenticar un manifiesto actual. Nunca confiar en un hash guardado sin firma.\n    with tempfile.TemporaryDirectory(prefix='manifest-', dir=cache) as tmp:\n        directory = Path(tmp)\n        for name in ('SHA512SUMS', 'SHA512SUMS.sign'):\n            fetch(BASE + name, directory / name)\n        verify_manifest(directory)\n        name, expected = signed_image(directory)\n    floor = cache / 'highest-version'\n    version = tuple(map(int, name.split('-')[1].split('.')))\n    if floor.exists():\n        previous = tuple(map(int, floor.read_text().strip().split('.')))\n        require(version >= previous, 'El manifiesto ofrece una versión anterior a la ya autenticada.')\n    with tempfile.NamedTemporaryFile(mode='w', dir=cache, delete=False) as f:\n        f.write('.'.join(map(str, version)) + '\\n'); pending = Path(f.name)\n    pending.replace(floor)\n    iso = cache / name\n    part = cache / (name + '.partial')\n    if iso.exists() and verify_file(iso, expected):\n        say('ISO existente: firma del manifiesto y hash comprobados nuevamente.')\n        return iso, expected\n    if iso.exists():\n        iso.unlink()\n    if part.exists() and verify_file(part, expected):\n        part.replace(iso)\n        return iso, expected\n    require(shutil.disk_usage(cache).free >= 3*1024**3, 'Liberá al menos 3 GiB y ejecutá nuevamente el mismo comando.')\n    say('Descargando ' + name + ' (la descarga se conserva si se interrumpe).')\n    fetch(BASE + name, part, resume=True)\n    say('Comprobando SHA-512...')\n    if not verify_file(part, expected):\n        say('Hash incorrecto. Se elimina solo la descarga parcial y se intenta una descarga limpia.')\n        part.unlink()\n        fetch(BASE + name, part, resume=True)\n        if not verify_file(part, expected):\n            part.unlink()\n            raise RuntimeError('La ISO no coincide con el manifiesto firmado. No se grabará nada.')\n    part.replace(iso)\n    return iso, expected\n\ndef digest_stream(f, length=None, progress=None):\n    h = hashlib.sha512(); total = 0; last = 0\n    while length is None or total < length:\n        data = f.read(CHUNK if length is None else min(CHUNK, length - total))\n        if not data:\n            break\n        h.update(data); total += len(data)\n        if progress and (time.monotonic() - last >= 1 or total == length):\n            progress(total); last = time.monotonic()\n    if length is not None:\n        require(total == length, 'Lectura incompleta.')\n    return h.hexdigest()\n\ndef newc(files):\n    result = bytearray()\n    for idx, (name, data) in enumerate(list(files.items()) + [('TRAILER!!!', b'')], 1):\n        n = name.encode() + b'\\0'\n        fields = [idx, 0o100644 if name != 'TRAILER!!!' else 0, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(n), 0]\n        result.extend(b'070701' + ''.join(f'{v:08x}' for v in fields).encode())\n        result.extend(n); result.extend(b'\\0' * (-len(result) % 4))\n        result.extend(data); result.extend(b'\\0' * (-len(result) % 4))\n    result.extend(b'\\0' * (-len(result) % 512))\n    return bytes(result)\n\ndef seeded_initrd(original, target, preseed):\n    # Concatenated gzip member containing independent newc archive; Linux initramfs supports this format.\n    raw = original.read_bytes()\n    archive = newc({'preseed.cfg': preseed})\n    with target.open('wb') as f:\n        f.write(raw); f.write(gzip.compress(archive, mtime=0))\n    with gzip.open(target, 'rb') as f:\n        tail = b''\n        while chunk := f.read(1024*1024): tail = (tail+chunk)[-len(archive):]\n    require(tail == archive, 'No se pudo verificar el preseed temprano.')\n\ndef iso_extract(iso, path, target):\n    run('xorriso','-osirrox','on','-indev',str(iso),'-extract',path,str(target))\n    require(target.is_file(), 'No se encontro ' + path)\n    target.chmod(stat.S_IMODE(target.stat().st_mode) | stat.S_IWUSR)\n\ndef boot_report(iso):\n    result=subprocess.run(['xorriso','-indev',str(iso),'-report_el_torito','plain','-report_system_area','plain'],check=True,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT).stdout\n    require(re.search(r'El Torito boot img\\s*:.*\\bBIOS\\b',result) and re.search(r'El Torito boot img\\s*:.*\\bUEFI\\b',result), 'No se confirman arranque BIOS y UEFI; no se grabara.')\n    return result\n\ndef xorriso_preflight(cache):\n    # Exercise actual installed xorriso with the same variable-length command\n    # delimiter and map/overwrite operations, before any USB selection.\n    with tempfile.TemporaryDirectory(prefix='prometeo-preflight-', dir=cache) as tmp:\n        folder=Path(tmp)\n        a=folder/'a'; b=folder/'b'; a.write_bytes(b'original\\n'); b.write_bytes(b'replacement\\n')\n        base=folder/'base.iso'; out=folder/'out.iso'\n        run('xorriso','-outdev',str(base),'-mkdir','/prometeo','--','-map',str(a),'/prometeo/a','-commit','-end')\n        run('xorriso','-indev',str(base),'-outdev',str(out),'-overwrite','on','-map',str(b),'/prometeo/a','-mkdir','/extra','--','-map',str(a),'/extra/b','-commit','-end')\n        for name, expected in [('/prometeo/a',b.read_bytes()),('/extra/b',a.read_bytes())]:\n            recovered=folder/('read-'+Path(name).name)\n            iso_extract(out,name,recovered)\n            require(recovered.read_bytes()==expected,'La prueba local de xorriso no coincide: '+name)\n    say('Prueba local xorriso: creación, delimitador, reemplazo y lectura OK.')\n\ndef build(original, expected, cache):\n    require(shutil.disk_usage(cache).free >= 3*1024**3, 'Liberá al menos 3 GiB de espacio local.')\n    xorriso_preflight(cache)\n    boot_report(original)\n    with tempfile.TemporaryDirectory(prefix='prometeo-build-',dir=cache) as tmp:\n        folder=Path(tmp)\n        files=payload(folder)\n        mappings={'/prometeo/'+k:folder/k for k in files}\n        stock_initrd=folder/'stock-initrd.gz'\n        iso_extract(original,'/install.amd/initrd.gz',stock_initrd)\n        seeded=folder/'initrd.gz'\n        seeded_initrd(stock_initrd,seeded,files['preseed.cfg'])\n        mappings['/prometeo/initrd.gz']=seeded\n        for path,entry in [('/boot/grub/grub.cfg',GRUB_ENTRY),('/isolinux/txt.cfg',BIOS_ENTRY)]:\n            target=folder/Path(path).name\n            iso_extract(original,path,target)\n            old=target.read_text()\n            require('prometeo' not in old.lower(), 'La imagen de entrada no parece original.')\n            target.write_text(entry+old if path.endswith('txt.cfg') else old+entry)\n            mappings[path]=target\n        sums=folder/'md5sum.txt'\n        iso_extract(original,'/md5sum.txt',sums)\n        rows=sums.read_text().splitlines()\n        # Keep the original media-check list except for files that we changed.\n        names={p.lstrip('/') for p in mappings}\n        kept=[]\n        for row in rows:\n            m=re.match(r'^[0-9a-fA-F]{32}\\s+\\*?(?:\\./)?(.*)$',row)\n            if not m or m[1] not in names:\n                kept.append(row)\n        for p, f in sorted(mappings.items()):\n            kept.append(hashlib.md5(f.read_bytes(),usedforsecurity=False).hexdigest()+'  .'+p)\n        sums.write_text('\\n'.join(kept)+'\\n')\n        mappings['/md5sum.txt']=sums\n        output=folder/'prometeo.iso'\n        args=['xorriso','-indev',str(original),'-outdev',str(output),'-overwrite','on','-mkdir','/prometeo','--']\n        for p,f in mappings.items(): args.extend(['-map',str(f),p])\n        args.extend(['-boot_image','any','replay','-commit','-end'])\n        run(*args)\n        boot_report(output)\n        for i,(p,f) in enumerate(mappings.items()):\n            check=folder/('check-'+str(i))\n            iso_extract(output,p,check)\n            require(check.read_bytes()==f.read_bytes(),'La ISO derivada no contiene el archivo esperado: '+p)\n        require(verify_file(original, expected), 'La ISO oficial cambió durante la preparación.')\n        require(output.stat().st_size % 512 == 0, 'Tamaño ISO inválido.')\n        with output.open('rb') as stream: derived=digest_stream(stream)\n        dest=cache/'prometeo-factory.iso'\n        output.replace(dest)\n        return dest,derived\n\n# Explicit, public package catalog. Personal credentials and documents never enter it.\nCATALOG = {\n 'sudo':'administración explícita', 'python3':'núcleo de Prometeo', 'ca-certificates':'HTTPS',\n 'curl':'descargas verificadas', 'git':'versionado local', 'gnupg':'verificar Debian',\n 'xorriso':'construir ISO', 'udisks2':'desmontar USB seleccionado',\n 'firefox-esr':'navegación', 'thunar':'archivos', 'network-manager':'red',\n 'network-manager-gnome':'control de red', 'fonts-dejavu-core':'tipografía',\n 'i3-wm':'escritorio X11 ligero', 'i3status':'estado X11', 'i3lock':'bloqueo X11',\n 'xss-lock':'bloqueo automático X11', 'xterm':'terminal de recuperación', 'rofi':'lanzador X11',\n 'sway':'escritorio Wayland', 'swaybg':'fondo Wayland', 'swaylock':'bloqueo Wayland',\n 'swayidle':'bloqueo automático Wayland', 'waybar':'estado Wayland', 'foot':'terminal Wayland',\n 'fuzzel':'lanzador Wayland', 'mako-notifier':'notificaciones', 'xwayland':'compatibilidad X11',\n 'brightnessctl':'brillo', 'pavucontrol':'audio', 'pulseaudio-utils':'control de audio',\n 'mate-polkit':'autorizaciones de sesión', 'dbus-user-session':'sesión local',\n 'apparmor':'confinamiento', 'ufw':'firewall', 'unattended-upgrades':'seguridad APT',\n 'restic':'respaldo cifrado', 'keepassxc':'bóveda local', 'xdg-utils':'integración escritorio',\n 'dunst':'notificaciones X11', 'x11-xserver-utils':'configuración X11', 'x11-xkb-utils':'teclado X11',\n 'xdg-desktop-portal-wlr':'portal Wayland', 'xdg-desktop-portal-gtk':'portal GTK',\n}\nTHEMES={'carbon':('17191d','e5e7eb','90b7c4','30353d'), 'amber':('171513','ded4c7','e99543','383431'), 'paper':('f0e9da','2d2925','a34c30','d9d1c1')}\nPRESEED = '''# PROMETEO. No claves, disco fijo ni confirmaciones destructivas pregrabadas.\nd-i debian-installer/locale string es_AR.UTF-8\nd-i debian-installer/country string AR\nd-i keyboard-configuration/xkb-keymap select latam\nd-i netcfg/get_hostname string prometeo\nd-i netcfg/get_domain string\nd-i mirror/country string manual\nd-i mirror/http/hostname string deb.debian.org\nd-i mirror/http/directory string /debian\nd-i mirror/http/proxy string\nd-i mirror/suite string trixie\nd-i clock-setup/utc boolean true\nd-i time/zone string America/Argentina/Buenos_Aires\nd-i partman-auto/method string crypto\nd-i partman-auto/choose_recipe select atomic\nd-i partman-auto-lvm/guided_size string max\nd-i passwd/root-login boolean false\nd-i passwd/user-fullname string Usuario\nd-i passwd/username string usuario\nd-i apt-setup/disable-cdrom-entries boolean true\nd-i apt-setup/use_mirror boolean true\nd-i apt-setup/services-select multiselect security, updates\ntasksel tasksel/first multiselect standard, desktop, lxde-desktop\nd-i pkgsel/run_tasksel boolean true\nd-i pkgsel/include string ''' + ' '.join(CATALOG) + '''\nd-i pkgsel/upgrade select none\npopularity-contest popularity-contest/participate boolean false\nd-i preseed/late_command string sh /cdrom/prometeo/late.sh\n'''\n# Keep stock boot entries. Only the explicitly chosen Prometeo entry has preseed.\nBOOT_ARGS = 'auto=true priority=high locale=es_AR.UTF-8 keymap=latam'\nGRUB_ENTRY = \"\\nmenuentry 'PROMETEO - Debian cifrado (instalacion guiada)' {\\n    linux /install.amd/vmlinuz \"+BOOT_ARGS+\" ---\\n    initrd /prometeo/initrd.gz\\n}\\n\"\nBIOS_ENTRY = \"\\nlabel prometeo\\n    menu label ^PROMETEO - Debian cifrado\\n    kernel /install.amd/vmlinuz\\n    append initrd=/prometeo/initrd.gz \"+BOOT_ARGS+\" ---\\n\"\nDESKTOP = '''[Desktop Entry]\nType=Application\nName=Prometeo\nComment=Configuracion, perfiles y preparacion USB\nExec=prometeo\nTerminal=true\nCategories=System;\n'''\nLATE = '''#!/bin/sh\nset -eu\nsrc=/cdrom/prometeo\n(cd \"$src\" && sha256sum -c PAYLOAD.sha256)\nmkdir -p /target/usr/local/bin /target/usr/share/applications\ncp \"$src/Prometeo.py\" /target/usr/local/bin/prometeo\nchmod 755 /target/usr/local/bin/prometeo\ncp \"$src/prometeo.desktop\" /target/usr/share/applications/prometeo.desktop\nchmod 644 /target/usr/share/applications/prometeo.desktop\n# No iniciar servicios de red o firewall dentro del instalador.\nmkdir -p /target/etc/apt/apt.conf.d /target/var/lib/prometeo\nprintf '%s\\\\n' 'APT::Periodic::Update-Package-Lists \"1\";' 'APT::Periodic::Unattended-Upgrade \"1\";' > /target/etc/apt/apt.conf.d/52prometeo-periodic\nin-target /usr/local/bin/prometeo --check-base\nin-target runuser -u usuario -- env HOME=/home/usuario /usr/local/bin/prometeo --seed\n# Set the X11 session only if its real config validator passes. LXDE stays available.\nif [ -f /target/usr/share/xsessions/i3.desktop ] && [ -d /target/etc/lightdm ] && in-target runuser -u usuario -- i3 -C -c /home/usuario/.config/i3/config; then\n    mkdir -p /target/etc/lightdm/lightdm.conf.d\n    printf '%s\\\\n' '[Seat:*]' 'user-session=i3' > /target/etc/lightdm/lightdm.conf.d/60-prometeo.conf\nelse\n    printf '%s\\\\n' 'fallback session retained; i3 not validated' > /target/var/lib/prometeo/desktop-warning\nfi\n# Set firewall for next boot, not in the installer network namespace.\ntest -f /target/etc/ufw/ufw.conf\nsed -i 's/^ENABLED=.*/ENABLED=yes/' /target/etc/ufw/ufw.conf\ngrep -qx 'ENABLED=yes' /target/etc/ufw/ufw.conf\nin-target systemctl enable ufw.service\nprintf '%s\\\\n' 'payload-and-packages-installed; boot-and-security-not-yet-verified' > /target/var/lib/prometeo/base-stage\n'''\n\ndef payload(folder):\n    files={'Prometeo.py':Path(__file__).read_bytes(),'preseed.cfg':PRESEED.encode(),'late.sh':LATE.encode(),'prometeo.desktop':DESKTOP.encode()}\n    files['PAYLOAD.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\\n' for k,v in files.items()).encode()\n    for k,v in files.items(): (folder/k).write_bytes(v)\n    return files\n\ndef profile(theme):\n    bg,fg,accent,dim=THEMES[theme]\n    common=f'''set $mod Mod4\nfont pango:DejaVu Sans Mono 10\nfloating_modifier $mod\nfocus_follows_mouse no\ndefault_border pixel 2\ngaps inner 8\ngaps outer 3\nclient.focused #{accent} #{accent} #{bg} #{accent} #{accent}\nclient.unfocused #{dim} #{bg} #{fg} #{dim} #{dim}\nbindsym $mod+Return exec firefox-esr\nbindsym $mod+b exec thunar\nbindsym $mod+n exec nm-connection-editor\nbindsym $mod+p exec pavucontrol\nbindsym $mod+q kill\nbindsym $mod+f fullscreen toggle\n'''\n    for k in ('Left','Down','Up','Right'):\n        common+=f'bindsym $mod+{k} focus {k.lower()}\\nbindsym $mod+Shift+{k} move {k.lower()}\\n'\n    for i in range(1,10): common+=f'bindsym $mod+{i} workspace number {i}\\nbindsym $mod+Shift+{i} move container to workspace number {i}\\n'\n    common+='bindsym XF86AudioRaiseVolume exec pactl set-sink-volume @DEFAULT_SINK@ +5%\\nbindsym XF86AudioLowerVolume exec pactl set-sink-volume @DEFAULT_SINK@ -5%\\nbindsym XF86AudioMute exec pactl set-sink-mute @DEFAULT_SINK@ toggle\\nbindsym XF86MonBrightnessUp exec brightnessctl set +5%\\nbindsym XF86MonBrightnessDown exec brightnessctl set 5%-\\n'\n    sway=common+f'''input type:keyboard xkb_layout latam\ninput type:touchpad tap enabled\noutput * bg #{bg} solid_color\nbindsym $mod+Shift+Return exec foot\nbindsym $mod+space exec foot -e prometeo\nbindsym $mod+d exec fuzzel\nbindsym $mod+l exec swaylock -f -c {bg}\nbindsym $mod+h splith\nbindsym $mod+v splitv\nbindsym $mod+e layout toggle split\nbindsym $mod+s layout stacking\nbindsym $mod+w layout tabbed\nbindsym $mod+Shift+space floating toggle\nbindsym $mod+Shift+r reload\nbindsym $mod+Shift+e exec swaynag -t warning -m 'Cerrar sesión?' -b 'Salir' 'swaymsg exit'\ninclude /etc/sway/config.d/*\nexec dbus-update-activation-environment --systemd WAYLAND_DISPLAY SWAYSOCK XDG_CURRENT_DESKTOP=sway\nexec swayidle -w timeout 300 'swaylock -f -c {bg}' before-sleep 'swaylock -f -c {bg}' lock 'swaylock -f -c {bg}'\nexec mako\nexec nm-applet --indicator\nexec /usr/libexec/polkit-mate-authentication-agent-1\nexec waybar\n'''\n    i3=common+f'''bindsym $mod+Shift+Return exec xterm\nbindsym $mod+space exec xterm -e prometeo\nbindsym $mod+d exec rofi -show drun\nbindsym $mod+l exec i3lock -c {bg}\nbindsym $mod+h split h\nbindsym $mod+v split v\nbindsym $mod+e layout toggle split\nbindsym $mod+s layout stacking\nbindsym $mod+w layout tabbed\nbindsym $mod+Shift+space floating toggle\nbindsym $mod+Shift+r restart\nbindsym $mod+Shift+e exec i3-nagbar -t warning -m 'Cerrar sesión?' -B 'Salir' 'i3-msg exit'\nexec --no-startup-id xsetroot -solid '#{bg}'\nexec --no-startup-id setxkbmap latam\nexec --no-startup-id xset s 300 300\nexec --no-startup-id xss-lock --transfer-sleep-lock -- i3lock --nofork -c {bg}\nexec --no-startup-id nm-applet\nexec --no-startup-id dunst\nbar {{\n position top\n status_command i3status -c ~/.config/i3status/config\n colors {{\n background #{bg}\n statusline #{fg}\n focused_workspace #{accent} #{accent} #{bg}\n inactive_workspace #{bg} #{bg} #{fg}\n }}\n}}\n'''\n    bar={'layer':'top','position':'top','height':30,'spacing':8,'modules-left':['sway/workspaces'],'modules-center':['clock'],'modules-right':['pulseaudio','network','battery','tray'],'clock':{'format':'{:%H:%M}'},'network':{'format-wifi':'WIFI {signalStrength}%','format-ethernet':'LAN','format-disconnected':'OFFLINE'},'pulseaudio':{'format':'VOL {volume}%','format-muted':'MUTE'},'battery':{'format':'{capacity}%'}}\n    return {'.config/sway/config':sway,'.config/i3/config':i3,'.config/i3status/config':'general {\\n interval = 5\\n colors = false\\n}\\norder += \"battery all\"\\norder += \"tztime local\"\\nbattery all {\\n format = \"%status %percentage\"\\n format_down = \"\"\\n}\\ntztime local {\\n format = \"%H:%M\"\\n}\\n', '.config/waybar/config':json.dumps(bar,indent=2)+'\\n','.config/waybar/style.css':f'* {{font-family: DejaVu Sans Mono; font-size: 12px; border: none; border-radius: 0;}}\\nwindow#waybar {{background: #{bg}; color: #{fg};}}\\n#workspaces button {{color: #{fg}; padding: 0 10px;}}\\n#workspaces button.focused {{background: #{accent}; color: #{bg};}}\\n#clock,#battery,#network,#pulseaudio,#tray {{padding: 0 8px;}}\\n', '.config/foot/foot.ini':f'[main]\\nfont=DejaVu Sans Mono:size=11\\n[colors]\\nbackground={bg}\\nforeground={fg}\\n', '.config/fuzzel/fuzzel.ini':f'[main]\\nfont=DejaVu Sans Mono:size=11\\nterminal=foot\\nwidth=38\\nlines=10\\n[colors]\\nbackground={bg}ff\\ntext={fg}ff\\nmatch={accent}ff\\nselection={dim}ff\\nselection-text={fg}ff\\nselection-match={accent}ff\\nborder={accent}ff\\n[border]\\nwidth=2\\nradius=0\\n','.config/mako/config':f'font=DejaVu Sans Mono 10\\nbackground-color=#{bg}\\ntext-color=#{fg}\\nborder-color=#{accent}\\nborder-size=2\\ndefault-timeout=5000\\n'}\n\ndef safe_path(home,relative):\n    p=Path(relative)\n    require(not p.is_absolute() and '..' not in p.parts,'Ruta fuera del perfil.')\n    dest=home/p\n    for x in (dest,*[q for q in dest.parents if q!=home and home in q.parents]):\n        require(not x.is_symlink(),'Enlace simbólico no gestionado: '+str(x))\n    require(not dest.exists() or dest.is_file(),'No es archivo regular: '+str(dest))\n    if dest.exists(): require(dest.stat().st_size <= (32*1024*1024 if relative.startswith('.local/state/') else 2*1024*1024),'Archivo de configuración excede el límite.')\n    return dest\n\ndef private_dir(home,relative):\n    p=home/relative\n    for x in (p,*[q for q in p.parents if q!=home and home in q.parents]): require(not x.is_symlink(),'Ruta de estado insegura.')\n    p.mkdir(parents=True,mode=0o700,exist_ok=True)\n    require(p.is_dir() and p.stat().st_uid==os.getuid() and not p.stat().st_mode&0o077,'Directorio de estado no privado.')\n    return p\n\ndef atomic_write(path,data,mode=0o600):\n    path.parent.mkdir(parents=True,exist_ok=True)\n    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:\n        tmp=Path(f.name)\n        try:\n            os.fchmod(f.fileno(),mode); f.write(data); f.flush(); os.fsync(f.fileno())\n        except BaseException:\n            tmp.unlink(missing_ok=True); raise\n    try: os.replace(tmp,path)\n    finally: tmp.unlink(missing_ok=True)\n\ndef read_snapshot(home,paths):\n    return {k:(base64.b64encode(p.read_bytes()).decode() if p.exists() else None) for k,p in ((k,safe_path(home,k)) for k in paths)}\n\ndef restore_snapshot(home,snap):\n    require(isinstance(snap,dict) and set(snap)==set(profile('carbon')),'Snapshot no corresponde al perfil.')\n    for k in snap: safe_path(home,k)\n    for k,v in snap.items():\n        p=safe_path(home,k)\n        if v is None: p.unlink(missing_ok=True)\n        else: atomic_write(p,base64.b64decode(v,validate=True))\n\ndef _profile_change(home,theme):\n    data=profile(theme); state=private_dir(home,'.local/state/prometeo-factory')\n    pending=safe_path(home,'.local/state/prometeo-factory/pending.json')\n    if pending.exists(): restore_snapshot(home,json.loads(pending.read_text())); pending.unlink()\n    before=read_snapshot(home,data)\n    if all(before[k]==base64.b64encode(v.encode()).decode() for k,v in data.items()): return False\n    snap=json.dumps(before,sort_keys=True).encode()\n    original=safe_path(home,'.local/state/prometeo-factory/original.json')\n    if not original.exists(): atomic_write(original,snap)\n    atomic_write(pending,snap)\n    try:\n        for k,v in data.items(): atomic_write(safe_path(home,k),v.encode())\n        atomic_write(safe_path(home,'.local/state/prometeo-factory/previous.json'),snap)\n        atomic_write(safe_path(home,'.local/state/prometeo-factory/theme'),theme.encode())\n        pending.unlink()\n    except BaseException:\n        restore_snapshot(home,before); pending.unlink(missing_ok=True); raise\n    return True\n\ndef _rollback(home,original=False):\n    state=private_dir(home,'.local/state/prometeo-factory'); pending=state/'pending.json'\n    require(not pending.is_symlink(),'Estado inseguro.')\n    if pending.exists(): restore_snapshot(home,json.loads(pending.read_text())); pending.unlink()\n    source=safe_path(home,'.local/state/prometeo-factory/'+('original.json' if original else 'previous.json'))\n    require(source.is_file(),'No hay copia de ese perfil.')\n    snap=json.loads(source.read_text()); before=read_snapshot(home,profile('carbon'))\n    atomic_write(pending,json.dumps(before).encode())\n    try:\n        restore_snapshot(home,snap); atomic_write(state/'previous.json',json.dumps(before).encode()); pending.unlink()\n    except BaseException:\n        restore_snapshot(home,before); pending.unlink(missing_ok=True); raise\n    (state/'theme').unlink(missing_ok=True)\n\ndef profile_change(home,theme):\n    state=private_dir(home,'.local/state/prometeo-factory')\n    with os.fdopen(os.open(state/'profile.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:\n        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB); return _profile_change(home,theme)\n\ndef rollback(home,original=False):\n    state=private_dir(home,'.local/state/prometeo-factory')\n    with os.fdopen(os.open(state/'profile.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:\n        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB); return _rollback(home,original)\n\ndef installed():\n    r=subprocess.run(['/usr/bin/dpkg-query','-W','-f=${Package}\\t${db:Status-Status}\\n'],check=True,text=True,stdout=subprocess.PIPE)\n    return {line.split('\\t')[0] for line in r.stdout.splitlines() if line.endswith('\\tinstalled')}\n\ndef inventory(home):\n    present=installed(); manual=set(run('/usr/bin/apt-mark','showmanual',capture=True).splitlines())\n    rows=[{'package':p,'manual':p in manual,'reason':CATALOG.get(p,'NO CLASIFICADO'),'managed':p in CATALOG} for p in sorted(present)]\n    state=private_dir(home,'.local/state/prometeo-factory')\n    out=state/'inventory.json'; atomic_write(out,json.dumps({'scope':'APT only','packages':rows},ensure_ascii=False,indent=2).encode())\n    print(f'APT: {len(present)} instalados, {len(manual)} manuales, {len(present & set(CATALOG))} del catálogo.\\nInventario local: {out}\\nNo se eliminan paquetes automáticamente.')\n\ndef host_check():\n    require(os.geteuid()!=0,'Ejecutar sin sudo. El programa pide privilegios sólo al necesitarlos.')\n    release=Path('/etc/os-release').read_text().splitlines()\n    require('ID=debian' in release and 'VERSION_ID=\"13\"' in release,'Este candidato admite Debian 13 como sistema anfitrión.')\n    require(platform.machine()=='x86_64','Este candidato fabrica imágenes amd64. Otra arquitectura requiere validación.')\n\nAPT_OPTIONS=['-o','Acquire::Check-Valid-Until=true','-o','Acquire::Check-Date=true','-o','APT::Get::AllowUnauthenticated=false','-o','Acquire::AllowInsecureRepositories=false','-o','Acquire::AllowDowngradeToInsecureRepositories=false','-o','Acquire::Retries=3','-o','DPkg::Lock::Timeout=120']\n\ndef apt_install(packages):\n    require(all(p in CATALOG or p=='util-linux' for p in packages),'Paquete no autorizado por catálogo.')\n    if packages:\n        run('sudo','/usr/bin/apt-get',*APT_OPTIONS,'-o','APT::Update::Error-Mode=any','update')\n        run('sudo','/usr/bin/apt-get',*APT_OPTIONS,'--no-remove','-y','install',*packages)\n\ndef dependencies():\n    needed={'curl':'curl','gpg':'gnupg','xorriso':'xorriso','udisksctl':'udisks2','lsblk':'util-linux'}\n    missing=sorted({p for c,p in needed.items() if not shutil.which(c)})\n    if missing:\n        print('Instalación necesaria de paquetes oficiales: '+', '.join(missing))\n        require(input('¿Autorizar APT? [s/N] ').strip().lower()=='s','Cancelado.')\n        apt_install(missing)\n    require(all(shutil.which(x) for x in needed),'Dependencias incompletas.')\n\ndef receipt(cache,iso,digest,original,expected):\n    data={'version':VERSION,'iso':iso.name,'sha512':digest,'source':original.name,'source_sha512':expected,'structural':True,'vm_install':False,'usb_readback':False}\n    atomic_write(cache/'image.json',json.dumps(data,indent=2).encode()); return data\n\ndef prepare():\n    host_check(); dependencies(); cache=private_dir(Path.home(),'.cache/prometeo-factory')\n    with os.fdopen(os.open(cache/'factory.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:\n        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)\n        say('[1/3] Autenticar ISO oficial Debian'); original,expected=get_iso(cache)\n        say('[2/3] Construir imagen y verificar contenido'); iso,digest=build(original,expected,cache)\n        receipt(cache,iso,digest,original,expected)\n    say('[3/3] Imagen local verificada estructuralmente: '+str(iso))\n    say('CANDIDATO: no validado todavía en instalación integral VM. No se escribió ningún dispositivo.')\n    return iso,digest\n\ndef disklist():\n    return json.loads(run('/usr/bin/lsblk','--json','--bytes','--output','NAME,PATH,TYPE,TRAN,RM,RO,SIZE,MODEL,SERIAL,MOUNTPOINTS',capture=True))['blockdevices']\n\ndef usb_disks(disks):\n    return [d for d in disks if d.get('type')=='disk' and d.get('tran')=='usb']\n\ndef choose_usb(disks):\n    # First release deliberately restricted to the known installer brand, not the backup.\n    all_usb=usb_disks(disks); require(len(all_usb)==1,'Conectá únicamente el USB instalador; el respaldo debe estar desconectado.')\n    d=all_usb[0]; model=(d.get('model') or '').strip(); serial=(d.get('serial') or '').strip()\n    require(re.fullmatch(r'/dev/sd[a-z]+',d.get('path','')) and not d.get('ro') and serial,'Identidad USB incompleta.')\n    require(re.search(r'VERBATIM|STORE\\s*N\\s*GO',model,re.I) is not None,'R1 sólo admite el instalador Verbatim/STORE N GO conocido; no se toca otro disco.')\n    return d\n\ndef nodes(d):\n    yield d\n    for child in d.get('children',[]): yield from nodes(child)\n\ndef mounts(d): return [x for x in (d.get('mountpoints') or []) if x]\n\ndef check_tree(d,allowed=()):\n    for n in nodes(d):\n        require(n['type'] in ('disk','part'),'Dispositivo ocupado por otra capa.')\n        h=Path('/sys/class/block')/n['name']/'holders'; require(h.is_dir() and not any(h.iterdir()),'Dispositivo con holders activos.')\n        require(all(any(m.startswith(a) for a in allowed) for m in mounts(n)),'Montaje activo no autorizado.')\n        for line in Path('/proc/swaps').read_text().splitlines()[1:]: require(os.path.realpath(line.split()[0])!=os.path.realpath(n['path']),'Dispositivo usado como swap.')\n\ndef seq(d): return int((Path('/sys/class/block')/d['name']/'diskseq').read_text())\n\ndef same_usb(path,serial,sequence):\n    d=choose_usb(disklist()); require(d['path']==path and (d['serial'] or '').strip()==serial and seq(d)==sequence,'Cambió la identidad del USB.'); return d\n\ndef ioctl_u64(fd,cmd):\n    a=array.array('Q',[0]); fcntl.ioctl(fd,cmd,a,True); return a[0]\n\ndef writer(path,serial,sequence,source,expected):\n    require(os.geteuid()==0 and re.fullmatch(r'[0-9a-f]{128}',expected),'Operación privilegiada inválida.')\n    d=same_usb(path,serial,sequence); check_tree(d)\n    with os.fdopen(os.open(source,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),'rb') as src:\n        st=os.fstat(src.fileno()); size=st.st_size\n        require(stat.S_ISREG(st.st_mode) and size>0 and size%512==0 and digest_stream(src)==expected,'Imagen alterada o inválida.')\n        src.seek(0); check_tree(same_usb(path,serial,sequence))\n        fd=os.open(path,os.O_RDWR|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC)\n        try:\n            require(stat.S_ISBLK(os.fstat(fd).st_mode) and ioctl_u64(fd,BLKGETDISKSEQ)==sequence and ioctl_u64(fd,BLKGETSIZE64)>=size,'Destino no coincide o es pequeño.')\n            total=0; h=hashlib.sha512(); last=0; started=time.monotonic()\n            while total<size:\n                b=src.read(min(CHUNK,size-total)); require(b,'Imagen truncada.'); h.update(b); view=memoryview(b)\n                while view:\n                    n=os.write(fd,view); require(n>0,'Escritura incompleta.'); view=view[n:]\n                total+=len(b)\n                if time.monotonic()-last>=1 or total==size: say(transfer_status('Grabación',total,size,started)); last=time.monotonic()\n            require(h.hexdigest()==expected,'Imagen cambió durante escritura. NO usar USB.')\n            os.fsync(fd); fcntl.ioctl(fd,BLKFLSBUF,0); os.lseek(fd,0,os.SEEK_SET)\n            started=time.monotonic()\n            with os.fdopen(os.dup(fd),'rb',buffering=0) as dst: require(digest_stream(dst,size,lambda n:say(transfer_status('Lectura',n,size,started)))==expected,'Lectura no coincide. NO usar USB.')\n        finally: os.close(fd)\n\ndef write_usb(selected=None):\n    host_check(); cache=private_dir(Path.home(),'.cache/prometeo-factory')\n    r=json.loads((cache/'image.json').read_text()); require(r.get('version')==VERSION and r.get('iso')=='prometeo-factory.iso' and r.get('structural') is True,'Primero preparar imagen.')\n    iso=cache/r['iso']; require(verify_file(iso,r['sha512']),'Imagen alterada.')\n    d=choose_usb(disklist()); s=(d['serial'] or '').strip(); sequence=seq(d); path=d['path']\n    require(selected is None or selected == (path,s,sequence),'Cambió el USB seleccionado. Volvé a seleccionar.')\n    print(f'USB: {path} | {d[\"model\"]} | {int(d[\"size\"])/1e9:.2f} GB | serial {s}\\nSe borrará únicamente este USB. Desconectá todo respaldo.\\nLa imagen es candidata; falta la prueba integral de arranque e instalación.')\n    require(int(d['size'])>=iso.stat().st_size,'USB demasiado pequeño.')\n    require(input('Para autorizar este USB candidato, escribí BORRAR '+path+': ').strip()=='BORRAR '+path,'Cancelado.')\n    user=pwd.getpwuid(os.getuid()).pw_name; allowed=(f'/media/{user}/',f'/run/media/{user}/')\n    check_tree(same_usb(path,s,sequence),allowed)\n    for n in reversed(list(nodes(d))):\n        if mounts(n): run('udisksctl','unmount','-b',n['path'])\n    check_tree(same_usb(path,s,sequence)); run('sudo','-v')\n    subprocess.run(['sudo','/usr/bin/python3','-I','-','--root-write',path,s,str(sequence),str(iso),r['sha512']],input=Path(__file__).read_bytes(),check=True)\n    r['usb_readback']=True; atomic_write(cache/'image.json',json.dumps(r,indent=2).encode()); print('USB grabado y lectura verificada. No equivale a instalación VM aprobada.')\n\ndef menu():\n    home=Path.home()\n    while True:\n        if sys.stdout.isatty(): print('\\033[2J\\033[H',end='')\n        print('\\n  /\\\\   P R O M E T E O\\n /__\\\\  SYSTEM FACTORY  |  '+VERSION+'\\n'+'='*48)\n        print('1  Preparar pendrive completo (candidato)\\n2  Construir ISO solamente / sin grabar\\n3  Cambiar tema / dotfiles (copia de seguridad)\\n4  Volver al perfil anterior\\n5  Restaurar dotfiles originales\\n6  Inventario de programas APT\\n7  Bóveda local KeePassXC\\n8  Instalar acceso local a Prometeo\\n9  Pruebas internas\\n10 Aplicar perfil completo y aplicaciones\\n0  Salir\\n')\n        choice=input('PROMETEO > ').strip()\n        if choice=='0': return\n        try:\n            if choice=='1': prepare(); write_usb()\n            elif choice=='2': prepare()\n            elif choice=='3':\n                print('Temas: '+', '.join(THEMES)); theme=input('Tema: ').strip(); require(theme in THEMES,'Tema desconocido.')\n                print('Modifica sólo: '+', '.join(profile(theme)))\n                require(input('Aplicar y guardar copia [s/N]? ').lower()=='s','Cancelado.')\n                missing=sorted(set(CATALOG)-installed()); print('Paquetes del catálogo ausentes: '+(', '.join(missing) or 'ninguno'))\n                profile_change(home,theme); print('Perfil escrito; cerrá y reabrí la sesión o recargá el escritorio. No se instalaron paquetes en este paso.')\n            elif choice in ('4','5'):\n                require(input('Restaurar archivos gestionados [s/N]? ').lower()=='s','Cancelado.'); rollback(home,choice=='5'); print('Configuración restaurada.')\n            elif choice=='6': inventory(home)\n            elif choice=='7': require(shutil.which('keepassxc'),'KeePassXC no instalado.'); subprocess.Popen(['keepassxc'],start_new_session=True)\n            elif choice=='8':\n                dest=safe_path(home,'.local/bin/prometeo'); desktop=safe_path(home,'.local/share/applications/prometeo-factory.desktop')\n                if dest.exists() and dest.read_bytes()!=Path(__file__).read_bytes(): require(input('Existe otro Prometeo. Guardar copia y sustituir [s/N]? ').lower()=='s','Cancelado.'); state=private_dir(home,'.local/state/prometeo-factory'); atomic_write(state/('previous-program-'+hashlib.sha256(dest.read_bytes()).hexdigest()),dest.read_bytes(),0o700)\n                atomic_write(dest,Path(__file__).read_bytes(),0o700); atomic_write(desktop,DESKTOP.replace('Exec=prometeo','Exec='+str(dest)).encode(),0o600); print('Acceso instalado. Conserva otros servicios y datos.')\n            elif choice=='9': selftest()\n            elif choice=='10':\n                host_check(); theme=input('Tema (carbon / amber / paper): ').strip(); require(theme in THEMES,'Tema desconocido.')\n                missing=sorted(set(CATALOG)-installed()); print('Paquetes a instalar: '+(', '.join(missing) or 'ninguno'))\n                print('Archivos a gestionar: '+', '.join(profile(theme)))\n                require(input('Aplicar paquetes y perfil [s/N]? ').lower()=='s','Cancelado.')\n                apt_install(missing); require(not set(CATALOG)-installed(),'Catálogo incompleto.'); profile_change(home,theme); inventory(home)\n            else: print('Opción desconocida.')\n        except (Exception,KeyboardInterrupt) as e: print('\\nDETENIDO: '+str(e or 'cancelado')+'\\nNo se declara éxito. Si empezó una grabación interrumpida, no uses ese USB.')\n        input('\\nEnter para volver al menú. ')\n\ndef selftest():\n    class Tests(unittest.TestCase):\n        def test_preseed_guards(self):\n            self.assertIn('partman-auto/method string crypto',PRESEED)\n            for field in ('partman-auto/disk','partman/confirm','partman-lvm/confirm','partman-partitioning/confirm','device_remove_lvm','device_remove_md','passwd/user-password','passphrase','preseed/early_command'):\n                self.assertNotIn(field,PRESEED)\n        def test_payload(self):\n            with tempfile.TemporaryDirectory() as t:\n                p=Path(t); files=payload(p)\n                self.assertEqual((p/'Prometeo.py').read_bytes(),Path(__file__).read_bytes())\n                subprocess.run(['sha256sum','-c','PAYLOAD.sha256'],cwd=p,check=True,stdout=subprocess.DEVNULL)\n                subprocess.run(['sh','-n',str(p/'late.sh')],check=True)\n                self.assertNotIn('github',LATE.lower()); self.assertNotIn('curl',LATE.lower())\n        def test_initrd(self):\n            with tempfile.TemporaryDirectory() as t:\n                a=Path(t)/'original'; b=Path(t)/'derived'; a.write_bytes(gzip.compress(newc({'original':b'abc'}),mtime=0)); seeded_initrd(a,b,PRESEED.encode()); self.assertTrue(gzip.decompress(b.read_bytes()).endswith(newc({'preseed.cfg':PRESEED.encode()})))\n        def test_profiles(self):\n            for t in THEMES:\n                data=profile(t); self.assertEqual(set(data),set(profile('amber'))); self.assertEqual(len(data),8); json.loads(data['.config/waybar/config']); self.assertIn('swayidle',data['.config/sway/config']); self.assertIn('prometeo',data['.config/i3/config'])\n            self.assertNotEqual(profile('amber'),profile('paper'))\n        def test_rollback(self):\n            with tempfile.TemporaryDirectory() as t:\n                home=Path(t); p=home/'.config/sway/config'; p.parent.mkdir(parents=True); p.write_text('old'); (home/'document').write_text('keep'); self.assertTrue(profile_change(home,'carbon')); self.assertFalse(profile_change(home,'carbon')); profile_change(home,'paper'); rollback(home); self.assertEqual(p.read_text(),profile('carbon')['.config/sway/config']); rollback(home,True); self.assertEqual(p.read_text(),'old'); self.assertFalse((home/'.config/foot/foot.ini').exists()); self.assertEqual((home/'document').read_text(),'keep')\n        def test_symlink(self):\n            with tempfile.TemporaryDirectory() as t:\n                home=Path(t); (home/'.config').symlink_to('/tmp'); self.assertRaises(RuntimeError,profile_change,home,'carbon')\n        def test_pending(self):\n            with tempfile.TemporaryDirectory() as t:\n                h=Path(t); profile_change(h,'carbon'); state=h/'.local/state/prometeo-factory'; atomic_write(state/'pending.json',json.dumps(read_snapshot(h,profile('carbon'))).encode()); (h/'.config/sway/config').write_text('interrupted'); self.assertFalse(profile_change(h,'carbon')); self.assertEqual((h/'.config/sway/config').read_text(),profile('carbon')['.config/sway/config'])\n        def test_usb(self):\n            good={'type':'disk','tran':'usb','path':'/dev/sdb','serial':'123','model':'STORE N GO','ro':False}; self.assertEqual(choose_usb([good]),good)\n            for bad in ([],[good,good],[dict(good,model='PS3')],[dict(good,ro=True)],[dict(good,serial='')],[dict(good,tran='nvme')],[dict(good,path='/dev/nvme0n1')]): self.assertRaises(RuntimeError,choose_usb,bad)\n        def test_manifest(self):\n            with tempfile.TemporaryDirectory() as t:\n                p=Path(t); (p/'SHA512SUMS').write_text('a'*128+'  debian-13.8.0-amd64-netinst.iso\\n'); self.assertEqual(signed_image(p)[1],'a'*128); (p/'SHA512SUMS').write_text('a'*128+'  debian-12.0.0-amd64-netinst.iso\\n'); self.assertRaises(RuntimeError,signed_image,p)\n        def test_cpio_real(self):\n            if not shutil.which('cpio'): self.skipTest('cpio no disponible')\n            with tempfile.TemporaryDirectory() as t:\n                data=b'preseed\\n'; r=subprocess.run(['cpio','-id','--quiet','--no-absolute-filenames'],cwd=t,input=newc({'preseed.cfg':data}),capture_output=True,check=True); self.assertEqual((Path(t)/'preseed.cfg').read_bytes(),data)\n        def test_write_guard(self):\n            from unittest.mock import patch\n            with patch(__name__+'.same_usb',side_effect=RuntimeError('cambio de identidad')), patch(__name__+'.os.geteuid',return_value=0), patch(__name__+'.os.open') as op:\n                self.assertRaises(RuntimeError,writer,'/dev/sdb','serial',1,'/tmp/iso','a'*128); op.assert_not_called()\n        def test_profile_lock(self):\n            with tempfile.TemporaryDirectory() as t:\n                home=Path(t); state=private_dir(home,'.local/state/prometeo-factory')\n                with open(state/'profile.lock','a') as f:\n                    fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); self.assertRaises(BlockingIOError,profile_change,home,'carbon')\n        def test_failed_transaction(self):\n            from unittest.mock import patch\n            with tempfile.TemporaryDirectory() as t:\n                home=Path(t); profile_change(home,'amber'); before=read_snapshot(home,profile('amber')); write=atomic_write; failed=False\n                def injected(path,data,mode=0o600):\n                    nonlocal failed\n                    if path.name=='foot.ini' and not failed: failed=True; raise OSError('synthetic disk failure')\n                    return write(path,data,mode)\n                with patch(__name__+'.atomic_write',side_effect=injected): self.assertRaises(OSError,profile_change,home,'paper')\n                self.assertEqual(before,read_snapshot(home,profile('amber')))\n        def test_no_remote_execution(self):\n            self.assertNotIn('github',PRESEED.lower()); self.assertNotIn('github',LATE.lower())\n            self.assertIn('pkgsel/include string '+' '.join(CATALOG),PRESEED)\n            self.assertIn('in-target /usr/local/bin/prometeo --check-base',LATE)\n        def test_invalid_snapshot(self):\n            with tempfile.TemporaryDirectory() as t: self.assertRaises(RuntimeError,restore_snapshot,Path(t),{'../../secret':None})\n        def test_corrupt_image(self):\n            with tempfile.TemporaryDirectory() as t:\n                p=Path(t)/'test.iso'; p.write_bytes(b'original'); expected=hashlib.sha512(p.read_bytes()).hexdigest(); self.assertTrue(verify_file(p,expected)); p.write_bytes(b'changed'); self.assertFalse(verify_file(p,expected))\n        def test_short_read(self):\n            import io\n            self.assertRaises(RuntimeError,digest_stream,io.BytesIO(b'abc'),5)\n            self.assertEqual(digest_stream(io.BytesIO(b'abc')),hashlib.sha512(b'abc').hexdigest())\n    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)); require(result.wasSuccessful(),'Pruebas fallidas.')\n\ndef main():\n    if len(sys.argv)==7 and sys.argv[1]=='--root-write': writer(sys.argv[2],sys.argv[3],int(sys.argv[4]),sys.argv[5],sys.argv[6]); return\n    if sys.argv[1:]==['--self-test']: selftest(); return\n    if sys.argv[1:]==['--check-base']:\n        missing=sorted(set(CATALOG)-installed()); require(not missing,'Paquetes base faltantes: '+', '.join(missing)); return\n    require(os.geteuid()!=0,'No ejecutar menú como root.')\n    if sys.argv[1:]==['--seed']: profile_change(Path.home(),'carbon'); return\n    if sys.argv[1:]==[]: menu(); return\n    raise RuntimeError('Argumento no admitido.')\n\n# R2: two stage UI, no external account or browser.\nVERSION = 'factory-r2.0.0'\n\n\ndef factory_targets(disks):\n    \"\"\"List all visible USBs; only the previously designated installer is eligible.\"\"\"\n    candidates = usb_disks(disks)\n    result = []\n    for d in candidates:\n        try:\n            choose_usb([d])\n            reason = '' if len(candidates) == 1 else 'Desconectar los otros USB, incluido el respaldo.'\n        except RuntimeError as exc:\n            reason = str(exc)\n        result.append((d, reason))\n    return result\n\n\ndef stage_mode(source, base_marker):\n    return 'desktop' if Path(source).resolve() == Path('/usr/local/bin/prometeo') and base_marker else 'factory'\n\n\ndef transfer_status(label,done,total,started):\n    elapsed=max(time.monotonic()-started,0.001)\n    rate=done/elapsed\n    eta=(total-done)/rate if rate else None\n    count=min(24,done*24//max(total,1))\n    bar='#'*count+'.'*(24-count)\n    return f'{label} [{bar}] {done*100//max(total,1)}% | {rate/1048576:.1f} MiB/s | {elapsed:.0f}s | ETA '+(f'{eta:.0f}s' if eta is not None else '?')\n\n\ndef banner(stage):\n    if sys.stdout.isatty():\n        print('\\033[2J\\033[H\\033[38;5;114m', end='')\n    print('       (  )\\n      (    )\\n       )  (\\n      /____\\\\    P R O M E T E O\\n        ||      '+stage+' / '+VERSION+'\\n'+'='*48)\n    if sys.stdout.isatty(): print('\\033[0m', end='')\n\n\ndef factory_menu():\n    host_check()\n    while True:\n        banner('USB FACTORY')\n        rows = factory_targets(disklist())\n        print('Dispositivos USB detectados. Disco interno excluido.\\n')\n        for i, (d, reason) in enumerate(rows, 1):\n            # Avoid printing control characters from device-provided metadata.\n            model = ''.join(c for c in str(d.get('model') or 'USB') if c.isprintable())\n            print(f'{i:2}  {model} | {int(d.get(\"size\") or 0)/1e9:.2f} GB | {d.get(\"path\")}'+(' [BLOQUEADO: '+reason+']' if reason else ' [INSTALADOR]'))\n        print('\\nR Actualizar lista   Q Salir')\n        choice = input('Seleccionar USB (número + Enter): ').strip().lower()\n        if choice == 'q': return\n        if choice == 'r' or not choice: continue\n        try:\n            require(choice.isdecimal() and 1 <= int(choice) <= len(rows), 'Selección inválida.')\n            selected, reason = rows[int(choice)-1]\n            require(not reason, reason)\n            path=selected['path']; serial=selected['serial'].strip(); sequence=seq(selected)\n            # Read-only construction first. The writer still needs explicit exact-disk consent.\n            start=time.monotonic()\n            say('Construcción y verificación. La velocidad de descarga depende de tu conexión; ETA global todavía desconocida.')\n            prepare()\n            same_usb(path,serial,sequence)\n            write_usb((path,serial,sequence))\n            say(f'Proceso de fabricación: {(time.monotonic()-start)/60:.1f} min. USB candidato, no instalación integral certificada.')\n            return\n        except (Exception, KeyboardInterrupt) as exc:\n            print('DETENIDO: '+str(exc or 'cancelado')+'\\nSi la grabación se interrumpió, no arrancar desde ese medio.')\n            input('Enter para volver a detectar USB. ')\n\n\n# The same program is installed from the ISO. i3/Sway are distinct sessions;\n# conventional LXDE is a fallback, not an isolated guest account.\n_DESKTOPS = {\n    '1': ('HACKER / ligero', 'i3', 'amber', '/usr/share/xsessions/i3.desktop'),\n    '2': ('STUDIO / mosaicos', 'Sway', 'carbon', '/usr/share/wayland-sessions/sway.desktop'),\n    '3': ('CLASICO / escritorio convencional', 'LXDE', None, '/usr/share/xsessions/LXDE.desktop'),\n}\n\n\ndef desktop_menu():\n    home=Path.home()\n    while True:\n        banner('DESKTOPS')\n        for k,(name, session, theme, path) in _DESKTOPS.items():\n            print(k+'  '+name+'  ['+('disponible' if Path(path).is_file() else 'no verificado')+']')\n        print('4  PAPER / tema claro para i3 o Sway\\n0  Salir')\n        choice=input('PROMETEO > ').strip()\n        if choice=='0': return\n        try:\n            if choice=='4':\n                require(input('Aplicar tema claro con copia de seguridad [s/N]? ').lower()=='s','Cancelado.')\n                profile_change(home,'paper'); print('Tema aplicado. Recargá el escritorio o volvé a iniciar sesión.')\n            else:\n                require(choice in _DESKTOPS,'Opción inválida.')\n                name, session, theme, path=_DESKTOPS[choice]\n                require(Path(path).is_file(),'Sesión no instalada o no verificada. No se modificó nada.')\n                if theme:\n                    require(input('Aplicar perfil con copia de seguridad [s/N]? ').lower()=='s','Cancelado.')\n                    profile_change(home,theme)\n                print('Perfil preparado: '+session+'. Si querés cambiar de entorno, cerrá la sesión y elegí '+session+' en el selector de inicio de sesión. No requiere reinstalar Debian.')\n                if session=='LXDE': print('No es una cuenta de invitado: tus archivos siguen accesibles. Usá otra cuenta sin privilegios para prestar el equipo.')\n        except (Exception,KeyboardInterrupt) as exc: print('DETENIDO: '+str(exc or 'cancelado'))\n        input('Enter para volver. ')\n\n\n_r1_profile=profile\n\ndef profile(theme):\n    result=_r1_profile(theme)\n    result['.config/i3/config'] += '\\nexec --no-startup-id xterm -e /usr/local/bin/prometeo --welcome\\n'\n    result['.config/sway/config'] += '\\nexec foot -e /usr/local/bin/prometeo --welcome\\n'\n    return result\n\n\nLATE += '''\nmkdir -p /target/etc/xdg/autostart\ncat > /target/etc/xdg/autostart/prometeo-welcome.desktop <<'EOF'\n[Desktop Entry]\nType=Application\nName=Prometeo\nExec=/usr/local/bin/prometeo --welcome\nTerminal=true\nOnlyShowIn=LXDE;\nEOF\n'''\n\n\ndef welcome():\n    # First login only. A failed launch before the marker write remains retryable.\n    require(os.geteuid()!=0,'Abrir como usuario normal.')\n    if stage_mode(__file__,Path('/var/lib/prometeo/base-stage').is_file())!='desktop': return\n    state=private_dir(Path.home(),'.local/state/prometeo-factory')\n    flag=state/'welcome-r2'\n    if flag.exists(): return\n    atomic_write(flag,b'opened\\n')\n    desktop_menu()\n\n\n_r1_main=main\n\ndef main():\n    if sys.argv[1:]==['--welcome']: return welcome()\n    if sys.argv[1:]==['--factory']: return factory_menu()\n    if sys.argv[1:]==[]:\n        require(os.geteuid()!=0,'No ejecutar como root.')\n        return desktop_menu() if stage_mode(__file__,Path('/var/lib/prometeo/base-stage').is_file())=='desktop' else factory_menu()\n    return _r1_main()\n\n\nif __name__=='__main__':\n    try: main()\n    except (Exception,KeyboardInterrupt) as exc: print('DETENIDO: '+str(exc or 'cancelado'),file=sys.stderr); sys.exit(1)\n","factory.py":"#!/usr/bin/env python3\n\"\"\"R3 derived netinst candidate. Only builds ISO files; cannot write block devices.\"\"\"\nimport argparse, fcntl, hashlib, importlib.util, json, os, re, shutil, sys\nfrom pathlib import Path\nHERE=Path(__file__).resolve().parent\ndef load_r2():\n    spec=importlib.util.spec_from_file_location('r2_factory',HERE/'factory-r2.py')\n    r=importlib.util.module_from_spec(spec); sys.modules[spec.name]=r; spec.loader.exec_module(r); return r\n\nFIRST_LOGIN='''#!/usr/bin/python3\nimport os, pathlib, shutil, subprocess, time\nif os.geteuid()==0: raise SystemExit(0)\nhome=pathlib.Path.home(); state=home/'.local/state/prometeo-first-login'\ntry:\n    state.mkdir(mode=0o700,parents=True,exist_ok=True)\n    if state.is_symlink() or (state/'started').exists(): raise SystemExit(0)\n    terminal=shutil.which('x-terminal-emulator')\n    if terminal:\n        proc=subprocess.Popen([terminal,'-e','/usr/local/bin/prometeo'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)\n        time.sleep(.5)\n        if proc.poll() in (None,0): (state/'started').touch(mode=0o600,exist_ok=True)\nexcept OSError: pass\n'''\nAUTOSTART='''[Desktop Entry]\nType=Application\nName=Prometeo primera sesión\nExec=/usr/local/bin/prometeo-first-login\nTerminal=false\n'''\ndef configure(r,launcher):\n    launcher=Path(launcher)\n    if not launcher.is_file() or launcher.is_symlink(): raise ValueError('launcher source not regular')\n    data=launcher.read_bytes()\n    compile(data,'candidate','exec')\n    # Preserve R2's guided disk/password policy. Netinst still requires network.\n    assert 'partman-auto/method string crypto' in r.PRESEED and 'partman-auto/disk' not in r.PRESEED\n    assert 'passwd/user-password' not in r.PRESEED\n    # Base remains LXDE, rather than choosing i3 before its real session is verified.\n    start=r.LATE.index('# Set the X11 session')\n    end=r.LATE.index('# Set firewall',start)\n    late=r.LATE[:start]+r.LATE[end:]+'''\n# Install packaged candidate after original base checks; preserve R2 as separate tool.\nmv /target/usr/local/bin/prometeo /target/usr/local/bin/prometeo-factory-base\ninstall -m 0755 \"$src/launcher.py\" /target/usr/local/bin/prometeo\ninstall -m 0755 \"$src/ops.py\" /target/usr/local/bin/prometeo-rescate\ninstall -m 0755 \"$src/first-login.py\" /target/usr/local/bin/prometeo-first-login\nmkdir -p /target/etc/xdg/autostart\ninstall -m 0644 \"$src/first-login.desktop\" /target/etc/xdg/autostart/prometeo-first-login.desktop\nin-target /usr/local/bin/prometeo --healthcheck\n'''\n    # Original R2 payload verifier checks PAYLOAD.sha256 before any target copy.\n    def payload(folder):\n        files={'Prometeo.py':(HERE/'factory-r2.py').read_bytes(),'preseed.cfg':r.PRESEED.encode(),'late.sh':late.encode(),'prometeo.desktop':r.DESKTOP.encode(),'launcher.py':data,'ops.py':(HERE/'ops.py').read_bytes(),'first-login.py':FIRST_LOGIN.encode(),'first-login.desktop':AUTOSTART.encode()}\n        files['PAYLOAD.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\\n' for k,v in files.items()).encode()\n        for k,v in files.items(): (folder/k).write_bytes(v)\n        return files\n    r.payload=payload; r.VERSION='factory-r3-candidate'\n    return r\ndef main():\n    p=argparse.ArgumentParser(); p.add_argument('action',choices=['prepare','payload-test']); p.add_argument('--launcher',required=True); a=p.parse_args()\n    r=configure(load_r2(),a.launcher)\n    if a.action=='payload-test':\n        import tempfile,subprocess\n        with tempfile.TemporaryDirectory() as d:\n            folder=Path(d); files=r.payload(folder)\n            subprocess.run(['sha256sum','-c','PAYLOAD.sha256'],cwd=folder,check=True)\n            subprocess.run(['sh','-n',str(folder/'late.sh')],check=True)\n            assert b'launcher.py' in files['late.sh'] and b'--healthcheck' in files['late.sh']\n        return\n    if os.geteuid()==0: raise ValueError('run without sudo')\n    r.host_check(); r.dependencies()\n    cache=r.private_dir(Path.home(),'.cache/prometeo-factory-r3')\n    with os.fdopen(os.open(cache/'factory.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'a') as lock:\n        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)\n        original,expected=r.get_iso(cache); iso,digest=r.build(original,expected,cache)\n        r.receipt(cache,iso,digest,original,expected)\n    print('CANDIDATO LOCAL:',iso,'SHA512:',digest,'No USB written; installation not certified.')\nif __name__=='__main__': main()\n"}
BUNDLE_SHA = {"ops.py":"843771029d827a4d74344683977489de014cf0403082a9cf6630b1ff8f0a7218","profiles.py":"dea0acde94278b667dc8ffc22b85f843ea457a16a08844c76a33298d3583766a","factory-r2.py":"997da983850673bdce42578dff0b31760adde8ec67fb219dcb525e7536b056cb","factory.py":"40640700311593c34089efabc843aa5e59db37604d4ec471fe6492989dc88909"}

# Candidate V2: local modules are embedded as immutable source data at assembly.
import math
import contextlib
import unicodedata
import datetime as dt
import argparse

def verify_bundle():
    require(set(BUNDLE)==set(BUNDLE_SHA),'bundle mismatch')
    for name,data in BUNDLE.items():
        require(re.fullmatch(r'[a-zA-Z0-9_.-]+',name) and digest(data.encode())==BUNDLE_SHA[name],'bundle integrity: '+name)
        compile(data,name,'exec')
    return True

def module_call(name,args):
    verify_bundle()
    require(name in ('profiles.py','ops.py','factory.py'),'unknown local module')
    with tempfile.TemporaryDirectory(prefix='prometeo-module-') as d:
        folder=Path(d)
        for file,source in BUNDLE.items(): (folder/file).write_text(source,encoding='utf-8')
        # No remote execution. These sources were packaged into the verified launcher.
        if name=='factory.py': args=[*args,'--launcher',str(Path(__file__).resolve())]
        return subprocess.run(['/usr/bin/python3','-I',str(folder/name),*args],check=False).returncode

def candidate_health(data):
    with tempfile.TemporaryDirectory(prefix='prometeo-health-') as d:
        p=Path(d)/'candidate.py'; p.write_bytes(data)
        env={'HOME':d,'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','TERM':'dumb','PYTHONDONTWRITEBYTECODE':'1'}
        try:
            result=subprocess.run(['/usr/bin/python3','-I',str(p),'--healthcheck'],cwd=d,env=env,stdin=subprocess.DEVNULL,capture_output=True,timeout=12)
            return result.returncode==0 and result.stdout==b'PROMETEO_HEALTH_OK\n'
        except (OSError,subprocess.TimeoutExpired): return False

def local_store(home):
    state=safe_dir(home,'.local/state/prometeo-launcher')
    dest=location(home)
    return Store(dest,state)

def install_v2(home,data,consent):
    verify_bundle(); store=local_store(home); dest=store.dest
    rescue=dest.with_name('prometeo-rescate'); rescue_data=BUNDLE['ops.py'].encode()
    if os.path.lexists(rescue): require(regular(rescue)==rescue_data,'existing rescue differs; leave untouched')
    existing=regular(dest) if os.path.lexists(dest) else None
    if existing is not None and existing!=data: require(consent(),'cancelled')
    require(candidate_health(data),'launcher healthcheck failed')
    with store.locked():
        require(not os.path.lexists(store.journal),'pending transaction; use prometeo-rescate')
        if not os.path.lexists(rescue): atomic(rescue,rescue_data,0o700)
        else: require(regular(rescue)==rescue_data,'rescue changed')
        if existing is None:
            require(not os.path.lexists(dest),'launcher appeared during install')
            atomic(dest,data,0o700); require(regular(dest)==data,'readback mismatch'); return dest
        require(regular(dest)==existing,'launcher changed during install')
    if existing!=data: store.activate(data,digest(existing),candidate_health,lambda:True)
    return dest

def fetch(path,limit=262144,deadline=None):
    require(re.fullmatch(r'(main|[0-9a-f]{40})/linux/launcher/[a-zA-Z0-9_.-]+',path),'outside release channel')
    seconds=15 if deadline is None else min(15,deadline-time.monotonic())
    require(seconds>=1,'consultation timed out')
    with tempfile.TemporaryDirectory(prefix='prometeo-fetch-') as d:
        target=Path(d)/'response'
        cmd=['/usr/bin/curl','-q','--silent','--show-error','--fail','--proto','=https','--connect-timeout','5','--max-time',str(seconds),'--max-filesize',str(limit),'--output',str(target),'--write-out','%{http_code}',CHANNEL+path]
        result=subprocess.run(cmd,capture_output=True,stdin=subprocess.DEVNULL,timeout=seconds+1)
        require(result.returncode==0 and result.stdout==b'200','HTTPS request failed or redirected')
        return regular(target,limit)

def update(home):
    deadline=time.monotonic()+20
    store=local_store(home); cache=store.state/'catalog.json'
    try:
        data=fetch('main/'+PATH+'/status.json',deadline=deadline); lines=news(data)
        atomic(cache,data); print('\n'.join(lines))
    except Exception as e:
        print('Sin consulta actual: '+visible(e))
        if cache.exists(): print('COPIA LOCAL, NO ACTUALIZADA\n'+'\n'.join(news(regular(cache,262144,True))))
        return
    if not TRUST.exists(): print('Actualización de código bloqueada: falta clave independiente de producción.'); return
    # Read signed release from fixed origin; the status catalog cannot authorize execution.
    key=trusted_keyring(); raw=fetch('main/'+PATH+'/release.json',65536,deadline)
    sig=fetch('main/'+PATH+'/release.sig',65536,deadline); verify_signature(raw,sig,key)
    floor_path=store.state/'highest-version'; floor=VERSION
    if floor_path.exists(): floor=max(floor,int(regular(floor_path,64,True).decode('ascii')))
    m=manifest(raw,datetime.datetime.now(datetime.timezone.utc),floor)
    data=fetch(m['commit']+'/'+PATH+'/prometeo.py',LIMIT,deadline)
    require(digest(data)==m['sha256'],'release digest mismatch')
    tree=ast.parse(data,'<signed-release>'); versions=[node.value.value for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='VERSION' for t in node.targets) and isinstance(node.value,ast.Constant)]
    require(versions==[m['version']],'release version mismatch')
    compile(tree,'<signed-release>','exec')
    if not store.dest.exists(): print('Primero instalar la copia local mediante prometeo --install.'); return
    require(regular(store.dest)==Path(__file__).read_bytes(),'active launcher changed; reopen it')
    def health_and_floor(payload):
        if not candidate_health(payload): return False
        # Conservative anti-replay: if later activation fails, require a higher signed version.
        atomic(floor_path,str(m['version']).encode()); return True
    store.activate(data,digest(Path(__file__).read_bytes()),health_and_floor,lambda:input('Instalar release firmada '+str(m['version'])+' [s/N]? ').strip().lower()=='s')
    print('Versión activada y verificada. Cerrá y volvé a abrir. Rescate independiente conservado.')

def donut_frame(i):
    # Original mathematical torus renderer. Small fixed canvas, no external assets.
    w,h=34,14; out=[' ']*(w*h); z=[-1e9]*(w*h)
    a=i*.14; b=i*.09; palette='.,-~:;=!*#$@'
    for j in range(0,628,19):
        t=j/100; ct,st=math.cos(t),math.sin(t)
        for k in range(0,628,11):
            p=k/100; cp,sp=math.cos(p),math.sin(p)
            x=(1.6+.65*ct)*cp; y=(1.6+.65*ct)*sp; zz=.65*st
            yy=y*math.cos(a)-zz*math.sin(a); depth=y*math.sin(a)+zz*math.cos(a)
            xx=x*math.cos(b)-yy*math.sin(b); yy2=x*math.sin(b)+yy*math.cos(b)
            perspective=4/(4.5-depth); col=int(w/2+xx*7*perspective); row=int(h/2+yy2*3.2*perspective)
            lum=ct*cp*.35+ct*sp*.2+st*.6
            if 0<=col<w and 0<=row<h and depth>z[row*w+col]:
                z[row*w+col]=depth; out[row*w+col]=palette[min(len(palette)-1,max(0,int((lum+1)*5.5)))]
    return [''.join(out[j*w:(j+1)*w]) for j in range(h)]

def choose(screen,options):
    try: curses.curs_set(0)
    except curses.error: pass
    screen.keypad(True)
    color=0
    if curses.has_colors() and 'NO_COLOR' not in os.environ:
        curses.start_color(); curses.use_default_colors(); curses.init_pair(1,curses.COLOR_YELLOW,-1); color=curses.color_pair(1)
    art_type='fire' if time.time_ns()%2==0 else 'donut'
    animated=os.environ.get('PROMETEO_NO_ANIMATION')!='1'
    selected=0
    def put(y,s,attr=0):
        h,w=screen.getmaxyx()
        if 0<=y<h-1 and w>2:
            s=s[:w-2]
            try: screen.addstr(y,max(1,(w-len(s))//2),s,attr)
            except curses.error: pass
    def draw(n):
        screen.erase(); h,w=screen.getmaxyx()
        if h<7 or w<20: put(1,'Ampliar terminal / Q salir'); screen.refresh(); return
        art=[]
        if animated and h>=len(options)+20 and w>=38: art=frame(n) if art_type=='fire' else donut_frame(n)
        y=1
        for line in art: put(y,line,color); y+=1
        put(y,'P R O M E T E O',curses.A_BOLD); y+=1; put(y,'CANDIDATO LOCAL / v'+str(VERSION)); y+=2
        count=max(1,h-y-2); start=min(max(0,selected-count+1),max(0,len(options)-count))
        for j in range(start,min(len(options),start+count)):
            put(y+j-start,('> ' if j==selected else '  ')+options[j],curses.A_REVERSE if j==selected else 0)
        put(h-2,'Flechas / Enter / Q salir'); screen.refresh()
    screen.timeout(65 if animated else -1)
    for n in range(12 if animated else 1):
        draw(n); key=screen.getch()
        if key!=-1: break
    screen.timeout(-1)
    while True:
        draw(0)
        if key==-1: key=screen.getch()
        if key in (ord('q'),27): return len(options)-1
        if key in (10,13,curses.KEY_ENTER) and screen.getmaxyx()[0]>=7 and screen.getmaxyx()[1]>=20: return selected
        if key==curses.KEY_UP: selected=(selected-1)%len(options)
        if key==curses.KEY_DOWN: selected=(selected+1)%len(options)
        key=-1

def profiles_menu():
    choices=['BASE','HACKER','MINIMAL','FRIENDLY','WORKSTATION','LABORATORY']
    for i,name in enumerate(choices,1): print(i,name)
    print('0 Volver | I Inventario | R Revertir')
    choice=input('> ').strip().lower()
    if choice=='i': return module_call('profiles.py',['inventory'])
    if choice=='r': return module_call('profiles.py',['rollback'])
    if choice.isdigit() and 1<=int(choice)<=len(choices):
        name=choices[int(choice)-1]; module_call('profiles.py',['plan',name])
        if input('Aplicar si dependencias y usuario son compatibles [s/N]? ').lower()=='s': return module_call('profiles.py',['apply',name])

def recovery_menu():
    print('Respaldo: prometeo respaldo [init|backup|check|snapshots|restore] --repo RUTA --password-file ARCHIVO ...')
    print('Recuperación independiente: prometeo-rescate versions / recover-launcher / rollback-launcher --snapshot HASH')
    print('Restaurar sólo a una carpeta privada nueva y vacía; sin overwrite de documentos.')
    print('Usar únicamente datos de prueba hasta certificación integral.')

def menu():
    options=['Actualizar / pendientes','Diagnóstico local','Escritorios / inventario','Preparar ISO candidata','Respaldo / recuperación','Salir']
    while True:
        if os.isatty(0) and os.isatty(1) and os.environ.get('TERM') not in ('','dumb',None):
            try: n=curses.wrapper(choose,options)
            except curses.error: n=-1
        else: n=-1
        if n==-1:
            print('PROMETEO · candidato')
            for i,s in enumerate(options,1): print(i,s)
            try: n=int(input('> '))-1
            except (EOFError,ValueError): return
        if n==len(options)-1: return
        try:
            if n==0: update(Path.home())
            elif n==1: print(json.dumps(report(Path.home()),ensure_ascii=False,indent=2))
            elif n==2: profiles_menu()
            elif n==3:
                print('Construcción local solamente. No escribe USB ni certifica instalación.')
                if input('Preparar imagen candidata [s/N]? ').lower()=='s': module_call('factory.py',['prepare'])
            elif n==4: recovery_menu()
        except (Exception,KeyboardInterrupt) as e: print('Detenido: '+visible(e))
        try: input('Enter para volver. ')
        except EOFError: return

def launcher_main():
    args=sys.argv[1:]
    if args==['--healthcheck']: verify_bundle(); print('PROMETEO_HEALTH_OK'); return
    if args==['--self-test']: return main()
    require(os.geteuid()!=0,'ejecutar sin sudo')
    if args==['--install']:
        d=install_v2(Path.home(),Path(__file__).read_bytes(),lambda:input('Guardar copia y sustituir lanzador existente [s/N]? ').lower()=='s'); print('Instalado:',d); return
    if args==['diagnostico']: print(json.dumps(report(Path.home()),ensure_ascii=False,indent=2)); return
    if args==['actualizar']: return update(Path.home())
    if args==['inventario']: return module_call('profiles.py',['inventory'])
    if args and args[0]=='perfiles': return module_call('profiles.py',args[1:] or ['list'])
    if args==['preparar']: return module_call('factory.py',['prepare'])
    if args and args[0]=='respaldo': return module_call('ops.py',args[1:])
    if args==['recuperar']: return recovery_menu()
    if args==['usb']: raise ValueError('Escritura USB bloqueada hasta puertas de aceptación integrales')
    if args: raise ValueError('Uso: prometeo [actualizar|diagnostico|perfiles|inventario|preparar|respaldo|recuperar]')
    return menu()

if __name__=='__main__':
    try: raise SystemExit(launcher_main() or 0)
    except (Exception,KeyboardInterrupt) as exc: print('PROMETEO: '+visible(exc),file=sys.stderr); raise SystemExit(1)
