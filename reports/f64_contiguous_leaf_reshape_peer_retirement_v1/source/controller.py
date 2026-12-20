import hashlib,json,os,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
phase=sys.argv[1]
assert phase in ('admit','retire')
O=R/(phase+'-process');O.mkdir()
argv=[sys.executable,'-I','-S','-B',str(R/'retire.py'),phase]
def pin(p):
 b=p.read_bytes();s=p.stat()
 return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=s.st_mode&511,device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
inputs=[pin(R/n) for n in ['retire.py','controller.py','confirmations.json','upstream-cd13-manifest-sdk.json','upstream-main-manifest-sdk.json']]
request=dict(argv=argv,cwd=str(R),timeout_seconds=300,stdin='DEVNULL',inputs=inputs,native_executed=False)
(O/'request.json').write_text(json.dumps(request,indent=2,sort_keys=True)+'\n')
start=time.monotonic();timeout=False
with (O/'stdout.bin').open('xb') as out,(O/'stderr.bin').open('xb') as err:
 p=subprocess.Popen(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
 try: code=p.wait(timeout=300)
 except subprocess.TimeoutExpired:
  timeout=True;p.kill();code=p.wait()
terminal=dict(argv=argv,pid=p.pid,exit_code=code,timed_out=timeout,elapsed_seconds=time.monotonic()-start,stdout=pin(O/'stdout.bin'),stderr=pin(O/'stderr.bin'),natural_eof=not timeout,inputs_before=inputs,inputs_after=[pin(Path(x['path'])) for x in inputs])
terminal['all_inputs_unchanged']=terminal['inputs_before']==terminal['inputs_after']
(O/'terminal.json').write_text(json.dumps(terminal,indent=2,sort_keys=True)+'\n')
print(json.dumps(terminal))
sys.exit(0 if code==0 and not timeout and terminal['all_inputs_unchanged'] else 1)
