from pathlib import Path
import hashlib,json,os,resource,subprocess,sys,time
P=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-scan480-source33-b8c3-publication-v1/repository/tools/current_runtime/successor_admission/source33_b8c3_gap_review_v1");O=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-scan480-source33-b8c3-publication-v1/portable-readback-v1");C=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-scan480-source33-b8c3-publication-v1/portable-readback-v1-control")
C.mkdir(parents=True,exist_ok=False)
def write(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
argv=[sys.executable,'-I','-S','-B',str(P/'verify.py'),'--output',str(O),'--restore']
write(C/'request.json',dict(argv=argv,reader_sha256=hashlib.sha256((P/'verify.py').read_bytes()).hexdigest(),memory_max_bytes=268435456,timeout_seconds=120,scope='Static data only'))
def limits():resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
t=time.monotonic();p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=limits)
try:
 out,err=p.communicate(timeout=120);timeout=False
except subprocess.TimeoutExpired:
 p.kill();out,err=p.communicate();timeout=True
write(C/'stdout',out);write(C/'stderr',err)
r=dict(exit_code=p.returncode,timed_out=timeout,elapsed_seconds=time.monotonic()-t,stdout_eof=True,stderr_eof=True,stdout_bytes=len(out),stderr_bytes=len(err),stdout_sha256=hashlib.sha256(out).hexdigest(),stderr_sha256=hashlib.sha256(err).hexdigest(),source33_executed=False,native_executed=False,Torch_executed=False)
write(C/'terminal.json',r);print(json.dumps(r,sort_keys=True));raise SystemExit(p.returncode if not timeout else 124)
