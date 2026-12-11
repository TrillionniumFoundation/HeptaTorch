#!/usr/bin/env python3
"""Exact source and two-cold admission for explicit getter protocol controls."""
import argparse
import hashlib
import importlib.util
import json
import stat
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CANDIDATE_DIRECTORY="softmax_exact1247_source_protocol_bridge_v2"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
FUNCTIONS=1247
CANDIDATE_PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a"
CANDIDATE_CONTRACT="03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99"
LOCAL=("project.py","gate.py","qualify.py","read_record.py","source_controls.py","README.md","source_protocol.py","common_protocol.py")
DEPENDENCIES={
 "tools/current_runtime/empty_saved_view_lifetime/qualify.py":"9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7",
 "tools/current_runtime/empty_saved_view_lifetime/validation/replay.py":"fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea",
 "tools/current_runtime/successor_admission/profile.py":"6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55",
 "tools/current_runtime/integrated_activation1177_gradfn_mode/history_model.py":"ed0f1a507a552f9715baf08a293d0e9e5164380dbb1d2798fd1501a9392a783f",
 "tests/integer_tensor_review/wire/protocol.py":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
 "tests/integer_tensor_review/wire/owner_client.py":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
}
EXPECTED=dict(geometries=3,reads=33,refusals=81)
def need(ok,message):
 if not ok:raise AssertionError("Explicit getter admission: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(path,value):
 with Path(path).open("xb") as f:f.write(data(value))
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical complete single-link file")
 raw=path.read_bytes();b=path.lstat()
 key=lambda v:(v.st_dev,v.st_ino,v.st_mode,v.st_size,v.st_mtime_ns,v.st_ctime_ns)
 need(key(a)==key(b) and (pin is None or sha(raw)==pin),"stable full input: "+str(path))
 return raw
def load(path,name,pin=None,bind=read):
 path=Path(path);raw=bind(path,pin)
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
 sys.modules[name]=module;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module
def python():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
      and sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__ and not sys.flags.optimize,
      "fresh unoptimized isolated CPython3.12 with bytecode disabled")
 need(not any(x=="torch" or x.startswith("torch.") for x in sys.modules),"protocol gate has no Torch execution")
def expected_contract():
 candidate=ROOT/"tools/current_runtime"/CANDIDATE_DIRECTORY
 raw=read(candidate/"source-contract.json",CANDIDATE_CONTRACT);cp=read(candidate/"project.py",CANDIDATE_PROJECT)
 module=load(candidate/"project.py","getter_native_candidate_contract",sha(cp))
 need(module.SOURCE==SOURCE and module.FUNCTIONS==FUNCTIONS,"one final four-body candidate")
 module.contract()
 for relative,pin in DEPENDENCIES.items():read(ROOT/relative,pin)
 return dict(schema="heptatorch.explicit-gradfn.native-source.v1",
  candidate_directory=str(candidate.relative_to(ROOT)),candidate_source_sha256=SOURCE,
  candidate_project_sha256=sha(cp),candidate_contract_sha256=sha(raw),functions=FUNCTIONS,
  inputs={name:sha(read(HERE/name)) for name in LOCAL},dependencies=DEPENDENCIES,expected=EXPECTED,
  metadata_mode=0,grad_fn_mode=1,invalid_mode_status=4,
  original76_and_original804_separate_required=True,numerical_qualification_claimed=False,
  native_executed=False,Torch_executed=False,cold_builds_reused_as_qualification=False)
def contract(pin):
 raw=read(HERE/"source-contract.json",pin);value=json.loads(raw)
 need(value==expected_contract(),"whole predeclared actual source contract")
 return value
class Sources:
 def __init__(self,output):
  self.output=Path(output);self.rows={}
  (self.output/"source-inputs").mkdir()
 def bind(self,path,pin=None):
  path=Path(path);raw=read(path,pin);digest=sha(raw)
  row=dict(bytes=len(raw),sha256=digest,mode=stat.S_IMODE(path.stat().st_mode),snapshot="source-inputs/"+digest+".bin")
  need(str(path) not in self.rows or self.rows[str(path)]==row,"one stable identity per physical input")
  destination=self.output/row["snapshot"]
  if destination.exists():need(read(destination,digest)==raw,"identical source snapshot")
  else:
   with destination.open("xb") as f:f.write(raw)
   destination.chmod(0o400)
  self.rows[str(path)]=row;return raw
 def check(self):
  for name,row in self.rows.items():
   path=Path(name);raw=read(path,row["sha256"])
   need(len(raw)==row["bytes"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],"every input unchanged after execution")
   need(read(self.output/row["snapshot"],row["sha256"])==raw,"whole captured input unchanged")
def setup(args):
 python();need(Path.cwd().resolve()==ROOT,"actual fixed repository cwd")
 own=contract(args.expected_source_contract_sha256)
 watched=Sources(args.output);watched.bind(HERE/"source-contract.json",args.expected_source_contract_sha256)
 for name,pin in own["inputs"].items():watched.bind(HERE/name,pin)
 for relative,pin in DEPENDENCIES.items():watched.bind(ROOT/relative,pin)
 candidate=ROOT/own["candidate_directory"]
 watched.bind(candidate/"source-contract.json",own["candidate_contract_sha256"])
 cp=load(candidate/"project.py","gradfn_final_candidate",own["candidate_project_sha256"],watched.bind)
 profile_path=ROOT/"tools/current_runtime/successor_admission/profile.py"
 pm=load(profile_path,"gradfn_final_physical_admission",DEPENDENCIES[str(profile_path.relative_to(ROOT))],watched.bind)
 watched.bind(HERE/"source_protocol.py","439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c")
 proof_adapter=load(HERE/"source_protocol.py","gradfn_original_tuple_protocol","439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c",watched.bind)
 def common_source(source,bind):
  return proof_adapter.validate(cp.verify_source(source,bind=bind),SOURCE,FUNCTIONS)
 profile,physical_admission=pm.admit_pair(args.build,args.second_build,common_source,
  expected_build_sha256=(args.expected_first_build_sha256,args.expected_second_build_sha256),bind=watched.bind)
 need(profile["source_sha256"]==SOURCE and profile["functions"]==FUNCTIONS
      and profile["native_sha256"]==args.expected_native_sha256,"exact final source and externally pinned actual image")
 qpath=ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py"
 q=load(qpath,"gradfn_original_capture_helpers",DEPENDENCIES[str(qpath.relative_to(ROOT))],watched.bind);ctx=q.helpers()
 hpath=ROOT/"tools/current_runtime/integrated_activation1177_gradfn_mode/history_model.py"
 history=load(hpath,"gradfn_readonly_physical_decoder",DEPENDENCIES[str(hpath.relative_to(ROOT))],watched.bind)
 gate=load(HERE/"gate.py","gradfn_actual_protocol_gate",own["inputs"]["gate.py"],watched.bind)
 need(gate.EXPECTED==EXPECTED,"all fixed native control denominators")
 for path,raw in q.witness.source_inventory([q,history,gate,pm,cp,*ctx["modules"],*list(sys.modules.values())]).items():
  need(watched.bind(path)==raw,"all imported complete helper sources")
 dump(args.output/"profile.json",profile);dump(args.output/"two-cold-admission.json",physical_admission)
 dump(args.output/"source-input-manifest.json",watched.rows)
 return dict(own=own,watched=watched,project=cp,q=q,ctx=ctx,history_memory=history.Memory,
             gate=gate,profile=profile,physical_admission=physical_admission)
def main():
 ap=argparse.ArgumentParser(description="Seal source inputs only; no native execution")
 ap.add_argument("--output",type=Path,required=True);args=ap.parse_args();python()
 args.output.mkdir(parents=True,exist_ok=False)
 own=expected_contract();raw=data(own);path=HERE/"source-contract.json"
 if path.exists():need(read(path)==raw,"unchanged existing exact source contract")
 else:
  with path.open("xb") as f:f.write(raw)
 controls=load(HERE/"source_controls.py","gradfn_native_source_controls",own["inputs"]["source_controls.py"])
 result=controls.check(args.output/"controls")
 need(read(path)==raw and expected_contract()==own,"all source bytes unchanged after controls")
 dump(args.output/"source-controls.json",result)
 dump(args.output/"report.json",dict(status="PASS_NATIVE_PROTOCOL_GATE_SOURCES_ONLY",
  candidate_source_sha256=SOURCE,candidate_project_sha256=own["candidate_project_sha256"],
  candidate_contract_sha256=own["candidate_contract_sha256"],source_contract_sha256=sha(raw),
  expected=EXPECTED,controls=result,native_executed=False,compiler_executed=False,Torch_executed=False))
 print(json.dumps(dict(status="PASS_NATIVE_PROTOCOL_GATE_SOURCES_ONLY",source_contract_sha256=sha(raw),controls=result),sort_keys=True),flush=True)
if __name__=="__main__":main()
