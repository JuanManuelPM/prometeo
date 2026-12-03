#!/usr/bin/env python3
"""One sequential real-media experiment. Screen is the oracle; no serial UI override.
No host disks, no fixed credentials in ISO, no VM shares. QMP types only synthetic
answers into known installer dialogs; unknown questions stop with screenshots.
"""
import contextlib,hashlib,importlib.util,json,os,re,secrets,shutil,socket,subprocess,sys,tempfile,time,unicodedata
from pathlib import Path
from PIL import Image,ImageOps
import assemble,media
HERE=Path(__file__).resolve().parent
OUT=HERE/'evidence'
def req(ok,msg):
    if not ok: raise RuntimeError(msg)
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m); return m
def qmp(f,cmd,args=None):
    request={'execute':cmd}
    if args is not None: request['arguments']=args
    f.write((json.dumps(request)+'\n').encode()); f.flush()
    while True:
        row=f.readline()
        if not row: raise RuntimeError('QMP EOF')
        obj=json.loads(row)
        if 'error' in obj: raise RuntimeError(str(obj['error']))
        if 'return' in obj: return obj['return']
def norm(s):
    s=unicodedata.normalize('NFKD',s.lower())
    return re.sub(r'\s+',' ',''.join(c for c in s if not unicodedata.combining(c))).strip()
def classify(s):
    # Kernel logs are not dialog text; a question mark is not evidence of a prompt.
    n=norm(s)
    if len(re.findall(r'(?m)^\s*.?\s*\d+\.\d{4,}',s))>=3 or ('run /init as init process' in n):
        return 'BOOT','WORKING'
    if re.search(r'error de instalacion|installation step failed|no se pudo instalar|failed to install|bad archive mirror',n):
        return 'ERROR','DEBIAN_ERROR'
    checks=[
      ('LANGUAGE','WAITING',r'select a language|seleccione (un |el )?idioma|choose language'),
      ('KEYBOARD','WAITING',r'keymap to use|distribucion del teclado|mapa de teclado|keyboard layout'),
      ('COUNTRY','WAITING',r'select your location|seleccione su ubicacion|seleccione.*pais|country, territory'),
      ('PASSWORD_CONFIRM','WAITING',r'(vuelva a introducir|repita|introduzca de nuevo|re-enter|verify).{0,90}(contrasena|frase|password|passphrase)'),
      ('ENCRYPT_KEY','WAITING',r'frase de (contrasena|paso)|contrasena de cifrado|encryption passphrase|passphrase for'),
      ('USER_PASSWORD','WAITING',r'contrasena (para|del|de) (el |la )?(nuevo )?usuario|password for the new user|choose a password'),
      ('DISK_SELECT','WAITING',r'seleccione.*disco.*particion|select disk to partition|disco a particionar'),
      ('ERASE','WAITING',r'(borrar|erase).{0,80}(datos|data).{0,80}(disco|disk)|erase data on'),
      ('LVM_CONFIRM','WAITING',r'(escribir|write).{0,80}(cambios|changes).{0,100}(lvm|volumen|volume)'),
      ('PARTITION_CONFIRM','WAITING',r'(escribir|write).{0,80}(cambios|changes).{0,80}(disco|disk)|write the changes to disks'),
      ('PARTITION_MENU','WAITING',r'finalizar el particionado|finish partitioning and write changes'),
      ('GRUB_SELECT','WAITING',r'dispositivo.*(cargador|arranque)|device for boot loader installation'),
      ('GRUB_CONFIRM','WAITING',r'instalar.*grub.*(unidad|disco)|install.*grub.*(drive|disk)'),
      ('FINISH','WAITING',r'instalacion (completada|terminada)|installation complete|installation is complete'),
      ('ERROR','WAITING',r'error de instalacion|installation step failed|no se pudo instalar|failed to install|bad archive mirror'),
      ('QUESTION_UNKNOWN','WAITING',r'\?|\bsi\s+no\b|\byes\s+no\b|<continuar>|<continue>'),
      ('PACKAGES','WORKING',r'seleccionar e instalar programas|select and install software|instalando (los )?programas|installing software|configurando.*paquete'),
      ('BASE','WORKING',r'instalando.*sistema base|installing the base system|retrieving|descargando|extrayendo|unpacking'),
      ('PARTITION','WORKING',r'particionado|partitioning|configurando el cifrado|configuring encrypted'),
      ('NETWORK','WORKING',r'configurando la red|configuring the network|detectando.*red|detecting network'),
      ('MEDIA','WORKING',r'(detectando|analizando|escaneando).*medio|detecting.*media|scanning.*media|cargando.*componentes|loading.*components'),
      ('BOOT','WORKING',r'linux version|booting|iniciando|loading|cargando'),
    ]
    for phase,status,pattern in checks:
        if re.search(pattern,n): return phase,status
    return 'UNCLASSIFIED','UNKNOWN'
def read_ocr(image, scratch, lang='spa+eng', scale=1, timeout=12, psm=6, runner=subprocess.run):
    """An OCR error is data, never a VM-control exception."""
    start=time.monotonic()
    try:
        gray=ImageOps.autocontrast(ImageOps.grayscale(image))
        if scale!=1: gray=gray.resize((gray.width*scale,gray.height*scale))
        gray.save(scratch)
        p=runner(['tesseract',str(scratch),'stdout','-l',lang,'--psm',str(psm)],
                 capture_output=True,text=True,timeout=timeout,
                 env={**os.environ,'OMP_THREAD_LIMIT':'1'})
        if p.returncode: return None,'exit '+str(p.returncode),time.monotonic()-start
        if not p.stdout.strip(): return None,'empty',time.monotonic()-start
        return p.stdout,None,time.monotonic()-start
    except (subprocess.TimeoutExpired,OSError) as e:
        return None,type(e).__name__,time.monotonic()-start

def selected_text(im, scratch, bios=False):
    """Conservative color-run detector; refuse ambiguous or unknown highlights.
    BIOS palette is calibrated against the retained 640x480 selected.png.
    Newt palette is provisional: a single connected red/blue row must be legible.
    """
    im=im.convert('RGB'); w,h=im.size; pix=im.load()
    bands=[]; previous=None
    for y in range(h):
        runs=[]; start=None
        for x in range(w):
            r,g,b=pix[x,y]
            match=(100<=r<=135 and 140<=g<=175 and 175<=b<=215) if bios else (
                (r>=110 and r>g+55 and r>b+55) or (b>=110 and b>r+55 and b>g+35))
            if match and start is None: start=x
            if not match and start is not None:
                if x-start>=max(32,w//18): runs.append((start,x))
                start=None
        if start is not None and w-start>=max(32,w//18): runs.append((start,w))
        # A selected row may contain glyphs, so use the union of aligned runs.
        if not runs: previous=None; continue
        a,b=max(runs,key=lambda t:t[1]-t[0])
        if previous is not None and y==previous[3] and min(b,previous[2])-max(a,previous[0])>=max(20,w//30):
            previous[0]=min(a,previous[0]); previous[2]=max(b,previous[2]); previous[3]=y+1
        else:
            previous=[a,y,b,y+1]; bands.append(previous)
    candidates=[(a,y,b,z) for a,y,b,z in bands if 7<=z-y<=max(34,h//12) and b-a>=max(40,w//15) and b-a<w*.94]
    if len(candidates)!=1: return None
    a,y,b,z=candidates[0]
    crop=im.crop((max(0,a-2),max(0,y-2),min(w,b+2),min(h,z+2)))
    text,err,_=read_ocr(crop,scratch,scale=3,psm=7)
    return norm(text) if text and not err else None

def replay_preflight():
    """Replay real retained kernel image before spending time rebuilding media."""
    fixture=HERE.parent/'results'/'runs'/'47187744917.png'
    req(fixture.is_file(),'historical OCR fixture absent')
    im=Image.open(fixture).convert('RGB')
    report=[]
    with tempfile.TemporaryDirectory() as d:
        scratch=Path(d)/'ocr.png'
        for lang in ('spa','eng','spa+eng'):
            for scale in (1,2):
                text,err,elapsed=read_ocr(im,scratch,lang=lang,scale=scale)
                report.append({'lang':lang,'scale':scale,'seconds':round(elapsed,3),'error':err,
                               'classification':classify(text) if text else None})
        def timeout(*a,**kw): raise subprocess.TimeoutExpired(a[0],kw['timeout'])
        failed,error,_=read_ocr(im,scratch,runner=timeout)
        req(failed is None and error=='TimeoutExpired','OCR timeout must be recoverable')
        recovered,error,_=read_ocr(im,scratch,lang='eng')
        req(recovered is not None and error is None,'OCR did not recover on next observation')
        req(classify('Installation step failed?')==('ERROR','DEBIAN_ERROR'),'error precedence')
        req(classify('unknown screen')==('UNCLASSIFIED','UNKNOWN'),'unknown screen')
    (OUT/'ocr-preflight.json').write_text(json.dumps(report,indent=2)+'\n')
    print('OCR_PREFLIGHT '+json.dumps(report),flush=True)

class VM:
    def __init__(self,temp,disk,usb=None):
        self.temp=temp; self.disk=disk; self.usb=usb
    def __enter__(self):
        self.sockpath=self.temp/'qmp'; self.sockpath.unlink(missing_ok=True)
        accel='kvm' if os.access('/dev/kvm',os.R_OK|os.W_OK) else 'tcg'
        req(self.disk.is_file() and self.disk.parent==self.temp,'guest disk not controlled')
        args=['qemu-system-x86_64','-machine','q35,accel='+accel,'-m','4096','-smp','2','-drive','if=none,format=qcow2,file='+str(self.disk)+',id=guest','-device','virtio-blk-pci,drive=guest,bootindex=2','-display','none','-serial','file:'+str(OUT/'kernel-serial.log'),'-monitor','none','-qmp','unix:'+str(self.sockpath)+',server=on,wait=off','-no-reboot','-nic','user,model=virtio-net-pci']
        if self.usb:
            req(self.usb.is_file() and self.usb.parent==self.temp,'not controlled USB file')
            args+=['-device','qemu-xhci,id=xhci','-drive','file='+str(self.usb)+',format=raw,if=none,id=medium,readonly=on','-device','usb-storage,drive=medium,bus=xhci.0,id=installerusb,bootindex=1']
        self.log=(OUT/('install-qemu.log' if self.usb else 'boot-qemu.log')).open('wb')
        self.proc=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=self.log,stderr=self.log)
        for _ in range(200):
            if self.sockpath.exists(): break
            req(self.proc.poll() is None,'QEMU exited before QMP'); time.sleep(.1)
        self.sock=socket.socket(socket.AF_UNIX); self.sock.settimeout(20); self.sock.connect(str(self.sockpath)); self.f=self.sock.makefile('rwb')
        req('QMP' in json.loads(self.f.readline()),'QMP greeting missing'); qmp(self.f,'qmp_capabilities')
        return self
    def __exit__(self,*exc):
        if self.proc.poll() is None:
            try: qmp(self.f,'quit')
            except (OSError,RuntimeError): pass
            try:self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:self.proc.kill(); self.proc.wait()
        self.f.close(); self.sock.close(); self.log.close()
    def key(self,k):
        qmp(self.f,'human-monitor-command',{'command-line':'sendkey '+k+' 80'}); time.sleep(.16)
    def type(self,s):
        for c in s:
            req(c in 'abcdefghijklmnopqrstuvwxyz0123456789 ','restricted synthetic typing')
            self.key('spc' if c==' ' else c)
    def capture(self,name='latest'):
        raw=self.temp/'screen.ppm'; qmp(self.f,'screendump',{'filename':str(raw)})
        with Image.open(raw) as source: im=source.convert('RGB')
        im.save(OUT/(name+'.png'))
        return im,hashlib.sha256(im.tobytes()).hexdigest()
    def screen(self,name='latest'):
        im,fp=self.capture(name)
        text,error,elapsed=read_ocr(im,self.temp/'ocr.png')
        with (OUT/'observations.jsonl').open('a') as f:
            f.write(json.dumps({'time':time.time(),'image':name+'.png','fingerprint':fp,
                                'ocr_error':error,'ocr_seconds':round(elapsed,3)})+'\n')
        if error:
            count=getattr(self,'ocr_failures',0)+1; self.ocr_failures=count
            im.save(OUT/('ocr-failure-%03d.png'%count))
        return text,fp
    def confirm_selected(self, pattern, name, bios=False):
        # Do not send Enter on an unrecognized, changed, or ambiguous selection.
        im,fp=self.capture(name)
        selected=selected_text(im,self.temp/'selection.png',bios=bios)
        with (OUT/'selections.jsonl').open('a') as f:
            f.write(json.dumps({'image':name+'.png','fingerprint':fp,'selected':selected,
                                'expected':pattern})+'\n')
        req(selected is not None and re.search(pattern,selected),'unverified selection: '+name)
        _,current=self.capture(name+'-before-enter')
        req(current==fp,'selection changed before confirmation: '+name)
        self.key('ret')
    def confirm_unchanged(self,fp):
        _,current=self.capture('before-input')
        req(current==fp,'dialog changed before typing')
def record(receipt,**kw):
    receipt.update(kw); (OUT/'result.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(kw,ensure_ascii=False),flush=True)
def install(vm,receipt,pw):
    last=None; stable=time.monotonic(); last_capture=0; start=stable
    booted=False; chosen=False; key_count=0; target_confirmed=False; locale_pass=False; actions=set(); unreadable_since=None; previous_fp=None
    while time.monotonic()-start<1500:
        if vm.proc.poll() is not None: raise RuntimeError('installer exited without confirmed finish')
        text,fp=vm.screen()
        if text is None:
            if unreadable_since is None: unreadable_since=time.monotonic()
            record(receipt,activity='READER_FAILURE',reader_failures=getattr(vm,'ocr_failures',0))
            req(time.monotonic()-unreadable_since<120,'READER_UNAVAILABLE: 120s without readable observation')
            previous_fp=None; time.sleep(2); continue
        unreadable_since=None
        phase,state=classify(text); n=norm(text)
        same_frame=fp==previous_fp; previous_fp=fp
        # Record transitions, not serial heartbeat. Ignore changing progress numerals for waiting detection.
        signature=(phase,state,re.sub(r'\d+','0',n)[:1200])
        now=time.monotonic()
        if signature!=last:
            last=signature; stable=now
            (OUT/'latest.txt').write_text(text)
            if phase!='UNCLASSIFIED' or now-last_capture>15:
                record(receipt,last_phase=phase,activity=state,last_question=text[:1600] if state=='WAITING' else None)
                last_capture=now
        if state=='DEBIAN_ERROR':
            vm.capture('debian-error'); raise RuntimeError('DEBIAN_ERROR: '+phase)
        if not booted and same_frame and 'prometeo' in n and ('install' in n or 'instal' in n):
            # Historical screenshots showed PROMETEO is the second BIOS item.
            vm.key('down'); time.sleep(.6)
            vm.confirm_selected(r'prometeo.*debian.*cifrad', 'selected', bios=True)
            booted=True; previous_fp=None; time.sleep(5); continue
        if phase in ('LANGUAGE','KEYBOARD','COUNTRY') and booted:
            vm.capture('unexpected-localization'); raise RuntimeError('unexpected locale/keyboard prompt: '+phase)
        if phase in ('USER_PASSWORD','ENCRYPT_KEY','PASSWORD_CONFIRM','DISK_SELECT') and booted and not locale_pass:
            locale_pass=True; record(receipt,localization_prompt_regression='PASS_NO_PROMPT_BEFORE_GUIDED_INPUT')
            vm.capture('localization-passed')
        # Inputs only after OCR recognized an allowlisted dialog. No generic "Enter until it works".
        if booted and state=='WAITING' and same_frame and now-stable>=1 and signature not in actions:
            acted=True
            if phase in ('USER_PASSWORD','ENCRYPT_KEY','PASSWORD_CONFIRM'):
                vm.confirm_unchanged(fp); vm.type(pw); vm.key('ret'); key_count+=1
            elif phase=='DISK_SELECT':
                req('vda' in n or 'virtio' in n,'cannot identify fresh virtio target from screen')
                # Home/first list option is allowed only if it visibly identifies vda and no other disk choice exists.
                rows=[x for x in text.splitlines() if re.search(r'\b(?:vda|sda|sdb|nvme)\b|virtio',norm(x))]
                req(len(rows)==1 and ('vda' in norm(rows[0]) or 'virtio' in norm(rows[0])),'ambiguous disk list')
                vm.key('home'); time.sleep(.5); vm.confirm_selected(r'\bvda\b|virtio','disk-selected'); chosen=True
            elif phase=='ERASE':
                req(chosen,'erase before explicit target selection')
                # Fresh synthetic disk only: choose No rather than unnecessary random overwrite.
                vm.key('right'); time.sleep(.5); vm.confirm_selected(r'^\W*no\W*
            elif phase in ('LVM_CONFIRM','PARTITION_CONFIRM'):
                req(chosen,'confirmation without explicit virtual disk selection')
                vm.key('left'); time.sleep(.5); vm.confirm_selected(r'^\W*(si|yes)\W*
            elif phase=='PARTITION_MENU':
                req(chosen,'partition menu without target')
                vm.key('end'); time.sleep(.5); vm.confirm_selected(r'finalizar.*particion|finish partitioning','partition-finish-selected')
            elif phase=='GRUB_CONFIRM':
                req(chosen and target_confirmed,'GRUB confirmation before target validation'); vm.key('left'); time.sleep(.5); vm.confirm_selected(r'^\W*(si|yes)\W*
            elif phase=='GRUB_SELECT':
                req(chosen and 'vda' in n and 'sda' not in n,'ambiguous GRUB destination'); vm.key('home'); time.sleep(.5); vm.confirm_selected(r'\bvda\b|virtio','grub-disk-selected')
            elif phase=='FINISH':
                req(locale_pass and chosen and target_confirmed and key_count>=2,'incomplete interaction evidence')
                vm.capture('installation-complete')
                record(receipt,installation='INSTALLER_REPORTED_COMPLETE',activity='WAITING_MEDIA_REMOVAL')
                # Guest shuts down/restarts; next run creates new VM without USB.
                vm.confirm_unchanged(fp); vm.key('ret'); time.sleep(8); return
            else: acted=False
            if acted:
                actions.add(signature); vm.capture('after-'+phase.lower()); previous_fp=None; time.sleep(4); continue
        if state=='WAITING' and now-stable>65:
            vm.capture('blocked-question'); raise RuntimeError('WAITING_USER: '+phase)
        if now-stable>300:
            vm.capture('stalled'); raise RuntimeError('STALLED_SCREEN: '+phase)
        time.sleep(2)
    raise RuntimeError('installation total budget exceeded')
def boot(vm,receipt,pw,second=False):
    start=time.monotonic(); unlocked=False; logged=False; terminal=False; last=None; stable=start; unreadable_since=None
    while time.monotonic()-start<240:
        req(vm.proc.poll() is None,'guest exited before desktop proof')
        text,fp=vm.screen('boot-latest')
        if text is None:
            if unreadable_since is None: unreadable_since=time.monotonic()
            record(receipt,activity='READER_FAILURE',reader_failures=getattr(vm,'ocr_failures',0))
            req(time.monotonic()-unreadable_since<90,'READER_UNAVAILABLE during boot')
            time.sleep(2); continue
        unreadable_since=None; n=norm(text)
        if n!=last: stable=time.monotonic(); last=n; record(receipt,boot_screen=text[:1200])
        if not unlocked and re.search(r'unlock disk|passphrase|desbloquear|frase de (paso|contrasena)|cryptsetup',n):
            vm.type(pw); vm.key('ret'); unlocked=True; time.sleep(5); continue
        if not logged and re.search(r'usuario|username|login|iniciar sesion|contrasena',n) and unlocked:
            vm.type('usuario'); vm.key('ret'); time.sleep(1); vm.type(pw); vm.key('ret'); logged=True; time.sleep(8); continue
        if logged and ('prometeo' in n or 'aplicaciones' in n or 'applications' in n):
            if not terminal:
                vm.screen('second-desktop' if second else 'first-desktop')
                # The first-login launcher should display its actual menu, not merely a healthcheck.
                if not second: req('prometeo' in n and ('actualizar' in n or 'pendientes' in n),'welcome menu not observed')
                else: req('actualizar' not in n,'welcome repeated after reboot')
                if not second: vm.key('q'); time.sleep(1)
                vm.key('alt-f2'); time.sleep(1); vm.type('xterm'); vm.key('ret'); time.sleep(2); terminal=True
                if second:
                    vm.type('cat documento'); vm.key('ret')
                else:
                    vm.type('nano documento'); vm.key('ret'); time.sleep(1); vm.type('prometeo prueba persistente'); vm.key('ctrl-o'); vm.key('ret'); vm.key('ctrl-x'); time.sleep(1); vm.type('cat documento'); vm.key('ret')
                time.sleep(2); continue
        if terminal and 'prometeo prueba persistente' in n:
            vm.screen('document-recovered' if second else 'document-created')
            record(receipt,document='PERSISTED_AFTER_REBOOT' if second else 'CREATED_AND_READ',unlocked=unlocked,login=logged)
            if not second: vm.type('systemctl reboot'); vm.key('ret'); time.sleep(12)
            return
        if time.monotonic()-stable>75: raise RuntimeError('boot stalled at recorded screen')
        time.sleep(3)
    raise RuntimeError('boot total budget exceeded')
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated CI only')
    OUT.mkdir(exist_ok=True)
    receipt={'scope':'one BIOS online experiment on exact R4 candidate, not released','installation':'NOT_RUN','document':'NOT_RUN','physical':'NOT_RUN','offline':'NOT_RUN'}
    record(receipt,status='OCR_PREFLIGHT',source_commit=os.environ.get('GITHUB_SHA','UNKNOWN'))
    replay_preflight()
    record(receipt,status='BUILDING')
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-') as d:
        t=Path(d); launcher=t/'prometeo'; launcher.write_text(assemble.assemble()); launcher.chmod(0o700)
        p=load('r4_launcher',launcher.with_suffix('.py')) if False else None
        # Extract the embedded dictionary without executing the launcher.
        import ast
        tree=ast.parse(launcher.read_text()); bundle=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='BUNDLE' for y in x.targets))
        folder=t/'bundle'; folder.mkdir()
        for name,data in bundle.items(): (folder/name).write_text(data)
        a=load('candidate_factory',folder/'factory.py'); r=a.configure(a.load_r2(),launcher)
        cache=t/'cache'; cache.mkdir(); stock,expected=r.get_iso(cache); iso,digest=r.build(stock,expected,cache)
        record(receipt,iso_sha512=digest,stock_sha512=expected,launcher_sha256=media.sha(launcher,'sha256'),iso_bytes=iso.stat().st_size,status='WRITING_EXACT_MEDIA')
        usb=t/'installer.raw'; media.write_media(iso,usb,digest); record(receipt,media_sha512=media.sha(usb),media_writer='PASS',status='INSTALLING')
        disk=t/'guest.qcow2'; subprocess.run(['qemu-img','create','-f','qcow2',str(disk),'32G'],check=True)
        pw='lab'+secrets.token_hex(7)
        try:
            with VM(t,disk,usb) as vm: install(vm,receipt,pw)
            req(media.sha(usb)==digest,'medium changed'); record(receipt,status='BOOT_WITHOUT_MEDIA')
            with VM(t,disk) as vm: boot(vm,receipt,pw)
            record(receipt,status='SECOND_BOOT')
            with VM(t,disk) as vm: boot(vm,receipt,pw,True)
            record(receipt,status='INCOMPLETE_POSTBOOT_PROOF',certification='NONE',missing=['LUKS2 from guest','locale/keymap/timezone from guest','unique document host hash','distinct boot IDs','menu reopen'])
            raise RuntimeError('postboot observations are not sufficient for certification')
        except Exception as e:
            record(receipt,status='FAIL',error=str(e)); raise
if __name__=='__main__': main()
,'erase-no')
            elif phase in ('LVM_CONFIRM','PARTITION_CONFIRM'):
                req(chosen,'confirmation without explicit virtual disk selection')
                vm.key('left'); vm.key('ret'); target_confirmed=True
            elif phase=='PARTITION_MENU':
                req(chosen,'partition menu without target')
                vm.key('end'); vm.key('ret')
            elif phase=='GRUB_CONFIRM':
                req(chosen and target_confirmed,'GRUB confirmation before target validation'); vm.key('left'); vm.key('ret')
            elif phase=='GRUB_SELECT':
                req(chosen and 'vda' in n and 'sda' not in n,'ambiguous GRUB destination'); vm.key('home'); vm.key('ret')
            elif phase=='FINISH':
                req(locale_pass and chosen and target_confirmed and key_count>=2,'incomplete interaction evidence')
                vm.screen('installation-complete')
                record(receipt,installation='INSTALLER_REPORTED_COMPLETE',activity='WAITING_MEDIA_REMOVAL')
                # Guest shuts down/restarts; next run creates new VM without USB.
                vm.key('ret'); time.sleep(8); return
            else: acted=False
            if acted:
                actions.add(signature); vm.screen('after-'+phase.lower()); time.sleep(4); continue
        if state=='WAITING' and now-stable>65:
            vm.screen('blocked-question'); raise RuntimeError('WAITING_USER: '+phase)
        if now-stable>300:
            vm.screen('stalled'); raise RuntimeError('STALLED_SCREEN: '+phase)
        time.sleep(2)
    raise RuntimeError('installation total budget exceeded')
def boot(vm,receipt,pw,second=False):
    start=time.monotonic(); unlocked=False; logged=False; terminal=False; last=None; stable=start
    while time.monotonic()-start<240:
        req(vm.proc.poll() is None,'guest exited before desktop proof')
        text,fp=vm.screen('boot-latest'); n=norm(text)
        if n!=last: stable=time.monotonic(); last=n; record(receipt,boot_screen=text[:1200])
        if not unlocked and re.search(r'unlock disk|passphrase|desbloquear|frase de (paso|contrasena)|cryptsetup',n):
            vm.type(pw); vm.key('ret'); unlocked=True; time.sleep(5); continue
        if not logged and re.search(r'usuario|username|login|iniciar sesion|contrasena',n) and unlocked:
            vm.type('usuario'); vm.key('ret'); time.sleep(1); vm.type(pw); vm.key('ret'); logged=True; time.sleep(8); continue
        if logged and ('prometeo' in n or 'aplicaciones' in n or 'applications' in n):
            if not terminal:
                vm.screen('second-desktop' if second else 'first-desktop')
                # The first-login launcher should display its actual menu, not merely a healthcheck.
                if not second: req('prometeo' in n and ('actualizar' in n or 'pendientes' in n),'welcome menu not observed')
                else: req('actualizar' not in n,'welcome repeated after reboot')
                if not second: vm.key('q'); time.sleep(1)
                vm.key('alt-f2'); time.sleep(1); vm.type('xterm'); vm.key('ret'); time.sleep(2); terminal=True
                if second:
                    vm.type('cat documento'); vm.key('ret')
                else:
                    vm.type('nano documento'); vm.key('ret'); time.sleep(1); vm.type('prometeo prueba persistente'); vm.key('ctrl-o'); vm.key('ret'); vm.key('ctrl-x'); time.sleep(1); vm.type('cat documento'); vm.key('ret')
                time.sleep(2); continue
        if terminal and 'prometeo prueba persistente' in n:
            vm.screen('document-recovered' if second else 'document-created')
            record(receipt,document='PERSISTED_AFTER_REBOOT' if second else 'CREATED_AND_READ',unlocked=unlocked,login=logged)
            if not second: vm.type('systemctl reboot'); vm.key('ret'); time.sleep(12)
            return
        if time.monotonic()-stable>75: raise RuntimeError('boot stalled at recorded screen')
        time.sleep(3)
    raise RuntimeError('boot total budget exceeded')
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated CI only')
    OUT.mkdir(exist_ok=True)
    receipt={'scope':'one BIOS online experiment on exact R4 candidate, not released','installation':'NOT_RUN','document':'NOT_RUN','physical':'NOT_RUN','offline':'NOT_RUN'}
    record(receipt,status='BUILDING')
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-') as d:
        t=Path(d); launcher=t/'prometeo'; launcher.write_text(assemble.assemble()); launcher.chmod(0o700)
        p=load('r4_launcher',launcher.with_suffix('.py')) if False else None
        # Extract the embedded dictionary without executing the launcher.
        import ast
        tree=ast.parse(launcher.read_text()); bundle=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='BUNDLE' for y in x.targets))
        folder=t/'bundle'; folder.mkdir()
        for name,data in bundle.items(): (folder/name).write_text(data)
        a=load('candidate_factory',folder/'factory.py'); r=a.configure(a.load_r2(),launcher)
        cache=t/'cache'; cache.mkdir(); stock,expected=r.get_iso(cache); iso,digest=r.build(stock,expected,cache)
        record(receipt,iso_sha512=digest,stock_sha512=expected,launcher_sha256=media.sha(launcher,'sha256'),iso_bytes=iso.stat().st_size,status='WRITING_EXACT_MEDIA')
        usb=t/'installer.raw'; media.write_media(iso,usb,digest); record(receipt,media_sha512=media.sha(usb),media_writer='PASS',status='INSTALLING')
        disk=t/'guest.qcow2'; subprocess.run(['qemu-img','create','-f','qcow2',str(disk),'32G'],check=True)
        pw='lab'+secrets.token_hex(7)
        try:
            with VM(t,disk,usb) as vm: install(vm,receipt,pw)
            req(media.sha(usb)==digest,'medium changed'); record(receipt,status='BOOT_WITHOUT_MEDIA')
            with VM(t,disk) as vm: boot(vm,receipt,pw)
            record(receipt,status='SECOND_BOOT')
            with VM(t,disk) as vm: boot(vm,receipt,pw,True)
            record(receipt,status='PASS_ONLINE_BIOS_DOCUMENT_ROUNDTRIP')
        except Exception as e:
            record(receipt,status='FAIL',error=str(e)); raise
if __name__=='__main__': main()
,phase.lower()+'-yes'); target_confirmed=True
            elif phase=='PARTITION_MENU':
                req(chosen,'partition menu without target')
                vm.key('end'); vm.key('ret')
            elif phase=='GRUB_CONFIRM':
                req(chosen and target_confirmed,'GRUB confirmation before target validation'); vm.key('left'); vm.key('ret')
            elif phase=='GRUB_SELECT':
                req(chosen and 'vda' in n and 'sda' not in n,'ambiguous GRUB destination'); vm.key('home'); vm.key('ret')
            elif phase=='FINISH':
                req(locale_pass and chosen and target_confirmed and key_count>=2,'incomplete interaction evidence')
                vm.screen('installation-complete')
                record(receipt,installation='INSTALLER_REPORTED_COMPLETE',activity='WAITING_MEDIA_REMOVAL')
                # Guest shuts down/restarts; next run creates new VM without USB.
                vm.key('ret'); time.sleep(8); return
            else: acted=False
            if acted:
                actions.add(signature); vm.screen('after-'+phase.lower()); time.sleep(4); continue
        if state=='WAITING' and now-stable>65:
            vm.screen('blocked-question'); raise RuntimeError('WAITING_USER: '+phase)
        if now-stable>300:
            vm.screen('stalled'); raise RuntimeError('STALLED_SCREEN: '+phase)
        time.sleep(2)
    raise RuntimeError('installation total budget exceeded')
def boot(vm,receipt,pw,second=False):
    start=time.monotonic(); unlocked=False; logged=False; terminal=False; last=None; stable=start
    while time.monotonic()-start<240:
        req(vm.proc.poll() is None,'guest exited before desktop proof')
        text,fp=vm.screen('boot-latest'); n=norm(text)
        if n!=last: stable=time.monotonic(); last=n; record(receipt,boot_screen=text[:1200])
        if not unlocked and re.search(r'unlock disk|passphrase|desbloquear|frase de (paso|contrasena)|cryptsetup',n):
            vm.type(pw); vm.key('ret'); unlocked=True; time.sleep(5); continue
        if not logged and re.search(r'usuario|username|login|iniciar sesion|contrasena',n) and unlocked:
            vm.type('usuario'); vm.key('ret'); time.sleep(1); vm.type(pw); vm.key('ret'); logged=True; time.sleep(8); continue
        if logged and ('prometeo' in n or 'aplicaciones' in n or 'applications' in n):
            if not terminal:
                vm.screen('second-desktop' if second else 'first-desktop')
                # The first-login launcher should display its actual menu, not merely a healthcheck.
                if not second: req('prometeo' in n and ('actualizar' in n or 'pendientes' in n),'welcome menu not observed')
                else: req('actualizar' not in n,'welcome repeated after reboot')
                if not second: vm.key('q'); time.sleep(1)
                vm.key('alt-f2'); time.sleep(1); vm.type('xterm'); vm.key('ret'); time.sleep(2); terminal=True
                if second:
                    vm.type('cat documento'); vm.key('ret')
                else:
                    vm.type('nano documento'); vm.key('ret'); time.sleep(1); vm.type('prometeo prueba persistente'); vm.key('ctrl-o'); vm.key('ret'); vm.key('ctrl-x'); time.sleep(1); vm.type('cat documento'); vm.key('ret')
                time.sleep(2); continue
        if terminal and 'prometeo prueba persistente' in n:
            vm.screen('document-recovered' if second else 'document-created')
            record(receipt,document='PERSISTED_AFTER_REBOOT' if second else 'CREATED_AND_READ',unlocked=unlocked,login=logged)
            if not second: vm.type('systemctl reboot'); vm.key('ret'); time.sleep(12)
            return
        if time.monotonic()-stable>75: raise RuntimeError('boot stalled at recorded screen')
        time.sleep(3)
    raise RuntimeError('boot total budget exceeded')
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated CI only')
    OUT.mkdir(exist_ok=True)
    receipt={'scope':'one BIOS online experiment on exact R4 candidate, not released','installation':'NOT_RUN','document':'NOT_RUN','physical':'NOT_RUN','offline':'NOT_RUN'}
    record(receipt,status='BUILDING')
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-') as d:
        t=Path(d); launcher=t/'prometeo'; launcher.write_text(assemble.assemble()); launcher.chmod(0o700)
        p=load('r4_launcher',launcher.with_suffix('.py')) if False else None
        # Extract the embedded dictionary without executing the launcher.
        import ast
        tree=ast.parse(launcher.read_text()); bundle=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='BUNDLE' for y in x.targets))
        folder=t/'bundle'; folder.mkdir()
        for name,data in bundle.items(): (folder/name).write_text(data)
        a=load('candidate_factory',folder/'factory.py'); r=a.configure(a.load_r2(),launcher)
        cache=t/'cache'; cache.mkdir(); stock,expected=r.get_iso(cache); iso,digest=r.build(stock,expected,cache)
        record(receipt,iso_sha512=digest,stock_sha512=expected,launcher_sha256=media.sha(launcher,'sha256'),iso_bytes=iso.stat().st_size,status='WRITING_EXACT_MEDIA')
        usb=t/'installer.raw'; media.write_media(iso,usb,digest); record(receipt,media_sha512=media.sha(usb),media_writer='PASS',status='INSTALLING')
        disk=t/'guest.qcow2'; subprocess.run(['qemu-img','create','-f','qcow2',str(disk),'32G'],check=True)
        pw='lab'+secrets.token_hex(7)
        try:
            with VM(t,disk,usb) as vm: install(vm,receipt,pw)
            req(media.sha(usb)==digest,'medium changed'); record(receipt,status='BOOT_WITHOUT_MEDIA')
            with VM(t,disk) as vm: boot(vm,receipt,pw)
            record(receipt,status='SECOND_BOOT')
            with VM(t,disk) as vm: boot(vm,receipt,pw,True)
            record(receipt,status='PASS_ONLINE_BIOS_DOCUMENT_ROUNDTRIP')
        except Exception as e:
            record(receipt,status='FAIL',error=str(e)); raise
if __name__=='__main__': main()
,'erase-no')
            elif phase in ('LVM_CONFIRM','PARTITION_CONFIRM'):
                req(chosen,'confirmation without explicit virtual disk selection')
                vm.key('left'); vm.key('ret'); target_confirmed=True
            elif phase=='PARTITION_MENU':
                req(chosen,'partition menu without target')
                vm.key('end'); vm.key('ret')
            elif phase=='GRUB_CONFIRM':
                req(chosen and target_confirmed,'GRUB confirmation before target validation'); vm.key('left'); vm.key('ret')
            elif phase=='GRUB_SELECT':
                req(chosen and 'vda' in n and 'sda' not in n,'ambiguous GRUB destination'); vm.key('home'); vm.key('ret')
            elif phase=='FINISH':
                req(locale_pass and chosen and target_confirmed and key_count>=2,'incomplete interaction evidence')
                vm.screen('installation-complete')
                record(receipt,installation='INSTALLER_REPORTED_COMPLETE',activity='WAITING_MEDIA_REMOVAL')
                # Guest shuts down/restarts; next run creates new VM without USB.
                vm.key('ret'); time.sleep(8); return
            else: acted=False
            if acted:
                actions.add(signature); vm.screen('after-'+phase.lower()); time.sleep(4); continue
        if state=='WAITING' and now-stable>65:
            vm.screen('blocked-question'); raise RuntimeError('WAITING_USER: '+phase)
        if now-stable>300:
            vm.screen('stalled'); raise RuntimeError('STALLED_SCREEN: '+phase)
        time.sleep(2)
    raise RuntimeError('installation total budget exceeded')
def boot(vm,receipt,pw,second=False):
    start=time.monotonic(); unlocked=False; logged=False; terminal=False; last=None; stable=start
    while time.monotonic()-start<240:
        req(vm.proc.poll() is None,'guest exited before desktop proof')
        text,fp=vm.screen('boot-latest'); n=norm(text)
        if n!=last: stable=time.monotonic(); last=n; record(receipt,boot_screen=text[:1200])
        if not unlocked and re.search(r'unlock disk|passphrase|desbloquear|frase de (paso|contrasena)|cryptsetup',n):
            vm.type(pw); vm.key('ret'); unlocked=True; time.sleep(5); continue
        if not logged and re.search(r'usuario|username|login|iniciar sesion|contrasena',n) and unlocked:
            vm.type('usuario'); vm.key('ret'); time.sleep(1); vm.type(pw); vm.key('ret'); logged=True; time.sleep(8); continue
        if logged and ('prometeo' in n or 'aplicaciones' in n or 'applications' in n):
            if not terminal:
                vm.screen('second-desktop' if second else 'first-desktop')
                # The first-login launcher should display its actual menu, not merely a healthcheck.
                if not second: req('prometeo' in n and ('actualizar' in n or 'pendientes' in n),'welcome menu not observed')
                else: req('actualizar' not in n,'welcome repeated after reboot')
                if not second: vm.key('q'); time.sleep(1)
                vm.key('alt-f2'); time.sleep(1); vm.type('xterm'); vm.key('ret'); time.sleep(2); terminal=True
                if second:
                    vm.type('cat documento'); vm.key('ret')
                else:
                    vm.type('nano documento'); vm.key('ret'); time.sleep(1); vm.type('prometeo prueba persistente'); vm.key('ctrl-o'); vm.key('ret'); vm.key('ctrl-x'); time.sleep(1); vm.type('cat documento'); vm.key('ret')
                time.sleep(2); continue
        if terminal and 'prometeo prueba persistente' in n:
            vm.screen('document-recovered' if second else 'document-created')
            record(receipt,document='PERSISTED_AFTER_REBOOT' if second else 'CREATED_AND_READ',unlocked=unlocked,login=logged)
            if not second: vm.type('systemctl reboot'); vm.key('ret'); time.sleep(12)
            return
        if time.monotonic()-stable>75: raise RuntimeError('boot stalled at recorded screen')
        time.sleep(3)
    raise RuntimeError('boot total budget exceeded')
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated CI only')
    OUT.mkdir(exist_ok=True)
    receipt={'scope':'one BIOS online experiment on exact R4 candidate, not released','installation':'NOT_RUN','document':'NOT_RUN','physical':'NOT_RUN','offline':'NOT_RUN'}
    record(receipt,status='BUILDING')
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-') as d:
        t=Path(d); launcher=t/'prometeo'; launcher.write_text(assemble.assemble()); launcher.chmod(0o700)
        p=load('r4_launcher',launcher.with_suffix('.py')) if False else None
        # Extract the embedded dictionary without executing the launcher.
        import ast
        tree=ast.parse(launcher.read_text()); bundle=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='BUNDLE' for y in x.targets))
        folder=t/'bundle'; folder.mkdir()
        for name,data in bundle.items(): (folder/name).write_text(data)
        a=load('candidate_factory',folder/'factory.py'); r=a.configure(a.load_r2(),launcher)
        cache=t/'cache'; cache.mkdir(); stock,expected=r.get_iso(cache); iso,digest=r.build(stock,expected,cache)
        record(receipt,iso_sha512=digest,stock_sha512=expected,launcher_sha256=media.sha(launcher,'sha256'),iso_bytes=iso.stat().st_size,status='WRITING_EXACT_MEDIA')
        usb=t/'installer.raw'; media.write_media(iso,usb,digest); record(receipt,media_sha512=media.sha(usb),media_writer='PASS',status='INSTALLING')
        disk=t/'guest.qcow2'; subprocess.run(['qemu-img','create','-f','qcow2',str(disk),'32G'],check=True)
        pw='lab'+secrets.token_hex(7)
        try:
            with VM(t,disk,usb) as vm: install(vm,receipt,pw)
            req(media.sha(usb)==digest,'medium changed'); record(receipt,status='BOOT_WITHOUT_MEDIA')
            with VM(t,disk) as vm: boot(vm,receipt,pw)
            record(receipt,status='SECOND_BOOT')
            with VM(t,disk) as vm: boot(vm,receipt,pw,True)
            record(receipt,status='PASS_ONLINE_BIOS_DOCUMENT_ROUNDTRIP')
        except Exception as e:
            record(receipt,status='FAIL',error=str(e)); raise
if __name__=='__main__': main()
,'grub-confirm-yes')
            elif phase=='GRUB_SELECT':
                req(chosen and 'vda' in n and 'sda' not in n,'ambiguous GRUB destination'); vm.key('home'); vm.key('ret')
            elif phase=='FINISH':
                req(locale_pass and chosen and target_confirmed and key_count>=2,'incomplete interaction evidence')
                vm.screen('installation-complete')
                record(receipt,installation='INSTALLER_REPORTED_COMPLETE',activity='WAITING_MEDIA_REMOVAL')
                # Guest shuts down/restarts; next run creates new VM without USB.
                vm.key('ret'); time.sleep(8); return
            else: acted=False
            if acted:
                actions.add(signature); vm.screen('after-'+phase.lower()); time.sleep(4); continue
        if state=='WAITING' and now-stable>65:
            vm.screen('blocked-question'); raise RuntimeError('WAITING_USER: '+phase)
        if now-stable>300:
            vm.screen('stalled'); raise RuntimeError('STALLED_SCREEN: '+phase)
        time.sleep(2)
    raise RuntimeError('installation total budget exceeded')
def boot(vm,receipt,pw,second=False):
    start=time.monotonic(); unlocked=False; logged=False; terminal=False; last=None; stable=start
    while time.monotonic()-start<240:
        req(vm.proc.poll() is None,'guest exited before desktop proof')
        text,fp=vm.screen('boot-latest'); n=norm(text)
        if n!=last: stable=time.monotonic(); last=n; record(receipt,boot_screen=text[:1200])
        if not unlocked and re.search(r'unlock disk|passphrase|desbloquear|frase de (paso|contrasena)|cryptsetup',n):
            vm.type(pw); vm.key('ret'); unlocked=True; time.sleep(5); continue
        if not logged and re.search(r'usuario|username|login|iniciar sesion|contrasena',n) and unlocked:
            vm.type('usuario'); vm.key('ret'); time.sleep(1); vm.type(pw); vm.key('ret'); logged=True; time.sleep(8); continue
        if logged and ('prometeo' in n or 'aplicaciones' in n or 'applications' in n):
            if not terminal:
                vm.screen('second-desktop' if second else 'first-desktop')
                # The first-login launcher should display its actual menu, not merely a healthcheck.
                if not second: req('prometeo' in n and ('actualizar' in n or 'pendientes' in n),'welcome menu not observed')
                else: req('actualizar' not in n,'welcome repeated after reboot')
                if not second: vm.key('q'); time.sleep(1)
                vm.key('alt-f2'); time.sleep(1); vm.type('xterm'); vm.key('ret'); time.sleep(2); terminal=True
                if second:
                    vm.type('cat documento'); vm.key('ret')
                else:
                    vm.type('nano documento'); vm.key('ret'); time.sleep(1); vm.type('prometeo prueba persistente'); vm.key('ctrl-o'); vm.key('ret'); vm.key('ctrl-x'); time.sleep(1); vm.type('cat documento'); vm.key('ret')
                time.sleep(2); continue
        if terminal and 'prometeo prueba persistente' in n:
            vm.screen('document-recovered' if second else 'document-created')
            record(receipt,document='PERSISTED_AFTER_REBOOT' if second else 'CREATED_AND_READ',unlocked=unlocked,login=logged)
            if not second: vm.type('systemctl reboot'); vm.key('ret'); time.sleep(12)
            return
        if time.monotonic()-stable>75: raise RuntimeError('boot stalled at recorded screen')
        time.sleep(3)
    raise RuntimeError('boot total budget exceeded')
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated CI only')
    OUT.mkdir(exist_ok=True)
    receipt={'scope':'one BIOS online experiment on exact R4 candidate, not released','installation':'NOT_RUN','document':'NOT_RUN','physical':'NOT_RUN','offline':'NOT_RUN'}
    record(receipt,status='BUILDING')
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-') as d:
        t=Path(d); launcher=t/'prometeo'; launcher.write_text(assemble.assemble()); launcher.chmod(0o700)
        p=load('r4_launcher',launcher.with_suffix('.py')) if False else None
        # Extract the embedded dictionary without executing the launcher.
        import ast
        tree=ast.parse(launcher.read_text()); bundle=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='BUNDLE' for y in x.targets))
        folder=t/'bundle'; folder.mkdir()
        for name,data in bundle.items(): (folder/name).write_text(data)
        a=load('candidate_factory',folder/'factory.py'); r=a.configure(a.load_r2(),launcher)
        cache=t/'cache'; cache.mkdir(); stock,expected=r.get_iso(cache); iso,digest=r.build(stock,expected,cache)
        record(receipt,iso_sha512=digest,stock_sha512=expected,launcher_sha256=media.sha(launcher,'sha256'),iso_bytes=iso.stat().st_size,status='WRITING_EXACT_MEDIA')
        usb=t/'installer.raw'; media.write_media(iso,usb,digest); record(receipt,media_sha512=media.sha(usb),media_writer='PASS',status='INSTALLING')
        disk=t/'guest.qcow2'; subprocess.run(['qemu-img','create','-f','qcow2',str(disk),'32G'],check=True)
        pw='lab'+secrets.token_hex(7)
        try:
            with VM(t,disk,usb) as vm: install(vm,receipt,pw)
            req(media.sha(usb)==digest,'medium changed'); record(receipt,status='BOOT_WITHOUT_MEDIA')
            with VM(t,disk) as vm: boot(vm,receipt,pw)
            record(receipt,status='SECOND_BOOT')
            with VM(t,disk) as vm: boot(vm,receipt,pw,True)
            record(receipt,status='PASS_ONLINE_BIOS_DOCUMENT_ROUNDTRIP')
        except Exception as e:
            record(receipt,status='FAIL',error=str(e)); raise
if __name__=='__main__': main()
,'erase-no')
            elif phase in ('LVM_CONFIRM','PARTITION_CONFIRM'):
                req(chosen,'confirmation without explicit virtual disk selection')
                vm.key('left'); vm.key('ret'); target_confirmed=True
            elif phase=='PARTITION_MENU':
                req(chosen,'partition menu without target')
                vm.key('end'); vm.key('ret')
            elif phase=='GRUB_CONFIRM':
                req(chosen and target_confirmed,'GRUB confirmation before target validation'); vm.key('left'); vm.key('ret')
            elif phase=='GRUB_SELECT':
                req(chosen and 'vda' in n and 'sda' not in n,'ambiguous GRUB destination'); vm.key('home'); vm.key('ret')
            elif phase=='FINISH':
                req(locale_pass and chosen and target_confirmed and key_count>=2,'incomplete interaction evidence')
                vm.screen('installation-complete')
                record(receipt,installation='INSTALLER_REPORTED_COMPLETE',activity='WAITING_MEDIA_REMOVAL')
                # Guest shuts down/restarts; next run creates new VM without USB.
                vm.key('ret'); time.sleep(8); return
            else: acted=False
            if acted:
                actions.add(signature); vm.screen('after-'+phase.lower()); time.sleep(4); continue
        if state=='WAITING' and now-stable>65:
            vm.screen('blocked-question'); raise RuntimeError('WAITING_USER: '+phase)
        if now-stable>300:
            vm.screen('stalled'); raise RuntimeError('STALLED_SCREEN: '+phase)
        time.sleep(2)
    raise RuntimeError('installation total budget exceeded')
def boot(vm,receipt,pw,second=False):
    start=time.monotonic(); unlocked=False; logged=False; terminal=False; last=None; stable=start
    while time.monotonic()-start<240:
        req(vm.proc.poll() is None,'guest exited before desktop proof')
        text,fp=vm.screen('boot-latest'); n=norm(text)
        if n!=last: stable=time.monotonic(); last=n; record(receipt,boot_screen=text[:1200])
        if not unlocked and re.search(r'unlock disk|passphrase|desbloquear|frase de (paso|contrasena)|cryptsetup',n):
            vm.type(pw); vm.key('ret'); unlocked=True; time.sleep(5); continue
        if not logged and re.search(r'usuario|username|login|iniciar sesion|contrasena',n) and unlocked:
            vm.type('usuario'); vm.key('ret'); time.sleep(1); vm.type(pw); vm.key('ret'); logged=True; time.sleep(8); continue
        if logged and ('prometeo' in n or 'aplicaciones' in n or 'applications' in n):
            if not terminal:
                vm.screen('second-desktop' if second else 'first-desktop')
                # The first-login launcher should display its actual menu, not merely a healthcheck.
                if not second: req('prometeo' in n and ('actualizar' in n or 'pendientes' in n),'welcome menu not observed')
                else: req('actualizar' not in n,'welcome repeated after reboot')
                if not second: vm.key('q'); time.sleep(1)
                vm.key('alt-f2'); time.sleep(1); vm.type('xterm'); vm.key('ret'); time.sleep(2); terminal=True
                if second:
                    vm.type('cat documento'); vm.key('ret')
                else:
                    vm.type('nano documento'); vm.key('ret'); time.sleep(1); vm.type('prometeo prueba persistente'); vm.key('ctrl-o'); vm.key('ret'); vm.key('ctrl-x'); time.sleep(1); vm.type('cat documento'); vm.key('ret')
                time.sleep(2); continue
        if terminal and 'prometeo prueba persistente' in n:
            vm.screen('document-recovered' if second else 'document-created')
            record(receipt,document='PERSISTED_AFTER_REBOOT' if second else 'CREATED_AND_READ',unlocked=unlocked,login=logged)
            if not second: vm.type('systemctl reboot'); vm.key('ret'); time.sleep(12)
            return
        if time.monotonic()-stable>75: raise RuntimeError('boot stalled at recorded screen')
        time.sleep(3)
    raise RuntimeError('boot total budget exceeded')
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated CI only')
    OUT.mkdir(exist_ok=True)
    receipt={'scope':'one BIOS online experiment on exact R4 candidate, not released','installation':'NOT_RUN','document':'NOT_RUN','physical':'NOT_RUN','offline':'NOT_RUN'}
    record(receipt,status='BUILDING')
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-') as d:
        t=Path(d); launcher=t/'prometeo'; launcher.write_text(assemble.assemble()); launcher.chmod(0o700)
        p=load('r4_launcher',launcher.with_suffix('.py')) if False else None
        # Extract the embedded dictionary without executing the launcher.
        import ast
        tree=ast.parse(launcher.read_text()); bundle=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='BUNDLE' for y in x.targets))
        folder=t/'bundle'; folder.mkdir()
        for name,data in bundle.items(): (folder/name).write_text(data)
        a=load('candidate_factory',folder/'factory.py'); r=a.configure(a.load_r2(),launcher)
        cache=t/'cache'; cache.mkdir(); stock,expected=r.get_iso(cache); iso,digest=r.build(stock,expected,cache)
        record(receipt,iso_sha512=digest,stock_sha512=expected,launcher_sha256=media.sha(launcher,'sha256'),iso_bytes=iso.stat().st_size,status='WRITING_EXACT_MEDIA')
        usb=t/'installer.raw'; media.write_media(iso,usb,digest); record(receipt,media_sha512=media.sha(usb),media_writer='PASS',status='INSTALLING')
        disk=t/'guest.qcow2'; subprocess.run(['qemu-img','create','-f','qcow2',str(disk),'32G'],check=True)
        pw='lab'+secrets.token_hex(7)
        try:
            with VM(t,disk,usb) as vm: install(vm,receipt,pw)
            req(media.sha(usb)==digest,'medium changed'); record(receipt,status='BOOT_WITHOUT_MEDIA')
            with VM(t,disk) as vm: boot(vm,receipt,pw)
            record(receipt,status='SECOND_BOOT')
            with VM(t,disk) as vm: boot(vm,receipt,pw,True)
            record(receipt,status='PASS_ONLINE_BIOS_DOCUMENT_ROUNDTRIP')
        except Exception as e:
            record(receipt,status='FAIL',error=str(e)); raise
if __name__=='__main__': main()
,phase.lower()+'-yes'); target_confirmed=True
            elif phase=='PARTITION_MENU':
                req(chosen,'partition menu without target')
                vm.key('end'); vm.key('ret')
            elif phase=='GRUB_CONFIRM':
                req(chosen and target_confirmed,'GRUB confirmation before target validation'); vm.key('left'); vm.key('ret')
            elif phase=='GRUB_SELECT':
                req(chosen and 'vda' in n and 'sda' not in n,'ambiguous GRUB destination'); vm.key('home'); vm.key('ret')
            elif phase=='FINISH':
                req(locale_pass and chosen and target_confirmed and key_count>=2,'incomplete interaction evidence')
                vm.screen('installation-complete')
                record(receipt,installation='INSTALLER_REPORTED_COMPLETE',activity='WAITING_MEDIA_REMOVAL')
                # Guest shuts down/restarts; next run creates new VM without USB.
                vm.key('ret'); time.sleep(8); return
            else: acted=False
            if acted:
                actions.add(signature); vm.screen('after-'+phase.lower()); time.sleep(4); continue
        if state=='WAITING' and now-stable>65:
            vm.screen('blocked-question'); raise RuntimeError('WAITING_USER: '+phase)
        if now-stable>300:
            vm.screen('stalled'); raise RuntimeError('STALLED_SCREEN: '+phase)
        time.sleep(2)
    raise RuntimeError('installation total budget exceeded')
def boot(vm,receipt,pw,second=False):
    start=time.monotonic(); unlocked=False; logged=False; terminal=False; last=None; stable=start
    while time.monotonic()-start<240:
        req(vm.proc.poll() is None,'guest exited before desktop proof')
        text,fp=vm.screen('boot-latest'); n=norm(text)
        if n!=last: stable=time.monotonic(); last=n; record(receipt,boot_screen=text[:1200])
        if not unlocked and re.search(r'unlock disk|passphrase|desbloquear|frase de (paso|contrasena)|cryptsetup',n):
            vm.type(pw); vm.key('ret'); unlocked=True; time.sleep(5); continue
        if not logged and re.search(r'usuario|username|login|iniciar sesion|contrasena',n) and unlocked:
            vm.type('usuario'); vm.key('ret'); time.sleep(1); vm.type(pw); vm.key('ret'); logged=True; time.sleep(8); continue
        if logged and ('prometeo' in n or 'aplicaciones' in n or 'applications' in n):
            if not terminal:
                vm.screen('second-desktop' if second else 'first-desktop')
                # The first-login launcher should display its actual menu, not merely a healthcheck.
                if not second: req('prometeo' in n and ('actualizar' in n or 'pendientes' in n),'welcome menu not observed')
                else: req('actualizar' not in n,'welcome repeated after reboot')
                if not second: vm.key('q'); time.sleep(1)
                vm.key('alt-f2'); time.sleep(1); vm.type('xterm'); vm.key('ret'); time.sleep(2); terminal=True
                if second:
                    vm.type('cat documento'); vm.key('ret')
                else:
                    vm.type('nano documento'); vm.key('ret'); time.sleep(1); vm.type('prometeo prueba persistente'); vm.key('ctrl-o'); vm.key('ret'); vm.key('ctrl-x'); time.sleep(1); vm.type('cat documento'); vm.key('ret')
                time.sleep(2); continue
        if terminal and 'prometeo prueba persistente' in n:
            vm.screen('document-recovered' if second else 'document-created')
            record(receipt,document='PERSISTED_AFTER_REBOOT' if second else 'CREATED_AND_READ',unlocked=unlocked,login=logged)
            if not second: vm.type('systemctl reboot'); vm.key('ret'); time.sleep(12)
            return
        if time.monotonic()-stable>75: raise RuntimeError('boot stalled at recorded screen')
        time.sleep(3)
    raise RuntimeError('boot total budget exceeded')
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated CI only')
    OUT.mkdir(exist_ok=True)
    receipt={'scope':'one BIOS online experiment on exact R4 candidate, not released','installation':'NOT_RUN','document':'NOT_RUN','physical':'NOT_RUN','offline':'NOT_RUN'}
    record(receipt,status='BUILDING')
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-') as d:
        t=Path(d); launcher=t/'prometeo'; launcher.write_text(assemble.assemble()); launcher.chmod(0o700)
        p=load('r4_launcher',launcher.with_suffix('.py')) if False else None
        # Extract the embedded dictionary without executing the launcher.
        import ast
        tree=ast.parse(launcher.read_text()); bundle=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='BUNDLE' for y in x.targets))
        folder=t/'bundle'; folder.mkdir()
        for name,data in bundle.items(): (folder/name).write_text(data)
        a=load('candidate_factory',folder/'factory.py'); r=a.configure(a.load_r2(),launcher)
        cache=t/'cache'; cache.mkdir(); stock,expected=r.get_iso(cache); iso,digest=r.build(stock,expected,cache)
        record(receipt,iso_sha512=digest,stock_sha512=expected,launcher_sha256=media.sha(launcher,'sha256'),iso_bytes=iso.stat().st_size,status='WRITING_EXACT_MEDIA')
        usb=t/'installer.raw'; media.write_media(iso,usb,digest); record(receipt,media_sha512=media.sha(usb),media_writer='PASS',status='INSTALLING')
        disk=t/'guest.qcow2'; subprocess.run(['qemu-img','create','-f','qcow2',str(disk),'32G'],check=True)
        pw='lab'+secrets.token_hex(7)
        try:
            with VM(t,disk,usb) as vm: install(vm,receipt,pw)
            req(media.sha(usb)==digest,'medium changed'); record(receipt,status='BOOT_WITHOUT_MEDIA')
            with VM(t,disk) as vm: boot(vm,receipt,pw)
            record(receipt,status='SECOND_BOOT')
            with VM(t,disk) as vm: boot(vm,receipt,pw,True)
            record(receipt,status='PASS_ONLINE_BIOS_DOCUMENT_ROUNDTRIP')
        except Exception as e:
            record(receipt,status='FAIL',error=str(e)); raise
if __name__=='__main__': main()
,'erase-no')
            elif phase in ('LVM_CONFIRM','PARTITION_CONFIRM'):
                req(chosen,'confirmation without explicit virtual disk selection')
                vm.key('left'); vm.key('ret'); target_confirmed=True
            elif phase=='PARTITION_MENU':
                req(chosen,'partition menu without target')
                vm.key('end'); vm.key('ret')
            elif phase=='GRUB_CONFIRM':
                req(chosen and target_confirmed,'GRUB confirmation before target validation'); vm.key('left'); vm.key('ret')
            elif phase=='GRUB_SELECT':
                req(chosen and 'vda' in n and 'sda' not in n,'ambiguous GRUB destination'); vm.key('home'); vm.key('ret')
            elif phase=='FINISH':
                req(locale_pass and chosen and target_confirmed and key_count>=2,'incomplete interaction evidence')
                vm.screen('installation-complete')
                record(receipt,installation='INSTALLER_REPORTED_COMPLETE',activity='WAITING_MEDIA_REMOVAL')
                # Guest shuts down/restarts; next run creates new VM without USB.
                vm.key('ret'); time.sleep(8); return
            else: acted=False
            if acted:
                actions.add(signature); vm.screen('after-'+phase.lower()); time.sleep(4); continue
        if state=='WAITING' and now-stable>65:
            vm.screen('blocked-question'); raise RuntimeError('WAITING_USER: '+phase)
        if now-stable>300:
            vm.screen('stalled'); raise RuntimeError('STALLED_SCREEN: '+phase)
        time.sleep(2)
    raise RuntimeError('installation total budget exceeded')
def boot(vm,receipt,pw,second=False):
    start=time.monotonic(); unlocked=False; logged=False; terminal=False; last=None; stable=start
    while time.monotonic()-start<240:
        req(vm.proc.poll() is None,'guest exited before desktop proof')
        text,fp=vm.screen('boot-latest'); n=norm(text)
        if n!=last: stable=time.monotonic(); last=n; record(receipt,boot_screen=text[:1200])
        if not unlocked and re.search(r'unlock disk|passphrase|desbloquear|frase de (paso|contrasena)|cryptsetup',n):
            vm.type(pw); vm.key('ret'); unlocked=True; time.sleep(5); continue
        if not logged and re.search(r'usuario|username|login|iniciar sesion|contrasena',n) and unlocked:
            vm.type('usuario'); vm.key('ret'); time.sleep(1); vm.type(pw); vm.key('ret'); logged=True; time.sleep(8); continue
        if logged and ('prometeo' in n or 'aplicaciones' in n or 'applications' in n):
            if not terminal:
                vm.screen('second-desktop' if second else 'first-desktop')
                # The first-login launcher should display its actual menu, not merely a healthcheck.
                if not second: req('prometeo' in n and ('actualizar' in n or 'pendientes' in n),'welcome menu not observed')
                else: req('actualizar' not in n,'welcome repeated after reboot')
                if not second: vm.key('q'); time.sleep(1)
                vm.key('alt-f2'); time.sleep(1); vm.type('xterm'); vm.key('ret'); time.sleep(2); terminal=True
                if second:
                    vm.type('cat documento'); vm.key('ret')
                else:
                    vm.type('nano documento'); vm.key('ret'); time.sleep(1); vm.type('prometeo prueba persistente'); vm.key('ctrl-o'); vm.key('ret'); vm.key('ctrl-x'); time.sleep(1); vm.type('cat documento'); vm.key('ret')
                time.sleep(2); continue
        if terminal and 'prometeo prueba persistente' in n:
            vm.screen('document-recovered' if second else 'document-created')
            record(receipt,document='PERSISTED_AFTER_REBOOT' if second else 'CREATED_AND_READ',unlocked=unlocked,login=logged)
            if not second: vm.type('systemctl reboot'); vm.key('ret'); time.sleep(12)
            return
        if time.monotonic()-stable>75: raise RuntimeError('boot stalled at recorded screen')
        time.sleep(3)
    raise RuntimeError('boot total budget exceeded')
def main():
    req(os.environ.get('GITHUB_ACTIONS')=='true' and os.geteuid()!=0,'isolated CI only')
    OUT.mkdir(exist_ok=True)
    receipt={'scope':'one BIOS online experiment on exact R4 candidate, not released','installation':'NOT_RUN','document':'NOT_RUN','physical':'NOT_RUN','offline':'NOT_RUN'}
    record(receipt,status='BUILDING')
    with tempfile.TemporaryDirectory(prefix='prometeo-r4-') as d:
        t=Path(d); launcher=t/'prometeo'; launcher.write_text(assemble.assemble()); launcher.chmod(0o700)
        p=load('r4_launcher',launcher.with_suffix('.py')) if False else None
        # Extract the embedded dictionary without executing the launcher.
        import ast
        tree=ast.parse(launcher.read_text()); bundle=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='BUNDLE' for y in x.targets))
        folder=t/'bundle'; folder.mkdir()
        for name,data in bundle.items(): (folder/name).write_text(data)
        a=load('candidate_factory',folder/'factory.py'); r=a.configure(a.load_r2(),launcher)
        cache=t/'cache'; cache.mkdir(); stock,expected=r.get_iso(cache); iso,digest=r.build(stock,expected,cache)
        record(receipt,iso_sha512=digest,stock_sha512=expected,launcher_sha256=media.sha(launcher,'sha256'),iso_bytes=iso.stat().st_size,status='WRITING_EXACT_MEDIA')
        usb=t/'installer.raw'; media.write_media(iso,usb,digest); record(receipt,media_sha512=media.sha(usb),media_writer='PASS',status='INSTALLING')
        disk=t/'guest.qcow2'; subprocess.run(['qemu-img','create','-f','qcow2',str(disk),'32G'],check=True)
        pw='lab'+secrets.token_hex(7)
        try:
            with VM(t,disk,usb) as vm: install(vm,receipt,pw)
            req(media.sha(usb)==digest,'medium changed'); record(receipt,status='BOOT_WITHOUT_MEDIA')
            with VM(t,disk) as vm: boot(vm,receipt,pw)
            record(receipt,status='SECOND_BOOT')
            with VM(t,disk) as vm: boot(vm,receipt,pw,True)
            record(receipt,status='PASS_ONLINE_BIOS_DOCUMENT_ROUNDTRIP')
        except Exception as e:
            record(receipt,status='FAIL',error=str(e)); raise
if __name__=='__main__': main()
