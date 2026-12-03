#!/usr/bin/env python3
import fcntl,importlib.util,os,pty,select,struct,subprocess,sys,tempfile,termios,time,unittest
from pathlib import Path
import assemble
class R4(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup); self.home=Path(self.temp.name)
        self.path=self.home/'prometeo'; self.path.write_text(assemble.assemble()); self.path.chmod(0o700)
        spec=importlib.util.spec_from_file_location('r4',self.home/'p.py')
        self.p=importlib.util.module_from_spec(spec); exec(compile(self.path.read_bytes(),str(self.path),'exec'),self.p.__dict__)
    def terminal(self,args,marker=None,cols=80,rows=24):
        m,s=pty.openpty(); fcntl.ioctl(s,termios.TIOCSWINSZ,struct.pack('HHHH',rows,cols,0,0))
        env={**os.environ,'HOME':str(self.home),'TERM':'xterm-256color'}
        proc=subprocess.Popen([str(self.path),*args],env=env,stdin=s,stdout=s,stderr=s,start_new_session=True); os.close(s)
        out=bytearray(); end=time.monotonic()+10
        try:
            sent=False
            while time.monotonic()<end:
                if select.select([m],[],[],.1)[0]:
                    try: out.extend(os.read(m,65536))
                    except OSError: break
                if marker and marker in out and not sent: os.write(m,b'q'); sent=True
                if proc.poll() is not None: break
            self.assertEqual(proc.wait(timeout=2),0,bytes(out)[-1000:])
            if marker: self.assertIn(marker,out)
            return bytes(out)
        finally:
            if proc.poll() is None: proc.kill(); proc.wait()
            os.close(m)
    def test_welcome_once(self):
        first=self.terminal(['--welcome'],b'PROMETEO ENTREGA EL FUEGO')
        self.assertIn(b'Actualizar',first)
        second=self.terminal(['--welcome']); self.assertNotIn(b'Actualizar',second)
        normal=self.terminal([],b'PROMETEO ENTREGA EL FUEGO'); self.assertIn(b'Actualizar',normal)
    def test_notty_no_marker(self):
        p=subprocess.run([str(self.path),'--welcome'],env={**os.environ,'HOME':str(self.home)},capture_output=True)
        self.assertNotEqual(p.returncode,0); self.assertFalse((self.home/'.local/state/prometeo-welcome/rendered-v1').exists())
    def test_bundle(self): self.assertTrue(self.p.verify_bundle()); self.assertIn('identity.py',self.p.BUNDLE)
    def test_payload(self):
        with tempfile.TemporaryDirectory() as d:
            for n,s in self.p.BUNDLE.items(): (Path(d)/n).write_text(s)
            subprocess.run(['/usr/bin/python3','-I',str(Path(d)/'factory.py'),'payload-test','--launcher',str(self.path)],check=True)
    def test_recovery_menu_wiring(self):
        from unittest.mock import patch
        with patch.object(self.p,'module_call') as m,patch('builtins.input',side_effect=['5','/repo','/key','a'*64,'/home/test/restore','s']):
            self.p.recovery_menu(); m.assert_called_once_with('ops.py',['restore','--repo','/repo','--password-file','/key','--snapshot','a'*64,'--dest','/home/test/restore'])
        with patch.object(self.p,'module_call') as m,patch('builtins.input',side_effect=['6','google','status']):
            self.p.recovery_menu(); m.assert_called_once_with('identity.py',['status','google'])
if __name__=='__main__': unittest.main(verbosity=2)
