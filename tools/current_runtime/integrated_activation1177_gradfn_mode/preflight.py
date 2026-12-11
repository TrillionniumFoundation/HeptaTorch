#!/usr/bin/env python3
"""Fresh source-only preflight for the explicit grad_fn getter layer."""
import argparse,hashlib,importlib.util,json,os,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,value):
 with Path(path).open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 if sys.version_info[:2]!=(3,12) or not __debug__ or sys.flags.optimize:raise RuntimeError("unoptimized CPython3.12 required")
 args.output.mkdir(parents=True,exist_ok=False);stage="source-projection";started=time.monotonic();stages=[]
 p=load(HERE/"project.py","explicit_gradfn1177_preflight_project")
 def step(name):
  nonlocal stage
  stage=name;print(json.dumps(dict(stage=stage,elapsed_seconds=time.monotonic()-started)),flush=True)
 try:
  local={n:p.read(HERE/n) for n in p.LOCAL}
  (args.output/"source-inputs").mkdir()
  for n,raw in local.items():(args.output/"source-inputs"/n).write_bytes(raw)
  parent=p.read(args.parent,p.PARENT);candidate=p.construct(parent);proof=p.verify_parent(parent,candidate)
  (args.output/"aggregate.hepta").write_bytes(candidate)
  save(args.output/"source-projection.json",proof)
  census=json.loads(local["mode-census.json"])
  p.need(p.sha(local["mode-census.json"])=="e885772604966112d1aeed2f641aac731b5f42c75493c588b98df602becbcafa","complete frozen argument census")
  p.need(not census["physical_metadata_nonzero_arg2"] and not census["unparsed_physical_files"],"all original physical opcode13 arguments decoded")
  p.need(len(census["original76_request_files"])==76 and sum(x["packets"] for x in census["original76_request_files"])==82507 and sum(x["opcode13"] for x in census["original76_request_files"])==14070,"entire original76 physical request inventory")
  p.need(len(census["classified_nonzero_or_dynamic_matches"])==24,"all source nonzero/dynamic matches classified")
  stages.append(dict(stage=stage,status="PASS",elapsed_seconds=time.monotonic()-started))
  step("local-source-and-observer-controls")
  controls=load(HERE/"source_controls.py","explicit_gradfn1177_preflight_controls").check(p,parent,candidate,args.output/"source-controls")
  p.need(controls["corrupted_candidates"]==22 and controls["production_refusals"]==44,"all declared whole-source refusals")
  p.need(controls["actual_history_model"]["original_physical_owner_cases"]==15 and controls["actual_case804_model"]["plain_metadata_frames"]==16,"both conflicting original observation domains")
  for n,raw in local.items():p.need(p.read(HERE/n)==raw,"all local frozen source bytes unchanged after models")
  stages.append(dict(stage=stage,status="PASS",elapsed_seconds=time.monotonic()-started))
  step("source-contract")
  contract=p.expected_contract()
  p.need(contract["local_inputs"]=={n:p.sha(raw) for n,raw in local.items()},"exact original complete local snapshot")
  raw=(json.dumps(contract,sort_keys=True,indent=2)+"\n").encode();path=HERE/"source-contract.json"
  if path.exists():p.need(p.read(path)==raw,"existing complete contract is byte-identical")
  else:
   with path.open("xb") as f:f.write(raw)
  (args.output/"source-inputs/source-contract.json").write_bytes(raw)
  p.contract()
  stages.append(dict(stage=stage,status="PASS",source_contract_sha256=p.sha(raw),elapsed_seconds=time.monotonic()-started))
  step("complete-owned1177-to-original800-source-readback")
  watched=p.verify_inputs();seen={}
  def bind(path,pin=None):
   path=Path(path);actual=p.read(path,pin)
   if path in seen:p.need(seen[path]==actual,"all repeated physical source bytes unchanged")
   seen[path]=actual;return actual
  original,whole=p.verify_source(candidate,bind)
  p.need(whole["whole_actual_to_original800_source_chain_verified"] and whole["source_sha256"]==p.SOURCE,"complete new source to original800 inverse")
  p.need(p.sha(original)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","complete original800 source bytes")
  for path,body in watched.items():p.need(p.read(path)==body,"every complete input unchanged after all production source admission")
  for path,body in seen.items():p.need(p.read(path)==body,"every recursive source read remains byte-identical")
  for n,body in local.items():p.need(p.read(HERE/n)==body,"complete initial local source snapshot unchanged")
  p.need(p.read(args.parent,p.PARENT)==parent,"entire original parent unchanged")
  save(args.output/"aggregate.source-proof.json",whole)
  inventory={str(path):dict(bytes=len(body),sha256=p.sha(body),mode=path.stat().st_mode&0o777) for path,body in sorted(seen.items())}
  save(args.output/"complete-source-inventory.json",inventory)
  stages.append(dict(stage=stage,status="PASS",complete_inputs=len(inventory),elapsed_seconds=time.monotonic()-started))
  result=dict(status="PASS_EXPLICIT_GRADFN_MODE_SOURCE_AND_MODELS_ONLY",source_sha256=p.SOURCE,project_sha256=p.sha(local["project.py"]),
   source_contract_sha256=p.sha(raw),parent_source_sha256=p.PARENT,functions=1177,changed_functions=["inspect_command"],unchanged_complete_functions=1176,
   original800_source_sha256=p.sha(original),complete_inputs=len(inventory),whole_actual_to_original800_source_chain_verified=True,
   full_proof_sha256=p.sha((args.output/"aggregate.source-proof.json").read_bytes()),source_controls_sha256=p.sha((args.output/"source-controls/report.json").read_bytes()),
   corrupted_candidates=22,production_refusals=44,observer_refusals=controls["observer_controls"]["negative_controls"],
   original15_history_models=15,original804_request_frames=56,original804_metadata_Owners=16,route_error_models=19,
   all_five_observers_have_complete_file_inverse=True,all_original76_cases_expectations_and_call_order_preserved=True,
   all_inputs_unchanged=True,native_executed=False,compiler_executed=False,Torch_executed=False,
   original76_native_pass_claimed=False,whole_packet_native_rollback_executed=False,
   stages=stages,elapsed_seconds=time.monotonic()-started)
  save(args.output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException as e:
  failure=dict(status="FAIL_SOURCE_PREFLIGHT",stage=stage,type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started,stages=stages,native_executed=False,compiler_executed=False)
  save(args.output/"failure.json",failure);raise
if __name__=="__main__":main()
