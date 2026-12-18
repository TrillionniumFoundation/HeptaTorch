import ast,hashlib,json,os,shutil,sys,time,traceback,types,urllib.request
from pathlib import Path
H=Path(__file__).resolve().parent
C=Path("/data/heptatorch-original35-declared-inputs-r138-v3")
R=C/"repository"
K=R/"tools/current_runtime/canonical3335_full35_r146_v1"
O=Path("/data/heptatorch-original35-3335-prepared-r146-v1")
G=Path("/data/heptatorch-original35-3335-source33-r146-v1")
P="/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/private/bin/python3.12"
A=Path("/data/heptatorch-original35-3335-profile-r138-v1/admission/admission.json")
AP=dict(bytes=387948,sha256="7f676e1cabd09d9e22f96f12459aef37e5061d05b6777d4e9f63d8e3d2ca101a")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n")
inputs={}
def bind(p,expected=None):
 p=Path(p);a=p.lstat()
 need(p.is_absolute() and p.resolve(strict=True)==p and p.is_file() and a.st_nlink==1,"ordinary independent input")
 b=p.read_bytes();z=p.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
 need(all(getattr(a,k)==getattr(z,k) for k in keys),"whole stable input")
 row=dict(**pin(b),mode=z.st_mode&0o777,physical={k:getattr(z,k) for k in keys})
 need(expected is None or pin(b)==expected,"predeclared entire input "+str(p))
 need(str(p) not in inputs or inputs[str(p)]==row,"unchanged entire input")
 inputs[str(p)]=row;return b
report=dict(schema="heptatorch.original35.same3335.source-preparation-and-original33.r146.v1",status="RUNNING",native_executed=False,Torch_executed=False,original35_qualified=False,F64_view_qualified=False,stages=[])
def persist():save(H/"report.json",report)
def stage(m,name,argv,timeout,cwd):
 d=H/"processes"/name;d.mkdir(parents=True)
 request=dict(argv=argv,cwd=str(cwd),timeout_seconds=timeout);save(d/"request.json",request)
 row=dict(name=name,request=request);report["stages"].append(row);persist()
 print(json.dumps(dict(phase=name,state="starting")),flush=True)
 receipt=m.execute(argv,d,timeout,cwd=cwd,mirror_stderr=True);row["receipt"]=receipt;persist()
 need(receipt["started"] is True and receipt["exit_code"]==0 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("timed_out","forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup")),"complete original supervisor stage "+name)
 for channel in ("stdout","stderr"):
  b=bind(d/("runner."+channel))
  need(len(b)==receipt[channel+"_bytes"] and pin(b)["sha256"]==receipt[channel+"_sha256"],"all original process bytes")
 print(json.dumps(dict(phase=name,state="completed",exit_code=0)),flush=True)
W=H/"pytorch-reference-wheel.whl"
WANT=dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
WHEEL_URL="https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl"
def fetch_fixed_wheel():
 need(shutil.disk_usage(H).free>4*(1<<30),"four GiB actual workspace reserve before fixed wheel and independent candidate")
 part=H/"pytorch-reference-wheel.partial";start=time.monotonic();digest=hashlib.sha256();size=0
 need(not W.exists() and not part.exists(),"fresh immutable original wheel destination")
 print(json.dumps(dict(phase="complete-original-wheel",state="starting",expected=WANT)),flush=True)
 try:
  request=urllib.request.Request(WHEEL_URL,headers={"User-Agent":"HeptaTorch-original35-fixed-wheel-r146"})
  with urllib.request.urlopen(request,timeout=120) as source,part.open("xb") as output:
   need(source.status==200,"original official wheel HTTP200")
   while chunk:=source.read(1<<20):
    size+=len(chunk);need(size<=WANT["bytes"] and time.monotonic()-start<1800,"original wheel byte/time bounds")
    digest.update(chunk);output.write(chunk)
   output.flush();os.fsync(output.fileno())
  actual=dict(bytes=size,sha256=digest.hexdigest());need(actual==WANT,"entire independently pinned original wheel download")
  part.rename(W);W.chmod(0o644);need(pin(bind(W))==WANT,"complete stable original wheel after publication")
  save(H/"wheel-acquisition.json",dict(status="PASS_COMPLETE_ORIGINAL_WHEEL_BYTES",url=WHEEL_URL,path=str(W),identity=actual,elapsed_seconds=time.monotonic()-start,installed=False,Torch_executed=False))
  print(json.dumps(dict(phase="complete-original-wheel",state="completed",identity=actual)),flush=True)
 except BaseException:
  save(H/"wheel-acquisition.json",dict(status="FAIL_ORIGINAL_WHEEL_ACQUISITION_RETAINED",url=WHEEL_URL,partial_path=str(part),observed=dict(bytes=size,sha256=digest.hexdigest()),error=traceback.format_exc(),replayed=False))
  raise
failed=False
try:
 os.umask(0o022);persist();fetch_fixed_wheel()
 c=json.loads(bind(C/"report.json"))
 need(c["status"]=="PASS_DECLARED_ORIGINAL_SOURCE_AND_FIXTURE_MATERIALIZATION_ONLY" and c["ref"]=="2d3671e70f3cb322a9e9c24e3b266601300be361","complete frozen input closure")
 need((c["original_observers"],c["original_execution_inputs"],c["frozen_observer_helpers"],c["frozen_build_helpers"],c["validation_files"],c["validation_bytes"])==(206,221,90,23,2829,708963896) and c["all_materialized_Git_bytes_modes_verified"] and c["all_declared_original_SHA256_pins_verified"],"all original input denominators")
 catalog=json.loads(bind(C/"materialized-files.json",c["materialized_files"]))
 need(sum(k.startswith("validation/") for k in catalog)==2829 and sum(k.startswith("repository/") for k in catalog)==c["repository_files"],"whole restored populations")
 need(json.loads(bind(A,AP))["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY","actual original canonical admission")
 q=json.loads(bind(H/"package.json"));need(set(q["files"])==set(q["pins"]) and not K.exists(),"fresh source package")
 K.mkdir()
 for name,content in q["files"].items():
  need(Path(name).name==name and pin(content.encode())==q["pins"][name],"whole published source")
  if name.endswith(".py"):ast.parse(content,filename=name)
  p=K/name;p.write_text(content);p.chmod(0o644);bind(p,q["pins"][name])
 raw=bind(H/"process.py",dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
 m=types.ModuleType("original35_supervisor_r146");m.__file__=str(H/"process.py");sys.modules[m.__name__]=m;exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 flags=[P,"-I","-S","-B"]
 stage(m,"prepare-original206",flags+[str(K/"prepare_execution.py"),"--admission",str(A),"--expected-admission-sha256",AP["sha256"],"--output",str(O),"--validation-source",str(C/"validation-source"),"--reference-wheel",str(W)],1800,R)
 p=json.loads(bind(O/"preparation.json"))
 need(p["status"]=="PREPARED_ALL206_SOURCE_INVERSES_ONLY" and (p["functions"],p["units"],p["whole_file_inverse_files"],p["fixed_validation_files"])==(3335,29,206,2829) and p["source_sha256"]=="07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad" and p["native_sha256"]=="f54485d093ba3cf23b19719e3d4999ba1df3fd02244729ba8af0e8e5afbe016d","whole original206 preparation")
 candidate=O/"candidate"
 stage(m,"all-original33-source-gates",flags+[str(candidate/"tools/current_runtime/successor_admission/preflight_original.py"),"--output",str(G)],7200,candidate)
 g=json.loads(bind(G/"report.json"))
 need(g["status"]=="PASS_SOURCE_ADMISSION_ONLY" and len(g["stages"])==33 and not g["failures"] and all(x["status"]=="PASS_SOURCE_ADMISSION_ONLY" for x in g["stages"]) and (g["original_group_count"],g["original_case_count"],g["mandatory_f64_cases"],g["mandatory_f64_sessions"])==(35,16365,1124,1175) and g["source_sha256"]==p["source_sha256"] and g["native_sha256"]==p["native_sha256"],"every original33 gate")
 report.update(status="PASS_ORIGINAL206_PREPARATION_AND_ORIGINAL33_SOURCE_ONLY",prepared=str(O),source_gate=str(G/"report.json"))
except BaseException:
 failed=True;report.update(status="FAIL_ORIGINAL35_SOURCE_PREPARATION_OR_GATE_RETAINED",error=traceback.format_exc());print(report["error"],file=sys.stderr,flush=True)
finally:
 for path,row in list(inputs.items()):bind(Path(path),{k:row[k] for k in ("bytes","sha256")})
 report["inputs"]=inputs;persist();print(json.dumps({k:report[k] for k in ("status","native_executed","Torch_executed","original35_qualified","F64_view_qualified")},sort_keys=True),flush=True)
raise SystemExit(int(failed))
