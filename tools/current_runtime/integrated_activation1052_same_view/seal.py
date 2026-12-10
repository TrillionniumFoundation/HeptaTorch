#!/usr/bin/env python3
"""Freeze same-view diagnostic inputs and their exact independent native identities."""
import hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
INPUTS=("gate.py","qualify.py","registry.json","seal.py","run.py")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def load(path,name):
 raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
 mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),mod.__dict__)
 return mod
def main():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"source-only CPython3.12")
 gate=load(HERE/"gate.py","same_view_source_only_fixture_generator")
 registry=json.loads((HERE/"registry.json").read_bytes())
 need(set(registry["candidates"])==set(gate.OPERATORS),"all four declared native operators")
 for name,row in registry["candidates"].items():
  source=ROOT/row["directory"]
  for filename,key in (("source-contract.json","contract_sha256"),("project.py","project_sha256"),("qualify_main.py","qualifier_sha256")):
   need(sha((source/filename).read_bytes())==row[key],"exact independent component source")
  contract=json.loads((source/"source-contract.json").read_bytes())
  need(contract.get("candidate_source_sha256",contract.get("source_sha256"))==row["source_sha256"]
       and contract.get("candidate_functions",contract.get("functions"))==row["functions"],"full actual component source identity")
  for path,key in ((row["build"],"first_build_sha256"),(row["second_build"],"second_build_sha256")):
   build=Path(path)
   need(sha((build/"build.json").read_bytes())==row[key] and sha((build/"heptatorch").read_bytes())==row["native_sha256"],
        "both actual complete cold-build receipts and images")
 own=dict(schema="heptatorch.same-view-mutation-reforward.source.v1",inputs={name:sha((HERE/name).read_bytes()) for name in INPUTS},
  generated_cases_sha256={name:sha(gate.data(gate.cases(name))) for name in gate.OPERATORS},
  operators=list(gate.OPERATORS),cases_per_operator=6,total_cases=24,
  orders=["backward-before-reforward","immediate-reforward"],layouts=["overlap","dense-singleton","empty"],
  comparison="Unchanged Tanhshrink F32 comparator; all metadata and old-gradient identities exact.",
  old_graph_allow_or_saved_version_refusal_decided_by_actual_pinned_Torch=True,
  complete_native_Owner_rollback_required_for_reference_saved_version_refusal=True,
  no_view_metadata_query_between_mutation_and_immediate_reforward=True,
  all_inputs_frozen_before_Torch=True,native_executed=False,Torch_executed=False,
  full_native_qualification_claimed=False,full_pytorch_rewrite_complete=False)
 raw=gate.data(own)
 with (HERE/"source-contract.json").open("xb") as f:f.write(raw)
 print(json.dumps(dict(status="SEALED_SAME_VIEW_DIAGNOSTIC_INPUTS_ONLY",source_contract_sha256=sha(raw),inputs=own["inputs"],cases=24),sort_keys=True),flush=True)
if __name__=="__main__":main()
