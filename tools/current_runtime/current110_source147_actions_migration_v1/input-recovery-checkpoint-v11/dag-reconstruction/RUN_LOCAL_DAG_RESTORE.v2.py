import hashlib,json,os,signal,subprocess,sys,time,traceback
from pathlib import Path
root=Path(__file__).parent;raw=(root/"ORIGINAL_LOCAL_RESTORE_REQUEST.v2.json").read_bytes()
assert len(raw)==1878 and hashlib.sha256(raw).hexdigest()=="8bfe52ed24c41bb1ec624561452c2dbc3fe6a47d04eb8c6240fadf03808a45da"
q=json.loads(raw);out=Path(q["process_output"]);out.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(name,b):
 with(out/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert(out/name).read_bytes()==b
 return dict(path=str(out/name),**pin(b))
start=time.monotonic_ns();p=None;stdout=stderr=b"";failure=None;timed_out=False
argv=[sys.executable,*q["args"]]
put("START.json",(json.dumps(dict(argv=argv,request=pin(raw),operation_key=q["operation_key"],outer_seconds=q["outer_seconds"]),sort_keys=True,indent=2)+"\n").encode())
try:
 for k in ("controller","manifest"):
  r=q[k];b=Path(r["path"]).read_bytes();assert pin(b)=={x:r[x] for x in ("bytes","sha256")}
 p=subprocess.Popen(argv,cwd=str(root),env=dict(os.environ,PYTHONHASHSEED="0"),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 stdout,stderr=p.communicate(timeout=q["outer_seconds"])
except BaseException as e:
 failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc());timed_out=isinstance(e,subprocess.TimeoutExpired)
 if p is not None and p.poll() is None:os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
finally:
 alive=None
 if p is not None:
  try:os.killpg(p.pid,0);alive=True
  except ProcessLookupError:alive=False
 result=dict(schema="heptatorch.source147.local-DAG-restore-process.v1",argv=argv,operation_key=q["operation_key"],pid=p.pid if p else None,process_group=p.pid if p else None,exit_code=p.returncode if p else None,timed_out=timed_out,failure=failure,stdout_EOF=p is not None,stderr_EOF=p is not None,descendant_group_remaining=alive,elapsed_ns=time.monotonic_ns()-start,request=pin(raw),stdout=put("stdout.raw",stdout),stderr=put("stderr.raw",stderr),aggregate_memory_qualification=False,original_SOURCE_executed=False)
 body=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();row=put("PROCESS.json",body)
 print(json.dumps(dict(exit_code=result["exit_code"],timed_out=timed_out,report=row),sort_keys=True))
sys.exit(0 if p is not None and p.returncode==0 and failure is None and alive is False else 1)
