#!/usr/bin/env python3
"""Read/compile the full literal collector and whole-original inverse; never import Torch."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(ok,msg):
 if not ok:raise ValueError(msg)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def identity(path):
 raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated source-only check")
 a.output.mkdir(parents=True,exist_ok=False)
 pins=json.loads((HERE/"inputs-lock.json").read_bytes())
 before={str(HERE/name):identity(HERE/name) for name in ("cases.py","cases.json","reference.py","collect_reference.py","inputs-lock.json","reference-derivation.json","check_reference.py")}
 for name,digest in pins["inherited_sources"].items():
  pin=identity(ROOT/name);need(pin["sha256"]==digest,"every original full helper and new literal file");before[str(ROOT/name)]=pin
 cases=load(HERE/"cases.py","whole_sgd_saved_literal_cases");rows=cases.cases()
 need(cases.digest(rows)==pins["cases_sha256"] and identity(HERE/"cases.py")["sha256"]==pins["cases_source_sha256"],"whole actual source population identity")
 reference=load(HERE/"reference.py","whole_sgd_saved_reference_source")
 need(reference.DERIVATION["whole_original_reference_inverse"] and reference.scope["DERIVATION"]["entire_original_source_inverse"],"both entire reference inverse levels")
 for name in ("cases.py","reference.py","collect_reference.py","check_reference.py"):
  compile((HERE/name).read_bytes(),str(HERE/name),"exec",dont_inherit=True,optimize=0)
 original_rows=json.loads((ROOT/"tests/unified3131_sgd_saved_v2/cases.json").read_bytes())
 for sample in rows:
  origin=sample["source_geometry"];prior=original_rows[origin["case_index"]]
  need(prior["id"]==origin["case_id"],"full fixed original geometry identity")
  if sample["special_matrix"] is None:need(sample["recipe"]==prior["recipe"],"original eight complete literal geometries")
  else:
   for key in ("shape","strides","offset","storage_words","numel","dtype"):need(sample["recipe"][key]==prior["recipe"][key],"unchanged original vector9 layout")
   words=sample["special_matrix"]
   physical=lambda values:b"".join(int(v,16).to_bytes(8,"little") for v in values).hex()
   need(sample["recipe"]["physical_hex"]==physical(words["leaf_input_u64_hex"])
        and sample["seed_recipes"][0]["physical_hex"]==physical(words["first_seed_u64_hex"]),"all declared special input64 words, not expected results")
 controls=[]
 base=json.loads(json.dumps(rows[0]["recipe"]))
 invalids=[("rank5",dict(base,shape=[1]*5,strides=[1]*5)),("dtype",dict(base,dtype=0)),("negative-offset",dict(base,offset=-1)),("short-raw",dict(base,physical_hex="")),("out-of-storage",dict(base,offset=base["storage_words"])),("negative-stride",dict(base,shape=[1],strides=[-1])),("count257",dict(base,shape=[257],strides=[1],numel=257))]
 for label,recipe in invalids:
  rejected=False
  try:cases._recipe(recipe)
  except ValueError:rejected=True
  need(rejected,"actual source rejection "+label);controls.append(dict(label=label,rejected=True))
 warning_contract=json.loads((HERE/"warning-derivation.json").read_bytes())
 original_warning=(ROOT/warning_contract["original_path"]).read_bytes()
 need(dict(bytes=len(original_warning),sha256=hashlib.sha256(original_warning).hexdigest())==warning_contract["original"],"whole previous warning helper")
 patched=original_warning.decode()
 for old,new,count in warning_contract["edits"]:
  need(patched.count(old)==count,"warning forward cardinality");patched=patched.replace(old,new)
 need(patched.encode()==(HERE/"warning_admission.py").read_bytes(),"whole new warning helper equals explicit source derivative")
 for old,new,count in reversed(warning_contract["edits"]):
  need(patched.count(new)==count,"warning inverse cardinality");patched=patched.replace(new,old)
 need(patched.encode()==original_warning,"whole original warning helper restored")
 reference.warning.lock()
 after={path:identity(path) for path in before};need(before==after,"every full source unchanged")
 report=dict(schema="heptatorch.f64-retained-optimizer.reference-source-check.v1",status="PASS_COMPLETE_REFERENCE_SOURCE_ONLY",counts=cases.COUNTS,inputs_before=before,inputs_after=after,whole_original_derivations=[reference.DERIVATION,reference.scope["DERIVATION"]],Torch_executed=False,native_executed=False,actual_reference_qualification=False,actual_input_rejection_controls=controls)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],sources=len(before),cases=len(rows))),flush=True)
if __name__=="__main__":main()
