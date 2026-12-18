#!/usr/bin/env python3
"""Prepare the entire fixed2923-file deployment payload without deploying or executing project gates."""
import argparse,base64,gzip,hashlib,json,re,sys,types
from pathlib import Path
SOURCE="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
CODE_PINS={
 "deploy_integration_v2.py":(17871,"daca7a7c84325318ad5491d7b04b4023c5601e6e12e5185f7acd964e0c7e0d0a"),
 "integration_plan.py":(7084,"9e781b73722f319ee67034ff6d6427e326e081cca920ec6d148b8be87b8e0d2e"),
 "integration_receipts.py":(7499,"fcb14612fa856fe61182593f97179c1c8cd6796635126c9b7ac4fab601781a12")}
def need(ok,message):
 if not ok:raise ValueError("complete integration payload: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=0o644)
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(path,raw,name):
 value=types.ModuleType(name);value.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in("basis","modules","parent-report","components","materializer","replacements","output"):
  p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--materializer-commit",required=True);p.add_argument("--desktop-output",required=True)
 a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16),
  "actual asserted exact CPython3.12.16")
 need(re.fullmatch("[0-9a-f]{40}",a.materializer_commit)is not None,"immutable final materializer publication")
 assembler_raw=(a.basis/"assemble.py").read_bytes()
 need((len(assembler_raw),sha(assembler_raw))==(15921,"a1026b95fffb1830d9b1cf13ed56c6c0f4fe5ed86bd62970caa79949018a7c63"),
  "whole unchanged original assembler")
 old=module(a.basis/"assemble.py",assembler_raw,"fixed_old_assembler")
 f,data,old_records=old.load_inputs();groups,baseline,prior,old_overlaps=old.inventory(f,data)
 inputs={};observed={}
 def bind(path):
  raw,physical=f.stable(path);observed[str(path)]=dict(raw=raw,physical=physical);return raw
 for name,expected in CODE_PINS.items():
  raw=bind(a.modules/name);need((len(raw),sha(raw))==expected,"whole published input-deployment code");inputs[name]=raw
 plan=module(a.modules/"integration_plan.py",inputs["integration_plan.py"],"fixed_integration_plan")
 parent_raw=bind(a.parent_report);components_raw=bind(a.components);materializer_raw=bind(a.materializer)
 need((len(parent_raw),sha(parent_raw))==(3991427,"e615eb5625b50fbc4ec83a6219a7ee1485616c9454e127c8c2560de4ea8a92d2"),"complete actual610b original")
 need((len(components_raw),sha(components_raw))==(84019,"67dd15bf0a4912ae8b71ec99613e1d4f6f90cac18abdb82eba2b24a17d0c18ea"),"complete published215 component manifest")
 need((len(materializer_raw),sha(materializer_raw))==(226352,"362fe24c6c95ae4415eb75c5c7e1a57b6ba212af5bd34b87229025e1b14230c4"),"complete final512 materializer manifest")
 parent=plan.parse(parent_raw);components=plan.parse(components_raw);materializer=plan.parse(materializer_raw)
 replacement_raw=bind(a.replacements);envelope=plan.parse(replacement_raw)
 new_groups={**groups,"components":plan.rows(components["files"]),"materializer":plan.rows(materializer)}
 desired={};overlaps=[]
 for role,rows in new_groups.items():
  for name,row in rows.items():
   normalized=plan.pin(row)
   if name in desired:
    need(plan.pin(desired[name])==normalized,"all complete overlapping source inputs agree")
    desired[name]["origins"].append(role);overlaps.append(dict(path=name,role=role))
   else:desired[name]=dict(normalized,origins=[role])
 expected=dict(schema="heptatorch.noalias-acceptance.integration-update-plan.v1",source_sha256=SOURCE,
  changed_paths=sorted(n for n in baseline if plan.pin(baseline[n])!=plan.pin(desired[n])),
  added_paths=sorted(set(desired)-set(baseline)),files_count=len(desired),files_bytes=sum(r["bytes"]for r in desired.values()),
  role_counts={role:len(rows)for role,rows in new_groups.items()},overlapping_origins=overlaps)
 need((expected["files_count"],expected["files_bytes"],len(expected["changed_paths"]),len(expected["added_paths"]),len(overlaps))==(2923,76056793,4,16,17),
  "exact original populations plus complete new source layers")
 selected=plan.construct(groups,parent,components,materializer,envelope,expected)
 for row in envelope["files"]:
  name=row["path"]
  source_ref=("a09bba87b7356dea6bbbda0c9048ad70c465fe36"if name=="tools/current_runtime/f64_factory3485_noalias_profile_v1/profile.py"
   else"f7472b0173545bbf411371a722de9e89475b5e7c"if name.startswith("tools/current_runtime/portable_f64_factory3485_noalias_pair_v2/")
   else a.materializer_commit)
  need(row["source_commit"]==source_ref and row["source_path"]==name,"every whole actual source publication and role")
 for name in("assemble.py",*data):
  raw=bind(a.basis/name);need(raw==(assembler_raw if name=="assemble.py"else data[name]),"all seven fixed original bodies")
  if name!="assemble.py":need(observed[str(a.basis/name)]["physical"]==old_records[name]["physical"],"all original inventory identities")
  inputs["basis/"+name]=raw
 inputs.update({"new-components-manifest.json":components_raw,"new-materializer-files.json":materializer_raw,
  "replacement-files.json":replacement_raw,"update-plan.json":encoded(expected)})
 need(len(inputs)==14,"complete14 source and plan inputs")
 request=dict(schema="heptatorch.noalias-acceptance.integration-deployment-inputs.v1",source_sha256=SOURCE,
  output=a.desktop_output,files={name:pin(raw)for name,raw in sorted(inputs.items())if name!="deploy_integration_v2.py"},
  complete_materializer_commit=a.materializer_commit,source_publications=dict(
   deployment_code="d00edbf65dc36562ea677b73a32a8907cde24a52",original_assembly_inputs="4eb3f43a4e80851b587f491ffb538474fff39b9d",
   actual_parent_report="8f06fd698540e235000c5d2752cf19475dab3dd7",component_manifest="d00edbf65dc36562ea677b73a32a8907cde24a52",
   profile="a09bba87b7356dea6bbbda0c9048ad70c465fe36",pair_reader="f7472b0173545bbf411371a722de9e89475b5e7c",
   materializer=a.materializer_commit))
 inputs["deployment-inputs.json"]=encoded(request)
 need(len(inputs)==15 and len(request["files"])==13,"all15 exact staged runtime inputs")
 root=a.output.absolute();need(root.parent.resolve(strict=True)==root.parent and not root.exists()and not root.is_symlink(),"fresh payload preparation root")
 root.mkdir()
 for name,raw in sorted(inputs.items()):f.put(root/"program"/name,raw)
 payload=encoded(dict(schema="heptatorch.noalias-acceptance.complete-integration-deployment-payload.v1",
  files=[dict(name=name,**pin(raw),base64=base64.b64encode(raw).decode())for name,raw in sorted(inputs.items())]))
 packed=gzip.compress(payload,mtime=0);need(gzip.decompress(packed)==payload,"whole prepared gzip CRC and EOF")
 f.put(root/"integration-v2-payload.json.gz",packed)
 index=dict(schema="heptatorch.noalias-acceptance.complete-integration-payload-index.v1",
  complete_payload=pin(packed),complete_raw_payload=pin(payload),request=pin(inputs["deployment-inputs.json"]),
  files={name:pin(raw)for name,raw in sorted(inputs.items())},files_count=15,complete_program_bytes=sum(map(len,inputs.values())),
  source_sha256=SOURCE,expected_integration=expected,materializer_commit=a.materializer_commit,desktop_output=a.desktop_output)
 f.dump(root/"integration-v2-payload-index.json",index)
 for path,row in observed.items():need(f.stable(Path(path))==(row["raw"],row["physical"]),"every complete preparation input unchanged")
 for name,raw in inputs.items():need(f.stable(root/"program"/name)[0]==raw,"every entire staged body read back")
 report=dict(schema="heptatorch.noalias-acceptance.complete-integration-payload-preparation.v1",
  status="PASS_COMPLETE_FIXED_INTEGRATION_PAYLOAD_PREPARED_ONLY",input_records={
   path:dict(**pin(row["raw"]),physical_identity=row["physical"])for path,row in observed.items()},
  request=pin(inputs["deployment-inputs.json"]),complete_payload=pin(packed),complete_raw_payload=pin(payload),
  complete_program_files=15,complete_program_bytes=sum(map(len,inputs.values())),expected_integration=expected,
  original_parent_report=pin(parent_raw),components_manifest=pin(components_raw),materializer_manifest=pin(materializer_raw),
  replacements=pin(replacement_raw),materializer_commit=a.materializer_commit,
  actual_deployment_performed=False,profile_admission_executed=False,source_gates_executed=False,
  compiler_executed=False,native_executed=False,Torch_executed=False,original33_executed=False,F64_executed=False,original35_executed=False)
 f.dump(root/"report.json",report)
 print(json.dumps(dict(status=report["status"],request=report["request"],payload=report["complete_payload"],
  expected_files=2923,expected_bytes=76056793,source_gates_executed=False,actual_deployment_performed=False),sort_keys=True))
if __name__=="__main__":main()
