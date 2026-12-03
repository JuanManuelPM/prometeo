#!/usr/bin/env python3
import importlib.util,os, pathlib, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import assemble
class Candidate(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); self.home=Path(self.t.name); self.file=self.home/'candidate.py'
        self.file.write_text(assemble.assemble()); spec=importlib.util.spec_from_file_location('candidate',self.file); self.p=importlib.util.module_from_spec(spec); spec.loader.exec_module(self.p)
    def test_health(self): self.assertTrue(self.p.candidate_health(self.file.read_bytes()))
    def test_bundle(self): self.assertTrue(self.p.verify_bundle()); self.p.BUNDLE['ops.py']+='bad'; self.assertRaises(ValueError,self.p.verify_bundle)
    def test_install(self):
        d=self.p.install_v2(self.home,self.file.read_bytes(),lambda:False); self.assertEqual(d.read_bytes(),self.file.read_bytes())
        self.assertTrue(d.with_name('prometeo-rescate').is_file()); self.assertEqual(self.p.install_v2(self.home,self.file.read_bytes(),lambda:False),d)
    def test_conflicting_rescue(self):
        d=self.p.location(self.home); d.with_name('prometeo-rescate').write_text('external')
        self.assertRaises(ValueError,self.p.install_v2,self.home,self.file.read_bytes(),lambda:True); self.assertFalse(d.exists())
    def test_old_install(self):
        d=self.p.location(self.home); d.write_bytes(b'old'); d.chmod(0o700)
        self.assertRaises(ValueError,self.p.install_v2,self.home,self.file.read_bytes(),lambda:False)
        self.assertEqual(d.read_bytes(),b'old')
        self.p.install_v2(self.home,self.file.read_bytes(),lambda:True); self.assertEqual(d.read_bytes(),self.file.read_bytes())
        self.p.local_store(self.home).rollback(self.p.digest(b'old'),lambda:True); self.assertEqual(d.read_bytes(),b'old')
    def test_animation(self):
        a=self.p.donut_frame(0); b=self.p.donut_frame(2); self.assertEqual(len(a),14); self.assertTrue(all(len(x)==34 and x.isascii() for x in a)); self.assertNotEqual(a,b)
    def test_offline_no_code_fetch(self):
        from unittest.mock import patch
        with patch.object(self.p,'TRUST',self.home/'missing'),patch.object(self.p,'fetch',return_value=b'{"schema":1,"status":"ok","pending":[]}') as f:
            self.p.update(self.home); self.assertEqual(f.call_count,1)
    def test_unsafe_url(self): self.assertRaises(ValueError,self.p.fetch,'https://example.invalid/foo')
    def test_module_payload(self):
        with tempfile.TemporaryDirectory() as d:
            for name,data in self.p.BUNDLE.items(): (Path(d)/name).write_text(data)
            subprocess.run(['/usr/bin/python3','-I',str(Path(d)/'factory.py'),'payload-test','--launcher',str(self.file)],check=True)
    def test_usb_block(self):
        if os.geteuid()==0: self.skipTest('requires non-root')
        proc=subprocess.run(['/usr/bin/python3','-I',str(self.file),'usb'],capture_output=True,text=True)
        self.assertNotEqual(proc.returncode,0); self.assertIn('bloqueada',proc.stderr)
if __name__=='__main__': unittest.main(verbosity=2)
