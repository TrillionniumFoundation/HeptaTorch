import ast,hashlib,json,os,resource,subprocess,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
P=Path("/home/qq/HeptaTorch-work/r47-highrank-half-adjoint-precision-v1/high196-complete-package-inputs-v1.json");b=P.read_bytes()
assert pin(b)==dict(bytes=37466,sha256="6ab107f6a0180081aeda139799eaa6108833046fba9a0e75f04c724582d5314d")
q=json.loads(b);out=Path(q["output"]);assert not out.exists();out.mkdir()
for n,r in q["copies"].items():
 p=Path(r["path"]);assert not p.is_symlink();raw=p.read_bytes();assert pin(raw)=={k:r[k]for k in("bytes","sha256")};put(out/n,raw)
for n,s in q["inline"].items():put(out/n,s.encode())
M=json.loads((out/"PACKAGE_MANIFEST.json").read_bytes());assert pin((out/"PACKAGE_MANIFEST.json").read_bytes())==q["manifest"]
assert {p.relative_to(out).as_posix()for p in out.rglob("*")if p.is_file()}==set(M["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"}
for n,r in M["files"].items():assert pin((out/n).read_bytes())==r
ast.parse((out/"verify_records.py").read_bytes())
ctl=Path(q["verification_control"]);assert not ctl.exists();ctl.mkdir()
argv=["/usr/bin/python3","-I","-S","-B",str(out/"verify_records.py"),"--output",q["verification_output"]]
request=dict(schema="r47.high196.record-reader-actual-request.v1",argv=argv,cwd=str(out),environment={},stdin=None,timeout_seconds=180,rlimit_as_bytes=2147483648,source_or_native_execution=False,package_manifest=q["manifest"])
rq=put(ctl/"REQUEST.json",enc(request))
def limits():resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
started=time.monotonic();startns=time.time_ns();error=None;timedout=False;pid=None;exitcode=None
with(ctl/"stdout.log").open("xb")as so,(ctl/"stderr.log").open("xb")as se:
 try:
  p=subprocess.Popen(argv,cwd=out,env={},stdin=subprocess.DEVNULL,stdout=so,stderr=se,preexec_fn=limits);pid=p.pid
  try:exitcode=p.wait(timeout=180)
  except subprocess.TimeoutExpired:timedout=True;p.kill();exitcode=p.wait()
 except BaseException as e:error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
 so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
result=dict(status="PASS_RECORD_READER_ACTUAL"if exitcode==0 and not timedout and error is None else"FAIL_RECORD_READER_ACTUAL",request=rq,pid=pid,exit_code=exitcode,timeout=timedout,error=error,started_time_ns=startns,finished_time_ns=time.time_ns(),elapsed_seconds=time.monotonic()-started,stdout=dict(path=str(ctl/"stdout.log"),**pin((ctl/"stdout.log").read_bytes())),stderr=dict(path=str(ctl/"stderr.log"),**pin((ctl/"stderr.log").read_bytes())),output_complete=True,source_or_native_reexecuted=False)
rp=Path(q["verification_output"])/"REPORT.json"
if rp.is_file():result["reader_report"]=dict(path=str(rp),**pin(rp.read_bytes()))
ap=put(ctl/"ACTUAL.json",enc(result));print(json.dumps(dict(status=result["status"],actual=ap,pid=pid,elapsed=result["elapsed_seconds"],exit_code=exitcode),sort_keys=True),flush=True)
