"""Execute the original double16 comparator with complete paired-runtime custody."""
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
os.umask(0o022)
config=json.load(sys.stdin)
R=Path("/tmp/HeptaTorch-lowrank-f32-double3395-strict-v1");R.mkdir(exist_ok=False)
N=Path("/tmp/HeptaTorch-lowrank-f32-double3395-native24-v1")
L=Path("/tmp/HeptaTorch-lowrank-f32-double3395-native24-launch-v1")
B=Path("/tmp/HeptaTorch-f32-double3395-native-H-v1")
O=Path("/tmp/HeptaTorch-lowrank-f32-double3395-value-comparison-v1")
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
need(set(config)=={"files","index","native_launch_index"} and set(config["files"])==set(config["index"])=={"compare.py","basis-compare.py","comparator-inverse.json","lowrank-comparator-inverse.json","paired_admission.py"},"entire frozen strict capsule")
for name,text in config["files"].items():
 need(pin(text.encode())==config["index"][name],"whole frozen strict source")
 if name.endswith(".py"):ast.parse(text)
 with (R/name).open("xb") as f:f.write(text.encode())
 (R/name).chmod(0o644);get(R/name)
save(R/"config.json",config);get(R/"config.json")
inverse=json.loads(get(R/"comparator-inverse.json"));original=inverse["complete_original"];current=get(R/"basis-compare.py").decode()
need(pin(original.encode())==inverse["original"]==dict(bytes=12445,sha256="97c578fd6dbc41e3017735a897d898b3ca091cd7372b24721ddb3559bafdb7e0"),"whole original14 comparator")
need(pin(current.encode())==inverse["derived"] and len(inverse["edits"])==4,"only four path and schema changes")
for edit in reversed(inverse["edits"]):
 at=edit["offset"];need(current[at:at+len(edit["after"])]==edit["after"],"complete comparator inverse offset")
 current=current[:at]+edit["before"]+current[at+len(edit["after"]):]
need(current==original,"entire original numeric and lifecycle predicates restored")
lowrank_inverse=json.loads(get(R/"lowrank-comparator-inverse.json"))
basis=get(R/"basis-compare.py");derived=get(R/"compare.py");text=derived.decode()
need(pin(basis)==lowrank_inverse["original"] and pin(derived)==lowrank_inverse["derived"] and lowrank_inverse["entire_original14_numeric_and_lifecycle_block_unchanged_except_observation_path"],"entire lowrank comparator endpoints")
for e in reversed(lowrank_inverse["edits"]):
 at=e["offset"];need(text[at:at+len(e["after"])]==e["after"],"each complete lowrank inverse occurrence")
 text=text[:at]+e["before"]+text[at+len(e["after"]):]
need(text.encode()==basis,"entire original double16 comparator restored")
prepared=Path("/tmp/HeptaTorch-lowrank-f32-double3395-baseline24-source-v1/prepared")
need(pin(get(prepared/"check.py"))==dict(bytes=10142,sha256="6bec54f8ba6411ed2a778b595abb91ea49ce69b61705e942c151be06bd594d59"),"entire new complete source checker")
source_reader=module("lowrank24_strict_complete_source",prepared/"check.py")
source_before=source_reader.verify();save(R/"complete-source-before.json",source_before);get(R/"complete-source-before.json")
reference_root=Path("/tmp/HeptaTorch-lowrank-f32-double3395-fixed24-reference-v1")
reference_outer=json.loads(get(reference_root/"report.json"))
reference_parent=json.loads(get(reference_root/"reference/report.json"))
reference_terminal=json.loads(get(reference_root/"control/terminal.json"))
terminal_ok(reference_terminal);streams(reference_root/"control",reference_terminal)
need(reference_outer["status"]=="PASS_COMPLETE_NEW_FIXED_REFERENCE24" and reference_outer["actual_process"]==reference_terminal and reference_outer["entire_source_before_after_equal"] and reference_outer["cases"]==24 and reference_outer["private_files"]==17467 and reference_outer["official_members"]==12567,"complete new actual reference outer")
need(pin(get(reference_root/"reference/report.json"))==reference_outer["reference_report"] and reference_parent["status"]=="PASS_COMPLETE_FIXED_TORCH24_LOWRANK_F32_CHAINS_AND_FULL_CUSTODY" and reference_parent["cases"]==24 and reference_parent["entire_before_after_custody_equal"] and reference_parent["all_inputs_unchanged"],"entire original reference predicates preserved")
rt=json.loads(get(reference_root/"reference/process/runner.json"))
need(rt==reference_parent["process"],"same actual original reference child")
terminal_ok(rt);streams(reference_root/"reference/process",rt)
need(pin(get(reference_root/"reference/actual-provenance/report.json"))==reference_parent["actual_eleven_report"],"entire actual original eleven report")
need(pin(get(reference_root/"reference/actual-provenance/native-reference.json"))==reference_parent["actual_native_reference"]==reference_outer["native_reference"]==dict(bytes=323714,sha256="9ccc441153fe9061651ba3c5a743a588ee8ee3b0f861389e02267dd5d70fe685"),"whole actual new24 reference")
for side in ("before","after"):
 need(pin(get(reference_root/("reference/complete-private-"+side+".json")))=={k:reference_parent[side][k] for k in ("bytes","sha256")},"whole original private custody")
need(get(reference_root/"reference/complete-private-before.json")==get(reference_root/"reference/complete-private-after.json"),"all17467 complete original private rows before and after")
need(get(reference_root/"complete-source-before.json")==get(reference_root/"complete-source-after.json"),"whole actual reference source before and after")
get(Path(__file__))
A=module("double3395_strict_pair",R/"paired_admission.py")
native=dict(bytes=12525568,sha256="692ed27aea184b9ca3666d503ae72d0df2c34fd1166411837fb725ff993e10c3")
pair_before=A.admit(B,native,get,pin,need);save(R/"paired-before.json",pair_before);get(R/"paired-before.json")
raw=get(L/"source-index.json");need(pin(raw)==config["native_launch_index"],"entire native launcher source index")
for name,wanted in json.loads(raw).items():need(Path(name).name==name and pin(get(L/name))==wanted,"every native consumer input")
outer=json.loads(get(L/"report.json"));nt=json.loads(get(L/"control/terminal.json"))
need(outer["status"]=="PASS_COMPLETE_LOW_RANK24_NATIVE_OBSERVATION" and outer["actual_process"]==nt and outer["all_inputs_unchanged"] and outer["complete_new_pair_before_after"],"complete actual native outer result")
terminal_ok(nt);streams(L/"control",nt)
summary_raw=get(N/"actual-observation-summary.json");summary=json.loads(summary_raw)
need(pin(summary_raw)==outer["summary"] and summary["observation_report"]==outer["observation_report"] and summary["identity"]["native"]==native and summary["cases"]==summary["functionality_complete_cases"]==24 and not summary["functionality_incomplete"] and not summary["observation_failed"],"entire complete same-image native16")
need(pin(get(N/"paired-before.json"))==summary["paired_before"] and pin(get(N/"paired-after.json"))==summary["paired_after"] and get(N/"paired-before.json")==get(N/"paired-after.json"),"whole original native before and after pair")
sup=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository/tests/current_runtime_process.py")
need(pin(get(sup))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original supervisor")
P=module("double3395_strict_original_process",sup)
logs=R/"comparison-process";logs.mkdir();argv=[sys.executable,"-I","-S","-B",str(R/"compare.py")]
save(logs/"request.json",dict(argv=argv,cwd=str(R),timeout_seconds=900))
t=P.execute(argv,logs,900,cwd=R,mirror_stderr=True);save(logs/"terminal.json",t)
result=dict(schema="heptatorch.lowrank-double3395.original14.source-cold-strict.v1",status="FAIL_COMPLETE_LOW_RANK24_STRICT",actual_process=t,numerically_qualified=False,full_pytorch_rewrite_complete=False,fixed_reference_not_reexecuted=True)
try:
 terminal_ok(t);streams(logs,t)
 raw=get(O/"report.json");comparison=json.loads(raw)
 need(comparison["status"]=="PASS_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY" and comparison["cases"]==24 and comparison["tensor_snapshots"]==390 and comparison["field_comparisons"]==5460 and comparison["differences"]==[] and comparison["original_numeric_and_lifecycle_comparator_block_unchanged"] and comparison["fixed_reference_not_reexecuted"],"all390 new lowrank snapshots and5460 original fields")
 need(len(comparison["rows"])==24 and all(r["forward_and_backward_completed"] and r["differing_fields"]==0 for r in comparison["rows"]),"all original cases complete and equal")
 for path,wanted in comparison["inputs"].items():need(pin(get(path))==wanted,"every complete comparator input unchanged")
 pair_after=A.admit(B,native,get,pin,need);need(pair_after==pair_before,"entire paired runtime unchanged after original comparison")
 save(R/"paired-after.json",pair_after);get(R/"paired-after.json")
 source_after=source_reader.verify();save(R/"complete-source-after.json",source_after);get(R/"complete-source-after.json")
 need(source_after==source_before,"entire original and new source gates unchanged")
 for path,wanted in bound.items():need(pin(read(path))==wanted,"all complete strict inputs unchanged")
 result.update(status="PASS_F32_DOUBLE3395_LOW_RANK24_SOURCE_COLD_NUMERICS_AND_LIFECYCLE",source=summary["identity"]["source"],native=native,cases=24,tensor_snapshots=390,field_comparisons=5460,differences=[],whole_original14_comparator_inverse=True,complete_current_source_and_paired_custody=True,current_pair_before_after_equal=True,native_observation=summary["observation_report"],comparison_report=pin(raw),paired_before=pin(get(R/"paired-before.json")),paired_after=pin(get(R/"paired-after.json")),inputs=bound,all_inputs_unchanged=True,numerically_qualified=True,qualification_scope="the pinned 692ed27a image and the independent frozen lowrank24 population")
except BaseException:result["error"]=traceback.format_exc()
save(R/"report.json",result)
print(json.dumps({k:result.get(k) for k in ("status","source","native","cases","tensor_snapshots","field_comparisons","comparison_report","error")}),flush=True)
raise SystemExit(result["status"]!="PASS_F32_DOUBLE3395_LOW_RANK24_SOURCE_COLD_NUMERICS_AND_LIFECYCLE")
