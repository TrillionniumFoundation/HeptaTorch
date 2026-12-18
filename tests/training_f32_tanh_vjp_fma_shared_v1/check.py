#!/usr/bin/env python3
"""Whole source/inverse and explicit observed-profile controls; no native or Torch."""
import argparse,ast,copy,hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
def complete_checker_inverses():
 proofs=[]
 for old_name,new_name,proof_name in (("basis-check3368.py","basis-check3395.py","original-check3395-derivation.json"),("basis-check3395.py","check.py","check-derivation.json")):
  old_raw=binding.read(HERE/old_name);proof=json.loads(binding.read(HERE/proof_name))
  binding.need(binding.derive.pin(old_raw)==proof["basis"],"entire original checker identity")
  full,proof_inverse=binding.derive.apply(old_raw,[(e["before"],e["after"],e["count"]) for e in proof["edits"]],"whole checker successor "+old_name)
  binding.need(full.encode()==binding.read(HERE/new_name) and binding.derive.pin(full.encode())==proof["derived"],"whole checker forward and inverse")
  proofs.append(proof_inverse)
 return proofs
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated whole source inspection")
 checker_inverses=complete_checker_inverses()
 spec=binding.source_spec();before={str(x):binding.identity(x) for x in binding.source_paths()}
 original=binding.native_admission();root_inverse=original.validate_inverse()
 previous=binding.read(HERE/"basis-binding3395.py").decode();current=binding._effective
 def bodies(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
 old,new=bodies(previous),bodies(current)
 retained=("need","sha","identity","read","save","load","arguments","configure","capture_map","native_modules","bind")
 binding.need(all(old[n]==new[n] for n in retained),"all retained original helpers and complete native/Owner-module admission are byte-identical")
 profile=json.loads(binding.read(HERE/"execution-lock.json"));binding._check_profile(profile)
 view=binding.profile(types.SimpleNamespace(execution_lock=HERE/"execution-lock.json",execution_lock_sha256="a01e1176e4e4ac89b5ec2feabb53c299f6af4c519a53cc29339073c9c4195993"))
 binding.need(view["complete_original_observed_profile"]==profile and all(view[k]==v for k,v in profile.items()) and view["native_first"]==dict(ELF=profile["native"],report=profile["builds"]["native-first"]) and view["native_second"]==dict(ELF=profile["native"],report=profile["builds"]["native-second"]) and view["native_units"]==profile["units"] and view["native_processes"]==profile["units"]+1,"all compatibility accessors derive from the unchanged complete original actual profile")
 rejected=[]
 for name,change in (
  ("source",lambda v:v["source"].update(sha256="0"*64)),
  ("native",lambda v:v["native"].update(sha256="0"*64)),
  ("paired",lambda v:v["paired_report"].update(bytes=v["paired_report"]["bytes"]+1)),
  ("status",lambda v:v.update(status="PENDING_COMPLETE_ACTUAL_COLD_READBACK")),
  ("units",lambda v:v.update(units=v["units"]-1)),
  ("products",lambda v:v.update(products=v["products"]-1)),
  ("scope",lambda v:v.update(numerical_qualification_transferred=True)),
  ("proof",lambda v:v["complete_readback"].update(sha256="0"*64))):
  bad=copy.deepcopy(profile);change(bad)
  try:binding._check_profile(bad)
  except ValueError:rejected.append(name)
  else:raise ValueError("corrupted original execution profile accepted: "+name)
 after={str(x):binding.identity(x) for x in binding.source_paths()};binding.need(before==after,"all complete source inputs unchanged")
 result=dict(schema="heptatorch.f32-tanh-vjp-fma.shared-source-check.v1",status="PASS_COMPLETE_SHARED_SOURCE_ONLY",source=spec["source"],inputs=before,files=len(before),complete_previous_binding_inverse=binding.BINDING_DERIVATION,complete_original_checker_inverses=checker_inverses,complete_original204_sources=len(spec["previous_shared_sources"]),complete_original_root_admission_inverse=root_inverse,unchanged_original_helpers=list(retained),rejected_profile_controls=rejected,all_complete_inputs_unchanged=True,current_physical_cold_admission_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 binding.save(a.output,result);print(json.dumps({k:result[k] for k in ("status","files","rejected_profile_controls","current_physical_cold_admission_executed","native_executed","Torch_executed")}))
if __name__=="__main__":main()
