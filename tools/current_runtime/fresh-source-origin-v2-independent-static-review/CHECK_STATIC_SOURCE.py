#!/usr/bin/env python3
"""Static complete-source review; does not execute either inspected controller."""
import argparse,ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
PINS={"PRODUCER.py":{"bytes":24359,"sha256":"675271bbb39deba6b29f1c6a53f7dcb72c2daac80dad8f0d60c5bce8dc1653a0"},"READER.py":{"bytes":29988,"sha256":"26c097a8dcdab7420e1c62705cba9438ce758ec8f38f5a91b900a63081d4061d"}}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def chain(n):
 keys=[]
 while isinstance(n,ast.Subscript)and isinstance(n.slice,ast.Constant)and isinstance(n.slice.value,str):keys.append(n.slice.value);n=n.value
 return (n.id,tuple(reversed(keys)))if isinstance(n,ast.Name)else None
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source-root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("static review12-second alarm")));signal.alarm(12)
 start=time.monotonic();sources={};trees={}
 for name,want in PINS.items():
  raw=(a.source_root/name).read_bytes();need(pin(raw)==want,"entire fixed source");sources[name]=raw.decode();trees[name]=ast.parse(raw,filename=name)
 selected={}
 for name,tree in trees.items():
  for node in ast.walk(tree):
   value=chain(node)
   if value and value[0]in("production","observed","binding","process","index"):selected.setdefault(name,[]).append({"root":value[0],"keys":list(value[1]),"line":node.lineno})
 found={(r["root"],tuple(r["keys"]))for r in selected["READER.py"]}
 need(("production",("final_cgroup","memory_max_bytes"))in found and("production",("final_cgroup","path"))not in found and("observed",("initial_cgroup",))not in found,"actual initial/final producer cgroup-path relation is not inspected")
 need(("production",("readiness",))in found and("production",("readiness","path"))not in found,"actual readiness content row is used without its path")
 unchecked_false=("candidate_profile_mutated","native_executed","Torch_executed","Core_models_started","full_pytorch_rewrite_complete")
 unchecked_none=("fresh65_qualification","machine64_qualification","original3043_qualification")
 for key in(*unchecked_false,*unchecked_none):need(("production",(key,))not in found,"producer scope field is not inspected "+key)
 need(all(("production",(key,))in found for key in("SOURCE_executed","Core_gate_grant_issued","original32_admission","full_SOURCE_admission")),"existing SOURCE/Core denial checks remain")
 need('report["complete_observed_files"]=list(WATCH.values())'in sources["PRODUCER.py"]and'raw=enc(report);put(out/"REPORT.json",raw)'in sources["PRODUCER.py"],"producer REPORT is emitted after its watched-file list is formed")
 need('production_raw=whole(origin/"REPORT.json");production=document(production_raw)'in sources["READER.py"],"producer terminal report has no separately fixed expected content input at first read")
 for text in('len(rows)==112','set(inverses["changed_unit_steps"])==expected_units','actual_scope==scope["source_scope"]','active_inspector_raw==actual["source82/"+profile["stack_inspector"]["path"]]','observed["active_stack_inspector"]==WATCH[str(active_inspector_path)]'):
  need(text in sources["READER.py"],"full actual source/inverse/113 entry retained")
 result={"schema":"heptatorch.fresh-source-origin.independent-static-v2-review.v1","status":"PASS_STATIC_IDENTIFICATION_OF_THREE_METADATA_CLOSURE_GAPS_ONLY","source_pins":PINS,"complete_selected_subscript_inventory":selected,"findings":[{"id":"F1","field":"production.final_cgroup.path","current_check":"only final memory_max_bytes is inspected; observed initial cgroup is not inspected","required_relation":"same producer initial/final path, each exact2GiB; independent reader may run in another cgroup"},{"id":"F2","field":"production.readiness.path","current_check":"whole() matches bytes and SHA while ignoring row.path","required_relation":"exact origin/FULL_SOURCE_READINESS.json path"},{"id":"F3","fields_required_false":list(unchecked_false),"fields_required_none":list(unchecked_none),"current_check":"these producer terminal report fields have no references in reader","required_relation":"reject conflicting producer-side execution/qualification claims"}],"scope":{"complete112_or113_input_content_bypass_found":False,"SOURCE_or_single_Core_grant_issued_by_these_controllers":False,"actual_semantic_mutant_executed":False,"native_or_Torch_or_source_model_executed":False,"full_SOURCE_or_runtime_admission":False},"actual_static_only_limits":{"CPU_seconds":10,"alarm_seconds":12,"RLIMIT_AS_bytes":268435456,"nice":os.getpriority(os.PRIO_PROCESS,0),"aggregate_memory_claimed":False},"elapsed_seconds":time.monotonic()-start}
 a.output.mkdir(parents=True,exist_ok=False);raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(a.output/"REPORT.json").write_bytes(raw);need((a.output/"REPORT.json").read_bytes()==raw,"whole output inverse");signal.alarm(0);print(json.dumps({"status":result["status"],"report":pin(raw),"elapsed_seconds":result["elapsed_seconds"]},sort_keys=True))
if __name__=="__main__":main()
