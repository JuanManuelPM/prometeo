def compact_fire(i):
    sparks=[' . * . ',' * . * ',' . . * ',' * * . '][i%4]
    return [
        '                 '+sparks,
        '                    /\\',
        '                   (  )',
        '            O       ||       o',
        '           /|\\_____/||_____ /|\\',
        '           / \\              / \\',
        '        PROMETEO ENTREGA EL FUEGO',
    ]

def welcome(home):
    """Exactly one successful rendered menu; failures before render remain retryable."""
    require(os.isatty(0) and os.isatty(1),'La bienvenida necesita una terminal interactiva')
    state=safe_dir(home,'.local/state/prometeo-welcome')
    safe_directory(state,owner=os.getuid(),private=True)
    flag=state/'rendered-v1'
    fd=os.open(state/'lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC,0o600)
    try:
        st=os.fstat(fd)
        require(stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_nlink==1 and not st.st_mode&0o077,'unsafe welcome lock')
        try: fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: return
        if os.path.lexists(flag):
            require(regular(flag,64,True)==b'menu-rendered\n','invalid welcome marker')
            return
        # Release lock only on menu exit. Marker is committed after first real screen draw.
        done=False
        def ready():
            nonlocal done
            if not done: atomic(flag,b'menu-rendered\n'); done=True
        return menu(ready)
    finally: os.close(fd)

def recovery_menu():
    actions={'1':'init','2':'backup','3':'check','4':'snapshots','5':'restore'}
    print('1 Crear repositorio  2 Respaldar  3 Verificar  4 Versiones  5 Restaurar')
    print('6 Identidad privada y cápsulas  0 Volver')
    c=input('> ').strip()
    if c=='6':
        print('Bóveda: documents / google / whatsapp / instagram / chatgpt')
        label=input('Bóveda: ').strip()
        action=input('Acción (init/open/close/status/browser): ').strip()
        if action in ('init','open','close','status','browser') and label in ('documents','google','whatsapp','instagram','chatgpt'):
            return module_call('identity.py',[action,label])
        return
    if c not in actions: return
    action=actions[c]
    repo=input('Ruta absoluta del repositorio local: ').strip()
    key=input('Ruta absoluta del archivo de contraseña privado (0600): ').strip()
    require(repo.startswith('/') and key.startswith('/'),'Rutas absolutas requeridas')
    args=[action,'--repo',repo,'--password-file',key]
    if action=='backup':
        source=input('Directorio específico dentro de HOME: ').strip(); require(source.startswith('/'),'Ruta absoluta requerida'); args+=['--source',source]
    if action=='restore':
        snap=input('ID completo del snapshot (64 hex): ').strip(); dest=input('Directorio privado nuevo y vacío: ').strip()
        require(dest.startswith('/') and re.fullmatch('[a-f0-9]{64}',snap),'Destino absoluto e ID completo requeridos')
        args+=['--snapshot',snap,'--dest',dest]
    if action in ('init','backup','restore'):
        if input('Confirmar operación local con datos de prueba [s/N]? ').strip().lower()!='s': return
    return module_call('ops.py',args)
