import hashlib,json,os,resource,signal,subprocess,time,traceback
from pathlib import Path
root=Path("/home/qq/HeptaTorch-work/r47-post-generic-source-binding-numeric-v1")
controls=root/"controls-v3";out=root/"actual-leaf-and-generic-record-check-v3"
assert not out.exists();out.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,x):
 b=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p=out/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
c=controls/"VERIFY_LEAF_RECORDS.py";b=c.read_bytes()
assert pin(b)==dict(bytes=6805,sha256="33bb40b54f245e3bf02bb9cdc9bca6dfbae2eb05a4b39049dcf599c8af5c0006")
cmd=["/usr/bin/python3","-I","-S","-B",str(c),"--controls",str(controls),"--output",str(out/"result")]
q=put("REQUEST.json",dict(schema="r47.post-generic.actual-record-check-request.v1",command=cmd,cwd=str(controls),env={},stdin=None,wall_timeout_seconds=180,address_space_limit_bytes=2147483648,resource_enforcement="POSIX RLIMIT_AS; this is a record checker, not a source/native cgroup execution",controller=dict(path=str(c),**pin(b)),compiler_executed=False,native_executed=False,old_job_replayed=False))
def bounds():resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
start=time.monotonic();p=None;timed=False;error=None;exitcode=None
with (out/"stdout.log").open("xb")as so,(out/"stderr.log").open("xb")as se:
 try:
  p=subprocess.Popen(cmd,cwd=controls,env={},stdin=subprocess.DEVNULL,stdout=so,stderr=se,preexec_fn=bounds,start_new_session=True)
  try:exitcode=p.wait(timeout=180)
  except subprocess.TimeoutExpired:
   timed=True;os.killpg(p.pid,signal.SIGKILL);exitcode=p.wait()
 except BaseException as e:error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
 so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
rows={n:dict(path=str(out/n),**pin((out/n).read_bytes()))for n in("stdout.log","stderr.log")}
actual=put("ACTUAL.json",dict(schema="r47.post-generic.actual-record-check.v1",request=q,actual_pid=p.pid if p else None,exit_code=exitcode,timed_out=timed,error=error,elapsed_seconds=time.monotonic()-start,wall_timeout_seconds=180,address_space_limit_bytes=2147483648,resource_enforcement="POSIX RLIMIT_AS",output_complete=True,whole_stdout=rows["stdout.log"],whole_stderr=rows["stderr.log"],new_record_verification_execution=True,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,actual_capacity_source=None,actual_cold=None,actual_native=None,original318_started=False))
print("R47_POST_GENERIC_LEAF_AND_GENERIC_V3_ACTUAL="+json.dumps(dict(actual=actual,exit_code=exitcode,timed_out=timed,streams=rows),sort_keys=True),flush=True)
