#!/usr/bin/env python3
"""Offline OCR on hash-verified QA artifacts only; does not upload screenshots."""
import csv,hashlib,io,json,os,pathlib,re,subprocess,sys,time
ROOT=pathlib.Path.home()/'.local/state/blackmesa/qa/runs'
VIEWS={'desktop.png','tablet.png','mobile.png'}
def inspect(root,job):
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,60}',job): raise ValueError('ID invalido')
    folder=root/job; report=folder/'report.json'
    if root.is_symlink() or folder.is_symlink() or report.is_symlink() or not report.is_file() or report.stat().st_size>1048576: raise ValueError('Informe no permitido')
    r=json.loads(report.read_text()); result={'schema':'prometeo.vision/1','job':job,'images':[]}; start=time.monotonic()
    for a in r.get('artifacts',[]):
        n=a.get('name')
        if n not in VIEWS: continue
        p=folder/n
        if p.is_symlink() or not p.is_file() or p.stat().st_size>20*1024**2 or hashlib.sha256(p.read_bytes()).hexdigest()!=a.get('sha256'): raise ValueError('Captura alterada o ausente')
        raw=subprocess.run(['tesseract',str(p),'stdout','-l','spa+eng','--psm','11','tsv'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True,text=True,timeout=45).stdout
        words=[]; size=[0,0]
        for row in csv.DictReader(io.StringIO(raw),delimiter='\t'):
            x,y,w,h=map(int,(row['left'],row['top'],row['width'],row['height']))
            if row['level']=='1': size=[w,h]
            if row['level']!='5' or not row['text'].strip() or float(row['conf'])<40: continue
            if len(words)>=350: break
            words.append({'text':row['text'][:100],'rect':[x,y,w,h],'confidence':round(float(row['conf']),1),'zone':('top' if y+h/2<size[1]/3 else 'middle' if y+h/2<2*size[1]/3 else 'bottom')+'-'+('left' if x+w/2<size[0]/3 else 'center' if x+w/2<2*size[0]/3 else 'right')})
        result['images'].append({'name':n,'sha256':a['sha256'],'size':size,'words':words})
    result['duration_ms']=round((time.monotonic()-start)*1000); return result
if __name__=='__main__':
    os.umask(0o077)
    try:
        if len(sys.argv)!=2: raise ValueError('Indicar ID de trabajo QA')
        print(json.dumps(inspect(ROOT,sys.argv[1]),ensure_ascii=False,indent=2))
    except Exception as e: print('PROMETEO VISION:',e,file=sys.stderr);sys.exit(1)
