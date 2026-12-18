import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
os.umask(0o022);payload=json.load(sys.stdin);X=Path(payload["root"]);X.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete file")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete file");return b
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def inverse(derived,basis,proof):
 need(pin(derived)==proof["derived"] and pin(basis)==proof["original"],"whole inverse endpoints")
 text=derived.decode()
 for e in reversed(proof["edits"]):
  at=e["offset"];need(text[at:at+len(e["after"])]==e["after"],"each exact offset in complete inverse")
  text=text[:at]+e["before"]+text[at+len(e["after"]):]
 need(text.encode()==basis,"entire original controller recovered")
need(set(payload)=={"root","files","index","config"} and set(payload["files"])==set(payload["index"]),"complete new native capsule")
for name,raw in payload["files"].items():
 need(Path(name).name==name and pin(raw.encode())==payload["index"][name],"entire frozen source input")
 if name.endswith(".py"):ast.parse(raw,filename=name)
 with (X/name).open("xb") as f:f.write(raw.encode())
save(X/"source-index.json",payload["index"])
inverse(read(X/"basis-native-controller.py"),read(X/"original3353-controller.py"),json.loads(read(X/"basis-controller-inverse.json")))
inverse(read(X/"native-controller.py"),read(X/"basis-native-controller.py"),json.loads(read(X/"native-controller-inverse.json")))
config=payload["config"];need(config["cases"]==24 and config["paired_admission_pin"]==pin(read(X/"paired_admission.py")),"new literal population and whole paired reader")
save(X/"config.json",config)
supervisor=Path(config["prepared"])/"native/observer-basis/process.py"
sup=read(supervisor);need(pin(sup)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original physical process supervisor")
s=importlib.util.spec_from_file_location("lowrank24_native_original_process",supervisor);P=importlib.util.module_from_spec(s);sys.modules[s.name]=P;s.loader.exec_module(P)
logs=X/"control";logs.mkdir();argv=[sys.executable,"-I","-S","-B",str(X/"driver.py")]
save(logs/"request.json",dict(argv=argv,cwd=str(X),timeout_seconds=2550))
terminal=P.execute(argv,logs,2550,cwd=X,mirror_stderr=True);save(logs/"terminal.json",terminal)
result=dict(schema="heptatorch.lowrank-f32-double3395.native24-supervised.v1",status="FAIL_LOW_RANK24_NATIVE",actual_process=terminal,whole_two_controller_inverses=True,numerically_qualified=False,error=None)
try:
 need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"whole actual native controller process")
 for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=terminal[ch+"_bytes"],sha256=terminal[ch+"_sha256"]),"complete native streams")
 summary_raw=read(Path("/tmp/HeptaTorch-lowrank-f32-double3395-native24-v1/actual-observation-summary.json"));summary=json.loads(summary_raw)
 need(summary["cases"]==24 and not summary["observation_failed"] and not summary["functionality_incomplete"] and summary["functionality_complete_cases"]==24 and summary["complete_new_double_pair_checked"] and summary["paired_before_after_equal"],"all exact24 cases with complete paired custody")
 for name,w in payload["index"].items():need(pin(read(X/name))==w,"all complete source inputs unchanged")
 need(read(supervisor)==sup and json.loads(read(X/"config.json"))==config,"whole supervisor and exact config unchanged")
 result.update(status="PASS_COMPLETE_LOW_RANK24_NATIVE_OBSERVATION",summary=pin(summary_raw),observation_report=summary["observation_report"],identity=summary["identity"],cases=24,frames=summary["frames"],complete_Owner_endpoints=summary["complete_Owner_endpoints"],complete_new_pair_before_after=True,all_inputs_unchanged=True)
except BaseException:result["error"]=traceback.format_exc()
save(X/"report.json",result);print(json.dumps({k:result.get(k) for k in ("status","cases","frames","complete_Owner_endpoints","observation_report","error")}),flush=True)
raise SystemExit(result["status"]!="PASS_COMPLETE_LOW_RANK24_NATIVE_OBSERVATION")
