#!/usr/bin/env python3
"""Local validation summary. Never reads browser data, exports logs or uploads files."""
import json, pathlib, re, stat, datetime, sys
H=pathlib.Path.home()

def regular(p):
    return p.is_file() and not p.is_symlink()

def tail(p,limit=65536):
    if not regular(p): return ''
    with p.open('rb') as f:
        f.seek(max(0,p.stat().st_size-limit)); return f.read(limit).decode(errors='replace')

def lab(base):
    if not base.is_dir() or base.is_symlink(): return {'state':'NOT_STARTED'}
    runs=[p for p in base.glob('prueba-*') if p.is_dir() and not p.is_symlink()]
    if not runs: return {'state':'NOT_STARTED'}
    p=max(runs,key=lambda x:x.stat().st_mtime_ns)
    log=tail(p/'proceso.log'); exitcodes=re.findall(r'^Final: codigo (\d+)\. Evidencia local:',log,re.M)
    exitcode=int(exitcodes[-1]) if exitcodes else None
    marker=regular(p/'installer-verified.txt') and tail(p/'installer-verified.txt').startswith('Instalador virtual finalizo y verifico crypttab y payload.')
    restic='Restic: copia, integridad y recuperacion sintetica OK.' in log
    checks={'iso_hash_recorded':bool(re.match(r'^[a-f0-9]{128}\s',tail(p/'ISO.sha512'))),'restic_synthetic':restic,'bios_capture':regular(p/'bios.ppm') and (p/'bios.ppm').stat().st_size>1000,'uefi_capture':regular(p/'uefi.ppm') and (p/'uefi.ppm').stat().st_size>1000,'installer_marker':marker,'first_boot_verified':False}
    complete=all(v for k,v in checks.items() if k!='first_boot_verified')
    state='FAILED' if exitcode not in (None,0) else 'PARTIAL_PASS' if exitcode==0 and complete else 'INCOMPLETE' if exitcode==0 else 'NO_FINAL_RESULT'
    return {'state':state,'exit_code':exitcode,'checks':checks,'scope':'local recorded evidence; not a release approval'}

def qa(base):
    counts={k:0 for k in ('OK','REVIEW','FAILED','RUNNING','OTHER')}
    if base.is_dir() and not base.is_symlink():
        for p in base.glob('*/report.json'):
            if p.parent.is_symlink() or not regular(p) or p.stat().st_size>1024**2: continue
            try:
                state=json.loads(p.read_text()).get('state')
                counts[state if state in counts else 'OTHER']+=1
            except (OSError,ValueError,AttributeError,TypeError): counts['OTHER']+=1
    return counts

def snapshot(home=H):
    return {'schema':'blackmesa.report/1','observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'validation':lab(home/'Laboratorio/blackmesa-v10'),'qa':qa(home/'.local/state/blackmesa/qa/runs'),'release_approved':False}
if __name__=='__main__': print(json.dumps(snapshot(),indent=2))
