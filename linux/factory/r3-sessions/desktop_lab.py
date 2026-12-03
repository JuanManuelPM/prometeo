#!/usr/bin/env python3
"""Real desktop process and rendered screenshot in an isolated Debian 13 container."""
import importlib.util, json, os, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'acceptance-20261203/profiles/prometeo-profiles.py'
OUT=HERE/'session-evidence'
def run(args,**kw): return subprocess.run(args,check=True,**kw)
def load():
    spec=importlib.util.spec_from_file_location('profiles_lab',SOURCE); p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p); return p
def prep(name):
    p=load(); plan=p.pf_plan(name); print(' '.join(plan['packages']))
def desktop(name):
    assert os.geteuid()==0 and os.environ.get('GITHUB_ACTIONS')=='true'
    user='prometeo-guest' if name=='FRIENDLY' else 'prometeo-test'
    run(['useradd','-m','-s','/bin/bash',user]); home=Path('/home')/user; home.chmod(0o700)
    run(['install','-d','-m','700','-o',user,'-g',user,str(home/'runtime')])
    # Guest isolation canary, never a real user's home.
    if name=='FRIENDLY':
        run(['useradd','-m','-s','/bin/bash','prometeo-owner']); owner=Path('/home/prometeo-owner'); owner.chmod(0o700); (owner/'canary').write_text('SYNTHETIC')
        assert subprocess.run(['runuser','-u',user,'--','cat',str(owner/'canary')],capture_output=True).returncode!=0
        print('FRIENDLY OWNER HOME READ DENIED (synthetic users)')
    run(['runuser','-u',user,'--','env','HOME='+str(home),'python3',str(SOURCE),'apply',name],input='s\n',text=True)
    OUT.mkdir(exist_ok=True)
    base=['runuser','-u',user,'--','env','HOME='+str(home),'XDG_RUNTIME_DIR='+str(home/'runtime'),'XDG_CONFIG_HOME='+str(home/'.config')]
    # Session capture uses real compositor process, not a drawn mock.
    processes=[]
    def spawn(args,log):
        f=(OUT/log).open('wb'); q=subprocess.Popen(args,stdout=f,stderr=subprocess.STDOUT,start_new_session=True); f.close(); processes.append(q); return q
    try:
        if name=='MINIMAL':
            env=['WLR_BACKENDS=headless','WLR_HEADLESS_OUTPUTS=1','WLR_RENDERER=pixman','WLR_LIBINPUT_NO_DEVICES=1','XDG_SESSION_TYPE=wayland']
            session=spawn(base+env+['dbus-run-session','--','sway','-c',str(home/'.config/sway/config')],'sway.log')
            end=time.monotonic()+45
            while time.monotonic()<end:
                sockets=list((home/'runtime').glob('sway-ipc.*.sock'))
                waylands=[x for x in (home/'runtime').glob('wayland-*') if not x.name.endswith('.lock')]
                if sockets and waylands: break
                if session.poll() is not None: raise RuntimeError('Sway exited')
                time.sleep(1)
            assert sockets and waylands,'Sway socket not created'
            cmd=base+env+['SWAYSOCK='+str(sockets[0]),'WAYLAND_DISPLAY='+waylands[0].name]
            run(cmd+['swaymsg','output','HEADLESS-1','mode','1366x768'])
            run(cmd+['swaymsg','exec','foot'])
            time.sleep(4)
            tree=subprocess.check_output(cmd+['swaymsg','-t','get_tree'],text=True)
            assert 'foot' in tree
            target=home/'minimal.png'; run(cmd+['grim',str(target)]); shutil.copyfile(target,OUT/'MINIMAL.png')
            print('MINIMAL actual Sway headless compositor + foot + capture PASS')
        elif name=='LABORATORY':
            # Actual QEMU from authenticated Debian image tested in R3 lab; this case verifies config
            # and isolated QEMU launch from a regular synthetic disk with no NIC/host mount.
            p=load(); cfg=json.loads((home/'.config/prometeo/lab.json').read_text()); assert cfg['network']=='none'
            with tempfile.TemporaryDirectory(prefix='prometeo-lab-',dir='/tmp') as d:
                root=Path(d); root.chmod(0o755); disk=root/'disk'; iso=root/'media'
                run(['qemu-img','create','-f','qcow2',str(disk),'64M']); iso.write_bytes(b'\0'*2048); iso.chmod(0o644)
                shutil.chown(disk,user=user,group=user); args=p.pf_vm_args(disk,iso,'tcg')
                assert '-nic' in args and args[args.index('-nic')+1]=='none'
                # A synthetic invalid ISO is deliberately not treated as a successful guest boot.
                session=spawn(base+args+['-display','none'],'qemu.log'); time.sleep(4)
                assert session.poll() is None,'QEMU failed to stay alive'
                print('LABORATORY actual isolated QEMU process PASS; authenticated guest boot covered separately')
        else:
            commands={'BASE':['startlxde'],'HACKER':['i3','-c',str(home/'.config/i3/config')],'FRIENDLY':['startxfce4'],'WORKSTATION':['startplasma-x11']}
            xv=spawn(['Xvfb',':99','-screen','0','1366x768x24','-ac','-nolisten','tcp'],'xvfb.log'); time.sleep(2)
            xenv=['DISPLAY=:99','XDG_SESSION_TYPE=x11','QT_QPA_PLATFORM=xcb']
            if name=='HACKER': run(base+xenv+['i3','-C','-c',str(home/'.config/i3/config')])
            session=spawn(base+xenv+['dbus-run-session','--',*commands[name]],name+'.log')
            end=time.monotonic()+60
            while time.monotonic()<end:
                result=subprocess.run(['xprop','-display',':99','-root','_NET_SUPPORTING_WM_CHECK'],capture_output=True,text=True)
                if 'window id #' in result.stdout and '0x0' not in result.stdout: break
                if session.poll() is not None: raise RuntimeError('session exited '+name)
                time.sleep(1)
            else: raise RuntimeError('no real window manager')
            spawn(base+xenv+['xterm','-title','PROMETEO real session','-bg','#151718','-fg','#e8e0d0','-e','sh','-c','printf "PROMETEO\\nSession validated\\n"; sleep 60'],'terminal.log')
            time.sleep(4); tree=subprocess.check_output(['xwininfo','-display',':99','-root','-tree'],text=True)
            assert 'PROMETEO real session' in tree
            run(['xwd','-display',':99','-root','-silent','-out',str(OUT/'root.xwd')]); run(['convert',str(OUT/'root.xwd'),str(OUT/(name+'.png'))]); (OUT/'root.xwd').unlink()
            print(name,'real X11 session and terminal capture PASS; Plasma X11 only, Wayland not certified')
    finally:
        for q in reversed(processes):
            try: os.killpg(q.pid,signal.SIGTERM)
            except ProcessLookupError: pass
        for q in processes:
            try: q.wait(timeout=5)
            except subprocess.TimeoutExpired:
                try: os.killpg(q.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                q.wait()
if __name__=='__main__':
    {'packages':prep,'session':desktop}[sys.argv[1]](sys.argv[2])
