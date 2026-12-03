#!/usr/bin/env python3
"""One-time R4 transport enrollment using an existing GitHub CLI login only."""
import base64, json, os, pathlib, re, shutil, stat, subprocess, sys, tempfile
OWNER='JuanManuelPM'; OWNER_ID=72280945
ROOT=pathlib.Path.home()/'.local/state/prometeo-independent/transport'
QUEUE={'schema':'prometeo.queue/4','jobs':[]}
RESULTS={'schema':'prometeo.results/4','results':[]}
class Stop(Exception): pass
def require(v,msg):
    if not v: raise Stop(msg)
def run(cmd, data=None, env=None, timeout=60):
    return subprocess.run(cmd,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=timeout,check=False)
class API:
    def __init__(self):
        self.gh=shutil.which('gh'); require(self.gh,'GitHub CLI no está instalado. No se cambió nada.')
        self.env=os.environ.copy()
        for k in ('GH_TOKEN','GITHUB_TOKEN','GH_ENTERPRISE_TOKEN','GITHUB_ENTERPRISE_TOKEN','GH_DEBUG','DEBUG','GH_REPO','GH_HOST'):
            self.env.pop(k,None)
        self.env.update(GH_PROMPT_DISABLED='1',GH_NO_UPDATE_NOTIFIER='1',GH_NO_EXTENSION_UPDATE_NOTIFIER='1')
    def call(self,path,method='GET',data=None,missing=False):
        cmd=[self.gh,'api','--hostname','github.com','--method',method,path]
        if data is not None: cmd+=['--input','-']
        r=run(cmd,None if data is None else json.dumps(data).encode(),self.env)
        if r.returncode:
            if missing and re.search(rb'HTTP 404\b',r.stderr): return None
            raise Stop('GitHub no autorizó '+method+' '+path.split('?')[0]+'. No se ampliaron permisos.')
        try: return json.loads(r.stdout)
        except ValueError: raise Stop('Respuesta GitHub inesperada.')
def public_keys(root):
    require(root.is_dir() and not root.is_symlink() and root.stat().st_uid==os.getuid() and not root.stat().st_mode&0o077,'No se encuentra el piloto R4 o sus permisos son inseguros.'); out={}
    for side in ('inbox','results'):
        priv=root/(side+'.key'); pub=root/(side+'.pub')
        for f in (priv,pub):
            require(f.is_file() and not f.is_symlink() and f.stat().st_uid==os.getuid(),'Archivo de clave inválido.')
        require(stat.S_IMODE(priv.stat().st_mode)&0o077==0,'Permisos inseguros de clave privada.')
        s=pub.read_text().strip(); require(re.fullmatch(r'ssh-ed25519 [A-Za-z0-9+/=]{68}',s),'Clave pública no válida.')
        from cryptography.hazmat.primitives import serialization
        k=serialization.load_ssh_private_key(priv.read_bytes(),None)
        actual=k.public_key().public_bytes(serialization.Encoding.OpenSSH,serialization.PublicFormat.OpenSSH).decode()
        require(actual==s,'Las claves pública y privada no coinciden.')
        out[side]=s
    require(out['inbox']!=out['results'],'Las claves deben ser distintas.'); return out
def repository(api,side):
    name='prometeo-'+side; path=f'repos/{OWNER}/{name}'; info=api.call(path,missing=True)
    if info is None:
        info=api.call('user/repos','POST',{'name':name,'private':True,'auto_init':False,'description':'Prometeo R4: canal privado exclusivo'})
    require(info.get('full_name')==f'{OWNER}/{name}' and info.get('private') is True and not info.get('archived') and info.get('owner',{}).get('id')==OWNER_ID and info.get('permissions',{}).get('admin') is True,'Repositorio no privado, archivado o sin administración. Se detuvo.')
    require(info.get('default_branch')=='main','Rama predeterminada incompatible; no se modificó.')
    return path
def validate_content(api,path,side):
    branches=api.call(path+'/branches?per_page=100'); require(isinstance(branches,list) and len(branches)<100,'Lista de ramas inesperada.')
    names=[x.get('name') for x in branches]; require(names in ([],['main']),'Repositorio no exclusivo: contiene otras ramas.')
    if not names:
        if side=='inbox': api.call(path+'/contents/queue.json','PUT',{'message':'Inicializar cola Prometeo','content':base64.b64encode(json.dumps(QUEUE).encode()).decode(),'branch':'main'})
        return
    entries=api.call(path+'/contents?ref=main'); allowed={'queue.json','README.md'} if side=='inbox' else {'results.json'}
    require(isinstance(entries,list) and all(x.get('name') in allowed and x.get('type')=='file' for x in entries),'Repositorio contiene archivos ajenos. No se autorizó acceso.')
    fname='queue.json' if side=='inbox' else 'results.json'; found=[x for x in entries if x.get('name')==fname]
    if not found:
        require(side=='inbox','Repositorio de resultados incompatible.')
        api.call(path+'/contents/queue.json','PUT',{'message':'Inicializar cola Prometeo','content':base64.b64encode(json.dumps(QUEUE).encode()).decode(),'branch':'main'}); return
    obj=api.call(path+'/contents/'+fname+'?ref=main'); require(obj.get('encoding')=='base64' and obj.get('size',999999)<=65536,'Formato de archivo incompatible.')
    value=json.loads(base64.b64decode(obj['content'])); field='jobs' if side=='inbox' else 'results'
    require(isinstance(value,dict) and set(value)=={'schema',field} and value['schema']==(QUEUE if side=='inbox' else RESULTS)['schema'] and isinstance(value[field],list),'Esquema de buzón incompatible.')
def key(api,path,side,pub):
    keys=api.call(path+'/keys?per_page=100'); require(isinstance(keys,list) and len(keys)<100,'Lista de claves inesperada.')
    expected=side=='inbox'; matches=[x for x in keys if ' '.join(x.get('key','').split()[:2])==pub]
    require(len(keys)<=1 and len(matches)<=1,'Existen otras claves en el repositorio; no se modificaron.')
    if matches:
        require(matches[0].get('read_only') is expected and matches[0].get('enabled',True) is True,'La clave existente tiene permiso incorrecto. No se cambió.')
        return
    require(not keys,'Existen otras claves en el repositorio; no se modificaron.')
    api.call(path+'/keys','POST',{'title':'Prometeo R4 '+side,'key':pub,'read_only':expected})
    keys=api.call(path+'/keys?per_page=100'); require(len(keys)==1 and ' '.join(keys[0].get('key','').split()[:2])==pub and keys[0].get('read_only') is expected and keys[0].get('enabled',True) is True,'No se verificó la autorización.')
def configure(api,keys):
    identity=api.call('user'); require(identity.get('id')==OWNER_ID and identity.get('login')==OWNER,'La sesión GitHub pertenece a otra cuenta. No se cambió nada.')
    paths={s:repository(api,s) for s in ('inbox','results')}
    for s,p in paths.items(): validate_content(api,p,s)
    for s,p in paths.items(): key(api,p,s,keys[s])
    return paths
def smoke(root):
    # Real SSH read, and first empty result publication using only the dedicated key.
    host=root/'known_hosts'; pin='github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl'
    require(host.is_file() and not host.is_symlink() and host.read_text().strip()==pin,'Huella de GitHub distinta de la fijada en R4.')
    import shlex
    for s in ('inbox','results'):
        env={'PATH':'/usr/bin:/bin','HOME':str(root),'LANG':'C','GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null','GIT_TERMINAL_PROMPT':'0','GIT_ALLOW_PROTOCOL':'ssh','GIT_AUTHOR_NAME':'Prometeo enrollment','GIT_AUTHOR_EMAIL':'prometeo@localhost','GIT_COMMITTER_NAME':'Prometeo enrollment','GIT_COMMITTER_EMAIL':'prometeo@localhost'}
        env['GIT_SSH_COMMAND']=shlex.join(['ssh','-F','/dev/null','-o','BatchMode=yes','-o','IdentitiesOnly=yes','-o','IdentityAgent=none','-o','StrictHostKeyChecking=yes','-o','HostKeyAlgorithms=ssh-ed25519','-o','GlobalKnownHostsFile=/dev/null','-o','UserKnownHostsFile='+str(host),'-o','ConnectTimeout=10','-i',str(root/(s+'.key'))])
        url=f'git@github.com:{OWNER}/prometeo-{s}.git'
        with tempfile.TemporaryDirectory(prefix='prometeo-enroll-') as tmp:
            def git(*args,data=None):
                r=run(['git','-c','core.hooksPath=/dev/null','-c','protocol.ext.allow=never','-c','fetch.fsckObjects=true','--git-dir',tmp,*args],data,env,35)
                require(r.returncode==0,'Conexión SSH '+s+' no verificada. Repetir el mismo procedimiento es seguro.')
                return r.stdout
            git('init','--bare','--initial-branch=main')
            head=git('ls-remote','--refs',url,'refs/heads/main').strip()
            if not head:
                require(s=='results','INBOX no inicializado.')
                blob=git('hash-object','-w','--stdin',data=json.dumps(RESULTS).encode()).strip()
                tree=git('mktree',data=b'100644 blob '+blob+b'\tresults.json\n').decode().strip()
                commit=git('commit-tree',tree,'-m','Prometeo: prueba inicial de retorno SSH').decode().strip()
                git('push',url,commit+':refs/heads/main')
            git('fetch','--no-tags','--no-recurse-submodules',url,'refs/heads/main:refs/heads/received')
            name='queue.json' if s=='inbox' else 'results.json'
            spec='refs/heads/received:'+name
            require(git('cat-file','-t',spec).strip()==b'blob' and int(git('cat-file','-s',spec))<=65536,'Buzón remoto incompatible.')
            obj=json.loads(git('cat-file','blob',spec)); field='jobs' if s=='inbox' else 'results'
            require(isinstance(obj,dict) and set(obj)=={'schema',field} and obj['schema']==(QUEUE if s=='inbox' else RESULTS)['schema'] and isinstance(obj[field],list),'Buzón remoto incompatible.')
def main():
    try:
        require(os.geteuid()!=0,'Ejecutar sin sudo.'); keys=public_keys(ROOT); api=API(); configure(api,keys); smoke(ROOT)
        print('PROMETEO: BUZONES_Y_CLAVES_VERIFICADOS. Si RESULTS estaba vacío, se publicó su primera respuesta. No se activaron servicios.')
    except (Stop,OSError,ValueError,ImportError,subprocess.SubprocessError) as e:
        print('PROMETEO: DETENIDO. '+(str(e) if isinstance(e,Stop) else 'Error local o de red. No se muestran credenciales.'),file=sys.stderr); return 1
    return 0
if __name__=='__main__': sys.exit(main())
