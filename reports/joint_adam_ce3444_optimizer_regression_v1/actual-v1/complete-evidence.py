import base64,gzip,hashlib,json,stat,sys
from pathlib import Path
optimizer=Path("/tmp/HeptaTorch-joint-adam-ce3444-optimizer84-H-v2")
triple=Path("/tmp/HeptaTorch-joint-adam-ce3444-triple16-H-v1")
compare=Path("/tmp/HeptaTorch-joint-adam-ce3444-triple16-compare-H-v1")
build=Path("/tmp/HeptaTorch-joint-adam-ce3444-H-v1")
old=Path("/tmp/HeptaTorch-joint-adam-ce3444-optimizer84-H-v1")
out=Path("/tmp/HeptaTorch-joint-adam-ce3444-optimizer-evidence-H-v1");out.mkdir(exist_ok=False)
bound={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,w=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete file")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole file")
 if w is not None:need(pin(b)=={k:w[k] for k in ("bytes","sha256")},"entire pinned file "+str(p))
 bound[str(p)]=pin(b);return b
def obj(p,w=None):return json.loads(read(p,w))
def term(d,w=None):
 t=obj(d/"terminal.json")
 if w is not None:need(t==w,"same original complete terminal")
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete original process")
 for ch in ("stdout","stderr"):read(d/("runner."+ch),{"bytes":t[ch+"_bytes"],"sha256":t[ch+"_sha256"]})
def allpins(v):
 for p,w in v.items():read(p,w)
SOURCE={"bytes":11250197,"sha256":"db68c77240d2d048de1ac3da3a7769144c6ca3b499af53d5888e140e0e50e3f7"}
NATIVE={"bytes":12668928,"sha256":"4ee65d6833520767ae53544b79292c927f6f7e24bca3dde1269bf0e222f4016c"}
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure evidence join")
paired=obj(build/"native-v1/report.json",{"bytes":26682,"sha256":"8aee4c95cff0d1fcb3cd7e7cf559b215847b0dcb1af601691db48a7de10c4b97"})
need(paired["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD" and paired["functions"]==3444 and paired["source"]==SOURCE and paired["native"]==NATIVE and paired["complete_products_identical"] and paired["inputs_unchanged"] and paired["native_limits_unchanged"],"same complete joint build")
read(build/"source-v1/aggregate.hepta",SOURCE)
for side in ("native-first","native-second"):read(build/"native-v1"/side/"heptatorch",NATIVE)
allpins(paired["inputs"])
outer=obj(optimizer/"regression-v1/report.json");need(outer["status"]=="PASS_JOINT3444_ORIGINAL84_AND_ORIGINAL5_REGRESSION" and outer["source"]==SOURCE and outer["native"]==NATIVE and outer["paired_source_and_native_unchanged"] and outer["all_test_sources_unchanged"],"whole joint optimizer run")
for phase in outer["phases"]:term(optimizer/"regression-v1"/(phase["name"]+"-process"),phase["terminal"]);read(optimizer/"regression-v1"/phase["name"]/"report.json",phase["report"])
for dirname,count,snap,status in [("original16",16,187,"PASS_FIXED_TORCH_AMSGRAD_NATIVE_COMPARISON"),("extended68",68,408,"PASS_FIXED_TORCH_ADAM_LERP_NATIVE_COMPARISON")]:
 p=optimizer/"regression-v1"/dirname;d=obj(p/"report.json")
 need(d["status"]==status and d["cases_passed"]==len(d["cases"])==count and d["snapshots"]==snap and d["mismatches"]==0 and d["source"]==SOURCE and d["native"]==NATIVE and d["all_inputs_unchanged"],"exact original optimizer cases")
 need(all(x["status"]=="PASS" and not x["mismatches"] for x in d["cases"]),"all observed rows")
 allpins(d["input_files"]);read(p/"native-traces.json",d["native_traces"])
 for name,want in d["artifact_manifest"].items():read(p/name,want)
life=obj(optimizer/"regression-v1/lifecycle5/report.json");need(life["status"]=="PASS_NATIVE_DYADIC_AND_LIFECYCLE" and len(life["cases"])==5 and life["frames"]==229 and life["exact_values"]==60 and life["source"]==SOURCE["sha256"] and life["native"]==NATIVE["sha256"] and life["inputs_unchanged"],"all original five lifecycles")
need(all(x["status"]=="PASS" for x in life["cases"]),"every original lifecycle")
obs=obj(triple/"report.json");need(obs["status"]=="PASS_NATIVE_OBSERVATION" and obs["source"]==SOURCE and obs["native"]==NATIVE and obs["cases"]==16 and obs["frames"]==1504 and obs["complete_Owner_endpoints"]==3008 and obs["all_inputs_unchanged"],"complete original16 native and Owner")
term(triple/"process",obs["actual_process"])
strict=obj(compare/"value-comparison/report.json");need(strict["status"]=="PASS_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY" and strict["cases"]==16 and strict["tensor_snapshots"]==324 and strict["field_comparisons"]==4536 and not strict["differences"] and strict["original_numeric_and_lifecycle_comparator_block_unchanged"] and strict["fixed_reference_not_reexecuted"],"strict original14 fields")
allpins(strict["inputs"]);term(compare/"triple16-comparison-process-v1")
for p,w in list(bound.items()):read(p,w)
report={"schema":"heptatorch.joint3444.optimizer84-lifecycle5-triple16.v1","status":"PASS_JOINT3444_OPTIMIZER84_LIFECYCLE5_TRIPLE16_REGRESSION","source":SOURCE,"native":NATIVE,"optimizer_cases":84,"optimizer_snapshots":595,"optimizer_mismatches":0,"lifecycle_cases":5,"lifecycle_frames":229,"lifecycle_exact_values":60,"triple_cases":16,"triple_snapshots":324,"triple_field_comparisons":4536,"triple_differences":0,"triple_frames":1504,"triple_complete_Owner_endpoints":3008,"all_complete_inputs_reread_unchanged":True,"inputs":dict(bound),"Torch_executed_here":False,"native_executed_here":False,"fixed_references_reexecuted":False,"full_pytorch_rewrite_complete":False,"scope":"Actual joint3444 image original84 optimizer cases, original5 optimizer lifecycle controls and original16 triple-matmul graphs only. CE/NLL and rankn owned optimizer48 qualifications are separate."}
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
paths={}
for label,directory in {"optimizer-v2":optimizer,"optimizer-v1-binding-failure":old,"triple16-native":triple,"triple16-compare":compare}.items():
 for p in sorted(directory.rglob("*")):
  if p.is_dir():continue
  paths[label+"/"+p.relative_to(directory).as_posix()]=p
paths["qualification/report.json"]=out/"report.json";paths["paired-build/report.json"]=build/"native-v1/report.json"
files={};blobs={}
for name,p in paths.items():
 b=read(p);q=pin(b);encoding="base64" if p.suffix==".bin" else "utf-8"
 try:data=b.decode("utf-8") if encoding=="utf-8" else base64.b64encode(b).decode("ascii")
 except UnicodeDecodeError:encoding="base64";data=base64.b64encode(b).decode("ascii")
 files[name]={"source":str(p),**q,"encoding":encoding}
 if q["sha256"] not in blobs:blobs[q["sha256"]]={"encoding":encoding,"data":data}
 else:
  v=blobs[q["sha256"]];previous=v["data"].encode("utf-8") if v["encoding"]=="utf-8" else base64.b64decode(v["data"]);need(previous==b,"exact deduplication")
for p,w in list(bound.items()):read(p,w)
payload=(json.dumps({"schema":"heptatorch.joint3444.optimizer-complete-raw-evidence.v1","files":files,"blobs":blobs},sort_keys=True,separators=(",",":"))+"\n").encode();packed=gzip.compress(payload,compresslevel=9,mtime=0);need(gzip.decompress(packed)==payload,"lossless full raw archive")
(out/"complete-evidence.json.gz").write_bytes(packed)
manifest={"schema":"heptatorch.joint3444.optimizer-raw-evidence-transport.v1","bundle":pin(payload),"gzip":pin(packed),"files":files,"unique_blobs":len(blobs),"all_sources_reread_unchanged":True,"qualification":pin((out/"report.json").read_bytes())}
(out/"manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":report["status"],"files":len(files),"unique_blobs":len(blobs),"bundle":pin(payload),"gzip":pin(packed)}),flush=True)
