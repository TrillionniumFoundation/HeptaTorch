#!/usr/bin/env python3
"""Reconstruct 3335 from complete repository source inputs and fixed predecessors."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"whole ordinary source")
 raw=p.read_bytes();b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source");return raw
def save(path,value):
 with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def check_inputs():
 raw=read(HERE/"inputs-lock.json");lock=json.loads(raw)
 need("Makefile" not in lock["files"],"source dependencies exclude the external target selector")
 for rel,want in lock["files"].items():
  need(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"contained complete dependency")
  need(pin(read(ROOT/rel))==want,"entire source dependency: "+rel)
 old=json.loads(read(ROOT/"tools/current_runtime/portable3294_r129_v1/inputs-lock.json"))
 need(len(old["files"])==671 and all(lock["files"].get(n)==v for n,v in old["files"].items()),"all original671 dependencies exact")
 return raw,lock
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete reconstruction")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 os.umask(0o022);a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
 lock_raw,lock=check_inputs();policy_raw=read(HERE/"policy.json");policy=json.loads(policy_raw)
 root=ROOT/"tools/current_runtime";old_lock=read(root/"portable3324_r133_v1/inputs-lock.json")
 proof=json.loads(read(HERE/"predecessor-lock-inverse.json"));need(pin(old_lock)==proof["derived"],"complete predecessor source lock")
 restored=old_lock
 for e in reversed(proof["edits"]):
  at=e["offset"];before=e["before"].encode();after=e["after"].encode()
  need(restored[at:at+len(after)]==after,"exact predecessor lock inverse")
  restored=restored[:at]+before+restored[at+len(after):]
 need(pin(restored)==proof["original"] and proof["whole_original_inverse"],"entire predecessor source lock restored")
 before=json.loads(restored);after=json.loads(old_lock)
 need(set(before["files"])-set(after["files"])=={"Makefile"} and len(after["files"])==727
      and all(before["files"][n]==v for n,v in after["files"].items()),"all727 actual predecessor source bindings unchanged")
 P=module(root/"unified_profiles_r126_v1/process.py","portable3335_original_process");stages=[]
 def phase(label,script,args):
  logs=a.output/"processes"/label;logs.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,"-I","-S","-B",str(script),*map(str,args)];save(logs/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=2400))
  t=P.execute(argv,logs,2400,cwd=ROOT,mirror_stderr=True);save(logs/"terminal.json",t);stages.append(dict(phase=label,terminal=t))
  for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"whole phase output")
  need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0
       and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"actual source phase: "+label)
  print(json.dumps(dict(phase=label,exit_code=0)),flush=True)
 predecessor=a.output/"predecessor3324";joined=a.output/"joined3335"
 phase("complete-predecessor3324",root/"portable3324_r133_v1/compose.py",["--output",predecessor])
 parent_raw=read(predecessor/"source-admission.json");parent=json.loads(parent_raw)
 need(parent["status"]=="PASS_COMPLETE_CHECKOUT_SOURCE" and parent["source_from_complete_checkout_only"]
      and parent["all_original633_inputs_unchanged"] and parent["all_original671_inputs_unchanged"]
      and parent["source"]==policy["predecessor"] and parent["units"]==28,"entire actual predecessor lineage")
 phase("complete-private-version3335",root/"joint3335_r136_v1/compose.py",["--parent",predecessor/"aggregate.hepta","--output",joined])
 join_raw=read(joined/"report.json");join=json.loads(join_raw);source=read(joined/"aggregate.hepta")
 need(join["status"]=="PASS_COMPLETE_SOURCE_ONLY" and join["source"]==pin(source)==policy["source"]
      and join["functions"]==3335 and join["whole_parent_inverse"] and join["whole_component_reproduced"]
      and join["all3335_function_SSA_checked"] and join["complete_call_arities_and_DAG_checked"],"complete current HIA inverse and semantics")
 builder=predecessor/"dense/builder"
 for rel,want in parent["derived_builder"].items():need(pin(read(builder/rel))==want,"whole unchanged dense builder")
 part=builder/"tools/current_runtime/integrated_is_set_to1317_v1"
 phase("current-partition",part/"partition_portable.py",["--runtime",joined/"aggregate.hepta","--rng",part/"rng03.hepta","--owners",part/"owners.hepta","--name","joint3335-r136-v1","--prefix","r136joint","--output",a.output/"partition"])
 partition=json.loads(read(a.output/"partition/partition.json"))
 need(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and read(a.output/"partition/manifest.json")==read(root/"canonical3335_r137_v1/original-manifest.json"),"complete fixed final partition")
 need(check_inputs()[0]==lock_raw and read(HERE/"policy.json")==policy_raw and read(root/"portable3324_r133_v1/inputs-lock.json")==old_lock,"all original source policies unchanged")
 (a.output/"aggregate.hepta").write_bytes(source)
 report=dict(schema="heptatorch.portable3335.complete-source.r138.v1",status="PASS_COMPLETE_CHECKOUT_SOURCE",source=pin(source),functions=3335,units=29,source_from_complete_checkout_only=True,historical_aggregate_input_paths_used=False,all_original633_inputs_unchanged=True,all_original671_inputs_unchanged=True,all727_predecessor_source_bindings_unchanged=True,whole_parent_inverse=True,all3335_function_SSA_checked=True,complete_call_arities_and_DAG_checked=True,source_inputs=len(lock["files"]),inputs_lock=pin(lock_raw),predecessor_report=pin(parent_raw),join_report=pin(join_raw),manifest=pin(read(a.output/"partition/manifest.json")),derived_builder=parent["derived_builder"],processes=stages,all_inputs_unchanged=True,native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(a.output/"source-admission.json",report);print(json.dumps({k:report[k] for k in ("status","source","functions","units")}),flush=True)
if __name__=="__main__":main()
