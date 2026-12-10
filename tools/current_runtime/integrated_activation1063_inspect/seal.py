#!/usr/bin/env python3
"""Freeze the single-function metadata source and verify its full original800 inverse."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--parent-source",type=Path,required=True)
 parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 if not(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
        and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):
  raise ValueError("fresh source-only isolated CPython3.12")
 path=HERE/"project.py";spec=importlib.util.spec_from_file_location("inspect1063_actual_sealer",path)
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),p.__dict__)
 args.output=args.output.resolve();args.output.mkdir(parents=True,exist_ok=False)
 try:
  parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
  candidate=p.construct(parent)
  own=dict(schema="heptatorch.integrated-activation1063-inspect.source-contract.v1",
   parent_source_sha256=p.PARENT,parent_functions=p.FUNCTIONS,source_sha256=p.sha(candidate),
   candidate_source_sha256=p.sha(candidate),functions=p.FUNCTIONS,candidate_functions=p.FUNCTIONS,
   parent_project_sha256=p.PARENT_PROJECT,parent_contract_sha256=p.PARENT_CONTRACT,
   changed_functions=sorted(p.CHANGED),added_functions=[],changes_sha256=p.CHANGES,forward_sha256=p.FORWARD,
   local_inputs={name:p.sha(p.read(HERE/name)) for name in p.LOCAL},
   original_body_byte_inverse_required=True,all_original_metadata_handle_error_paths_preserved=True,
   native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  contract_raw=data(own)
  with (HERE/"source-contract.json").open("xb") as stream:stream.write(contract_raw)
  (args.output/"declared-source-contract.json").write_bytes(contract_raw)
  (args.output/"aggregate.hepta").write_bytes(candidate)
  (args.output/"executed-seal.py").write_bytes(Path(__file__).read_bytes())
  captured={}
  def bind(path,expected=None):
   path=Path(path).resolve(strict=True);raw=p.read(path,expected)
   p.need(path not in captured or captured[path]==raw,"one complete ancestry source identity")
   captured[path]=raw;return raw
  original800,proof=p.verify_source(candidate,bind)
  p.need(proof["whole_actual_to_original800_source_chain_verified"] is True,"complete original800 ancestor source checked")
  (args.output/"aggregate.source-proof.json").write_bytes(data(proof))
  (args.output/"source-input-manifest.json").write_bytes(data({str(path):dict(bytes=len(raw),sha256=p.sha(raw))
   for path,raw in captured.items()}))
  p.need(all(p.read(path)==raw for path,raw in captured.items()),"all full source dependencies reread unchanged")
  result=dict(status="PASS_METADATA_INSPECT_SOURCE_SEAL_AND_COMPLETE_ORIGINAL800_INVERSE_ONLY",
   source_sha256=p.sha(candidate),source_contract_sha256=p.sha(contract_raw),
   project_sha256=p.sha(p.read(HERE/"project.py")),functions=p.FUNCTIONS,
   changed_functions=sorted(p.CHANGED),added_functions=[],
   source_proof_sha256=p.sha((args.output/"aggregate.source-proof.json").read_bytes()),
   source_input_manifest_sha256=p.sha((args.output/"source-input-manifest.json").read_bytes()),
   source_inputs=len(captured),canonical800_source_sha256=p.sha(original800),
   native_execution_performed=False,numerical_qualification_transferred=False)
  (args.output/"report.json").write_bytes(data(result));print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  (args.output/"failure.json").write_bytes(data(dict(status="FAIL_SOURCE_SEAL",traceback=traceback.format_exc(),
   native_execution_performed=False,numerical_qualification_transferred=False)))
  raise
if __name__=="__main__":main()
