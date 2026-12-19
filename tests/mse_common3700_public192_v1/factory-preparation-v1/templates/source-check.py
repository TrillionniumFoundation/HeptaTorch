#!/usr/bin/env python3
"""Check the original observer and the exact dedicated-MSE successor."""
from pathlib import Path
import ast,hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
IMAGE_SHA="__ACTUAL_RANK_IMAGE_SHA256__"
OLD_MANIFEST={"bytes":3184,"sha256":"91ff71310ff559e24ba34d44d94136e1da76af451c7220eb8ddee90cab8737c2"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==1,"isolated exact source checker")
 files={}
 for p in HERE.rglob("*"):
  if p.is_dir():continue
  need(p.is_file() and not p.is_symlink() and p.stat().st_nlink==1,"ordinary source package")
  files[str(p.relative_to(HERE))]=p.read_bytes()
 manifest=json.loads(files["native-source-manifest.json"])
 need(set(files)==set(manifest["files"])|{"native-source-manifest.json"} and len(files)==35,"complete successor source census")
 for name,want in manifest["files"].items():
  need(pin(files[name])==want,"whole frozen source "+name)
  if name.endswith(".py"):ast.parse(files[name],filename=name)
 need(pin(files["common_source_admission.py"])=={"bytes":17601,"sha256":"faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852"},"whole unchanged common source helper")
 for name,wanted in (("joint_source_binding.py",{"bytes":5314,"sha256":"1b14216571aef2236f277ce981f7cc0af13d76ea0b28835e13503bfb7afa4fc1"}),
                     ("joint_source_admission.py",{"bytes":16239,"sha256":"3c3e3bfc9ec5b9005ec2e48a21b8ef29a7342b0dafa9fcd12117931d02b700a3"}),
                     ("basis-adam-source-admission.py",{"bytes":8903,"sha256":"e52d0b0e2734d0b193b64af51625bfd9716063392a93ce187631c0777f90113c"})):
  need(pin(files[name])==wanted,"whole joint physical source reader "+name)
 old=files["basis-mse3608/native-source-manifest.json"];need(pin(old)==OLD_MANIFEST,"whole preceding observer manifest")
 basis=HERE/"basis-mse3608";spec=importlib.util.spec_from_file_location("complete_original_MSE_observer",basis/"source_check.py")
 prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior);prior.main()
 inv=json.loads(files["observer-inverses.json"])
 need(inv["previous_manifest"]==OLD_MANIFEST and len(inv["records"])==2,"both complete successor inverses")
 for r in inv["records"]:
  need(r["basis"]=="basis-mse3608/"+r["target"],"exact original file binding")
  prior.inverse(files[r["basis"]],files[r["target"]],r)
 for name in ("public_wire.py","basis-resource.py","cases.json"):
  need(files[name]==files["basis-mse3608/"+name],"entire original wire/resource/cases")
 for name in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):
  need(prior.literal(files["run_native.py"],name)==prior.literal(files["basis-mse3608/run_native.py"],name),"original "+name)
 def function(raw,name):
  lines=raw.decode().splitlines(keepends=True)
  for n in ast.parse(raw).body:
   if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name:return "".join(lines[n.lineno-1:n.end_lineno])
  raise ValueError("missing complete function "+name)
 for name in ("need","pin","read","save","wire","options_words","observe"):
  need(function(files["native.py"],name)==function(files["basis-mse3608/native.py"],name),"unchanged observer body "+name)
 native=prior.literal(files["native.py"],"NATIVE")
 need(prior.literal(files["native.py"],"SOURCE")==SOURCE==manifest["source"] and native==manifest["native"] and native["sha256"]==IMAGE_SHA,"exact source and native binding")
 actual=json.loads(files["actual-cold-admission.json"])
 need(actual["source"]==SOURCE and actual["native"]==native and actual["units"]==32 and actual["products"]==103 and actual["both_full_images_read"] and actual["all_complete_cold_reports_read"],"whole actual paired admission")
 plan=json.loads(files["cases.json"])
 frames=sum(20 if not(c["input"]["requires"] or c["target"]["requires"]) else 30+7*(int(c["input"]["requires"])+int(c["target"]["requires"])) for c in plan["cases"])
 need(plan["expected_case_count"]==192 and len(plan["cases"])==192 and plan["expected_cycle_count"]==288 and plan["expected_snapshot_count"]==1680 and frames==6624,"complete original observation population")
 text=files["native.py"].decode()
 need(not any(s in text for s in ("ptrace","process_vm_readv","/proc/","import torch","import numpy","import ctypes")),"original public protocol")
 print(json.dumps(dict(status="PASS_COMPLETE_COMMON3700_MSE_PUBLIC192_SOURCE_ONLY",files=len(files),whole_file_inverses=8,cases=192,cycles=288,snapshots=1680,frames=6624,source=SOURCE,native=native,all_original_numeric_observation_bodies_unchanged=True,original_resource_and_process_gates_unchanged=True,manifest=pin(files["native-source-manifest.json"]),native_executed=False,numerical_qualification=False),sort_keys=True))
if __name__=="__main__":main()

