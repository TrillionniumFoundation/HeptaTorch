#!/usr/bin/env python3
"""Freeze an explicit972 build reader derived from the complete original C6 reader."""
from pathlib import Path
import argparse,hashlib,importlib.util,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
BUILD="15d1b7a0142e4805fb05625c4b8cac94911745642c94d4f9de0bc35b5e9b9768"
OLD="435d63c7e951827c110df54d999d9ee03fc018948a24f0295392de265c3292b0"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def raw(p):
 p=Path(p);need(p.resolve(strict=True)==p and p.is_file() and not p.is_symlink(),"canonical source input")
 return p.read_bytes()
def dump(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def prepare(a):
 build=a.build_directory.resolve(strict=True);original=a.ancestor_repository.resolve(strict=True)
 manifest=a.source_manifest.resolve(strict=True);fixed=a.parent_source.resolve(strict=True)
 braw=raw(build/"build.json");built=json.loads(braw);mraw=raw(manifest);m=json.loads(mraw)
 need(a.expected_build_sha256==BUILD==sha(braw),"explicit actual972 build SHA256")
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY" and built["objects_reused"] is False
  and built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE
  and built["functions"]==972 and len(built["units"])==21 and len(built["processes"])==22,
  "the actual972 complete cold build")
 need(built["manifest_sha256"]==sha(mraw) and raw(build/"manifest.json")==mraw
  and sha(raw(build/"runtime.hepta"))==SOURCE and sha(raw(build/"heptatorch"))==IMAGE,"complete source/manifest/image bytes")
 original_reader=raw(original/"tools/current_runtime/qualification.py")
 need(sha(original_reader)==OLD,"exact original C6 cold-build reader")
 old_here=original/"tools/current_runtime/canonical933_admission"
 old_profile_raw=raw(old_here/"actual-profile.json");old_profile=json.loads(old_profile_raw)
 need(old_profile["functions"]==933 and old_profile["units"]==17
  and old_profile["source_sha256"]=="54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10",
  "explicit historical933 profile")
 objects={row["name"]:row["object_sha256"] for row in built["units"]}
 need(len(objects)==21 and set(objects)=={row["name"] for row in m["units"]},"all21 actual objects")
 profile=dict(schema="heptatorch.canonical972.actual-cold-build-profile.v1",build_directory=str(build),
 build_sha256=BUILD,source_manifest=str(manifest),manifest_sha256=sha(mraw),source_sha256=SOURCE,
 native_sha256=IMAGE,functions=972,units=21,object_order=[r["name"] for r in built["units"]],
 object_sha256=objects,numerical_qualification_granted=False)
 changes=[
 ("ROOT = Path(__file__).resolve().parents[2]","ROOT = Path(__file__).resolve().parents[3]"),
 ("PROFILE_PATH = Path("+repr(old_profile["source_manifest"])+")","PROFILE_PATH = Path("+repr(str(manifest))+")"),
 ("IMAGE = "+repr(old_profile["native_sha256"]),"IMAGE = "+repr(IMAGE)),
 (repr(dict(sorted(old_profile["object_sha256"].items()))),repr(dict(sorted(objects.items()))))]
 derived=original_reader
 for before,after in changes:
  need(derived.count(before.encode())==1,"one original reader identity anchor")
  derived=derived.replace(before.encode(),after.encode(),1)
 inverse=derived
 for before,after in reversed(changes):
  need(inverse.count(after.encode())==1,"one actual reader inverse anchor")
  inverse=inverse.replace(after.encode(),before.encode(),1)
 need(inverse==original_reader,"whole reader inverse")
 compile(derived,str(HERE/"qualification.py"),"exec")
 proof=dict(schema="heptatorch.canonical972.build-reader-derivation.v1",
 source_qualification_sha256=OLD,derived_qualification_sha256=sha(derived),unique_replacement_sites=4,
 replacements=[dict(before=x,after=y,expected_count=1) for x,y in changes],whole_file_inverse_exact=True,
 original_complete_object_link_stack_process_checks_retained=True,numeric_expected_values_changed=False)
 for name,data in [("qualification-original933.py",original_reader),("qualification.py",derived)]:
  with (HERE/name).open("xb") as f:f.write(data)
 dump(HERE/"actual-profile.json",profile);dump(HERE/"qualification-derivation.json",proof)
 integration=ROOT/"tools/current_runtime/canonical972_integration"
 project=load(integration/"project.py","canonical972_prepare_projection")
 project.input_inventory()
 expected=project.project(raw(fixed));need(expected==raw(build/"runtime.hepta"),"actual build is the complete integrated source")
 source_proof=project.verify(raw(fixed),expected)
 original_inventory=json.loads(raw(old_here/"original-inputs.json"))
 local={}
 for name in ["runtime.py","prepare.py","qualification.py","qualification-original933.py","qualification-derivation.json","actual-profile.json"]:
  data=raw(HERE/name);local[name]=dict(bytes=len(data),sha256=sha(data))
 c=dict(schema="heptatorch.canonical972.actual-admission.v1",source_sha256=SOURCE,native_sha256=IMAGE,
 build_sha256=BUILD,functions=972,units=21,native_execution_performed_by_preparation=False,
 numerical_qualification_transferred=False,original_qualification_sha256=OLD,
 original_runtime_sha256=sha(raw(old_here/"runtime.py")),actual_profile_sha256=sha(raw(HERE/"actual-profile.json")),
 derived_qualification_sha256=sha(derived),qualification_derivation_sha256=sha(raw(HERE/"qualification-derivation.json")),
 ancestor_profile=str(old_here/"actual-profile.json"),ancestor_profile_sha256=sha(old_profile_raw),
 ancestor_runtime=str(old_here/"runtime.py"),ancestor_run_config=str(old_here/"run-config.json"),
 ancestor_run_config_sha256=sha(raw(old_here/"run-config.json")),
 ancestor933_source=str(Path(old_profile["build_directory"])/"runtime.hepta"),
 canonical800_sha256=original_inventory["canonical_source_sha256"],
 fixed858_source=str(fixed),fixed858_sha256=project.FIXED858,
 integration_project_sha256=sha(raw(integration/"project.py")),
 integration_contract_sha256=sha(raw(integration/"source-contract.json")),
 local_inputs=local,complete_source_inverse_verified=source_proof["complete_fixed858_to972_source_chain_verified"])
 need(c["original_runtime_sha256"]=="faada9b76a78d3425960b7efdaea73f5d1757774047b43dfd2b0bc25beee2233","frozen original C6 runtime")
 dump(HERE/"admission-contract.json",c)
 print(json.dumps(dict(status="PREPARED_ACTUAL972_ADMISSION_NATIVE_NOT_RUN",source_sha256=SOURCE,native_sha256=IMAGE,
 functions=972,units=21,reader_sha256=sha(derived),contract_sha256=sha(raw(HERE/"admission-contract.json")),
 complete_reader_inverse=True,numerical_qualification_transferred=False)),flush=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--build-directory",type=Path,required=True);p.add_argument("--expected-build-sha256",required=True)
 p.add_argument("--source-manifest",type=Path,required=True);p.add_argument("--ancestor-repository",type=Path,required=True)
 p.add_argument("--parent-source",type=Path,required=True);prepare(p.parse_args())
if __name__=="__main__":main()
