#!/usr/bin/env python3
"""Execute all original 33 source gates on the repaired image; no numerical credit."""
import ast,hashlib,json,os,shutil,sys,time,traceback,types
from pathlib import Path
H=Path("/tmp/HeptaTorch-fma3395-full35-original33-source-v2")
R=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository")
O=Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-prepared-v4")
G=H/"gates"
P="/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/private/bin/python3.12"
A=Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-preparation-v4/actual-profile/admission.json")
AP=dict(bytes=593006,sha256="8a03d9122f5fa8a722efeaff2b5ebc1b3aaed73f888c1054626fe7db4f687b77")
OUTER=Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-preparation-v4/report.json")
OUTER_PIN=dict(bytes=96845,sha256="c65995e4f4bf2a3f4c6b3456f38938bc570b594571f61b2cc380aa28eae3438d")
PREPARATION_PIN=dict(bytes=1874926,sha256="b95d828cde30aad4c7776ee13468266bef40f318cde00158e5cc5090bbe26c60")
PREFLIGHT_PIN=dict(bytes=16124,sha256="424f0a338e10be41e1aea55b75699a4f32daaff1e6d2982010bb341f938ff71a")
PYTHON_PIN=dict(bytes=8020928,sha256="e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f")
inputs={}
report=dict(schema="heptatorch.fma3395.original33-source.actual.v2",status="RUNNING",native_executed=False,Torch_executed=False,original35_qualified=False,F64_view_qualified=False,actual_outer_command_routes_admitted=False,stages=[])

def need(v,m):
 if not v:raise ValueError(m)

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n")

def bind(p,expected=None):
 p=Path(p);a=p.lstat()
 need(p.is_absolute() and p.resolve(strict=True)==p and p.is_file() and a.st_nlink==1,"ordinary independent input")
 b=p.read_bytes();z=p.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
 need(all(getattr(a,k)==getattr(z,k) for k in keys),"whole stable input")
 row=dict(**pin(b),mode=z.st_mode&0o777,physical={k:getattr(z,k) for k in keys})
 need(expected is None or pin(b)==expected,"predeclared entire input "+str(p))
 need(str(p) not in inputs or inputs[str(p)]==row,"unchanged entire input")
 inputs[str(p)]=row;return b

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


failed=False
started=time.monotonic()
try:
 os.umask(0o022)
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"original isolated unoptimized source interpreter")
 need(sys.version_info[:2]==(3,12),"original source Python3.12")
 mem=[x.split() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")]
 need(len(mem)==1 and mem[0][2]=="kB" and int(mem[0][1])*1024>=3<<30 and shutil.disk_usage("/tmp").free>=2<<30,"original complete source startup reserves")
 need(not H.exists(),"new source33 output identity");H.mkdir()
 persist()
 basis=bind(Path(__file__).resolve().parent/"basis-source33-r141.py")
 oldtree=ast.parse(basis.decode())
 newraw=bind(Path(__file__).resolve());newtree=ast.parse(newraw.decode())
 def functions(raw,tree):
  lines=raw.decode().splitlines(True)
  return {n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode() for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 olddefs=functions(basis,oldtree);newdefs=functions(newraw,newtree)
 preserved=("need","pin","save","bind","persist","stage")
 need(all(olddefs[n]==newdefs[n] for n in preserved),"six complete original supervisor/custody helper bodies")
 report["original_complete_helpers"]={n:pin(olddefs[n]) for n in preserved}
 outer=json.loads(bind(OUTER,OUTER_PIN))
 need(outer["status"]=="PASS_COMPLETE_FMA_COLD_ORIGINAL206_AND_FE97_SOURCE_ONLY"
      and outer["all_complete_inputs_unchanged"] and outer["actual_outer_command_routes_admitted"] is False,"actual FMA cold and206 preparation")
 for name,row in outer["stages"].items():
  receipt=row["receipt"]
  need(receipt["started"] is True and receipt["exit_code"]==0 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("timed_out","forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup")),"complete prior source-only stage "+name)
 a=json.loads(bind(A,AP));p=json.loads(bind(O/"preparation.json",PREPARATION_PIN))
 need(a["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY" and p["status"]=="PREPARED_ALL206_SOURCE_INVERSES_ONLY","complete existing source receipts")
 need((p["functions"],p["units"],p["whole_file_inverse_files"],p["fixed_validation_files"],p["fixed_validation_bytes"])==(3395,29,206,2829,708963896),"all original exact populations")
 need(p["source_sha256"]=="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9" and p["native_sha256"]=="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7","actual repaired image")
 candidate=O/"candidate";entry=candidate/"tools/current_runtime/successor_admission/preflight_original.py"
 bind(entry,PREFLIGHT_PIN);bind(Path(P),PYTHON_PIN)
 process_path=R/"tests/current_runtime_process.py"
 raw=bind(process_path,dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
 m=types.ModuleType("original35_fma_source33_supervisor");m.__file__=str(process_path);sys.modules[m.__name__]=m;exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 flags=[P,"-I","-S","-B"]
 stage(m,"all-original33-source-gates",flags+[str(entry),"--output",str(G)],7200,candidate)
 g=json.loads(bind(G/"report.json"))
 need(g["status"]=="PASS_SOURCE_ADMISSION_ONLY" and len(g["stages"])==33 and not g["failures"] and all(x["status"]=="PASS_SOURCE_ADMISSION_ONLY" for x in g["stages"]) and (g["original_group_count"],g["original_case_count"],g["mandatory_f64_cases"],g["mandatory_f64_sessions"])==(35,16365,1124,1175) and g["source_sha256"]==p["source_sha256"] and g["native_sha256"]==p["native_sha256"],"every original33 source gate")
 report.update(status="PASS_ORIGINAL33_SOURCE_ONLY",prepared=str(O),source_gate=str(G/"report.json"))
except BaseException:
 failed=True;report.update(status="FAIL_ORIGINAL33_SOURCE_GATE_RETAINED",error=traceback.format_exc());print(report["error"],file=sys.stderr,flush=True)
finally:
 try:
  for path,row in list(inputs.items()):bind(Path(path),{k:row[k] for k in ("bytes","sha256")})
  if (G/"report.json").is_file():report["complete_original_source_gate_report"]=dict(path=str(G/"report.json"),**pin(bind(G/"report.json")))
  report["all_bound_inputs_unchanged"]=True
 except BaseException:failed=True;report["readback_error"]=traceback.format_exc()
 report["elapsed_seconds"]=time.monotonic()-started;report["inputs"]=inputs
 persist();print(json.dumps({k:report[k] for k in ("status","native_executed","Torch_executed","original35_qualified","F64_view_qualified","actual_outer_command_routes_admitted")},sort_keys=True),flush=True)
raise SystemExit(int(failed))
