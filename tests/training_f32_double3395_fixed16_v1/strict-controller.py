"""Execute the original double16 comparator with complete paired-runtime custody."""
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
os.umask(0o022)
config=json.load(sys.stdin)
R=Path("/tmp/HeptaTorch-f32-double3395-strict-H-v1");R.mkdir(exist_ok=False)
N=Path("/tmp/HeptaTorch-f32-double3395-native16-H-v1")
L=Path("/tmp/HeptaTorch-f32-double3395-native16-launch-H-v1")
B=Path("/tmp/HeptaTorch-f32-double3395-native-H-v1")
O=Path("/tmp/HeptaTorch-f32-double3395-value-comparison-H-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary entire input")
 raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable entire input");return raw
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
bound={}
def get(path):
 raw=read(path);need(bound.setdefault(str(path),pin(raw))==pin(raw),"unchanged entire input");return raw
def module(name,path):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;sp.loader.exec_module(m);return m
def terminal_ok(t):
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete successful original process and cleanup")
def streams(logs,t):
 for ch in ("stdout","stderr"):need(pin(get(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"complete original process stream")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated comparison")
need(set(config)=={"files","index","native_launch_index"} and set(config["files"])==set(config["index"])=={"compare.py","comparator-inverse.json","paired_admission.py"},"entire frozen strict capsule")
for name,text in config["files"].items():
 need(pin(text.encode())==config["index"][name],"whole frozen strict source")
 if name.endswith(".py"):ast.parse(text)
 with (R/name).open("xb") as f:f.write(text.encode())
 (R/name).chmod(0o644);get(R/name)
save(R/"config.json",config);get(R/"config.json")
inverse=json.loads(get(R/"comparator-inverse.json"));original=inverse["complete_original"];current=get(R/"compare.py").decode()
need(pin(original.encode())==inverse["original"]==dict(bytes=12445,sha256="97c578fd6dbc41e3017735a897d898b3ca091cd7372b24721ddb3559bafdb7e0"),"whole original14 comparator")
need(pin(current.encode())==inverse["derived"] and len(inverse["edits"])==4,"only four path and schema changes")
for edit in reversed(inverse["edits"]):
 at=edit["offset"];need(current[at:at+len(edit["after"])]==edit["after"],"complete comparator inverse offset")
 current=current[:at]+edit["before"]+current[at+len(edit["after"]):]
need(current==original,"entire original numeric and lifecycle predicates restored")
A=module("double3395_strict_pair",R/"paired_admission.py")
native=dict(bytes=12525568,sha256="692ed27aea184b9ca3666d503ae72d0df2c34fd1166411837fb725ff993e10c3")
pair_before=A.admit(B,native,get,pin,need);save(R/"paired-before.json",pair_before);get(R/"paired-before.json")
raw=get(L/"source-index.json");need(pin(raw)==config["native_launch_index"],"entire native launcher source index")
for name,wanted in json.loads(raw).items():need(Path(name).name==name and pin(get(L/name))==wanted,"every native consumer input")
outer=json.loads(get(L/"report.json"));nt=json.loads(get(L/"control/terminal.json"))
need(outer["status"]=="PASS_ORIGINAL_DOUBLE16_NATIVE_OBSERVATION" and outer["actual_process"]==nt and outer["all_inputs_unchanged"] and outer["complete_new_pair_before_after"],"complete actual native outer result")
terminal_ok(nt);streams(L/"control",nt)
summary_raw=get(N/"actual-observation-summary.json");summary=json.loads(summary_raw)
need(pin(summary_raw)==outer["summary"] and summary["observation_report"]==outer["observation_report"] and summary["identity"]["native"]==native and summary["cases"]==summary["functionality_complete_cases"]==16 and not summary["functionality_incomplete"] and not summary["observation_failed"],"entire complete same-image native16")
need(pin(get(N/"paired-before.json"))==summary["paired_before"] and pin(get(N/"paired-after.json"))==summary["paired_after"] and get(N/"paired-before.json")==get(N/"paired-after.json"),"whole original native before and after pair")
sup=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository/tests/current_runtime_process.py")
need(pin(get(sup))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original supervisor")
P=module("double3395_strict_original_process",sup)
logs=R/"comparison-process";logs.mkdir();argv=[sys.executable,"-I","-S","-B",str(R/"compare.py")]
save(logs/"request.json",dict(argv=argv,cwd=str(R),timeout_seconds=900))
t=P.execute(argv,logs,900,cwd=R,mirror_stderr=True);save(logs/"terminal.json",t)
result=dict(schema="heptatorch.double3395.original16.source-cold-strict.v1",status="FAIL_COMPLETE_DOUBLE16_STRICT",actual_process=t,numerically_qualified=False,full_pytorch_rewrite_complete=False,fixed_reference_not_reexecuted=True)
try:
 terminal_ok(t);streams(logs,t)
 raw=get(O/"report.json");comparison=json.loads(raw)
 need(comparison["status"]=="PASS_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY" and comparison["cases"]==16 and comparison["tensor_snapshots"]==260 and comparison["field_comparisons"]==3640 and comparison["differences"]==[] and comparison["original_numeric_and_lifecycle_comparator_block_unchanged"] and comparison["fixed_reference_not_reexecuted"],"all260 original snapshots and3640 fields")
 need(len(comparison["rows"])==16 and all(r["forward_and_backward_completed"] and r["differing_fields"]==0 for r in comparison["rows"]),"all original cases complete and equal")
 for path,wanted in comparison["inputs"].items():need(pin(get(path))==wanted,"every complete comparator input unchanged")
 pair_after=A.admit(B,native,get,pin,need);need(pair_after==pair_before,"entire paired runtime unchanged after original comparison")
 save(R/"paired-after.json",pair_after);get(R/"paired-after.json")
 for path,wanted in bound.items():need(pin(read(path))==wanted,"all complete strict inputs unchanged")
 result.update(status="PASS_F32_DOUBLE3395_ORIGINAL16_SOURCE_COLD_NUMERICS_AND_LIFECYCLE",source=summary["identity"]["source"],native=native,cases=16,tensor_snapshots=260,field_comparisons=3640,differences=[],whole_original14_comparator_inverse=True,complete_current_source_and_paired_custody=True,current_pair_before_after_equal=True,native_observation=summary["observation_report"],comparison_report=pin(raw),paired_before=pin(get(R/"paired-before.json")),paired_after=pin(get(R/"paired-after.json")),inputs=bound,all_inputs_unchanged=True,numerically_qualified=True,qualification_scope="the pinned double3395 image and the unchanged frozen double16 population")
except BaseException:result["error"]=traceback.format_exc()
save(R/"report.json",result)
print(json.dumps({k:result.get(k) for k in ("status","source","native","cases","tensor_snapshots","field_comparisons","comparison_report","error")}),flush=True)
raise SystemExit(result["status"]!="PASS_F32_DOUBLE3395_ORIGINAL16_SOURCE_COLD_NUMERICS_AND_LIFECYCLE")
