#!/usr/bin/env python3
"""R4 immutable candidate assembler. Builds from reviewed R3 sources; no network."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
LINUX=HERE.parent.parent
def read(p): return p.read_text(encoding='utf-8')
def replace(s,a,b):
    if s.count(a)!=1: raise ValueError('patch anchor not unique: '+a[:100])
    return s.replace(a,b)
def assemble():
    v1=read(LINUX/'launcher/prometeo.py')
    old=v1.rsplit("\nif __name__ == '__main__':",1)[0].replace('VERSION = 1','VERSION = 3')
    ops=read(LINUX/'factory/r3/ops.py')
    primitives='import argparse'+ops.split('\nclass Tests(unittest.TestCase):',1)[0].split('\nimport argparse',1)[1]
    profiles=read(LINUX/'factory/acceptance-20261203/profiles/prometeo-profiles.py')
    bundle={'ops.py':ops,'profiles.py':profiles,'identity.py':read(LINUX/'factory/r3-identity/identity.py'),'factory-r2.py':read(LINUX/'factory/r2/Prometeo.py'),'factory.py':read(HERE/'factory.py')}
    hashes={k:hashlib.sha256(v.encode()).hexdigest() for k,v in bundle.items()}
    addon=read(LINUX/'launcher/r2-candidate/launcher-addon.py')
    addon=replace(addon,"('profiles.py','ops.py','factory.py')","('profiles.py','ops.py','factory.py','identity.py')")
    addon=replace(addon,"def choose(screen,options):","def choose(screen,options,on_ready=lambda:None):")
    addon=replace(addon,"art_type='fire' if time.time_ns()%2==0 else 'donut'","art_type='fire'")
    addon=replace(addon,"if animated and h>=len(options)+20 and w>=38: art=frame(n) if art_type=='fire' else donut_frame(n)","if animated and w>=38:\n            available=max(0,h-len(options)-7)\n            if available>=len(frame(n)): art=frame(n)\n            elif available>=6: art=compact_fire(n)[:available]")
    addon=replace(addon,"put(h-2,'Flechas / Enter / Q salir'); screen.refresh()","put(h-2,'Flechas / Enter / Q salir'); screen.refresh(); on_ready()")
    addon=replace(addon,"def menu():","def menu(on_ready=lambda:None):")
    addon=replace(addon,"curses.wrapper(choose,options)","curses.wrapper(choose,options,on_ready)")
    addon=replace(addon,"for i,s in enumerate(options,1): print(i,s)\n            try:","for i,s in enumerate(options,1): print(i,s)\n            sys.stdout.flush(); on_ready()\n            try:")
    addon=replace(addon,"    if args==['--install']:","    if args==['--welcome']: return welcome(Path.home())\n    if args and args[0]=='identidad': return module_call('identity.py',args[1:])\n    if args==['--install']:")
    addon=replace(addon,"if n==len(options)-1: return","if n==len(options)-1 or n<0 or n>=len(options): return")
    start=addon.index('def recovery_menu():')
    end=addon.index('def menu(',start)
    addon=addon[:start]+read(HERE/'interaction.py')+'\n'+addon[end:]
    return old+'\n\n'+primitives+'\nBUNDLE = '+json.dumps(bundle,ensure_ascii=False,separators=(',',':'))+'\nBUNDLE_SHA = '+json.dumps(hashes,separators=(',',':'))+'\n'+addon
if __name__=='__main__':
    out=Path(sys.argv[1]); out.write_text(assemble(),encoding='utf-8'); print(hashlib.sha256(out.read_bytes()).hexdigest())
