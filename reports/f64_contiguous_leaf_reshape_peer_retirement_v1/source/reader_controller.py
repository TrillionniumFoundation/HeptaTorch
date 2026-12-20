import hashlib,json,subprocess,sys,time
from pathlib import Path
N=Path(__file__).resolve().parent.parent
O=N/'reader-process';O.mkdir()
def pin(p):
 b=p.read_bytes();s=p.stat();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=s.st_mode&511,device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
inputs=[pin(N/p) for p in ['verify.py','container.json','index.json']]
argv=[sys.executable,'-I','-S','-B',str(N/'verify.py')]
(O/'request.json').write_text(json.dumps(dict(argv=argv,inputs=inputs,timeout_seconds=300),indent=2,sort_keys=True)+'\n')
start=time.monotonic()
with (O/'stdout.bin').open('xb') as out,(O/'stderr.bin').open('xb') as err:
 p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
 try: code=p.wait(timeout=300);timeout=False
 except subprocess.TimeoutExpired:p.kill();code=p.wait();timeout=True
result=dict(exit_code=code,timed_out=timeout,natural_eof=not timeout,elapsed_seconds=time.monotonic()-start,stdout=pin(O/'stdout.bin'),stderr=pin(O/'stderr.bin'),inputs_before=inputs,inputs_after=[pin(Path(x['path'])) for x in inputs])
result['all_inputs_unchanged']=result['inputs_before']==result['inputs_after']
(O/'terminal.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result))
sys.exit(0 if code==0 and not timeout and result['all_inputs_unchanged'] else 1)
