import hashlib,json,subprocess,sys,time
from pathlib import Path
root=Path(__file__).resolve().parent
directory=root/'execution-v1'
directory.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(root/'replay.py'),'--archive-root','/dev/shm/heptatorch-root-v26/f16-empty348/offhost-restore-v1/files','--output',str(root/'actual-v1')]
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
save(directory/'request.json',dict(argv=argv,timeout_seconds=600,source=pin((root/'replay.py').read_bytes()),native_or_Torch_requested=False))
started=time.monotonic()
with (directory/'stdout').open('xb')as out,(directory/'stderr').open('xb')as err:
 process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
 save(directory/'start.json',dict(pid=process.pid,argv=argv))
 try:code=process.wait(timeout=600);timed_out=False
 except subprocess.TimeoutExpired:process.kill();code=process.wait();timed_out=True
terminal=dict(argv=argv,pid=process.pid,exit_code=code,timed_out=timed_out,stdout=pin((directory/'stdout').read_bytes()),stderr=pin((directory/'stderr').read_bytes()),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-started)
save(directory/'terminal.json',terminal)
print(json.dumps(terminal,sort_keys=True))
raise SystemExit(code)
