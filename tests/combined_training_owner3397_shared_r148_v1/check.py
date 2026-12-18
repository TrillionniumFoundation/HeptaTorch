#!/usr/bin/env python3
"""Whole source/inverse and explicit observed-profile controls; no native or Torch."""
import argparse,ast,copy,hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated whole source inspection")
 spec=binding.source_spec();before={str(x):binding.identity(x) for x in binding.source_paths()}
 original=binding.native_admission();root_inverse=original.validate_inverse()
 for basis_name,current_name,proof_name in (
  ("basis-binding-wrapper3395.py","binding.py","binding-wrapper-inverse.json"),
  ("basis-check3368.py","basis-check3395.py","original-check3395-derivation.json"),
  ("basis-check3395.py","check.py","check-derivation.json")):
  proof=json.loads(binding.read(HERE/proof_name));basis=binding.read(HERE/basis_name);current_raw=binding.read(HERE/current_name)
  binding.need(binding.derive.pin(basis)==proof["basis"] and binding.derive.pin(current_raw)==proof["derived"],"whole original wrapper and source-check identities")
  restored=current_raw
  for edit in reversed(proof["edits"]):
   before_text,after_text=edit["before"].encode(),edit["after"].encode()
   binding.need(restored.count(after_text)==edit["count"],"whole wrapper or source-check inverse cardinality")
   restored=restored.replace(after_text,before_text)
  binding.need(restored==basis and proof["whole_original_source_inverse"],"every whole original wrapper and source check restored")
 previous=binding.read(HERE/"basis-binding3395.py").decode();current=binding._effective
 def bodies(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
 old,new=bodies(previous),bodies(current)
 retained=("need","sha","identity","read","save","load","arguments","configure","capture_map","native_modules","bind")
 binding.need(all(old[n]==new[n] for n in retained),"all retained original helpers and complete native/Owner-module admission are byte-identical")
 profile=json.loads(binding.read(HERE/"execution-lock.json"));binding._check_profile(profile)
 view=binding.profile(types.SimpleNamespace(execution_lock=HERE/"execution-lock.json",execution_lock_sha256="2d260f508f31a7f3324449019e746fcc3fbc9b5753ef83c2a1fa48cf0468d80b"))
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
 result=dict(schema="heptatorch.combined3397.shared-source-check.r148.v1",status="PASS_COMPLETE_SHARED_SOURCE_ONLY",source=spec["source"],inputs=before,files=len(before),complete_previous_binding_inverse=binding.BINDING_DERIVATION,complete_original_root_admission_inverse=root_inverse,unchanged_original_helpers=list(retained),rejected_profile_controls=rejected,all_complete_inputs_unchanged=True,current_physical_cold_admission_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 binding.save(a.output,result);print(json.dumps({k:result[k] for k in ("status","files","rejected_profile_controls","current_physical_cold_admission_executed","native_executed","Torch_executed")}))
if __name__=="__main__":main()
