#!/usr/bin/env python3
"""Seal all additional844 sources and exact1083 identity before actual measurement."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
INPUTS=("cases.py","oracle-contract.json","qualify.py","read_record.py","seal.py","source-derivation.json")
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
PROJECT="427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d"
CONTRACT="611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b"
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 a=path.lstat();need(path.is_file() and not path.is_symlink() and a.st_nlink==1,"regular single-link source")
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"complete stable fixed source")
 return raw
def load(path,name,pin):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
 sys.modules[name]=module;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,
  "source-only isolated CPython3.12")
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--mixed-directory",type=Path,required=True)
 parser.add_argument("--expected-mixed-contract-sha256",required=True)
 args=parser.parse_args()
 proof=json.loads(read(HERE/"source-derivation.json"))
 need(proof["schema"]=="heptatorch.final1083.additional-mixed.source-derivation.v1"
  and set(proof["members"])=={"read_record.py"},"complete explicit reader derivation")
 for name,row in proof["members"].items():
  current=read(HERE/name,row["derived_sha256"]).decode();restored=current
  for edit in reversed(row["changes"]):
   i=edit["offset"];need(restored[i:i+len(edit["after"])]==edit["after"],"exact declared source inverse slice")
   restored=restored[:i]+edit["before"]+restored[i+len(edit["after"]):]
  original=read(ROOT/row["original_path"],row["original_sha256"])
  need(restored.encode()==original==row["original_utf8"].encode(),"complete explicit source derivation inverse")
 mixed=args.mixed_directory.resolve(strict=True)
 need(mixed==ROOT/"tools/current_runtime/integrated_activation1052_mixed_ownership1083",
  "one exact final1083 original mixed admission")
 own=json.loads(read(mixed/"source-contract.json",args.expected_mixed_contract_sha256))
 for name,pin in own["inputs"].items():read(mixed/name,pin)
 need(own["candidate_source_sha256"]==SOURCE and own["candidate_project_sha256"]==PROJECT
  and own["candidate_contract_sha256"]==CONTRACT and own["candidate_functions"]==1083,
  "complete final1083 candidate identity")
 origin=json.loads(read(mixed/"candidate-derivation.json",own["inputs"]["candidate-derivation.json"]))
 identity=origin["candidate"];candidate=ROOT/"tools/current_runtime/integrated_activation1083"
 need(identity["candidate_directory"]==str(candidate) and identity["source_sha256"]==SOURCE
  and identity["functions"]==1083,"same exact explicitly derived actual candidate")
 read(candidate/"project.py",PROJECT);read(candidate/"source-contract.json",CONTRACT)
 producer=load(HERE/"qualify.py","additional1083_premeasurement_producer",sha(read(HERE/"qualify.py")))
 need(own["inputs"]["cases.py"]==producer.FROZEN_CASES and own["inputs"]["gate.py"]==producer.FROZEN_GATE,
  "unchanged entire original mixed corpus and native predicates")
 cases=load(HERE/"cases.py","additional1083_premeasurement_fixtures",producer.CASES)
 oracle=json.loads(read(HERE/"oracle-contract.json",producer.ORACLE_CONTRACT))
 need(oracle==cases.contract() and oracle["cases"]==844 and oracle["families"]==producer.FAMILIES
  and oracle["backward_successes"]==1496 and oracle["comparison"]==cases.BASE.contract()["comparison"],
  "all additional fixture bytes and unmodified complete comparison predicates")
 for name in INPUTS:
  if name.endswith(".py"):compile(read(HERE/name),str(HERE/name),"exec",dont_inherit=True,optimize=0)
 external={str(path.relative_to(ROOT)):sha(raw) for path,raw in cases.verify_inputs().items()}
 contract=dict(schema="heptatorch.final1083.additional-mixed.source.v1",source_sha256=SOURCE,
  native_sha256=identity["native_sha256"],functions=1083,cases=844,families=producer.FAMILIES,
  backward_successes=1496,saved_version_refusals=0,
  inputs={name:sha(read(HERE/name)) for name in INPUTS},external_fixture_inputs=external,
  generated_cases_sha256=oracle["generated_cases_sha256"],
  mixed_directory=str(mixed.relative_to(ROOT)),candidate_directory=str(candidate.relative_to(ROOT)),
  mixed_contract_sha256=args.expected_mixed_contract_sha256,mixed_qualifier_sha256=own["inputs"]["qualify.py"],
  original_mixed_gate_sha256=producer.FROZEN_GATE,original_cases_sha256=producer.FROZEN_CASES,
  original_full_mixed_gate_and_comparison_unchanged=True,additional_to_original1092=True,
  mutation_cases=0,glu_mixed_cases=0,native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 raw=data(contract)
 with (HERE/"source-contract.json").open("xb") as stream:stream.write(raw)
 print(json.dumps(dict(status="SEALED_ADDITIONAL844_SOURCE_ONLY",source_contract_sha256=sha(raw),
  source_sha256=SOURCE,native_sha256=identity["native_sha256"],functions=1083,inputs=contract["inputs"],
  cases=844,backward_successes=1496,native_executed=False,Torch_executed=False,
  numerical_qualification_transferred=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
