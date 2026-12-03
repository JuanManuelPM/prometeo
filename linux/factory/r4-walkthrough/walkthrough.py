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
    # Explicit input prompts take priority over generic progress text.
    n=norm(s)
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
    def screen(self,name='latest'):
        raw=self.temp/'screen.ppm'; qmp(self.f,'screendump',{'filename':str(raw)})
        im=Image.open(raw).convert('RGB'); im.save(OUT/(name+'.png'))
        # OCR is used solely for automated UI test observation; raw screenshot is retained.
        gray=ImageOps.grayscale(im); gray=ImageOps.autocontrast(gray)
        gray.resize((gray.width*2,gray.height*2)).save(self.temp/'ocr.png')
        p=subprocess.run(['tesseract',str(self.temp/'ocr.png'),'stdout','-l','spa+eng','--psm','6'],capture_output=True,text=True,timeout=15)
        return p.stdout,hashlib.sha256(im.tobytes()).hexdigest()
def record(receipt,**kw):
    receipt.update(kw); (OUT/'result.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(kw,ensure_ascii=False),flush=True)
def install(vm,receipt,pw):
    last=None; stable=time.monotonic(); last_capture=0; start=stable
    booted=False; chosen=False; key_count=0; target_confirmed=False; locale_pass=False; actions=set()
    while time.monotonic()-start<1500:
        if vm.proc.poll() is not None: raise RuntimeError('installer exited without confirmed finish')
        text,fp=vm.screen(); phase,state=classify(text); n=norm(text)
        # Record transitions, not serial heartbeat. Ignore changing progress numerals for waiting detection.
        signature=(phase,state,re.sub(r'\d+','0',n)[:1200])
        now=time.monotonic()
        if signature!=last:
            last=signature; stable=now
            (OUT/'latest.txt').write_text(text)
            if phase!='UNCLASSIFIED' or now-last_capture>15:
                record(receipt,last_phase=phase,activity=state,last_question=text[:1600] if state=='WAITING' else None)
                last_capture=now
        if not booted and 'prometeo' in n and ('install' in n or 'instal' in n):
            # Historical screenshots showed PROMETEO is the second BIOS item.
            vm.key('down'); time.sleep(.6); vm.screen('selected'); vm.key('ret'); booted=True; time.sleep(5); continue
        if phase in ('LANGUAGE','KEYBOARD','COUNTRY') and booted:
            vm.screen('unexpected-localization'); raise RuntimeError('unexpected locale/keyboard prompt: '+phase)
        if phase in ('USER_PASSWORD','ENCRYPT_KEY','PASSWORD_CONFIRM','DISK_SELECT') and booted and not locale_pass:
            locale_pass=True; record(receipt,localization_prompt_regression='PASS_NO_PROMPT_BEFORE_GUIDED_INPUT')
            vm.screen('localization-passed')
        # Inputs only after OCR recognized an allowlisted dialog. No generic "Enter until it works".
        if booted and state=='WAITING' and now-stable>=1 and signature not in actions:
            acted=True
            if phase in ('USER_PASSWORD','ENCRYPT_KEY','PASSWORD_CONFIRM'):
                vm.type(pw); vm.key('ret'); key_count+=1
            elif phase=='DISK_SELECT':
                req('vda' in n or 'virtio' in n,'cannot identify fresh virtio target from screen')
                # Home/first list option is allowed only if it visibly identifies vda and no other disk choice exists.
                rows=[x for x in text.splitlines() if re.search(r'\b(?:vda|sda|sdb|nvme)\b|virtio',norm(x))]
                req(len(rows)==1 and ('vda' in norm(rows[0]) or 'virtio' in norm(rows[0])),'ambiguous disk list')
                vm.key('home'); vm.key('ret'); chosen=True
            elif phase=='ERASE':
                req(chosen,'erase before explicit target selection')
                # Fresh synthetic disk only: choose No rather than unnecessary random overwrite.
                vm.key('right'); vm.key('ret')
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
