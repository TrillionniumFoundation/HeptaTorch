#!/usr/bin/env python3
"""Seal the unchanged844 corpus to the actual final1119 two-cold candidate."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE="a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17"
PROJECT="133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0"
CONTRACT="027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a"
INPUTS=("cases.py","oracle-contract.json","qualify.py","read_record.py","verify.py","seal.py",
 "candidate-identity-derivation.json","readback_v3/read_record.py","readback_v3/read_record.derivation.json",
 "source-controls.json","source-inverses.json")
INPUTS=INPUTS+("candidate_seal.py","candidate_identity.py","candidate-seal-derivation.json",
 "candidate-seal-controls.json","cold-identity-binding.json")

def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,pin=None):
 a=p.lstat();need(p.is_file() and not p.is_symlink() and a.st_nlink==1,"regular single-link complete source")
 b=p.read_bytes();z=p.lstat()
 key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(z) and len(b)==a.st_size and (pin is None or sha(b)==pin),"unchanged complete source bytes")
 return b
def load(p,name):
 b=read(p);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,"source-only CPython3.12")
 ap=argparse.ArgumentParser();ap.add_argument("--expected-mixed-contract-sha256",required=True);ap.add_argument("--expected-native-sha256",required=True);a=ap.parse_args()
 v=load(HERE/"verify.py","additional1119_exact_source_inverse");verification=v.verify()
 mixed=HERE.parent/"integrated_activation1052_mixed_ownership1119"
 own=json.loads(read(mixed/"source-contract.json",a.expected_mixed_contract_sha256))
 need(own["candidate_source_sha256"]==SOURCE and own["candidate_project_sha256"]==PROJECT
  and own["candidate_contract_sha256"]==CONTRACT and own["candidate_functions"]==1119,"exact final candidate source identity")
 for n,p in own["inputs"].items():read(mixed/n,p)
 origin=json.loads(read(mixed/"candidate-derivation.json",own["inputs"]["candidate-derivation.json"]))
 identity=origin["candidate"];candidate=HERE.parent/"integrated_activation1119"
 binder=load(HERE/"candidate_identity.py","additional1119_actual_cold_identity");binder.verify_seal(__file__)
 identity,binding=binder.bind_candidate(identity,a.expected_native_sha256)
 need(identity["candidate_directory"]==str(candidate) and identity["source_sha256"]==SOURCE
  and identity["functions"]==1119 and len(identity["native_sha256"])==64,"exact actual two-cold derived identity")
 read(candidate/"project.py",PROJECT);read(candidate/"source-contract.json",CONTRACT)
 q=load(HERE/"qualify.py","additional1119_complete_producer")
 need(own["inputs"]["cases.py"]==q.FROZEN_CASES and own["inputs"]["gate.py"]==q.FROZEN_GATE,"all original1092 fixture and full gate bytes unchanged")
 cases=load(HERE/"cases.py","additional1119_unchanged844_fixtures");read(HERE/"cases.py",q.CASES)
 oracle=json.loads(read(HERE/"oracle-contract.json",q.ORACLE_CONTRACT))
 need(oracle==q.oracle_contract(cases) and oracle["cases"]==844 and oracle["families"]==q.FAMILIES
  and oracle["backward_successes"]==1496 and oracle["comparison"]==cases.BASE.contract()["comparison"],"all complete844 case and comparison bytes")
 external={str(p.relative_to(ROOT)):sha(b) for p,b in cases.verify_inputs().items()}
 for n in INPUTS:
  if n.endswith(".py"):compile(read(HERE/n),str(HERE/n),"exec",dont_inherit=True,optimize=0)
 with (HERE/"cold-identity-binding.json").open("xb") as stream:stream.write(data(binding))
 result=dict(schema="heptatorch.final1119.additional-mixed.source.v1",source_sha256=SOURCE,
  native_sha256=identity["native_sha256"],functions=1119,cases=844,families=q.FAMILIES,
  backward_successes=1496,saved_version_refusals=0,inputs={n:sha(read(HERE/n)) for n in INPUTS},
  external_fixture_inputs=external,generated_cases_sha256=oracle["generated_cases_sha256"],
  mixed_directory=str(mixed.relative_to(ROOT)),candidate_directory=str(candidate.relative_to(ROOT)),
  mixed_contract_sha256=a.expected_mixed_contract_sha256,mixed_qualifier_sha256=own["inputs"]["qualify.py"],
  original_mixed_gate_sha256=q.FROZEN_GATE,original_cases_sha256=q.FROZEN_CASES,
  original_full_mixed_gate_and_comparison_unchanged=True,additional_to_original1092=True,
  mutation_cases=0,glu_mixed_cases=0,native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 raw=data(result)
 with (HERE/"source-contract.json").open("xb") as f:f.write(raw)
 print(json.dumps(dict(status="SEALED_FINAL1119_ADDITIONAL844_SOURCE_ONLY",source_contract_sha256=sha(raw),
  source_sha256=SOURCE,native_sha256=identity["native_sha256"],inputs=result["inputs"],
  cases=844,backward_successes=1496,native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
