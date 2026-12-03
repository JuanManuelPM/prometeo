
# Candidate V2: local modules are embedded as immutable source data at assembly.
import math
import contextlib
import unicodedata
import datetime as dt
import argparse

def verify_bundle():
    require(set(BUNDLE)==set(BUNDLE_SHA),'bundle mismatch')
    for name,data in BUNDLE.items():
        require(re.fullmatch(r'[a-zA-Z0-9_.-]+',name) and digest(data.encode())==BUNDLE_SHA[name],'bundle integrity: '+name)
        compile(data,name,'exec')
    return True

def module_call(name,args):
    verify_bundle()
    require(name in ('profiles.py','ops.py','factory.py'),'unknown local module')
    with tempfile.TemporaryDirectory(prefix='prometeo-module-') as d:
        folder=Path(d)
        for file,source in BUNDLE.items(): (folder/file).write_text(source,encoding='utf-8')
        # No remote execution. These sources were packaged into the verified launcher.
        if name=='factory.py': args=[*args,'--launcher',str(Path(__file__).resolve())]
        return subprocess.run(['/usr/bin/python3','-I',str(folder/name),*args],check=False).returncode

def candidate_health(data):
    with tempfile.TemporaryDirectory(prefix='prometeo-health-') as d:
        p=Path(d)/'candidate.py'; p.write_bytes(data)
        env={'HOME':d,'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','TERM':'dumb','PYTHONDONTWRITEBYTECODE':'1'}
        try:
            result=subprocess.run(['/usr/bin/python3','-I',str(p),'--healthcheck'],cwd=d,env=env,stdin=subprocess.DEVNULL,capture_output=True,timeout=12)
            return result.returncode==0 and result.stdout==b'PROMETEO_HEALTH_OK\n'
        except (OSError,subprocess.TimeoutExpired): return False

def local_store(home):
    state=safe_dir(home,'.local/state/prometeo-launcher')
    dest=location(home)
    return Store(dest,state)

def install_v2(home,data,consent):
    verify_bundle(); store=local_store(home); dest=store.dest
    rescue=dest.with_name('prometeo-rescate'); rescue_data=BUNDLE['ops.py'].encode()
    if os.path.lexists(rescue): require(regular(rescue)==rescue_data,'existing rescue differs; leave untouched')
    existing=regular(dest) if os.path.lexists(dest) else None
    if existing is not None and existing!=data: require(consent(),'cancelled')
    require(candidate_health(data),'launcher healthcheck failed')
    with store.locked():
        require(not os.path.lexists(store.journal),'pending transaction; use prometeo-rescate')
        if not os.path.lexists(rescue): atomic(rescue,rescue_data,0o700)
        else: require(regular(rescue)==rescue_data,'rescue changed')
        if existing is None:
            require(not os.path.lexists(dest),'launcher appeared during install')
            atomic(dest,data,0o700); require(regular(dest)==data,'readback mismatch'); return dest
        require(regular(dest)==existing,'launcher changed during install')
    if existing!=data: store.activate(data,digest(existing),candidate_health,lambda:True)
    return dest

def fetch(path,limit=262144,deadline=None):
    require(re.fullmatch(r'(main|[0-9a-f]{40})/linux/launcher/[a-zA-Z0-9_.-]+',path),'outside release channel')
    seconds=15 if deadline is None else min(15,deadline-time.monotonic())
    require(seconds>=1,'consultation timed out')
    with tempfile.TemporaryDirectory(prefix='prometeo-fetch-') as d:
        target=Path(d)/'response'
        cmd=['/usr/bin/curl','-q','--silent','--show-error','--fail','--proto','=https','--connect-timeout','5','--max-time',str(seconds),'--max-filesize',str(limit),'--output',str(target),'--write-out','%{http_code}',CHANNEL+path]
        result=subprocess.run(cmd,capture_output=True,stdin=subprocess.DEVNULL,timeout=seconds+1)
        require(result.returncode==0 and result.stdout==b'200','HTTPS request failed or redirected')
        return regular(target,limit)

def update(home):
    deadline=time.monotonic()+20
    store=local_store(home); cache=store.state/'catalog.json'
    try:
        data=fetch('main/'+PATH+'/status.json',deadline=deadline); lines=news(data)
        atomic(cache,data); print('\n'.join(lines))
    except Exception as e:
        print('Sin consulta actual: '+visible(e))
        if cache.exists(): print('COPIA LOCAL, NO ACTUALIZADA\n'+'\n'.join(news(regular(cache,262144,True))))
        return
    if not TRUST.exists(): print('Actualización de código bloqueada: falta clave independiente de producción.'); return
    # Read signed release from fixed origin; the status catalog cannot authorize execution.
    key=trusted_keyring(); raw=fetch('main/'+PATH+'/release.json',65536,deadline)
    sig=fetch('main/'+PATH+'/release.sig',65536,deadline); verify_signature(raw,sig,key)
    floor_path=store.state/'highest-version'; floor=VERSION
    if floor_path.exists(): floor=max(floor,int(regular(floor_path,64,True).decode('ascii')))
    m=manifest(raw,datetime.datetime.now(datetime.timezone.utc),floor)
    data=fetch(m['commit']+'/'+PATH+'/prometeo.py',LIMIT,deadline)
    require(digest(data)==m['sha256'],'release digest mismatch')
    tree=ast.parse(data,'<signed-release>'); versions=[node.value.value for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='VERSION' for t in node.targets) and isinstance(node.value,ast.Constant)]
    require(versions==[m['version']],'release version mismatch')
    compile(tree,'<signed-release>','exec')
    if not store.dest.exists(): print('Primero instalar la copia local mediante prometeo --install.'); return
    require(regular(store.dest)==Path(__file__).read_bytes(),'active launcher changed; reopen it')
    def health_and_floor(payload):
        if not candidate_health(payload): return False
        # Conservative anti-replay: if later activation fails, require a higher signed version.
        atomic(floor_path,str(m['version']).encode()); return True
    store.activate(data,digest(Path(__file__).read_bytes()),health_and_floor,lambda:input('Instalar release firmada '+str(m['version'])+' [s/N]? ').strip().lower()=='s')
    print('Versión activada y verificada. Cerrá y volvé a abrir. Rescate independiente conservado.')

def donut_frame(i):
    # Original mathematical torus renderer. Small fixed canvas, no external assets.
    w,h=34,14; out=[' ']*(w*h); z=[-1e9]*(w*h)
    a=i*.14; b=i*.09; palette='.,-~:;=!*#$@'
    for j in range(0,628,19):
        t=j/100; ct,st=math.cos(t),math.sin(t)
        for k in range(0,628,11):
            p=k/100; cp,sp=math.cos(p),math.sin(p)
            x=(1.6+.65*ct)*cp; y=(1.6+.65*ct)*sp; zz=.65*st
            yy=y*math.cos(a)-zz*math.sin(a); depth=y*math.sin(a)+zz*math.cos(a)
            xx=x*math.cos(b)-yy*math.sin(b); yy2=x*math.sin(b)+yy*math.cos(b)
            perspective=4/(4.5-depth); col=int(w/2+xx*7*perspective); row=int(h/2+yy2*3.2*perspective)
            lum=ct*cp*.35+ct*sp*.2+st*.6
            if 0<=col<w and 0<=row<h and depth>z[row*w+col]:
                z[row*w+col]=depth; out[row*w+col]=palette[min(len(palette)-1,max(0,int((lum+1)*5.5)))]
    return [''.join(out[j*w:(j+1)*w]) for j in range(h)]

def choose(screen,options):
    try: curses.curs_set(0)
    except curses.error: pass
    screen.keypad(True)
    color=0
    if curses.has_colors() and 'NO_COLOR' not in os.environ:
        curses.start_color(); curses.use_default_colors(); curses.init_pair(1,curses.COLOR_YELLOW,-1); color=curses.color_pair(1)
    art_type='fire' if time.time_ns()%2==0 else 'donut'
    animated=os.environ.get('PROMETEO_NO_ANIMATION')!='1'
    selected=0
    def put(y,s,attr=0):
        h,w=screen.getmaxyx()
        if 0<=y<h-1 and w>2:
            s=s[:w-2]
            try: screen.addstr(y,max(1,(w-len(s))//2),s,attr)
            except curses.error: pass
    def draw(n):
        screen.erase(); h,w=screen.getmaxyx()
        if h<7 or w<20: put(1,'Ampliar terminal / Q salir'); screen.refresh(); return
        art=[]
        if animated and h>=len(options)+20 and w>=38: art=frame(n) if art_type=='fire' else donut_frame(n)
        y=1
        for line in art: put(y,line,color); y+=1
        put(y,'P R O M E T E O',curses.A_BOLD); y+=1; put(y,'CANDIDATO LOCAL / v'+str(VERSION)); y+=2
        count=max(1,h-y-2); start=min(max(0,selected-count+1),max(0,len(options)-count))
        for j in range(start,min(len(options),start+count)):
            put(y+j-start,('> ' if j==selected else '  ')+options[j],curses.A_REVERSE if j==selected else 0)
        put(h-2,'Flechas / Enter / Q salir'); screen.refresh()
    screen.timeout(65 if animated else -1)
    for n in range(12 if animated else 1):
        draw(n); key=screen.getch()
        if key!=-1: break
    screen.timeout(-1)
    while True:
        draw(0)
        if key==-1: key=screen.getch()
        if key in (ord('q'),27): return len(options)-1
        if key in (10,13,curses.KEY_ENTER) and screen.getmaxyx()[0]>=7 and screen.getmaxyx()[1]>=20: return selected
        if key==curses.KEY_UP: selected=(selected-1)%len(options)
        if key==curses.KEY_DOWN: selected=(selected+1)%len(options)
        key=-1

def profiles_menu():
    choices=['BASE','HACKER','MINIMAL','FRIENDLY','WORKSTATION','LABORATORY']
    for i,name in enumerate(choices,1): print(i,name)
    print('0 Volver | I Inventario | R Revertir')
    choice=input('> ').strip().lower()
    if choice=='i': return module_call('profiles.py',['inventory'])
    if choice=='r': return module_call('profiles.py',['rollback'])
    if choice.isdigit() and 1<=int(choice)<=len(choices):
        name=choices[int(choice)-1]; module_call('profiles.py',['plan',name])
        if input('Aplicar si dependencias y usuario son compatibles [s/N]? ').lower()=='s': return module_call('profiles.py',['apply',name])

def recovery_menu():
    print('Respaldo: prometeo respaldo [init|backup|check|snapshots|restore] --repo RUTA --password-file ARCHIVO ...')
    print('Recuperación independiente: prometeo-rescate versions / recover-launcher / rollback-launcher --snapshot HASH')
    print('Restaurar sólo a una carpeta privada nueva y vacía; sin overwrite de documentos.')
    print('Usar únicamente datos de prueba hasta certificación integral.')

def menu():
    options=['Actualizar / pendientes','Diagnóstico local','Escritorios / inventario','Preparar ISO candidata','Respaldo / recuperación','Salir']
    while True:
        if os.isatty(0) and os.isatty(1) and os.environ.get('TERM') not in ('','dumb',None):
            try: n=curses.wrapper(choose,options)
            except curses.error: n=-1
        else: n=-1
        if n==-1:
            print('PROMETEO · candidato')
            for i,s in enumerate(options,1): print(i,s)
            try: n=int(input('> '))-1
            except (EOFError,ValueError): return
        if n==len(options)-1: return
        try:
            if n==0: update(Path.home())
            elif n==1: print(json.dumps(report(Path.home()),ensure_ascii=False,indent=2))
            elif n==2: profiles_menu()
            elif n==3:
                print('Construcción local solamente. No escribe USB ni certifica instalación.')
                if input('Preparar imagen candidata [s/N]? ').lower()=='s': module_call('factory.py',['prepare'])
            elif n==4: recovery_menu()
        except (Exception,KeyboardInterrupt) as e: print('Detenido: '+visible(e))
        try: input('Enter para volver. ')
        except EOFError: return

def launcher_main():
    args=sys.argv[1:]
    if args==['--healthcheck']: verify_bundle(); print('PROMETEO_HEALTH_OK'); return
    if args==['--self-test']: return main()
    require(os.geteuid()!=0,'ejecutar sin sudo')
    if args==['--install']:
        d=install_v2(Path.home(),Path(__file__).read_bytes(),lambda:input('Guardar copia y sustituir lanzador existente [s/N]? ').lower()=='s'); print('Instalado:',d); return
    if args==['diagnostico']: print(json.dumps(report(Path.home()),ensure_ascii=False,indent=2)); return
    if args==['actualizar']: return update(Path.home())
    if args==['inventario']: return module_call('profiles.py',['inventory'])
    if args and args[0]=='perfiles': return module_call('profiles.py',args[1:] or ['list'])
    if args==['preparar']: return module_call('factory.py',['prepare'])
    if args and args[0]=='respaldo': return module_call('ops.py',args[1:])
    if args==['recuperar']: return recovery_menu()
    if args==['usb']: raise ValueError('Escritura USB bloqueada hasta puertas de aceptación integrales')
    if args: raise ValueError('Uso: prometeo [actualizar|diagnostico|perfiles|inventario|preparar|respaldo|recuperar]')
    return menu()

if __name__=='__main__':
    try: raise SystemExit(launcher_main() or 0)
    except (Exception,KeyboardInterrupt) as exc: print('PROMETEO: '+visible(exc),file=sys.stderr); raise SystemExit(1)
