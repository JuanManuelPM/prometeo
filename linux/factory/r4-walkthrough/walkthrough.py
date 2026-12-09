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
    if 'starting speech synthesis' in n or 'no sound card detected' in n:
        return 'WRONG_BOOT_ENTRY','WRONG_ENTRY'
    if len(re.findall(r'(?m)^\s*.?\s*\d+\.\d{4,}',s))>=3 or ('run /init as init process' in n):
        return 'BOOT','WORKING'
    if re.search(r'error de instalacion|installation step failed|no se pudo instalar|failed to install|bad archive mirror',n):
        return 'ERROR','DEBIAN_ERROR'
    # A cancel button on an overwrite progress screen is not a question.
    if re.search(r'borrando los datos|erasing data|sobrescribiendo|overwriting',n) and re.search(r'datos aleatorios|random data',n) and re.search(r'\bvda[0-9]+\b',n):
        return 'CRYPTO_OVERWRITE','WORKING'
    checks=[
      ('LANGUAGE','WAITING',r'select a language|seleccione (un |el )?idioma|choose language'),
      ('KEYBOARD','WAITING',r'keymap to use|distribucion del teclado|mapa de teclado|keyboard layout'),
      ('COUNTRY','WAITING',r'select your location|seleccione su ubicacion|seleccione.*pais|country, territory'),
      ('PASSWORD_CONFIRM','WAITING',r'(vuelva a introducir|repita|introduzca de nuevo|re-enter|verify).{0,90}(contrasena|frase|password|passphrase)'),
      ('ENCRYPT_KEY','WAITING',r'frase de (contrasena|paso)|contrasena de cifrado|encryption passphrase|passphrase for'),
      ('USER_PASSWORD','WAITING',r'contrasena (para|del|de) (el |la )?(nuevo )?usuario|password for the new user|choose a password'),
      ('PARTITION_METHOD','WAITING',r'metodo de particionado|partitioning method'),
      ('DISK_SELECT','WAITING',r'seleccione.*disco.*particion|select disk to partition|disco a particionar'),
      ('ERASE','WAITING',r'(borrar|erase).{0,80}(datos|data).{0,80}(disco|disk)|erase data on'),
      ('LVM_CONFIRM','WAITING',r'(guardar|escribir|write).{0,80}(cambios|changes).{0,100}(configurar lvm|configure lvm|lvm|volumen|volume)'),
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
def bios_menu(text):
    n=norm(text)
    return 'prometeo' in n and 'debian' in n and ('graphical install' in n or 'installer menu' in n)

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

def newt_selected(im, scratch):
    """Newt text console: the selected row has dense #aa0000 fill.
    Blue background and sparse red dialog title are not selections."""
    im=im.convert('RGB'); w,h=im.size; p=im.load(); bands=[]
    for y in range(h):
        xs=[x for x in range(w) if p[x,y]==(170,0,0)]
        if len(xs)<16: continue
        row=(y,min(xs),max(xs)+1,len(xs))
        if bands and y==bands[-1][-1][0]+1: bands[-1].append(row)
        else: bands.append([row])
    boxes=[]
    for band in bands:
        y=band[0][0]; z=band[-1][0]+1; a=min(r[1] for r in band); b=max(r[2] for r in band)
        if 7<=z-y<=32 and 24<=b-a<w*.94 and sum(r[3] for r in band)/((b-a)*(z-y))>=.55:
            boxes.append((a,y,b,z))
    if len(boxes)!=1: return None
    gray=ImageOps.autocontrast(ImageOps.grayscale(im.crop(boxes[0])))
    gray=ImageOps.expand(ImageOps.invert(gray),border=8,fill=255)
    text,error,_=read_ocr(gray,scratch,scale=3,psm=7)
    return norm(text) if text and not error else None

ENCRYPTED_METHOD=r'^(guiado|guided).*(lvm cifrado|encrypted lvm)$'
PLAIN_METHOD=r'^(guiado|guided).*(todo el disco|entire disk|disco completo)$'
LVM_METHOD=r'^(guiado|guided).*(configurar l[vy]m|set up l[vy]m)$'

# Exact lab-only roles from QEMU configuration and the observed Debian dialog.
LAB_TARGET=r'^(disco virtual|virtual disk)\s+1\s+\(vda\)\s*-\s*34[.,]4\s*gb\s+virtio block device$'
LAB_MEDIUM=r'^.*\(sda\)\s*-\s*819[.,]3\s*mb[\s_]*.*qemu\s+harddisk$'

def lab_disk_rows(text):
    rows=[norm(x) for x in text.splitlines() if re.search(r'\b(?:vda|sda|sdb|vdb|nvme\w*|virtio)\b',norm(x))]
    return len(rows)==2 and sum(bool(re.fullmatch(LAB_TARGET,x)) for x in rows)==1 and sum(bool(re.fullmatch(LAB_MEDIUM,x)) for x in rows)==1

def lab_lvm_confirmation(text):
    n=norm(text)
    rows=[norm(x) for x in text.splitlines() if re.search(r'\b(?:vda|vdb|sda|sdb|nvme\w*)\b',norm(x))]
    return (('guardar los cambios a los discos y configurar lvm' in n or 'write the changes to disks and configure lvm' in n)
            and len(rows)==1 and re.fullmatch(r'(disco virtual|virtual disk)\s+1\s+\(vda\)',rows[0]) is not None)

def overwrite_progress(im):
    """Calibrated against real 1280x800 Newt overwrite screen; no guess if unknown.
    Returns the observed bar fraction, not an overall installation percentage."""
    im=im.convert('RGB')
    if im.size!=(1280,800): return None
    p=im.load(); red=(170,0,0); blue=(0,0,170); grey=(170,170,170)
    if not all(p[x,y]==grey for x,y in [(32,351),(32,369),(1239,351),(1239,369)]):
        return None
    pixels=[p[x,353] for x in range(32,1240)]
    n=pixels.count(red)
    if pixels!=[red]*n+[blue]*(len(pixels)-n): return None
    return n/len(pixels)

def progress_clock(value, highest, last_advance, now):
    """Reset only for a new measured high-water mark; not OCR noise or repeated frames."""
    if value is not None and value>highest:
        return value,now
    return highest,last_advance

def selected_text(im, scratch, bios=False):
    if not bios: return newt_selected(im,scratch)
    """Conservative color-run detector; refuse ambiguous or unknown highlights.
    BIOS palette is calibrated against the retained 640x480 selected.png.
    BIOS only; Newt is handled by the calibrated red-fill detector.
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
        req(classify('Starting speech synthesis, please wait')==('WRONG_BOOT_ENTRY','WRONG_ENTRY'),'wrong entry')
        req(bios_menu('Debian GNU/Linux installer menu (BIOS mode) Graphical install PROMETEO - Debian cifrado 28 seconds'),'menu with countdown')
        fixture=HERE.parent/'results'/'runs'/'47197310492.png'
        im=Image.open(fixture).convert('RGB')
        text,err,_=read_ocr(im,scratch)
        req(not err and classify(text)==('PARTITION_METHOD','WAITING'),'partition method replay')
        row=newt_selected(im,scratch)
        req(row and re.fullmatch(PLAIN_METHOD,row) and not re.fullmatch(ENCRYPTED_METHOD,row),'real unencrypted row must not pass')
        # This is a synthetic highlight derived from the historical image, not a VM result.
        req(im.size==(1280,800),'partition fixture dimensions')
        synthetic=im.copy(); pixels=synthetic.load()
        for y in range(400,416):
            for x in range(400,848):
                pixels[x,y]=(170,170,170) if pixels[x,y]==(170,0,0) else (0,0,0)
        for y in range(432,448):
            for x in range(400,848):
                pixels[x,y]=(170,170,170) if pixels[x,y]==(0,0,0) else (170,0,0)
        positive=newt_selected(synthetic,scratch)
        req(positive and re.fullmatch(ENCRYPTED_METHOD,positive),'synthetic encrypted row replay')
        ambiguous=synthetic.copy()
        ambiguous.paste(im.crop((400,400,848,416)),(400,400))
        req(newt_selected(ambiguous,scratch) is None,'ambiguous selection must fail closed')
        # Actual run 48215192349 read the unencrypted middle row as LYM.
        # This alias authorizes Down only; Enter still needs strict ENCRYPTED_METHOD.
        observed='guiado - utilizar el disco completo y configurar lym'
        req(re.fullmatch(LVM_METHOD,observed) and not re.fullmatch(ENCRYPTED_METHOD,observed),'LYM navigation regression')
        req(not re.fullmatch(ENCRYPTED_METHOD,'guiado - utilizar todo el disco y configurar lym cifrado'),'no OCR alias for destructive selection')
        req(newt_selected(Image.new('RGB',im.size,(0,0,170)),scratch) is None,'blank screen must fail closed')
        report.append({'partition_fixture':'47197310492.png','real_selected':row,'synthetic_selected':positive,'ambiguous_rejected':True,'blank_rejected':True})
        fixture=HERE.parent/'results'/'runs'/'48216806386.png'
        diskim=Image.open(fixture).convert('RGB')
        text,err,_=read_ocr(diskim,scratch)
        req(not err and classify(text)==('DISK_SELECT','WAITING') and lab_disk_rows(text),'real two-disk dialog replay')
        selected=newt_selected(diskim,scratch)
        req(selected and re.fullmatch(LAB_MEDIUM,selected) and not re.fullmatch(LAB_TARGET,selected),'actual selected USB must not pass')
        synthetic=diskim.copy(); pixels=synthetic.load()
        req(diskim.size==(1280,800),'disk fixture dimensions')
        for y in range(400,416):
            for x in range(416,824):
                pixels[x,y]=(170,170,170) if pixels[x,y]==(170,0,0) else (0,0,0)
        for y in range(416,432):
            for x in range(416,824):
                pixels[x,y]=(170,170,170) if pixels[x,y]==(0,0,0) else (170,0,0)
        target=newt_selected(synthetic,scratch)
        req(target and re.fullmatch(LAB_TARGET,target),'synthetic target highlight replay')
        req(not lab_disk_rows(text+'\nDisco virtual 2 (vdb) - 34.4 GB Virtio Block Device'),'extra disk rejected')
        req(not lab_disk_rows(text.replace('34.4','68.7').replace('34,4','68,7')),'wrong target size rejected')
        report.append({'disk_fixture':'48216806386.png','actual_selected':selected,'synthetic_target':target,'extra_disk_rejected':True,'wrong_size_rejected':True})
        fixture=HERE.parent/'results'/'runs'/'48218386734.png'
        confirm=Image.open(fixture).convert('RGB')
        text,err,_=read_ocr(confirm,scratch)
        req(not err and classify(text)==('LVM_CONFIRM','WAITING') and lab_lvm_confirmation(text),'real LVM confirmation replay')
        req(not lab_lvm_confirmation(text+'\nDisco virtual 2 (vdb)'),'unexpected modified disk rejected')
        req(not lab_lvm_confirmation(text.replace('(vda)','(sda)')),'installer USB rejected')
        row=newt_selected(confirm,scratch)
        req(row and re.fullmatch(r'^\W*no\W*$',row),'historical default No')
        req(confirm.size==(1280,800),'confirmation fixture dimensions')
        synthetic=confirm.copy(); pixels=synthetic.load()
        for y in range(480,496):
            for x in range(1168,1200):
                pixels[x,y]=(170,170,170) if pixels[x,y]==(170,0,0) else (0,0,0)
            for x in range(72,104):
                pixels[x,y]=(170,170,170) if pixels[x,y]==(0,0,0) else (170,0,0)
        row_yes=newt_selected(synthetic,scratch)
        req(row_yes and re.fullmatch(r'^\W*(si|yes)\W*$',row_yes),'synthetic Yes replay')
        report.append({'lvm_confirmation_fixture':'48218386734.png','actual_selected':row,'synthetic_selected':row_yes,'unexpected_disk_rejected':True})
        fixture=HERE.parent/'results'/'runs'/'48221506656.png'
        overwrite=Image.open(fixture).convert('RGB')
        text,err,_=read_ocr(overwrite,scratch)
        req(not err and classify(text)==('CRYPTO_OVERWRITE','WORKING'),'real overwrite classification')
        fraction=overwrite_progress(overwrite)
        req(fraction is not None and .83<fraction<.85,'observed 84% bar replay')
        req(overwrite_progress(confirm) is None and overwrite_progress(diskim) is None,'dialog is not progress')
        hi,clock=progress_clock(.4,-1,0,10)
        req((hi,clock)==(.4,10),'first sample')
        req(progress_clock(.4,hi,clock,100)==(.4,10),'unchanged sample cannot reset')
        req(progress_clock(.3,hi,clock,100)==(.4,10),'regressed sample cannot reset')
        req(progress_clock(None,hi,clock,100)==(.4,10),'missing sample cannot reset')
        req(progress_clock(.41,hi,clock,100)==(.41,100),'measured advance resets')
        report.append({'overwrite_fixture':'48221506656.png','observed_fraction':fraction,'clock_checks':'PASS'})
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
        self.last_image=im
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
    def verify_lab_disks(self):
        req(self.usb is not None,'expected install USB')
        blocks=qmp(self.f,'query-block')
        attached={b.get('device'):b['inserted'] for b in blocks if b.get('inserted')}
        req(set(attached)=={'guest','medium'},'unexpected QEMU block devices')
        for name,path,size,readonly,fmt in (
            ('guest',self.disk,32*1024**3,False,'qcow2'),
            ('medium',self.usb,self.usb.stat().st_size,True,'raw')):
            b=attached[name]; img=b.get('image',{})
            req(Path(img.get('filename','')).resolve()==path.resolve() and b.get('ro') is readonly
                and img.get('virtual-size')==size and img.get('format')==fmt,'QEMU identity mismatch: '+name)
        (OUT/'lab-disk-roles.json').write_text(json.dumps({'guest':{'bytes':32*1024**3,'read_only':False,'format':'qcow2'},'medium':{'bytes':self.usb.stat().st_size,'read_only':True,'format':'raw'}},indent=2)+'\n')
    def confirm_unchanged(self,fp):
        _,current=self.capture('before-input')
        req(current==fp,'dialog changed before typing')
def record(receipt,**kw):
    receipt.update(kw); (OUT/'result.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(kw,ensure_ascii=False),flush=True)
def install(vm,receipt,pw):
    last=None; stable=time.monotonic(); last_capture=0; start=stable
    booted=False; chosen=False; method_confirmed=False; key_count=0; target_confirmed=False; locale_pass=False; actions=set(); unreadable_since=None; previous_fp=None; unknown_count=0; overwrite_high=-1.; overwrite_started=None; overwrite_last=None
    while time.monotonic()-start<1800:
        if vm.proc.poll() is not None: raise RuntimeError('installer exited without confirmed finish')
        text,fp=vm.screen()
        if text is None:
            if unreadable_since is None: unreadable_since=time.monotonic()
            record(receipt,activity='READER_FAILURE',reader_failures=getattr(vm,'ocr_failures',0))
            req(time.monotonic()-unreadable_since<120,'READER_UNAVAILABLE: 120s without readable observation')
            previous_fp=None; time.sleep(2); continue
        if unreadable_since is not None: last=None
        unreadable_since=None
        if not booted and not bios_menu(text):
            # VGA boot menu can be tiny. Re-read the same image at 2x before it expires.
            fallback,err,_=read_ocr(vm.last_image,vm.temp/'menu-ocr.png',scale=2)
            if fallback and bios_menu(fallback): text=fallback
        phase,state=classify(text); n=norm(text)
        same_frame=fp==previous_fp; previous_fp=fp
        if state=='UNKNOWN' and not same_frame and unknown_count<20:
            unknown_count+=1
            vm.last_image.save(OUT/('unknown-%02d.png'%unknown_count))
        # Record transitions, not serial heartbeat. Ignore changing progress numerals for waiting detection.
        signature=(phase,state,re.sub(r'\d+','0',n)[:1200])
        now=time.monotonic()
        if signature!=last:
            last=signature; stable=now
            (OUT/'latest.txt').write_text(text)
            if phase!='UNCLASSIFIED' or now-last_capture>15:
                record(receipt,last_phase=phase,activity=state,last_question=text[:1600] if state=='WAITING' else None)
                last_capture=now
        if phase=='CRYPTO_OVERWRITE':
            req(chosen and method_confirmed and receipt.get('lvm_confirmation')=='VDA_ONLY','overwrite before verified target and LVM authorization')
            if overwrite_started is None:
                overwrite_started=now; overwrite_last=now
            fraction=overwrite_progress(vm.last_image)
            prior=overwrite_high
            overwrite_high,overwrite_last=progress_clock(fraction,overwrite_high,overwrite_last,now)
            if overwrite_high>prior:
                elapsed=now-overwrite_started
                eta=round(elapsed*(1-overwrite_high)/overwrite_high) if overwrite_high>.05 and elapsed>30 else None
                record(receipt,last_phase=phase,activity='WORKING',stage_progress_pct=round(overwrite_high*100,2),stage_eta_seconds=eta)
            if now-overwrite_last>300:
                vm.capture('overwrite-no-progress'); raise RuntimeError('CRYPTO_OVERWRITE: no measured advance for 300s')
            time.sleep(2); continue
        if state=='DEBIAN_ERROR':
            vm.capture('debian-error'); raise RuntimeError('DEBIAN_ERROR: '+phase)
        if state=='WRONG_ENTRY':
            vm.capture('wrong-entry'); raise RuntimeError('WRONG_BOOT_ENTRY: speech synthesis; no confirmation sent')
        if not booted and bios_menu(text):
            # Syslinux countdown changes every frame. Navigation is harmless here;
            # only Enter needs exact selected-row proof. Stop the countdown immediately.
            vm.last_image.save(OUT/'boot-menu-before-nav.png')
            vm.key('home'); time.sleep(.35)
            im,_=vm.capture('boot-menu-home')
            row=selected_text(im,vm.temp/'selection.png',bios=True)
            req(row is not None and ('graphical install' in row or ('prometeo' in row and 'cifrad' in row)),
                'unrecognized initial BIOS selection after Home: '+str(row))
            if 'graphical install' in row:
                vm.key('down'); time.sleep(.35)
            vm.confirm_selected(r'prometeo.*debian.*cifrad', 'selected', bios=True)
            booted=True; previous_fp=None
            record(receipt,boot_menu='PROMETEO_SELECTED',last_phase='BOOT',activity='WORKING',last_question=None)
            time.sleep(5); continue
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
            elif phase=='PARTITION_METHOD':
                vm.confirm_unchanged(fp)
                req(('lvm cifrado' in n or 'encrypted lvm' in n) and ('guiado' in n or 'guided' in n),'encrypted option absent')
                for attempt in range(3):
                    im,_=vm.capture('method-nav-'+str(attempt))
                    row=selected_text(im,vm.temp/'selection.png')
                    req(row is not None,'unreadable partition method selection')
                    if re.fullmatch(ENCRYPTED_METHOD,row):
                        vm.confirm_selected(ENCRYPTED_METHOD,'partition-encrypted-selected')
                        method_confirmed=True
                        record(receipt,partition_method='ENCRYPTED_LVM_SELECTED')
                        break
                    req(re.fullmatch(PLAIN_METHOD,row) or re.fullmatch(LVM_METHOD,row),'unrecognized partition method: '+row)
                    vm.key('down'); time.sleep(.35)
                req(method_confirmed,'encrypted partition method not selected')
            elif phase=='DISK_SELECT':
                req(method_confirmed,'disk selection before explicit encrypted method evidence')
                req(lab_disk_rows(text),'unexpected or ambiguous lab disk list')
                vm.verify_lab_disks()
                vm.confirm_unchanged(fp)
                im,_=vm.capture('disk-initial-selection')
                row=selected_text(im,vm.temp/'selection.png')
                if row and re.fullmatch(LAB_MEDIUM,row):
                    vm.key('down'); time.sleep(.5)
                else:
                    req(row and re.fullmatch(LAB_TARGET,row),'unrecognized initial disk row')
                vm.verify_lab_disks()
                vm.confirm_selected(LAB_TARGET,'disk-selected'); chosen=True
                record(receipt,disk_selection='VDA_32G_VIRTIO_ONLY')
            elif phase=='ERASE':
                req(chosen,'erase before explicit target selection')
                # Do not skip the normal cryptographic overwrite. A genuine unfamiliar
                # erase question requires its own observed, target-bound policy.
                acted=False
            elif phase=='LVM_CONFIRM':
                req(chosen and method_confirmed and lab_lvm_confirmation(text),'LVM confirmation target not proven')
                vm.verify_lab_disks()
                vm.confirm_unchanged(fp)
                vm.key('left'); time.sleep(.5)
                vm.confirm_selected(r'^\W*(si|yes)\W*$','lvm-confirm-yes')
                record(receipt,lvm_confirmation='VDA_ONLY')
            elif phase=='PARTITION_CONFIRM':
                req(chosen and method_confirmed,'confirmation without explicit virtual disk selection')
                req(re.search(r'\bvda\b',n) and not re.search(r'\b(?:sda|sdb|vdb|nvme\w*)\b',n),'final partition write target not proven')
                vm.verify_lab_disks()
                vm.confirm_unchanged(fp)
                vm.key('left'); time.sleep(.5); vm.confirm_selected(r'^\W*(si|yes)\W*$',phase.lower()+'-yes'); target_confirmed=True
            elif phase=='PARTITION_MENU':
                req(chosen,'partition menu without target')
                vm.key('end'); time.sleep(.5); vm.confirm_selected(r'finalizar.*particion|finish partitioning','partition-finish-selected')
            elif phase=='GRUB_CONFIRM':
                req(chosen and target_confirmed,'GRUB confirmation before target validation'); vm.key('left'); time.sleep(.5); vm.confirm_selected(r'^\W*(si|yes)\W*$','grub-confirm-yes')
            elif phase=='GRUB_SELECT':
                req(chosen and 'vda' in n and 'sda' not in n,'ambiguous GRUB destination'); vm.key('home'); time.sleep(.5); vm.confirm_selected(r'\bvda\b|virtio','grub-disk-selected')
            elif phase=='FINISH':
                req(locale_pass and method_confirmed and chosen and target_confirmed and key_count>=2,'incomplete interaction evidence')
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
        time.sleep(2 if booted else .3)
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
