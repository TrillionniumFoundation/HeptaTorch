from pathlib import Path
import ast,gzip,hashlib,importlib.util,json,os,stat,sys,traceback
C=json.loads(sys.stdin.read());os.umask(0o022);R=Path(C["root"]);R.mkdir(exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"));return raw
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
(R/"controller.py").write_text(C.pop("controller_code"));pkg=C.pop("package");save(R/"request.json",C);S=R/"source";S.mkdir()
for row in pkg:
 raw=row["text"].encode();assert pin(raw)==row["pin"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["blob"]
 with (S/row["name"]).open("xb") as f:f.write(raw)
 (S/row["name"]).chmod(0o644)
 if row["name"].endswith(".py"):ast.parse(raw)
report_raw=read(C["native_diagnostic"]);assert pin(report_raw)==C["native_diagnostic_pin"];baseline=json.loads(report_raw)
assert baseline["status"]=="PASS_CURRENT_COMPLETE_SLOT_MODEL_AND_ACTUAL_BOUNDARIES" and baseline["mismatches"]==0
packed=read(C["native_rows"]);assert pin(packed)==baseline["complete_rows_gzip"];raw=gzip.decompress(packed);assert pin(raw)==baseline["complete_all_function_rows"]
rows=json.loads(raw);original={(r["unit"],r["function"]):r for r in rows};assert len(original)==len(rows)==3363
for path,want in baseline["inputs"].items():assert pin(read(path))==want
F=module(S/"check.py","literal_aware_slot_counter");B=module(S/"basis-build.py","unchanged_source_envelope")
mraw=read(C["manifest"]);m=json.loads(mraw);bound={}
def bind(path,expected=None):
 raw=read(path)
 if expected is not None:assert pin(raw)["sha256"]==expected
 bound[str(path)]=pin(raw);return raw
source,units,summary=B.check_sources(m,Path(C["source_root"]),bind)
actual={};mismatches=[]
for entry,body,parsed in units:
 for name,body in parsed["definitions"].items():
  key=(entry["name"],name);old=original[key];assert pin(body)==old["source"]
  highest=F.highest_slot(body);actual[key]=highest
  if highest!=old["actual_highest_slot"]:mismatches.append(dict(unit=entry["name"],function=name,actual=old["actual_highest_slot"],predicted=highest))
assert set(actual)==set(original);save(R/"model-mismatches.json",mismatches)
sup=Path(C["supervisor"]);assert pin(read(sup))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
P=module(sup,"unchanged_slot_checker_process");cases=[]
for label,path,unit,expected in (("current-core",Path(C["source_root"])/m["runtime"]["path"],False,0),("accepted-boundary",Path(C["boundary_root"])/"boundary-2047/input.hepta",True,0),("rejected-boundary",Path(C["boundary_root"])/"boundary-2048/input.hepta",True,1)):
 logs=R/"processes"/label;logs.mkdir(parents=True,exist_ok=False)
 out=R/(label+".json");argv=[sys.executable,"-I","-S","-B",str(S/"check.py"),"--source",str(path),"--output",str(out)]
 if unit:argv.append("--unit")
 save(logs/"request.json",dict(argv=argv,cwd=str(R),timeout_seconds=120,expected_exit_code=expected))
 t=P.execute(argv,logs,120,cwd=R,mirror_stderr=True);save(logs/"terminal.json",t)
 for ch in ("stdout","stderr"):assert pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"])
 assert t["started"] and t["exit_code"]==expected and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 rr=read(out);r=json.loads(rr);assert r["status"]==("FAIL_SSA_SLOT_LIMIT" if expected else "PASS_SSA_SLOT_LIMIT") and r["source"]==pin(read(path))
 if label=="current-core":assert r["functions"]==3335 and r["maximum_highest_ssa_slot"]==1504
 elif label=="accepted-boundary":assert r["functions"]==1 and r["maximum_highest_ssa_slot"]==2047
 else:assert r["functions"]==1 and r["maximum_highest_ssa_slot"]==2048 and len(r["violations"])==1 and r["violations"][0]["function"]=="chain"
 cases.append(dict(case=label,report=pin(rr),expected_exit_code=expected,terminal=t));print(json.dumps(dict(case=label,exit_code=t["exit_code"],status=r["status"])),flush=True)
for path,want in baseline["inputs"].items():assert pin(read(path))==want
for path,want in bound.items():assert pin(read(path))==want
for row in pkg:assert pin(read(S/row["name"]))==row["pin"]
assert read(C["native_diagnostic"])==report_raw and read(C["native_rows"])==packed
status="PASS_ALL_ACTUAL_FUNCTION_METADATA_AND_SOURCE_BOUNDARIES" if not mismatches else "FAIL_LITERAL_AWARE_SLOT_MODEL"
result=dict(schema="heptatorch.literal-aware-ssa-slot-complete-check.r139.v2",status=status,complete_native_diagnostic=C["native_diagnostic_pin"],complete_native_rows=baseline["complete_all_function_rows"],functions=len(actual),mismatches=mismatches,maximum_actual_slot=baseline["maximum_actual_slot"],maximum_predicted_slot=max(actual.values()),current_core_functions=3335,all_whole_inputs_unchanged=True,cases=cases,source_package={r["name"]:r["pin"] for r in pkg},source_input_pins=bound,application_workloads_executed=False,full_pytorch_rewrite_complete=False)
save(R/"report.json",result);print(json.dumps({k:result[k] for k in ("status","functions","mismatches","maximum_predicted_slot")}),flush=True);raise SystemExit(int(bool(mismatches)))
