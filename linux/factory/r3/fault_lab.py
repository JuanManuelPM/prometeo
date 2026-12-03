#!/usr/bin/env python3
"""Hard process-death and generated input cases. Only temporary regular files."""
import hashlib, os, signal, subprocess, sys, tempfile, unittest, random, json, time
from pathlib import Path
import ops
class Faults(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); self.root=Path(self.t.name)
        self.state=self.root/'state'; self.state.mkdir(mode=0o700); self.dest=self.root/'prometeo'; self.dest.write_bytes(b'previous')
    def test_hard_death(self):
        for stage in ('journal','activated'):
            child=subprocess.Popen([sys.executable,__file__,'child',str(self.dest),str(self.state),stage])
            self.assertEqual(child.wait(timeout=10),-signal.SIGKILL)
            store=ops.Store(self.dest,self.state)
            self.assertTrue(store.journal.exists()); self.assertIn(self.dest.read_bytes(),(b'previous',b'candidate'))
            self.assertTrue(store.recover()); self.assertEqual(self.dest.read_bytes(),b'previous'); self.assertFalse(store.journal.exists())
    def test_catalog_generated(self):
        rng=random.Random(20261203)
        controls=['\x1b','\x00','\u202e','\x07','\u2066','\r','\n']
        for i in range(1000):
            value=''.join(rng.choice(controls+list('AZ09ñ日本')) for _ in range(rng.randrange(1,300)))
            payload=json.dumps({'schema':1,'status':value,'pending':[value]}).encode()
            rows=ops.news(payload)
            for c in controls: self.assertTrue(all(c not in row for row in rows))
            self.assertLessEqual(len(rows[-1]),182)
    def test_duplicate_generated(self):
        rng=random.Random(123)
        for i in range(250):
            k='k'+str(rng.randrange(1,10000000)); payload=('{"'+k+'":1,"'+k+'":2}').encode()
            with self.assertRaises(ValueError): ops.strict_json(payload)
    def test_manifest_mutation(self):
        import datetime as dt
        now=dt.datetime(2026,12,3,tzinfo=dt.timezone.utc); m=dict(schema=1,version=3,commit='a'*40,sha256='b'*64,expires='2026-12-04T00:00:00Z')
        invalid={'schema':[True,2,'1',None], 'version':[1,2,True,'3',None,2**32], 'commit':['../x','https://example.org','g'*40,'a'*39,None], 'sha256':['z'*64,'a'*63,'a'*65,None], 'expires':['2026-12-02T00:00:00Z','2030-01-01T00:00:00Z','bad',None]}
        for field,values in invalid.items():
            for value in values:
                with self.assertRaises(ValueError): ops.manifest(json.dumps(m|{field:value}).encode(),now,2)
    def test_cross_process_lock(self):
        store=ops.Store(self.dest,self.state)
        with store.locked():
            p=subprocess.run([sys.executable,__file__,'lock',str(self.dest),str(self.state)],capture_output=True,timeout=10)
            self.assertEqual(p.returncode,7)
        self.assertEqual(self.dest.read_bytes(),b'previous')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='child':
        store=ops.Store(Path(sys.argv[2]),Path(sys.argv[3])); target=sys.argv[4]
        store.activate(b'candidate',ops.digest(b'previous'),lambda _:True,lambda:True,lambda stage: os.kill(os.getpid(),signal.SIGKILL) if stage==target else None)
        raise SystemExit(8)
    if len(sys.argv)>1 and sys.argv[1]=='lock':
        store=ops.Store(Path(sys.argv[2]),Path(sys.argv[3]))
        try:
            with store.locked(): raise SystemExit(8)
        except BlockingIOError: raise SystemExit(7)
    unittest.main(verbosity=2)
