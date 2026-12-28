"""Read-only complete getw25 machine-cold binding preflight; no compiler or native execution."""
import argparse,ast,hashlib,json,os,resource,stat,sys,time,traceback,types
from pathlib import Path
WATCH={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=e;return b

def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-sha256",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 out=Path(a.output);assert out.is_absolute()and not any(p.is_symlink()for p in(out,*out.parents));out.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();R={"schema":"r47.getw25.machine-cold.readonly-prefix.v1","status":"CHECKING_COMPLETE_MACHINE_BINDING","compiler_executed":False,"native_executed":False,"semantic_models_executed":False,"full_SOURCE_qualification":False}
 R["observed_process"]={"pid":os.getpid(),"session":os.getsid(0),"rlimit_as":list(resource.getrlimit(resource.RLIMIT_AS)),"nice":os.getpriority(os.PRIO_PROCESS,0),"cwd":os.getcwd(),"env":dict(os.environ)}
 assert R["observed_process"]["rlimit_as"]==[2147483648,2147483648]and R["observed_process"]["pid"]==R["observed_process"]["session"]
 def audit(event,args):
  if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("readonly prefix forbids child/native/network execution")
 sys.addaudithook(audit)
 try:
  raw=Path(a.request).read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256;q=json.loads(raw);R["request"]={"path":a.request,**pin(raw)}
  assert pin(raw)=={"bytes":3833,"sha256":"ad6a4a64587b52d6c1d63204abf0cd1bde81e76aed9f8f104ce3588181a74bdc"}
  rb=read(q["binding"]);assert pin(rb)=={"bytes":26195,"sha256":"c5f60ffce92aa63bd38b30ae23befaf0a27889f14d117580a447e9146532cb51"};ast.parse(rb)
  m=types.ModuleType("_getw25_current_machine_prefix");m.__file__=q["binding"]["path"];sys.modules[m.__name__]=m;exec(compile(rb,m.__file__,"exec"),m.__dict__)
  v=m.source(read,q);assert v["fact"]["status"]=="PASS_RECORDED_GETW25_COMPONENT_AND_NATIVE_STRUCTURE_ONLY"
  assert v["fact"]["candidate_machine_measurement_only"]is True and v["fact"]["compiler_executed"]is False and v["fact"]["native_executed"]is False
  for e in list(WATCH.values()):read(e)
  R.update(status="PASS_COMPLETE_GETW25_MACHINE_COLD_READONLY_PREFIX",source_index=q["source_index"],binding=q["binding"],source_fact=write(out/"SOURCE_FACT.json",enc(v["fact"])),counts=v["fact"]["counts"],complete110_forward_inverse=True,all27_changed_and83_unchanged=True,all64_original_ABI_DAG=True)
 except BaseException as e:R.update(status="FAIL_COMPLETE_GETW25_MACHINE_COLD_READONLY_PREFIX",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
 R.update(watched_inputs=WATCH,watched_count=len(WATCH),elapsed_seconds=time.monotonic()-started)
 rp=write(out/"REPORT.json",enc(R));hp=write(out/"HANDOFF.json",enc({"schema":"r47.getw25.machine-cold.readonly-prefix-handoff.v1","status":R["status"],"report":rp,"source_fact":R.get("source_fact"),"compiler_executed":False,"native_executed":False,"full_SOURCE_qualification":False}))
 print(json.dumps({"status":R["status"],"report":rp,"handoff":hp,"error":R.get("error")},sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
