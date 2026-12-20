"""Capture one distinct source-proof process; never retry a request."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
def sha(b):return hashlib.sha256(b).hexdigest()
p=Path(sys.argv[1]);request=json.loads(p.read_text());out=p.parent
assert not(out/'terminal.json').exists()
t=time.monotonic();timed=False
with(out/'stdout').open('xb')as stdout,(out/'stderr').open('xb')as stderr:
    child=subprocess.Popen(request['argv'],cwd='/',stdout=stdout,stderr=stderr)
    (out/'started.json').write_text(json.dumps(dict(pid=child.pid,request_sha256=sha(p.read_bytes())),sort_keys=True,indent=2)+'\n')
    try:code=child.wait(timeout=request['timeout_seconds'])
    except subprocess.TimeoutExpired:
        timed=True;child.kill();code=child.wait()
files={}
for n in('stdout','stderr'):
    b=(out/n).read_bytes();files[n]=dict(bytes=len(b),sha256=sha(b))
terminal=dict(pid=child.pid,exit_code=code,timed_out=timed,elapsed_seconds=time.monotonic()-t,complete_streams=files,request_sha256=sha(p.read_bytes()))
(out/'terminal.json').write_text(json.dumps(terminal,sort_keys=True,indent=2)+'\n')
print(json.dumps(terminal,sort_keys=True),flush=True)
raise SystemExit(0 if code==0 and not timed else 1)
