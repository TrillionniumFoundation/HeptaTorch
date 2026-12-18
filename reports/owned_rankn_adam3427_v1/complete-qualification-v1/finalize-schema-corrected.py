import base64,gzip,hashlib,json,stat,sys,traceback
from pathlib import Path
root=Path("/tmp/HeptaTorch-owned-rankn-adam3427-H-v1")
triple=Path("/tmp/HeptaTorch-f32-triple3410-fixed16-reference-H-v1")
out=root/"complete-evidence-v2";out.mkdir(exist_ok=False)
bound={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,w=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary file "+str(p));b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable whole file "+str(p))
 if w is not None:need(pin(b)=={k:w[k] for k in ("bytes","sha256")},"whole input "+str(p))
 bound[str(p)]=pin(b);return b
def obj(p,w=None):return json.loads(read(p,w))
def term(d,n="terminal.json",want=None):
 t=obj(d/n)
 if want is not None:need(t==want,"same complete terminal")
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","execution_error","terminated_process_groups","running_descendants_after_cleanup")),"successful complete original terminal")
 for ch in ("stdout","stderr"):read(d/("runner."+ch),{"bytes":t[ch+"_bytes"],"sha256":t[ch+"_sha256"]})
 return t
def allpins(ps):
 for p,w in ps.items():read(p,w)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"pure isolated complete-evidence join")
SOURCE={"bytes":11246732,"sha256":"c83684ffa80add4aeaa894b2fb1615324305bbc9c6daaf8206a6a7af9b7db0eb"}
NATIVE={"bytes":12660736,"sha256":"3d4e735a463a852a3d358c431de0e3337c1bf6befaf0621670d759e8681a6944"}
read(root/"source-v1/aggregate.hepta",SOURCE);read(root/"native-v1/native-first/heptatorch",NATIVE);read(root/"native-v1/native-second/heptatorch",NATIVE)
paired=obj(root/"native-v1/report.json");need(paired["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD" and paired["source"]==SOURCE and paired["native"]==NATIVE and paired["functions"]==3449 and paired["complete_products_identical"] and paired["native_limits_unchanged"] and paired["inputs_unchanged"],"actual paired3449")
allpins(paired["inputs"])
for phase in paired["processes"]:term(root/"native-v1/processes"/phase["phase"],want=phase["terminal"])
fixed=root/"fixed-reference-v1";f=obj(fixed/"report.json")
need(f["status"]=="PASS_FIXED_TORCH_RANKN_ADAM_TRACES_AND_FULL_CUSTODY" and f["entire_before_after_custody_equal"] and f["lock_released_before_native_join"] and f["all_inputs_unchanged"],"original full new48 custody")
r=obj(fixed/"actual-provenance/amsgrad-report.json",f["actual_amsgrad_report"]);eleven=obj(fixed/"actual-provenance/report.json",f["actual_eleven_report"])
case_path=root/"repository/tests/owned_rankn_adam3427_v1/fixed_reference/cases.json";cases=obj(case_path,r["case_source"])["cases"]
need(r["status"]=="OBSERVED_FIXED_TORCH_RANKN_ADAM_TRACES" and r["cases"]==len(r["rows"])==len(cases)==48 and r["snapshots"]==sum(len(x["cycles"]) for x in cases)==384,"complete actual48 matrix")
need(eleven["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and eleven["actual_process"]==r["actual_process"] and r["actual_process"]["pid"]==f["process"]["pid"],"same private child and original eleven")
for a,b in zip(cases,r["rows"],strict=True):need(a==b["spec"] and a["name"]==b["name"] and len(a["cycles"])==len(b["cycles"]),"literal reference rows")
term(fixed/"process","runner.json",f["process"])
need(read(fixed/"complete-private-before.json",f["before"])==read(fixed/"complete-private-after.json",f["after"]),"complete new48 before-after custody equality")
n=obj(root/"rankn-comparison-v2/report.json");need(n["status"]=="PASS_FIXED_TORCH_RANKN_ADAM_NATIVE_COMPARISON" and n["source"]==SOURCE and n["native"]==NATIVE and n["cases_passed"]==len(n["cases"])==48 and n["snapshots"]==384 and n["mismatches"]==0 and n["all_inputs_unchanged"],"all48 actual native")
need(n["comparison_policy"]=={"absolute":1e-6,"relative":1e-5,"nan_equal":True,"signed_zero_exact":True},"unchanged numerical policy")
allpins(n["input_files"])
for p,w in n["artifact_manifest"].items():read(root/"rankn-comparison-v2"/p,w)
term(root/"rankn-comparison-process-v2")
t=obj(root/"triple16-comparison-v1/report.json");need(t["status"]=="PASS_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY" and t["cases"]==16 and t["tensor_snapshots"]==324 and t["field_comparisons"]==4536 and not t["differences"] and t["original_numeric_and_lifecycle_comparator_block_unchanged"] and t["fixed_reference_not_reexecuted"],"whole unchanged triple16 comparison")
allpins(t["inputs"]);term(root/"triple16-comparison-process-v1")
o=obj(root/"triple16-regression-v1/report.json");need(o["status"]=="PASS_NATIVE_OBSERVATION" and o["source"]==SOURCE and o["native"]==NATIVE and o["cases"]==16 and o["frames"]==1504 and o["complete_Owner_endpoints"]==3008 and o["all_inputs_unchanged"],"same image and full original Owner")
term(root/"triple16-regression-v1/process",want=o["actual_process"])
tf=obj(triple/"report.json",{"bytes":4367,"sha256":"73fffe0507a1667d9db0fd1a4dc31d05fe87c2610bdc52453ec8bd33056353ad"});tc=obj(triple/"actual/report.json",tf["actual_complete_custody_report"])
need(tf["status"]=="PASS_COMPLETE_FIXED_REFERENCE16" and tc["status"]=="PASS_COMPLETE_FIXED_TORCH16_RANKN_F32_CHAINS_AND_FULL_CUSTODY" and tc["entire_before_after_custody_equal"] and tc["lock_released_before_join"] and tc["all_inputs_unchanged"],"full reused triple reference")
read(triple/"actual/actual-provenance/native-reference.json",tf["actual_complete_numerical_reference"]);term(triple/"actual/process","runner.json",tc["process"])
need(read(triple/"actual/complete-private-before.json",tc["before"])==read(triple/"actual/complete-private-after.json",tc["after"]),"complete original triple custody equality")
old=[]
for directory,count,snap,status in [("original16",16,187,"PASS_FIXED_TORCH_AMSGRAD_NATIVE_COMPARISON"),("extended68",68,408,"PASS_FIXED_TORCH_ADAM_LERP_NATIVE_COMPARISON")]:
 d=obj(root/"regression-v1"/directory/"report.json")
 need(d["status"]==status and d["cases_passed"]==len(d["cases"])==count and d["snapshots"]==snap and d["mismatches"]==0 and d["source"]==SOURCE and d["native"]==NATIVE and d["all_inputs_unchanged"],"original84 current image")
 allpins(d["input_files"]);read(root/"regression-v1"/directory/"native-traces.json",d["native_traces"]);term(root/"regression-v1"/(directory+"-process"));old.append(d)
l5=obj(root/"regression-v1/lifecycle5/report.json");l6=obj(root/"rankn-lifecycle-v1/report.json")
need(l5["status"]=="PASS_NATIVE_DYADIC_AND_LIFECYCLE" and len(l5["cases"])==5 and l5["frames"]==229 and l5["exact_values"]==60 and l5["source"]==SOURCE["sha256"] and l5["native"]==NATIVE["sha256"] and l5["inputs_unchanged"],"original5 lifecycle")
need(l6["status"]=="PASS_RANKN_ADAM_LIFECYCLE" and len(l6["cases"])==6 and l6["frames"]==266 and l6["exact_values"]==56 and l6["inputs_unchanged"],"new6 lifecycle")
need(all(x["status"]=="PASS" for x in l5["cases"]+l6["cases"]),"all lifecycle rows")
allpins(l6["input_files"]);term(root/"regression-v1/lifecycle5-process");term(root/"rankn-lifecycle-process-v1")
need((f["cases"],f["snapshots"])==(68,408),"preserve known original display literals")
erratum={"schema":"heptatorch.rankn-adam3449.reference-display-erratum.v1","original_outer":pin(read(fixed/"report.json")),"original_fields":{"cases":f["cases"],"snapshots":f["snapshots"]},"actual_cases":len(cases),"actual_snapshots":r["snapshots"],"actual_full_reference":f["actual_amsgrad_report"],"literal_matrix":r["case_source"],"reason":"Only result.update display literals remained 68/408. The executed coordinator admission predicates, full registered matrix, actual child rows and native comparator require48/384.","original_record_unmodified":True,"Torch_reexecuted":False}
(out/"reference-display-erratum.json").write_text(json.dumps(erratum,sort_keys=True,indent=2)+"\n")
for p,w in list(bound.items()):read(p,w)
report={"schema":"heptatorch.owned-rankn-adam3449.complete-qualification.v1","status":"PASS_COMPLETE_RANKN_OWNED_ADAM_QUALIFICATION","source":SOURCE,"native":NATIVE,"original_optimizer_cases":84,"original_optimizer_snapshots":595,"original_optimizer_mismatches":0,"original_lifecycle_cases":5,"new_rankn_lifecycle_cases":6,"new_rankn_cases":48,"new_rankn_snapshots":384,"new_rankn_frames":4344,"new_rankn_mismatches":0,"new_rankn_counters":{k:sum(x["counters"][k] for x in n["cases"]) for k in ("values","bit_exact","finite_within_tolerance","NaN_equivalent","metadata")},"triple_cases":16,"triple_tensor_snapshots":324,"triple_field_comparisons":4536,"triple_differences":0,"triple_frames":1504,"triple_complete_Owner_endpoints":3008,"original84_reference_not_reexecuted":True,"triple_reference_not_reexecuted":True,"all_complete_join_inputs_reread_unchanged":True,"inputs":dict(bound),"reference_display_erratum":pin((out/"reference-display-erratum.json").read_bytes()),"Torch_executed_here":False,"native_executed_here":False,"full_pytorch_rewrite_complete":False,"scope":"CPU F32 ordinary Adam/AdamW and AMSGrad, existing valid rank5..64 trainable leaves and nonoverlapping separable layout, standard and signed-zero matrices as registered.","limitations":["is_leaf is constrained by HIA admission; it is not a field queried by this optimizer observer","no transfer to other image, dtype, nonleaf high-rank parameter or arbitrary overlapping layout","original H source Make8GiB resource gate is not claimed"]}
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
directories={"rankn-fixed-reference":fixed,"rankn-native48":root/"rankn-comparison-v2","rankn-native48-process":root/"rankn-comparison-process-v2","triple16-native":root/"triple16-regression-v1","triple16-comparison":root/"triple16-comparison-v1","triple16-comparison-process":root/"triple16-comparison-process-v1","reused-triple16-fixed-reference":triple/"actual","actual-test-source":root/"repository/tests/owned_rankn_adam3427_v1"}
paths={}
for label,directory in directories.items():
 for p in sorted(directory.rglob("*")):
  if p.is_dir():continue
  paths[label+"/"+p.relative_to(directory).as_posix()]=p
paths["reused-triple16-fixed-reference/outer-report.json"]=triple/"report.json"
paths["qualification/report.json"]=out/"report.json";paths["qualification/reference-display-erratum.json"]=out/"reference-display-erratum.json"
files={};blobs={}
for name,p in paths.items():
 b=read(p);q=pin(b)
 encoding="base64" if p.suffix==".bin" else "utf-8"
 try:data=b.decode("utf-8") if encoding=="utf-8" else base64.b64encode(b).decode("ascii")
 except UnicodeDecodeError:encoding="base64";data=base64.b64encode(b).decode("ascii")
 files[name]={"source":str(p),**q,"encoding":encoding}
 if q["sha256"] not in blobs:blobs[q["sha256"]]={"encoding":encoding,"data":data}
 else:
  old_blob=blobs[q["sha256"]];old_bytes=old_blob["data"].encode("utf-8") if old_blob["encoding"]=="utf-8" else base64.b64decode(old_blob["data"]);need(old_bytes==b,"exact content-addressed archive deduplication")
for p,w in list(bound.items()):read(p,w)
payload=(json.dumps({"schema":"heptatorch.rankn-adam3449.complete-raw-evidence.v1","files":files,"blobs":blobs},sort_keys=True,separators=(",",":"))+"\n").encode()
packed=gzip.compress(payload,compresslevel=9,mtime=0);need(gzip.decompress(packed)==payload,"lossless complete raw archive")
(out/"complete-evidence.json.gz").write_bytes(packed)
manifest={"schema":"heptatorch.rankn-adam3449.raw-evidence-transport.v1","bundle":pin(payload),"gzip":pin(packed),"files":files,"unique_blobs":len(blobs),"all_sources_reread_unchanged":True,"qualification":pin((out/"report.json").read_bytes()),"reference_display_erratum":pin((out/"reference-display-erratum.json").read_bytes())}
(out/"manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":report["status"],"files":len(files),"unique_blobs":len(blobs),"bundle":pin(payload),"gzip":pin(packed),"new_rankn_cases":48,"triple_cases":16}),flush=True)
