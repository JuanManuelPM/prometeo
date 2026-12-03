#!/usr/bin/env python3
"""Collect guest facts as normal user; compare on host, not in the guest.
Transport and visual checks are separate. Do not use against personal data.
"""
import argparse, hashlib, json, os, re, subprocess, uuid
from pathlib import Path


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def command(*args):
    return subprocess.check_output(args, text=True, timeout=15).strip()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def collect(document):
    home = Path.home().resolve()
    document = Path(document).resolve(strict=True)
    require(document.parent == home and document.name == 'documento', 'lab fixture only')
    require(os.getuid() != 0, 'collect as normal desktop user')
    marker = home / '.local/state/prometeo-welcome/rendered-v1'
    return {
        'schema': 1,
        'uid': os.getuid(), 'username': command('id', '-un'),
        'boot_id': Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
        'blocks': json.loads(command('lsblk', '--json', '--paths', '-o',
                                      'NAME,TYPE,FSTYPE,FSVER,MOUNTPOINTS'))['blockdevices'],
        'locale': command('locale'),
        'keyboard': Path('/etc/default/keyboard').read_text(),
        'active_keyboard': command('setxkbmap', '-query'),
        'timezone': command('timedatectl', 'show', '-p', 'Timezone', '--value'),
        'display': os.environ.get('DISPLAY', ''),
        'session_type': os.environ.get('XDG_SESSION_TYPE', ''),
        'document_sha256': digest(document.read_bytes()),
        'welcome_marker_sha256': digest(marker.read_bytes()),
        'welcome_marker_mtime_ns': marker.stat().st_mtime_ns,
    }


def root_ancestries(blocks, path=()):
    roots = []
    for block in blocks:
        chain = path + (block,)
        if '/' in (block.get('mountpoints') or []):
            roots.append(chain)
        roots += root_ancestries(block.get('children') or [], chain)
    return roots


def verify_one(proof, expected):
    require(proof.get('schema') == 1, 'schema')
    require(type(proof.get('uid')) is int and proof['uid'] > 0 and proof.get('username') == 'usuario', 'normal user')
    ident = str(uuid.UUID(proof['boot_id']))
    require(ident == proof['boot_id'] and ident != str(uuid.UUID(int=0)), 'boot ID')
    roots = root_ancestries(proof['blocks'])
    require(len(roots) == 1, 'ambiguous root')
    chain = roots[0]
    luks = [i for i, b in enumerate(chain) if str(b.get('fstype')).lower() == 'crypto_luks' and str(b.get('fsver')) == '2']
    require(any(any(b.get('type') == 'crypt' for b in chain[i+1:]) for i in luks), 'root not under LUKS2 and crypt')
    require(re.search(r'(?m)^LANG=(?:"?es_AR\.UTF-8"?)$', proof['locale']), 'locale')
    require(re.search(r'(?m)^XKBLAYOUT="?latam"?\s*$', proof['keyboard']), 'keyboard config')
    require(re.search(r'(?m)^layout:\s*latam\s*$', proof['active_keyboard']), 'active XKB layout')
    require(proof.get('timezone') == 'America/Argentina/Buenos_Aires', 'timezone')
    require(bool(proof.get('display')) and proof.get('session_type') in ('x11', ''), 'graphical X11 session')
    require(re.fullmatch('[0-9a-f]{64}', expected) and proof.get('document_sha256') == expected, 'document hash')
    require(proof.get('welcome_marker_sha256') == digest(b'menu-rendered\n'), 'welcome marker content')
    require(type(proof.get('welcome_marker_mtime_ns')) is int and proof['welcome_marker_mtime_ns'] > 0, 'welcome marker time')
    return ident


def verify_pair(first, second, expected):
    require(verify_one(first, expected) != verify_one(second, expected), 'same boot ID')
    require(first['welcome_marker_mtime_ns'] == second['welcome_marker_mtime_ns'], 'welcome marker changed')
    return {'structured_guest_facts': 'PASS', 'visual_menu_and_welcome_checks': 'REQUIRED_SEPARATELY', 'certification': 'NONE'}


def selftest():
    import copy
    expected = digest(b'unique laboratory document\n')
    first = {'schema':1,'uid':1000,'username':'usuario','boot_id':str(uuid.uuid4()),
             'blocks':[{'name':'/dev/vda','type':'disk','children':[{'name':'/dev/vda5','type':'part','fstype':'crypto_LUKS','fsver':'2','children':[{'name':'/dev/mapper/crypt','type':'crypt','children':[{'name':'/dev/mapper/root','type':'lvm','mountpoints':['/']}]}]}]}],
             'locale':'LANG=es_AR.UTF-8','keyboard':'XKBLAYOUT="latam"','active_keyboard':'layout: latam',
             'timezone':'America/Argentina/Buenos_Aires','display':':0','session_type':'x11',
             'document_sha256':expected,'welcome_marker_sha256':digest(b'menu-rendered\n'),'welcome_marker_mtime_ns':123}
    second = copy.deepcopy(first); second['boot_id'] = str(uuid.uuid4())
    assert verify_pair(first, second, expected)['structured_guest_facts'] == 'PASS'
    cases = [('same boot', lambda p:p.update(boot_id=first['boot_id'])),
             ('root user', lambda p:p.update(uid=0)),
             ('wrong document', lambda p:p.update(document_sha256='0'*64)),
             ('LUKS1', lambda p:p['blocks'][0]['children'][0].update(fsver='1')),
             ('unencrypted root', lambda p:p.update(blocks=[{'name':'/dev/vda1','type':'part','mountpoints':['/']}])) ,
             ('wrong locale', lambda p:p.update(locale='LANG=en_US.UTF-8')),
             ('wrong active keyboard', lambda p:p.update(active_keyboard='layout: us')),
             ('wrong timezone', lambda p:p.update(timezone='UTC')),
             ('repeated marker', lambda p:p.update(welcome_marker_mtime_ns=124))]
    for name, mutate in cases:
        p=copy.deepcopy(second); mutate(p)
        try: verify_pair(first,p,expected)
        except ValueError: pass
        else: raise AssertionError('accepted '+name)
    print('PASS 1 positive +',len(cases),'negative synthetic fixtures; not a VM test')


if __name__ == '__main__':
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='action',required=True)
    c=sub.add_parser('collect'); c.add_argument('document')
    v=sub.add_parser('verify'); v.add_argument('first'); v.add_argument('second'); v.add_argument('expected')
    sub.add_parser('selftest'); a=p.parse_args()
    if a.action=='selftest': selftest()
    elif a.action=='collect': print(json.dumps(collect(a.document),indent=2))
    else: print(json.dumps(verify_pair(json.loads(Path(a.first).read_text()),json.loads(Path(a.second).read_text()),a.expected),indent=2))
