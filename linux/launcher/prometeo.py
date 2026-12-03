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

VERSION = 1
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


if __name__ == '__main__':
    try: launcher_main()
    except (Exception,KeyboardInterrupt) as exc: print('PROMETEO: '+visible(exc),file=sys.stderr); raise SystemExit(1)
