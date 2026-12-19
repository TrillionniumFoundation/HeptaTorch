#!/usr/bin/env python3
import hashlib,importlib.util,json,os,re,stat,sys,traceback
from pathlib import Path
ROOT=Path("/run/heptatorch-optimizer-f64-workbench-v3")
PACKAGE=ROOT/"focused/source-package"
OUTPUT=ROOT/"graft-source-preliminary-v1"
PARENT={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644)
def main():
 os.umask(0o022);OUTPUT.mkdir(parents=True,exist_ok=False)
 report=dict(schema="heptatorch.adam-f64-parameter.whole-graft-preliminary.v1",status="FAIL",all17_ancestor_gates_executed=False,partition_executed=False,native_compilation_executed=False,numerical_qualification_granted=False)
 try:
  F=load(PACKAGE/"check_source.py","focused_exact_original_gate")
  focused=F.verify(PACKAGE);focused_raw=F.encode(focused)
  need(pin(focused_raw)==dict(bytes=51718,sha256="fe5e6a2f1038b83dd86d40f8c8ab1217c9a96df90c6f515e6d134644c42c05ad"),"complete frozen original focused gate byte-for-byte")
  save(OUTPUT/"focused-source-admission.json",focused_raw)
  component=json.loads((PACKAGE/"component-lock.json").read_bytes())
  snapshot_raw,snapshot=F.decode_snapshot((PACKAGE/"parent-snapshot.json.gz.b64").read_bytes(),component["parent_snapshot_gzip"])
  D=load(PACKAGE/"derive.py","exact_f64_parameter_deriver")
  helpers,changes,derivations,originals=D.generate(PACKAGE/"original",snapshot["whole_function_index"])
  call_checker_raw=F.read(ROOT/"checks/basis-call-checker.py")
  need(pin(call_checker_raw)==json.loads((ROOT/"checks/basis-call-checker.identity.json").read_bytes()),"whole fixed original call checker")
  C=load(ROOT/"checks/basis-call-checker.py","whole_original_call_ABI_checker")
  S=load(PACKAGE/"checkers/basis-source-checker.py","whole_original_block_checker")
  A=load(PACKAGE/"checkers/basis-ssa-slot-checker.py","whole_original_ssa_checker")
  B=load(PACKAGE/"checkers/basis-dense-builder.py","whole_original_dense_parser")
  parent=F.read(ROOT/"parent/aggregate.hepta");need(pin(parent)==PARENT,"complete fixed restored parent")
  before=C.functions(parent.decode());need(len(before)==3700 and set(before)==set(snapshot["whole_function_index"]),"whole actual parent census")
  need(all(pin(body.encode())==snapshot["whole_function_index"][name] for name,body in before.items()),"every complete actual parent function equals original index")
  need(len(helpers)==len(changes)==8 and not set(helpers)&set(before),"exact eight new and eight changed functions")
  candidate=parent
  for name,body in changes.items():
   old=before[name].encode();need(old==originals[name].encode() and candidate.count(old)==1,"one entire original integration body")
   candidate=candidate.replace(old,body.encode(),1)
  suffix="".join(helpers.values()).encode();candidate+=suffix
  def project(raw):
   current=C.functions(raw.decode())
   need(len(current)==3708 and set(current)==set(before)|set(helpers),"complete candidate census")
   need({n for n in before if current[n]!=before[n]}==set(changes),"only eight declared existing functions change")
   need(all(current[n]==b for n,b in {**helpers,**changes}.items()),"all new and changed functions are complete frozen bodies")
   need(raw.endswith(suffix),"all eight appended helpers remain complete")
   recovered=raw[:-len(suffix)]
   for name,body in reversed(list(changes.items())):
    need(recovered.count(body.encode())==1,"one entire replacement in inverse");recovered=recovered.replace(body.encode(),before[name].encode(),1)
   need(recovered==parent,"whole 11900931-byte parent inverse")
   return current
  current=project(candidate)
  dense=B.parse_source(candidate);need(dense["functions"]==3708 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"whole original dense source parser")
  highest=0
  for name,body in current.items():
   S.check_function(name,body.encode());slot=A.highest_slot(body.encode());need(slot<=2047,"unchanged full-source SSA bound");highest=max(highest,slot)
  abi=C.check_calls(before,current)
  controls=[]
  def reject(name,raw):
   try:project(raw)
   except (ValueError,AssertionError,KeyError) as error:controls.append(dict(name=name,status="REJECTED",error=str(error)))
   else:raise ValueError("corrupt whole source accepted "+name)
  reject("restored_F32_only_group_admission",candidate.replace(changes["owned_adam_fill_group"].encode(),before["owned_adam_fill_group"].encode(),1))
  reject("removed_F64_initializer",candidate.replace(changes["owned_adam_initialize"].encode(),b"",1))
  reject("removed_new_F64_element",candidate.replace(helpers["adam_f64_element"].encode(),b"",1))
  reject("changed_unrelated_MSE",candidate.replace(current["mse_reduce_order_sum"].encode(),current["mse_reduce_order_sum"].encode().replace(b"fn mse_reduce_order_sum(",b"fn mse_reduce_order_sum_unexpected(",1),1))
  reject("duplicate_complete_helper",candidate+helpers["adam_f64_less"].encode())
  for name in ("owned_adam_config","owned_adam_word","owned_adam_create","owned_adam_group_payload","owned_adam_element","owned_amsgrad_element4"):
   need(current[name]==before[name],"original option/config and corrected F32 math unchanged")
  need(F.read(ROOT/"parent/aggregate.hepta")==parent,"complete parent unchanged")
  need(F.read(ROOT/"checks/basis-call-checker.py")==call_checker_raw,"whole call checker unchanged")
  save(OUTPUT/"aggregate.hepta",candidate)
  old_calls=sum(body.count('{"function":"') for body in before.values());new_calls=sum(body.count('{"function":"') for body in current.values())
  report.update(status="PASS_COMPLETE3708_GRAFT_ABI_SSA_ONLY",parent=PARENT,source=pin(candidate),functions=3708,changed_functions=sorted(changes),new_functions=sorted(helpers),unchanged_original_functions=3692,complete_parent_byte_inverse=True,complete_focused_gate=pin(focused_raw),all3700_actual_parent_functions_bound_to_original_snapshot=True,all13_focused_whole_function_derivations_preserved=len(derivations)==13,complete_call_ABI_and_DAG=abi,highest_SSA_slot=highest,original_SSA_ceiling=2047,original_max_block_arguments=16,dense_envelope={k:dense[k] for k in ("functions","blocks","instructions")},original_source_call_sites=old_calls,new_source_call_sites=new_calls,source_call_delta=new_calls-old_calls,negative_controls=controls,original_call_checker=pin(call_checker_raw),original_F32_option_carrier_unchanged=True,initial_options_scope="exact dyadic values in original F32 carriers widened to F64",nonexact_bias_domains_qualified=False,global_external_patch_capacity_unchanged=32768)
 except BaseException:report["error"]=traceback.format_exc()
 save(OUTPUT/"report.json",enc(report))
 print(json.dumps({k:report.get(k) for k in ("status","source","functions","highest_SSA_slot","source_call_delta","error")}),flush=True)
 return int(report["status"]!="PASS_COMPLETE3708_GRAFT_ABI_SSA_ONLY")
if __name__=="__main__":raise SystemExit(main())
