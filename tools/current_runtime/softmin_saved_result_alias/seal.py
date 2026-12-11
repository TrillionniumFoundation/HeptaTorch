#!/usr/bin/env python3
"""Seal independent Saved-output Tensor aliases and the entire original800 inverse; no native run."""
import argparse,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def save(path,value):
 with path.open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in("parent-source","output"):ap.add_argument("--"+name,type=Path,required=True)
 a=ap.parse_args()
 if not(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):
  raise ValueError("fixed isolated unoptimized CPython3.12 without site packages")
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();stages=[]
 try:
  path=HERE/"project.py";spec=importlib.util.spec_from_file_location("softmin_saved_alias_full_source_seal_project",path)
  p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p;exec(compile(path.read_bytes(),str(path),"exec"),p.__dict__)
  parent=p.read(a.parent_source.resolve(strict=True),p.PARENT)
  kernels=b"".join(p.read(HERE/n)for n in p.KERNELS);candidate=p.construct(parent,kernels)
  parsed=p.generic_parse(candidate);p.verify_framework()
  model=p.module(HERE/"source_model.py",p.sha(p.read(HERE/"source_model.py")),"softmin_source_seal_model")
  routing=model.exercise(p.bodies(candidate))
  controls=p.module(HERE/"source_controls.py",p.sha(p.read(HERE/"source_controls.py")),"softmin_source_seal_controls")
  preliminary=controls.local_variants(p,parent,candidate);semantic=0
  for label,damaged in preliminary:
   if label.startswith(("missing_","duplicate_","unknown_","changed_parent_")):continue
   bad=p.bodies(damaged)
   try:model.exercise(bad)
   except(ValueError,KeyError,AssertionError):semantic+=1
   else:raise ValueError("actual routing predicate accepted preseal mutation: "+label)
  value=p.expected_contract(p.sha(candidate));raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
  contract=HERE/"source-contract.json"
  if contract.exists():p.need(p.read(contract)==raw,"existing sealed contract exactly matches all source bytes")
  else:
   with contract.open("xb")as f:f.write(raw)
   contract.chmod(0o644)
  p.need(p.recover_parent(candidate)==parent,"complete parent inverse")
  candidate_path=a.output/"aggregate.hepta"
  with candidate_path.open("xb")as f:f.write(candidate)
  candidate_path.chmod(0o400)
  source_controls=controls.run(p,parent,candidate,a.output/"source-controls")
  stages.append(dict(stage="actual-routing-and-full-source-controls",status="PASS_SOURCE_ONLY",
   report_sha256=p.sha(p.read(a.output/"source-controls/report.json"))))
  generic=p.module(HERE/"generic_preflight.py",value["local_inputs"]["generic_preflight.py"],"softmin_frozen_physical_partition")
  partition=generic.run(candidate_path,p.sha(candidate),a.output/"generic-preflight")
  stages.append(dict(stage="frozen-parser-and-physical-partition",status=partition["status"],
   report_sha256=p.sha(p.read(a.output/"generic-preflight/report.json"))))
  snapshots=a.output/"source-inputs";snapshots.mkdir();watched={};manifest={}
  def bind(path,pin=None):
   path=Path(path);data=p.read(path,pin);digest=p.sha(data);s=path.lstat()
   p.need(path not in watched or watched[path]==data,"one complete real physical source identity")
   row=dict(bytes=len(data),sha256=digest,mode=stat.S_IMODE(s.st_mode),snapshot="source-inputs/"+digest+".bin")
   p.need(str(path)not in manifest or manifest[str(path)]==row,"unchanged actual source mode and contents")
   target=a.output/row["snapshot"]
   if target.exists():p.need(target.read_bytes()==data,"complete source CAS equality")
   else:
    with target.open("xb")as f:f.write(data)
    target.chmod(0o400)
   watched[path]=data;manifest[str(path)]=row;return data
  bind(a.parent_source.resolve(strict=True),p.PARENT);bind(candidate_path,p.sha(candidate))
  original,proof=p.verify_source(candidate,bind)
  p.need(proof["whole_actual_to_original800_source_chain_verified"]and
   all(p.read(path)==data for path,data in watched.items()),"whole canonical800 inverse and actual unchanged sources")
  save(a.output/"aggregate.source-proof.json",proof)
  save(a.output/"source-input-manifest.json",manifest)
  bodies=p.bodies(candidate);old=p.bodies(parent)
  save(a.output/"whole-body-inverse.json",dict(parent_source_sha256=p.PARENT,candidate_source_sha256=p.sha(candidate),
   added_functions=sorted(p.ADDED),changed_functions=sorted(p.CHANGED),
   original_body_sha256={n:p.sha(b)for n,b in old.items()},candidate_body_sha256={n:p.sha(b)for n,b in bodies.items()},
   complete_parent_byte_inverse=True,unchanged_original_functions=sum(old[n]==bodies[n]for n in old)))
  result=dict(status="PASS_COMPLETE_SOFTMIN_SAVED_ALIAS1186_SOURCE_SEAL_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
   project_sha256=p.sha(p.read(HERE/"project.py")),source_contract_sha256=p.sha(raw),
   source_proof_sha256=p.sha(p.read(a.output/"aggregate.source-proof.json")),
   source_inputs_sha256=p.sha(p.read(a.output/"source-input-manifest.json")),complete_source_files=len(watched),
   canonical800_sha256=p.sha(original),whole_actual_to_original800_source_chain_verified=True,
   complete_parent_byte_inverse=True,changed_functions=sorted(p.CHANGED),added_functions=sorted(p.ADDED),
   all_original_numeric_and_gradient_functions_unchanged=True,synthetic_SoftminBackward_added=False,
   actual_graphs=[20,6],internal_transparent_Tensor_alias84=True,no_math_graph84=True,
   all_function_SSA_and_original_ABI_verified=True,blocks=parsed["blocks"],physical_units=partition["units"],
   actual_HIA_routing_positive_cases=routing["cases"],corrupted_candidates=source_controls["corrupted_candidates"],
   production_refusals=source_controls["production_refusals"],semantic_corruptions_rejected=semantic,
   stages=stages,seconds=time.monotonic()-started,compiler_executed=False,
   native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(a.output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(a.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),stages=stages,
   native_execution_performed=False,numerical_qualification_transferred=False));raise
if __name__=="__main__":main()
