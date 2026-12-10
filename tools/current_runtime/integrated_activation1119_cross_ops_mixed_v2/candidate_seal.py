#!/usr/bin/env python3
"""Bind every fixed cross4014 source and actual reference policy to one actual final1119 candidate."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE="a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17"
PROJECT="133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0"
CONTRACT="027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a"
INPUTS=("cases.py","gate.py","gate-derivation.json","observe_without_policy.py","observer-derivation.json","verify.py",
 "source_controls.py","source-controls.json","source-only-inverses.json","source-only-cases-v1.json",
 "reference_probe.py","reference-source-contract.json","reference-policy.json","reference-report.json",
 "reference-authoritative-terminal.json","oracle-contract.json","qualify.py","read_record.py",
 "readback/read_record.py","readback/read_record.derivation.json","qualification-derivation.json",
 "qualification_verify.py","qualification-controls.json","qualification-inverses.json","seal.py")
INPUTS=INPUTS+("candidate_seal.py","candidate_identity.py","candidate-seal-derivation.json",
 "candidate-seal-controls.json","cold-identity-binding.json")
INPUTS=INPUTS+("native-release-derivation.json","observer-v1-source-manifest.json",
 "release_controls.py","release-controls.json","release-observer-equivalence.json",
 "actual-release-alias-witness.json")

def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,pin=None):
 a=p.lstat();need(p.is_file() and not p.is_symlink() and a.st_nlink==1,"regular private source")
 b=p.read_bytes();z=p.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns)
 need(sig(a)==sig(z) and len(b)==a.st_size and (pin is None or sha(b)==pin),"entire stable source")
 return b
def load(p,name):
 b=read(p);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
  and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,"source-only CPython3.12")
 a=argparse.ArgumentParser();a.add_argument("--expected-mixed-contract-sha256",required=True);a.add_argument("--expected-native-sha256",required=True);args=a.parse_args()
 mixed=HERE.parent/"integrated_activation1052_mixed_ownership1119"
 own=json.loads(read(mixed/"source-contract.json",args.expected_mixed_contract_sha256))
 need(own["candidate_source_sha256"]==SOURCE and own["candidate_project_sha256"]==PROJECT
  and own["candidate_contract_sha256"]==CONTRACT and own["candidate_functions"]==1119,"one exact final native candidate")
 for name,pin in own["inputs"].items():read(mixed/name,pin)
 original=json.loads(read(mixed/"candidate-derivation.json",own["inputs"]["candidate-derivation.json"]))
 identity=original["candidate"];candidate=HERE.parent/"integrated_activation1119"
 binder=load(HERE/"candidate_identity.py","cross1119_actual_cold_identity");binder.verify_seal(__file__)
 identity,binding=binder.bind_candidate(identity,args.expected_native_sha256)
 need(identity["candidate_directory"]==str(candidate) and identity["source_sha256"]==SOURCE
  and identity["functions"]==1119 and len(identity["native_sha256"])==64,"one actual original mixed candidate identity")
 read(candidate/"project.py",PROJECT);read(candidate/"source-contract.json",CONTRACT)
 qual=load(HERE/"qualify.py","cross1119_frozen_actual_producer")
 need(own["inputs"]["gate.py"]==qual.FROZEN_GATE and own["inputs"]["cases.py"]==qual.FROZEN_CASES,"all original1092 gate and cases unchanged")
 need(load(HERE/"verify.py","cross1119_complete_gate_inverse").verify()["derived_gate_sha256"]==qual.CROSS_GATE,"whole gate source inverse")
 load(HERE/"qualification_verify.py","cross1119_complete_qualification_inverse").verify()
 cases=load(HERE/"cases.py","cross1119_complete_bound_cases");read(HERE/"cases.py",qual.CASES)
 oracle=json.loads(read(HERE/"oracle-contract.json",qual.ORACLE_CONTRACT))
 need(oracle==cases.contract() and oracle["cases"]==4014 and oracle["families"]==qual.FAMILIES
  and oracle["expected_successful_backwards"]==5826 and oracle["expected_saved_refusals"]==1082
  and oracle["expected_backward_attempts"]==6908 and oracle["comparison"]==cases.BASE.contract()["comparison"],"all complete actual reference policy and comparison fields")
 policy=json.loads(read(HERE/"reference-policy.json",qual.REFERENCE_POLICY))
 ref=json.loads(read(HERE/"reference-report.json",qual.REFERENCE_REPORT))
 terminal=json.loads(read(HERE/"reference-authoritative-terminal.json"))
 need(policy["reference_report_sha256"]==qual.REFERENCE_REPORT and policy["reference_source_contract_sha256"]==
  sha(read(HERE/"reference-source-contract.json")) and ref["status"]=="PASS_ALL4014_ACTUAL_REFERENCE_FIXTURES_ONLY"
  and ref["saved_version_refusals"]==1082 and terminal["state"]=="succeeded" and terminal["exit_code"]==0
  and terminal["job_id"]=="1a260f9f54b-10ced-50e0" and terminal["output_complete"] is terminal["output_durable"] is True,
  "all real pre-native reference outcomes and authoritative termination")
 rows=cases.cases()
 def count(operation):return sum(any(s["operation"].startswith(operation) for s in row["graph"]["steps"]) for row in rows)
 for name in INPUTS:
  if name.endswith(".py"):compile(read(HERE/name),str(HERE/name),"exec",dont_inherit=True,optimize=0)
 with (HERE/"cold-identity-binding.json").open("xb") as stream:stream.write(data(binding))
 result=dict(schema="heptatorch.cross1119-mixed.source.v1",source_sha256=SOURCE,native_sha256=identity["native_sha256"],
  functions=1119,cases=4014,families=qual.FAMILIES,backward_successes=5826,saved_version_refusals=1082,
  backward_attempts=6908,inputs={name:sha(read(HERE/name)) for name in INPUTS},
  external_fixture_inputs={str(p.relative_to(ROOT)):sha(b) for p,b in cases.verify_inputs().items()},
  generated_cases_sha256=oracle["generated_cases_sha256"],mixed_directory=str(mixed.relative_to(ROOT)),
  candidate_directory=str(candidate.relative_to(ROOT)),mixed_contract_sha256=args.expected_mixed_contract_sha256,
  mixed_qualifier_sha256=own["inputs"]["qualify.py"],matrix_graphs=78,matrix_geometries=8,
  original_mixed_gate_sha256=qual.FROZEN_GATE,original_cases_sha256=qual.FROZEN_CASES,
  derived_mixed_gate_sha256=qual.CROSS_GATE,glu_mixed_cases=count("glu"),prelu_mixed_cases=count("prelu"),
  nan_to_num_mixed_cases=count("nan_to_num"),mutation_cases=1392,
  numerical_comparison_unchanged=True,complete_original_gate_inverse_required=True,additional_to_original1092=True,
  native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 raw=data(result)
 with (HERE/"source-contract.json").open("xb") as f:f.write(raw)
 print(json.dumps(dict(status="SEALED_ALL_CROSS4014_FINAL1119_SOURCE_AND_ACTUAL_REFERENCE_POLICY_ONLY",
  source_contract_sha256=sha(raw),source_sha256=SOURCE,native_sha256=identity["native_sha256"],
  cases=4014,backward_successes=5826,saved_refusals=1082,inputs=result["inputs"],
  native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
