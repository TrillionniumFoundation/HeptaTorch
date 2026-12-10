#!/usr/bin/env python3
"""Bind the unchanged Mish qualification to the complete1154 source ancestry, without native credit."""
import argparse,hashlib,importlib.util,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
BINDING="e42ea32e9942a0c00c23df9bc04835760fc5679ddd2c97e9bf3e4fa86cbd46a6"
def load(path,name,pin):
 raw=path.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError("complete pinned source binding")
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def dump(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--source",type=Path,required=True);parser.add_argument("--output",type=Path,required=True)
 args=parser.parse_args();started=time.monotonic()
 if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("isolated unoptimized fixed CPython3.12")
 binding=load(HERE/"binding.py","mish1154_handle_seal_binding",BINDING)
 candidate=binding.read(args.source.resolve(strict=True),binding.SOURCE)
 contract=binding.contract_payload();dump(HERE/"source-contract.json",contract);watched=binding.admit()
 args.output.mkdir(parents=True,exist_ok=False);snapshots=args.output/"source-inputs";snapshots.mkdir()
 project=load(binding.CANDIDATE/"project.py","mish1154_handle_seal_original800_project",binding.PROJECT)
 def bind(path,pin=None):
  raw=project.read(path,pin);binding.need(path not in watched or watched[path]==raw,"one whole stable physical source")
  watched[path]=raw;target=snapshots/(project.sha(raw)+".bin")
  if target.exists():binding.need(target.read_bytes()==raw,"identical complete source snapshot")
  else:
   with target.open("xb") as f:f.write(raw)
   target.chmod(0o400)
  return raw
 for path,raw in list(watched.items()):binding.need(bind(path,binding.sha(raw))==raw,"complete frozen qualification source inputs")
 original,proof=project.verify_source(candidate,bind)
 binding.need(proof["whole_actual_to_original800_source_chain_verified"] and proof["source_sha256"]==binding.SOURCE
  and proof["functions"]==1154 and all(project.read(path)==raw for path,raw in watched.items()),"entire1154 to original800 source inverse and unchanged source inputs")
 dump(args.output/"source-proof.json",proof)
 dump(args.output/"source-inputs.json",{str(path):dict(bytes=len(raw),sha256=project.sha(raw),
  snapshot="source-inputs/"+project.sha(raw)+".bin") for path,raw in watched.items()})
 result=dict(status="PASS_QUALIFICATION_SOURCE_BINDING_ONLY",candidate_source_sha256=binding.SOURCE,
  candidate_project_sha256=binding.PROJECT,candidate_contract_sha256=binding.CONTRACT,candidate_functions=1154,
  qualification_contract_sha256=binding.sha(binding.read(HERE/"source-contract.json")),
  complete_original_gate_inverse=True,all_numerical_predicates_and_case_order_unchanged=True,
  whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=binding.sha(original),
  whole_source_files=len(watched),source_proof_sha256=binding.sha((args.output/"source-proof.json").read_bytes()),
  source_inputs_sha256=binding.sha((args.output/"source-inputs.json").read_bytes()),seconds=time.monotonic()-started,
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 dump(args.output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
