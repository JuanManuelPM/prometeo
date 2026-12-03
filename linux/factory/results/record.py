#!/usr/bin/env python3
"""Publish only validated CI result metadata and bounded synthetic screenshots.
Never import or execute artifact code. Read trusted workflow_run metadata via API.
"""
import argparse,io,json,os,re,struct,urllib.error,urllib.parse,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO='JuanManuelPM/prometeo'
WORKFLOWS={
 'Prometeo R4 exact media BIOS walkthrough':('walkthrough','.github/workflows/prometeo-r4-walkthrough.yml','r4-walkthrough-evidence'),
 'Prometeo R4 welcome and language regression':('candidate','.github/workflows/prometeo-r4.yml',None),
}
MAX_ARCHIVE=12*1024*1024
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None
def get(url,limit=MAX_ARCHIVE,auth=True):
    # Do not send Authorization to a signed artifact storage redirect.
    headers={'User-Agent':'prometeo-ci-result-ledger','Accept':'application/vnd.github+json'}
    if auth:
        assert urllib.parse.urlsplit(url).netloc=='api.github.com'
        headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    req=urllib.request.Request(url,headers=headers)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=30) as f:
            data=f.read(limit+1)
            if len(data)>limit: raise ValueError('oversized response')
            return data
    except urllib.error.HTTPError as e:
        if auth and e.code in (302,303,307,308):
            target=e.headers['Location']; u=urllib.parse.urlsplit(target)
            if u.scheme!='https' or not u.netloc or u.username or u.password: raise ValueError('unsafe artifact redirect')
            return get(target,limit,False)
        raise
def api(path): return json.loads(get('https://api.github.com/repos/'+REPO+path))
def sanitize(s,n=1800):
    if not isinstance(s,str): return None
    s=re.sub(r'lab[0-9a-f]{14}', '[SYNTHETIC-KEY-REDACTED]',s,flags=re.I)
    return ''.join(c for c in s if c.isprintable() or c in '\n\t')[:n]
def inspect_archive(data):
    z=zipfile.ZipFile(io.BytesIO(data)); names={}
    for info in z.infolist():
        path=info.filename; leaf=Path(path).name
        if path.startswith('/') or '..' in Path(path).parts or info.is_dir(): continue
        if leaf in names: raise ValueError('ambiguous artifact member')
        names[leaf]=info
    result={}; screenshot=None
    if 'result.json' in names:
        info=names['result.json']
        if info.file_size>64*1024: raise ValueError('result too large')
        raw=json.loads(z.read(info))
        for k in ('scope','status','installation','document','physical','offline','iso_sha512','stock_sha512','launcher_sha256','media_sha512','media_writer','last_phase','activity','last_question','error','localization_prompt_regression','boot_screen'):
            if k in raw: result[k]=sanitize(raw[k])
        if isinstance(raw.get('iso_bytes'),int) and 0<raw['iso_bytes']<20*1024**3: result['iso_bytes']=raw['iso_bytes']
        # Key/login screens are not copied into the permanent public ledger.
        phase=result.get('last_phase') or ''
        if any(x in phase for x in ('PASSWORD','KEY')): result['last_question']='[sensitive prompt screen retained only in disposable CI evidence]'
        elif not result.get('boot_screen'):
            for name in ('blocked-question.png','unexpected-localization.png','stalled.png','installation-complete.png','latest.png'):
                if name not in names: continue
                info=names[name]
                if not 24<=info.file_size<=3*1024*1024: continue
                png=z.read(info)
                if png[:8]!=b'\x89PNG\r\n\x1a\n' or png[12:16]!=b'IHDR': continue
                w,h=struct.unpack('>II',png[16:24])
                if not (1<=w<=4096 and 1<=h<=4096): continue
                screenshot=png; result['retained_screen']=name; break
    return result,screenshot
def main():
    p=argparse.ArgumentParser(); p.add_argument('run_id',type=int); a=p.parse_args()
    run=api('/actions/runs/'+str(a.run_id))
    if run['name'] not in WORKFLOWS: raise ValueError('unapproved workflow')
    label,path,artifact=WORKFLOWS[run['name']]
    if run['head_branch']!='main' or run['head_repository']['full_name']!=REPO or run['event'] not in ('push','workflow_dispatch') or run['status']!='completed' or run['path'].split('@')[0]!=path:
        raise ValueError('untrusted or unfinished run')
    if not re.fullmatch('[0-9a-f]{40}',run['head_sha']): raise ValueError('bad source sha')
    out={'schema':1,'run_id':a.run_id,'workflow':run['name'],'source_commit':run['head_sha'],'finished_at':run['updated_at'],'conclusion':run['conclusion'],'run_url':'https://github.com/'+REPO+'/actions/runs/'+str(a.run_id),'certification':'NONE: lab result only'}
    screen=None
    if artifact:
        artifacts=api('/actions/runs/'+str(a.run_id)+'/artifacts')['artifacts']
        matches=[x for x in artifacts if x['name']==artifact and not x['expired']]
        if len(matches)==1:
            ident=int(matches[0]['id']); out['artifact_url']=out['run_url']+'/artifacts/'+str(ident)
            try: out['evidence'],screen=inspect_archive(get('/'.join(['https://api.github.com/repos',REPO,'actions/artifacts',str(ident),'zip'])))
            except (ValueError,KeyError,zipfile.BadZipFile,OSError) as e: out['evidence_error']=type(e).__name__
        else: out['evidence_error']='artifact absent or ambiguous'
    folder=ROOT/'runs'; folder.mkdir(exist_ok=True)
    if screen is not None:
        name=str(a.run_id)+'.png'; (folder/name).write_bytes(screen); out['screen_file']='runs/'+name
    data=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
    (folder/(str(a.run_id)+'.json')).write_text(data)
    latest=ROOT/('latest-'+label+'.json')
    if not latest.exists() or int(json.loads(latest.read_text())['run_id'])<=a.run_id: latest.write_text(data)
    print('Recorded terminal run status:',a.run_id,run['conclusion'])
if __name__=='__main__': main()
