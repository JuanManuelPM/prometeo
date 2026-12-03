#!/usr/bin/env python3
"""Reproduce the bundled candidate from versioned sources; no downloading."""
import hashlib,json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
linux=here.parent.parent
def read(p): return p.read_text(encoding='utf-8')
def assemble():
    v1=read(linux/'launcher/prometeo.py')
    assert v1.count('VERSION = 1')==1
    old=v1.rsplit("\nif __name__ == '__main__':",1)[0].replace('VERSION = 1','VERSION = 2')
    ops=read(linux/'factory/r3/ops.py')
    primitives=ops.split('\nclass Tests(unittest.TestCase):',1)[0].split('\nimport argparse',1)[1]
    primitives='import argparse'+primitives
    bundle={'ops.py':ops,'profiles.py':read(linux/'factory/acceptance-20261203/profiles/prometeo-profiles.py'),'factory-r2.py':read(linux/'factory/r2/Prometeo.py'),'factory.py':read(here/'factory.py')}
    hashes={k:hashlib.sha256(v.encode()).hexdigest() for k,v in bundle.items()}
    return old+'\n\n'+primitives+'\nBUNDLE = '+json.dumps(bundle,ensure_ascii=False,separators=(',',':'))+'\nBUNDLE_SHA = '+json.dumps(hashes,separators=(',',':'))+'\n'+read(here/'launcher-addon.py')
if __name__=='__main__': Path(sys.argv[1]).write_text(assemble(),encoding='utf-8')
