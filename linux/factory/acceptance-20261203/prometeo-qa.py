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


if __name__ == '__main__':
    main()
