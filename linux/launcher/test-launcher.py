import importlib.util, tempfile, pathlib, unittest, os, datetime, json, subprocess, hashlib, shutil
from unittest.mock import patch
from pathlib import Path
spec=importlib.util.spec_from_file_location('pl',str(Path(__file__).resolve().with_name('prometeo.py'))); p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
class Launcher(unittest.TestCase):
    def test_install_repeat(self):
        with tempfile.TemporaryDirectory() as t:
            h=Path(t); d=p.install(h,b'one',lambda:False); self.assertEqual(d.read_bytes(),b'one'); self.assertEqual(d.stat().st_mode&0o777,0o700); self.assertEqual(p.install(h,b'one',lambda:False),d)
    def test_conflict(self):
        with tempfile.TemporaryDirectory() as t:
            h=Path(t); d=p.install(h,b'one',lambda:False)
            with self.assertRaises(ValueError): p.install(h,b'two',lambda:False)
            self.assertEqual(d.read_bytes(),b'one'); p.install(h,b'two',lambda:True); self.assertEqual(d.read_bytes(),b'two'); self.assertEqual(next((h/'.local/state/prometeo-launcher').glob('previous-*')).read_bytes(),b'one')
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as t:
            h=Path(t); (h/'.local').symlink_to('/tmp')
            with self.assertRaises(ValueError): p.location(h)
    def test_news_not_command(self):
        self.assertIn('rm -rf',p.news(b'{"schema":1,"pending":["rm -rf /tmp/example"]}')[2]); self.assertNotIn('\x1b',p.visible('\x1b[31m'))
    def test_news_invalid(self):
        with self.assertRaises(ValueError): p.news(b'{"schema":1,"pending":[{}]}')
    def test_manifest(self):
        now=datetime.datetime.now(datetime.timezone.utc); m={'schema':1,'version':2,'commit':'a'*40,'sha256':'b'*64,'expires':(now+datetime.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%SZ')}; self.assertEqual(p.manifest(json.dumps(m),now),m)
        for k,v in [('version',1),('version',True),('commit','../../bad'),('sha256','bad'),('expires','2000-01-01T00:00:00Z')]:
            with self.assertRaises(ValueError): p.manifest(json.dumps(dict(m,**{k:v})),now)
    def test_reject_arbitrary_url(self):
        with self.assertRaises(ValueError): p.fetch('https://evil.invalid/script')
    def test_unsigned(self):
        with tempfile.TemporaryDirectory() as t, patch.object(p,'TRUST',Path(t)/'missing'),patch.object(p,'fetch',return_value=b'{"schema":1,"status":"ok","pending":[]}') as f:
            p.update(Path(t)); self.assertEqual(f.call_count,1); self.assertFalse((Path(t)/'.local').exists())
    def test_real_signature(self):
        with tempfile.TemporaryDirectory() as t:
            h=Path(t); g=h/'g'; g.mkdir(mode=0o700); base=['gpg','--batch','--homedir',str(g),'--pinentry-mode','loopback','--passphrase','']; subprocess.run(base+['--quick-generate-key','Prometeo QA <qa@example.invalid>','ed25519','sign','1d'],check=True,capture_output=True); key=h/'key.gpg'; key.write_bytes(subprocess.check_output(base+['--export'])); m=h/'m'; m.write_bytes(b'test'); subprocess.run(base+['--detach-sign',str(m)],check=True,capture_output=True); sig=(h/'m.sig').read_bytes(); p.verify_signature(b'test',sig,key)
            with self.assertRaises(ValueError): p.verify_signature(b'tamper',sig,key)
    def test_animation(self):
        self.assertEqual(len(p.frame(0)),len(p.frame(1))); self.assertNotEqual(p.frame(0),p.frame(1)); self.assertTrue(all(x.isascii() for x in p.frame(1)))
if __name__=='__main__': unittest.main(verbosity=2)
