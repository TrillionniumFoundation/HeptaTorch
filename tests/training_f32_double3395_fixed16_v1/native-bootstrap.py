import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
os.umask(0o022)
payload=json.load(sys.stdin)
X=Path("/tmp/HeptaTorch-f32-double3395-native16-launch-H-v1");X.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete file")
 raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete file");return raw
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(set(payload)=={"files","index","config"} and set(payload["files"])==set(payload["index"]),"complete prepared native consumer")
for name,text in payload["files"].items():
 need(Path(name).name==name and pin(text.encode())==payload["index"][name],"whole frozen consumer bytes")
 if name.endswith(".py"):ast.parse(text)
 with (X/name).open("xb") as f:f.write(text.encode())
 (X/name).chmod(0o644)
save(X/"source-index.json",payload["index"])
basis=read(X/"basis-native-controller.py")
need(pin(basis)==dict(bytes=7083,sha256="d8e1141c3e4d828381960cf2b3e81d14b7031054a09ba6c608726782f5baa7bc"),"entire original3353 native observer controller")
inverse=json.loads(read(X/"native-controller-inverse.json"));derived=read(X/"native-controller.py");restored=derived.decode()
need(pin(derived)==inverse["derived"] and pin(basis)==inverse["original"],"complete observer controller identities")
for edit in reversed(inverse["edits"]):
 at=edit["offset"];need(restored[at:at+len(edit["after"])]==edit["after"],"entire literal observer inverse")
 restored=restored[:at]+edit["before"]+restored[at+len(edit["after"]):]
need(restored.encode()==basis,"whole original observer controller restored")
basis_config_raw=read(X/"basis-native-config.json")
need(pin(basis_config_raw)==dict(bytes=116383,sha256="d4c5e98a0c4f77ce3c293491d8c95a303230cf58397fe9edd7b0fdf0936ddf4b"),"entire original frozen38 configuration")
config=payload["config"];old=json.loads(basis_config_raw)
need({k:v for k,v in config.items() if k!="paired_admission_pin"}==old and len(config)==len(old)+1 and config["paired_admission_pin"]==pin(read(X/"paired_admission.py")),"all original case source bootstrap and observer parameters retained")
save(X/"config.json",config)
driver=read(X/"driver.py")
need(pin(driver)==payload["index"]["driver.py"],"whole frozen file-backed stdin driver")
supervisor=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository/tests/current_runtime_process.py")
sup=read(supervisor);need(pin(sup)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original physical supervisor")
spec=importlib.util.spec_from_file_location("double3395_native_original_process",supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
logs=X/"control";logs.mkdir();argv=[sys.executable,"-I","-S","-B",str(X/"driver.py")]
save(logs/"request.json",dict(argv=argv,cwd=str(X),timeout_seconds=2550))
terminal=P.execute(argv,logs,2550,cwd=X,mirror_stderr=True);save(logs/"terminal.json",terminal)
result=dict(schema="heptatorch.f32-double3395.native16-supervised.v1",status="FAIL_ORIGINAL_DOUBLE16_NATIVE",actual_process=terminal,original38_files_unchanged=True,whole_original_controller_inverse=True,numerically_qualified=False,full_pytorch_rewrite_complete=False)
try:
 need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"actual complete native controller process")
 for channel in ("stdout","stderr"):need(pin(read(logs/("runner."+channel)))==dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]),"whole native controller stream")
 summary_raw=read(Path("/tmp/HeptaTorch-f32-double3395-native16-H-v1/actual-observation-summary.json"));summary=json.loads(summary_raw)
 need(summary["cases"]==16 and not summary["observation_failed"] and not summary["functionality_incomplete"] and summary["functionality_complete_cases"]==16 and summary["complete_new_double_pair_checked"] and summary["paired_before_after_equal"],"all original16 cases with whole current runtime custody")
 for name,wanted in payload["index"].items():need(pin(read(X/name))==wanted,"all complete consumer source inputs unchanged")
 need(read(supervisor)==sup and json.loads(read(X/"config.json"))==config,"entire supervisor and exact config unchanged")
 result.update(status="PASS_ORIGINAL_DOUBLE16_NATIVE_OBSERVATION",summary=pin(summary_raw),observation_report=summary["observation_report"],identity=summary["identity"],cases=16,frames=summary["frames"],complete_Owner_endpoints=summary["complete_Owner_endpoints"],all_inputs_unchanged=True,complete_new_pair_before_after=True)
except BaseException:result["error"]=traceback.format_exc()
save(X/"report.json",result)
print(json.dumps({k:result.get(k) for k in ("status","summary","observation_report","cases","frames","complete_Owner_endpoints","error")}),flush=True)
raise SystemExit(result["status"]!="PASS_ORIGINAL_DOUBLE16_NATIVE_OBSERVATION")
