#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]] || { echo 'Ejecutar sin sudo.'; exit 1; }
command -v bwrap >/dev/null || sudo apt-get install -y --no-install-recommends bubblewrap
mkdir -p "$HOME/.local/bin" "$HOME/.local/share/blackmesa/link" "$HOME/.local/state/blackmesa/link" "$HOME/.config/systemd/user" "$HOME/.local/share/applications"
d="$HOME/.local/share/blackmesa/link"
cat > "$d/agent.py" <<'PY'
import json, os, pathlib, re, subprocess, sys, time, urllib.request, fcntl, tempfile, resource
HOME=pathlib.Path.home()
STATE=HOME/'.local/state/blackmesa/link'
URL='https://raw.githubusercontent.com/JuanManuelPM/prometeo/main/blackmesa/link/queue.json'
STATE.mkdir(mode=0o700,parents=True,exist_ok=True)
def atomic(p,s):
    fd,tmp=tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd,'w') as f: f.write(s)
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def validate(job):
    if not isinstance(job,dict) or not isinstance(job.get('id'),str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,60}',job['id']): raise ValueError('ID invalido')
    if set(job)!={'id','action','script'} or job['action']!='sandbox': raise ValueError('Accion no autorizada')
    if not isinstance(job['script'],str) or len(job['script'].encode())>16384: raise ValueError('Script invalido')
def limits():
    resource.setrlimit(resource.RLIMIT_FSIZE,(262144,262144))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def sandbox(code):
    # No fallback to host shell. No host home, credentials, network or writeable system mounts.
    args=['/usr/bin/bwrap','--unshare-all','--unshare-user','--unshare-net','--unshare-pid',
          '--die-with-parent','--new-session','--clearenv',
          '--ro-bind','/usr','/usr','--tmpfs','/usr/local',
          '--symlink','usr/bin','/bin','--symlink','usr/sbin','/sbin','--symlink','usr/lib','/lib',
          '--symlink','usr/lib64','/lib64','--proc','/proc','--dev','/dev','--tmpfs','/tmp',
          '--dir','/etc','--dir','/home','--dir','/root','--dir','/run','--dir','/var',
          '--setenv','PATH','/usr/bin:/bin','--setenv','HOME','/tmp','--setenv','LANG','C',
          '--chdir','/tmp','/usr/bin/bash','-s']
    with tempfile.TemporaryFile() as out:
        try:
            p=subprocess.run(args,input=code.encode(),stdout=out,stderr=subprocess.STDOUT,
                             timeout=30,preexec_fn=limits)
            rc=p.returncode
        except subprocess.TimeoutExpired:
            rc=124
        out.seek(0)
        return rc,out.read(262144).decode(errors='replace')
def poll():
    with (STATE/'lock').open('a') as lock:
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: return
        req=urllib.request.Request(URL,headers={'User-Agent':'BlackMesaLink/1'})
        with urllib.request.urlopen(req,timeout=15) as response:
            if response.geturl()!=URL: raise ValueError('Redireccion no autorizada')
            data=response.read(65537)
        if len(data)>65536: raise ValueError('Cola demasiado grande')
        queue=json.loads(data)
        if not isinstance(queue,dict) or queue.get('version')!=1 or not isinstance(queue.get('jobs'),list) or len(queue['jobs'])>10: raise ValueError('Cola invalida')
        for job in queue['jobs']: validate(job)
        for job in queue['jobs']:
            target=STATE/(job['id']+'.json')
            if target.exists(): continue
            atomic(target,json.dumps({'id':job['id'],'state':'RUNNING','time':time.time()}))
            try:
                rc,output=sandbox(job['script'])
                result={'id':job['id'],'state':'OK' if rc==0 else 'FAILED','rc':rc,'output':output,'time':time.time()}
            except Exception as e:
                result={'id':job['id'],'state':'FAILED','output':str(e),'time':time.time()}
            atomic(target,json.dumps(result,ensure_ascii=False))
            print(result['id'],result['state'],flush=True)
            break
        atomic(STATE/'last-poll',time.strftime('%Y-%m-%d %H:%M:%S'))
def status():
    p=STATE/'last-poll'
    print('Ultima consulta:',p.read_text() if p.exists() else 'pendiente')
    for p in sorted(STATE.glob('*.json'),key=lambda p:p.stat().st_mtime)[-5:]:
        x=json.loads(p.read_text())
        print(x['id'],x['state'])
        # Strip terminal control characters from remote command output.
        print(''.join(c if c.isprintable() or c in '\n\t' else '?' for c in x.get('output',''))[:2000])
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='status': status()
    else: poll()
PY
python3 -m py_compile "$d/agent.py"
cat > "$HOME/.config/systemd/user/blackmesa-link.service" <<'UNIT'
[Unit]
Description=Black Mesa Link isolated public queue
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 %h/.local/share/blackmesa/link/agent.py
TimeoutStartSec=60
UMask=0077
MemoryMax=256M
CPUQuota=50%
TasksMax=32
UNIT
cat > "$HOME/.config/systemd/user/blackmesa-link.timer" <<'UNIT'
[Unit]
Description=Check Black Mesa Link
[Timer]
OnStartupSec=15s
OnUnitInactiveSec=120s
AccuracySec=10s
[Install]
WantedBy=timers.target
UNIT
cat > "$HOME/.local/bin/bm" <<'SH'
#!/bin/sh
case "${1:-}" in
estado) systemctl --user is-active blackmesa-link.timer; exec python3 "$HOME/.local/share/blackmesa/link/agent.py" status ;;
ahora) systemctl --user start blackmesa-link.service; exec python3 "$HOME/.local/share/blackmesa/link/agent.py" status ;;
pausa) exec systemctl --user disable --now blackmesa-link.timer blackmesa-link.service ;;
seguir) exec systemctl --user enable --now blackmesa-link.timer ;;
*) exec firefox-esr https://github.com/JuanManuelPM/prometeo/tree/main/bm ;;
esac
SH
chmod 700 "$HOME/.local/bin/bm"
systemctl --user daemon-reload
systemctl --user enable --now blackmesa-link.timer
systemctl --user start blackmesa-link.service || true
"$HOME/.local/bin/bm" estado
echo 'BLACK MESA LINK | instalado; revisar resultado de link-test-001 arriba.'
