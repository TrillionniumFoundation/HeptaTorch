#!/usr/bin/env python3
"""Complete ordinary cold-file custody; no compiler, HIA, Torch or Owner capture."""
import gzip,hashlib,json,os,stat
from pathlib import Path,PurePosixPath
ROOT=Path("/tmp/HeptaTorch-combined-core3700-adam-order-cold-readback-H-v2")
COLD=Path("/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1/native-sampled-v1")
SOURCE={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"}
LIMITS={"schema":"heptatorch.f32-triple3410.paired-resource.v1","startup_disk_bytes":8589934592,"disk_reserve_bytes":2147483648,
 "startup_memory_bytes":3221225472,"memory_reserve_bytes":2147483648,"group_output_cap_bytes":4294967296,
 "stop_before_group_bytes":3758096384,"sample_interval_seconds":2,"timeout_seconds":3600}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(ok,m):
 if not ok:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def encode(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def decode(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def before(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete original "+str(p));return a
def stable(a,b):
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete file")
def read(p):
 a=before(p);b=p.read_bytes();stable(a,p.lstat());need(len(b)==a.st_size,"whole bytes");return b
def whole_pin(p):
 a=before(p);h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while True:
   b=f.read(1048576)
   if not b:break
   n+=len(b);h.update(b)
 stable(a,p.lstat());need(n==a.st_size,"whole extent");return {"bytes":n,"sha256":h.hexdigest()}
def write(p,b):
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,"whole output reread")
def terminal(t):
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in BAD),"whole original terminal")
def main():
 need(__debug__,"assertions enabled");os.umask(0o022);ROOT.mkdir(exist_ok=False)
 names=["report.json","build/report.json","build/source/source-admission.json","build/complete-source-admission.json",
 "build/native-first/build.json","build/native-second/build.json","build/native-first-products.json","build/native-second-products.json",
 "control/terminal.json","control/resource-report.json","control/runner.stdout","control/runner.stderr"]
 phases=("source","partition","native-first","native-second")
 for phase in phases:names.extend("build/processes/"+phase+"/"+n for n in ("request.json","terminal.json","runner.stdout","runner.stderr"))
 need(len(names)==len(set(names))==28,"whole28 original population")
 bodies={n:read(COLD/n) for n in names};get=lambda n:decode(bodies[n])
 records=[{"path":n,"original_path":str(COLD/n),**pin(bodies[n]),"mode":stat.S_IMODE((COLD/n).stat().st_mode),"content":bodies[n].decode()} for n in names]
 need(all(r["mode"]==420 for r in records),"all original modes")
 outer=get("report.json");pair=get("build/report.json");sp=get("build/source/source-admission.json");physical=get("build/complete-source-admission.json")
 need(outer["status"]=="PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY" and outer["all_original_resource_limits_preserved"] and
 outer["whole_original_resource_implementation_unchanged"] and outer["whole_original_supervisor_unchanged"] and outer["all_inputs_unchanged"],"complete outer")
 need(pair["status"]=="PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY" and pair["units"]==32 and pair["functions"]==3700 and
 pair["complete_products_identical"] and pair["inputs_unchanged"] and pair["native_limits_unchanged"] and pair["whole_3700_runtime_built"] and
 not pair["combined_public_APIs_qualified"] and not pair["HIA_native_executed"],"complete original paired gates")
 need(outer["paired_report"]==pin(bodies["build/report.json"]) and outer["resource_report"]==pin(bodies["control/resource-report.json"]) and
 pair["complete_source_admission"]==pin(bodies["build/complete-source-admission.json"]),"whole report pins")
 need(pair["source"]==outer["source"]==sp["source"]==physical["source"]==SOURCE and outer["native"]==pair["native"],"whole source/native joins")
 need(sp["status"]=="PASS_COMPLETE_CORE3700_ADAM_ORDER_SOURCE_ONLY" and len(sp["changed_functions"])==2 and not sp["added_functions"] and
 sp["unchanged_parent_functions"]==3698 and sp["all_inputs_unchanged"] and sp["all_frozen_source_modes_0644"] and
 sp["all_original_common3700_producers_and_controls_executed"] and sp["all17_original_ancestor_gates_reexecuted"] and
 len(sp["all_seventeen_direct_whole_source_inverses"])==17 and sp["only_two_whole_Adam_tail_bodies_changed"] and
 sp["all_L1_MSE_ND_cumsum_bodies_unchanged"] and sp["original_powuf_moments_denominators_unchanged"],"whole new and inherited source gates")
 need(physical["status"]=="PASS_COMPLETE_PHYSICAL3700_ADAM_ORDER_AND_ORIGINAL_COMMON_CHAIN" and
 physical["source_proof"]==pin(bodies["build/source/source-admission.json"]) and physical["all_full_inputs_reread"] and
 physical["all_frozen_source_modes_0644"] and physical["all_package_directories_closed"] and physical["original3675_builder_gate_still_required"] and
 len(physical["all_seventeen_physical_source_inverses"])==17 and
 physical["source_population_counts"]=={"focused":5,"common_native":16,"basis_native":364,"Adam":12,"MSE":25,"patch":9},"complete physical gate")
 cap=sp["complete_original_partition_report"]["partition_capacity"]
 need(cap["global_patch_capacity"]==32768 and cap["external_call_sites"]==32357 and cap["units"]==32 and
 cap["all_complete_function_bodies_unchanged"] and cap["all_original_unit_limits_preserved"],"original capacity")
 tables=[get("build/"+side+"-products.json") for side in ("native-first","native-second")]
 need(tables[0]==tables[1] and len(tables[0])==103 and bodies["build/native-first-products.json"]==bodies["build/native-second-products.json"],"all103 products match")
 count=0
 for side,table in zip(("native-first","native-second"),tables):
  b=get("build/"+side+"/build.json");directory=COLD/"build"/side
  need(b["status"]=="PASS_NATIVE_BUILD_ONLY" and b["units_planned"]==32 and len(b["units"])==32 and len(b["processes"])==33 and
  b["all_inputs_unchanged"] and b["complete_core_bodies_matched"] and b["link_exit"]==0 and not b["objects_reused"],"complete fresh native build")
  need(b["source_sha256"]==SOURCE["sha256"] and b["native_sha256"]==pair["native"]["sha256"] and b["native_bytes"]==pair["native"]["bytes"] and
  pair["builds"][side]["report"]==pin(bodies["build/"+side+"/build.json"]),"complete native identities")
  for k,v in {"image_bytes":16777216,"link_bytes":33554432,"objects":64,"instructions":8192,"functions":256,"parameters":16,"stack_bytes":8388608}.items():
   need(b["limits"][k]==v,"original native limit "+k)
  for t in b["processes"]:terminal(t);count+=1
  paths=list(directory.rglob("*"));need(all(not p.is_symlink() for p in paths),"ordinary products")
  need({p.relative_to(directory).as_posix() for p in paths if p.is_file() and p.name!="build.json"}==set(table),"entire product directory")
  for name,want in table.items():
   rel=PurePosixPath(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"ordinary product path")
   p=directory/rel;need(whole_pin(p)=={k:want[k] for k in ("bytes","sha256")} and stat.S_IMODE(p.stat().st_mode)==want["mode"],"every actual product bytes/mode")
  need(whole_pin(directory/"heptatorch")==pair["native"],"whole actual executable")
 need(len(pair["processes"])==4 and count==66,"all original four phases/66 compiler-link processes")
 for name,row in zip(phases,pair["processes"]):
  prefix="build/processes/"+name+"/";t=get(prefix+"terminal.json");terminal(t)
  need(row["phase"]==name and row["terminal"]==t and get(prefix+"request.json")["timeout_seconds"]==1200,"complete original phase and budget")
  for ch in ("stdout","stderr"):need(pin(bodies[prefix+"runner."+ch])=={"bytes":t[ch+"_bytes"],"sha256":t[ch+"_sha256"]},"full phase stream")
 t=get("control/terminal.json");terminal(t);need(t==outer["process"],"same complete outer process")
 for ch in ("stdout","stderr"):need(pin(bodies["control/runner."+ch])=={"bytes":t[ch+"_bytes"],"sha256":t[ch+"_sha256"]},"full resource stream")
 r=get("control/resource-report.json")
 need(r["profile"]==LIMITS and r["sample_count"]>0 and outer["sample_count"]==r["sample_count"] and
 r["actual_process_resource_violation"] is None and r["final_resource_violation"] is None and
 r["minima"]["disk_free_bytes"]>=LIMITS["disk_reserve_bytes"] and r["minima"]["memory_available_bytes"]>=LIMITS["memory_reserve_bytes"] and
 max(r["peaks"]["group_logical_bytes"],r["peaks"]["group_allocated_bytes"])<LIMITS["stop_before_group_bytes"] and
 r["complete_original_process_inverse"]["complete_original_file_inverse"] and
 r["complete_original_process_inverse"]["original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged"],"all original resource predicates")
 for path,want in pair["inputs"].items():need(whole_pin(Path(path))==want,"all physical inputs reread")
 for name,b in bodies.items():need(read(COLD/name)==b,"all original reports unchanged")
 raw=encode({"schema":"heptatorch.complete-common3700-adam-order-cold-records.v1","files":records})
 gz=gzip.compress(raw,mtime=0);need(gzip.decompress(gz)==raw,"complete compressed equality");write(ROOT/"complete-originals.json.gz",gz)
 result={"schema":"heptatorch.complete-common3700-adam-order-cold-custody.v1","status":"PASS_COMPLETE28_AND_EVERY_ACTUAL_PRODUCT",
 "gzip":pin(gz),"raw":pin(raw),"files":[{k:v for k,v in row.items() if k!="content"} for row in records],
 "source":SOURCE,"native":pair["native"],"source_proof":pin(bodies["build/source/source-admission.json"]),
 "physical_admission":pin(bodies["build/complete-source-admission.json"]),"outer_report":pin(bodies["report.json"]),
 "paired_report":pin(bodies["build/report.json"]),"resource_report":pin(bodies["control/resource-report.json"]),
 "units":32,"products_per_build":103,"compiler_link_processes":66,"resource_samples":r["sample_count"],
 "all28_originals_whole_bytes_and_modes":True,"all_actual_products_and_inputs_reread":True,
 "compiler_linker_or_HIA_execution_requested":False,"new_numerical_qualification":False,"full35_status":"OPEN"}
 write(ROOT/"report.json",encode(result))
 print(json.dumps({k:result[k] for k in ("status","source","native","gzip","raw","units","products_per_build","compiler_link_processes","resource_samples")},sort_keys=True),flush=True)
if __name__=="__main__":main()
