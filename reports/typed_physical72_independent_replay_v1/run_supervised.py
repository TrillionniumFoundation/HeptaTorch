import hashlib,json,subprocess,sys,time
from pathlib import Path
root=Path(__file__).resolve().parent;out=root/'execution-v1';out.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(root/'replay72.py'),'--archive-root','/dev/shm/heptatorch-root-v26/f16-physical36/native72-originals/files','--output',str(root/'actual-v1')]
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(name,value):(out/name).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
save('request.json',dict(argv=argv,timeout_seconds=600,source=pin((root/'replay72.py').read_bytes()),basis=pin((root/'basis-replay.py').read_bytes()),native_or_Torch_requested=False));start=time.monotonic()
with(out/'stdout').open('xb')as stdout,(out/'stderr').open('xb')as stderr:
 child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr);save('start.json',dict(pid=child.pid,argv=argv))
 try:code=child.wait(timeout=600);timed_out=False
 except subprocess.TimeoutExpired:child.kill();code=child.wait();timed_out=True
result=dict(argv=argv,pid=child.pid,exit_code=code,timed_out=timed_out,stdout=pin((out/'stdout').read_bytes()),stderr=pin((out/'stderr').read_bytes()),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start);save('terminal.json',result);print(json.dumps(result,sort_keys=True));raise SystemExit(code)
