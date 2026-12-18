#!/usr/bin/env python3
"""Finite read-only plan/receipt controls over complete archived inputs; no deployment or source gate."""
import argparse,base64,copy,hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("integration finite controls: "+message)
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(path,name):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def write(path,raw):
 with path.open("xb")as stream:stream.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw,"whole controls output")
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in("modules","basis","parent-report","materializer","replacement-files","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and tuple(sys.version_info[:3])==(3,12,16),"actual isolated exact Python")
 need(not a.output.exists(),"fresh finite-controls output");a.output.mkdir();started=time.monotonic()
 old_raw=(a.basis/"assemble.py").read_bytes()
 need((len(old_raw),sha(old_raw))==(15921,"a1026b95fffb1830d9b1cf13ed56c6c0f4fe5ed86bd62970caa79949018a7c63"),"whole unchanged original assembler before import")
 old=load(a.basis/"assemble.py","original_assembler");f,data,old_records=old.load_inputs();groups,baseline,prior,old_overlap=old.inventory(f,data)
 plan=load(a.modules/"integration_plan.py","integration_plan_under_test")
 receipt=load(a.modules/"integration_receipts.py","integration_receipts_under_test")
 report=dict(schema="heptatorch.noalias-acceptance.integration-plan-and-receipt-controls.v1",status="FAIL_FINITE_INPUT_CONTROLS_ONLY",
  positives=[],refusals=[],actual_deployment_performed=False,source_gates_executed=False,compiler_executed=False,native_executed=False,
  Torch_executed=False,profile_admission_executed=False,original33_executed=False,original35_executed=False,F64_executed=False,
  model_receipts_derive_from_archived_610b_records_only=True)
 fixed={a.parent_report:(3991427,"e615eb5625b50fbc4ec83a6219a7ee1485616c9454e127c8c2560de4ea8a92d2"),
  a.materializer:(222805,"f0496126f442a0a910dd2c0ddb29ae150ca2dd4c824fdf9688f753108c8f451b"),
  a.replacement_files:(158296,"56adeeec42e7712f4ccde8bbffbbe0a18cd3004f9b5bdc335c43f525cd67261a")}
 bound={}
 for path,pin in fixed.items():
  raw,physical=f.stable(path);need((len(raw),sha(raw))==pin,"complete fixed actual control basis")
  bound[str(path)]=dict(raw=raw,physical=physical)
 for path in(a.modules/"integration_plan.py",a.modules/"integration_receipts.py",a.modules/"deploy_integration_v2.py",Path(__file__).resolve()):
  raw,physical=f.stable(path);bound[str(path)]=dict(raw=raw,physical=physical)
 for name in("assemble.py",*data):
  path=a.basis/name;raw,physical=f.stable(path)
  need(raw==(old_raw if name=="assemble.py"else data[name]),"all seven whole original sources and manifests")
  if name!="assemble.py":need(physical==old_records[name]["physical"],"original reader physical inputs unchanged")
  bound[str(path)]=dict(raw=raw,physical=physical)
 try:
  parent=plan.parse(bound[str(a.parent_report)]["raw"]);components=plan.parse(data["components-manifest.json"])
  materializer=plan.parse(bound[str(a.materializer)]["raw"]);old_envelope=plan.parse(bound[str(a.replacement_files)]["raw"])
  envelope=dict(schema="heptatorch.noalias-acceptance.integration-replacement-bytes.v1",
   files=[dict(row,source_commit=old_envelope["commit"],source_path=row["path"])for row in old_envelope["files"]])
  new_groups={**groups,"materializer":{row["path"]:row for row in materializer}};desired={};overlaps=[]
  for role,rows in new_groups.items():
   for name,pin in rows.items():
    normalized=plan.pin(pin)
    if name in desired:
     need(plan.pin(desired[name])==normalized,"fixed observed basis overlap");desired[name]["origins"].append(role);overlaps.append(dict(path=name,role=role))
    else:desired[name]=dict(normalized,origins=[role])
  expected=dict(schema="heptatorch.noalias-acceptance.integration-update-plan.v1",source_sha256=plan.SOURCE,
   changed_paths=sorted(n for n in baseline if plan.pin(baseline[n])!=plan.pin(desired[n])),
   added_paths=sorted(set(desired)-set(baseline)),files_count=len(desired),files_bytes=sum(r["bytes"]for r in desired.values()),
   role_counts={role:len(rows)for role,rows in new_groups.items()},overlapping_origins=overlaps)
  args=[groups,parent,components,materializer,envelope,expected]
  got=plan.construct(*args)
  need((got["files_count"],got["files_bytes"],len(got["changed_paths"]),len(got["added_paths"]))==(2911,75820020,2,4),
   "complete observed ae240 input delta")
  report["positives"].append(dict(name="complete_original2907_plus_fixed_ae240_six",files=2911,bytes=75820020,changed=2,added=4,
   exact_old_source_inputs_preserved=True,actual_new_deployment_claimed=False))
  def reject(name,call):
   try:call()
   except (ValueError,KeyError,TypeError,AssertionError)as error:
    report["refusals"].append(dict(name=name,error_type=type(error).__name__,error=str(error)));return
   raise AssertionError("control unexpectedly accepted: "+name)
  def mutation(name,change):
   current=copy.deepcopy(args);change(current);reject(name,lambda:plan.construct(*current))
  first=sorted(groups["foundation"])[0];component_name=components["files"][0]["path"]
  mutation("original_foundation_omission",lambda c:c[0]["foundation"].pop(first))
  mutation("actual_parent_whole_body_mismatch",lambda c:c[1]["files"][0].__setitem__("sha256","0"*64))
  mutation("actual_parent_mode_mismatch",lambda c:c[1]["files"][0].__setitem__("mode",0o755))
  mutation("actual_parent_path_mismatch",lambda c:c[1]["files"][0].__setitem__("path","/other/"+c[1]["files"][0]["relative"]))
  mutation("actual_parent_numerical_scope_claim",lambda c:c[1].__setitem__("F64_executed",True))
  mutation("wrong_component_source",lambda c:c[2].__setitem__("source_sha256","0"*64))
  mutation("component_cold_qualification_claim",lambda c:c[2].__setitem__("actual_cold_receipts_included",True))
  mutation("component_original_path_omission",lambda c:c[2]["files"].pop())
  mutation("materializer_original_path_omission",lambda c:c[3].pop())
  mutation("duplicate_complete_materializer_path",lambda c:c[3].append(copy.deepcopy(c[3][0])))
  mutation("materializer_original_mode_changed",lambda c:c[3][0].__setitem__("mode",0o755))
  shared=next(i for i,r in enumerate(materializer)if r["path"]in groups["components"])
  mutation("overlap_source_disagreement",lambda c:c[3][shared].__setitem__("sha256","0"*64))
  mutation("whole_delta_omission",lambda c:c[5]["changed_paths"].pop())
  mutation("whole_file_count_changed",lambda c:c[5].__setitem__("files_count",2910))
  mutation("whole_byte_count_changed",lambda c:c[5].__setitem__("files_bytes",75820019))
  mutation("overlap_population_omission",lambda c:c[5]["overlapping_origins"].pop())
  mutation("missing_replacement_bytes",lambda c:c[4]["files"].pop())
  mutation("duplicate_replacement_body",lambda c:c[4]["files"].append(copy.deepcopy(c[4]["files"][0])))
  mutation("replacement_body_corrupted",lambda c:c[4]["files"][0].__setitem__("base64",base64.b64encode(b"incorrect").decode()))
  mutation("replacement_immutable_ref_corrupted",lambda c:c[4]["files"][0].__setitem__("source_commit","main"))
  mutation("replacement_wrong_original_git_path",lambda c:c[4]["files"][0].__setitem__("source_path","other.py"))
  reject("ordinary_member_rejects_git_metadata",lambda:plan.relative(".git/config"))
  reject("ordinary_member_rejects_parent_escape",lambda:plan.relative("../source.py"))
  reject("duplicate_JSON_member",lambda:plan.parse('{"files":1,"files":2}'))
  reject("nonfinite_JSON_constant",lambda:plan.parse('{"files":NaN}'))
  records={r["relative"]:dict(path=r["path"],bytes=r["bytes"],sha256=r["sha256"],git_blob_sha1=r["git_blob_sha1"],
   mode=r["mode"],physical_identity=r["physical"],origins=r["origins"])for r in parent["files"]}
  model=dict(schema=receipt.MANIFEST_SCHEMA,source_sha256=plan.SOURCE,repository=parent["repository"],
   files_count=2907,files_bytes=75748810,census=parent["complete_census"],files=records)
  raw=encoded(model);model_path=a.output/"archived-parent-manifest-model.json";write(model_path,raw)
  body,physical=f.stable(model_path)
  model_record=dict(path=str(model_path),bytes=len(body),sha256=sha(body),git_blob_sha1=git(body),mode=0o644,physical_identity=physical)
  subset=dict(schema=receipt.DEPLOYMENT_SCHEMA,status=receipt.DEPLOYMENT_STATUS,repository=parent["repository"],
   source_sha256=plan.SOURCE,original_components=components,complete_manifest_sha256=sha(data["components-manifest.json"]),
   files_count=209,files_bytes=6170795,deployed_components={n:receipt.file_record(records[n])for n in groups["components"]},
   integration_manifest=model_record,integration_repository_files=2907,integration_repository_bytes=75748810,
   complete_integration_census=parent["complete_census"],**{k:True for k in receipt.TRUE_FIELDS},**{k:False for k in receipt.FALSE_FIELDS})
  receipt.validate_subset(subset,data["components-manifest.json"],raw,model_record)
  report["positives"].append(dict(name="complete_archived2907_to209_subset_record_relation",actual_deployment_claimed=False))
  def subset_mutation(name,change):
   current=copy.deepcopy(subset);change(current)
   reject(name,lambda:receipt.validate_subset(current,data["components-manifest.json"],raw,model_record))
  subset_mutation("subset_missing_component_record",lambda v:v["deployed_components"].pop(component_name))
  subset_mutation("subset_wrong_recorded_physical_identity",lambda v:v["deployed_components"][component_name]["physical_identity"].__setitem__("st_ino",1))
  subset_mutation("subset_wrong_file_SHA",lambda v:v["deployed_components"][component_name].__setitem__("sha256","0"*64))
  subset_mutation("subset_wrong_actual_path",lambda v:v["deployed_components"][component_name].__setitem__("path","/other.py"))
  subset_mutation("subset_wrong_recorded_mode",lambda v:v["deployed_components"][component_name].__setitem__("mode",0o755))
  subset_mutation("subset_claims_whole_repository_population",lambda v:v.__setitem__("exact_deployed_population",True))
  subset_mutation("subset_wrong_integration_count",lambda v:v.__setitem__("integration_repository_files",2906))
  subset_mutation("subset_wrong_integration_census",lambda v:v["complete_integration_census"].__setitem__("directories",312))
  subset_mutation("subset_wrong_manifest_physical_identity",lambda v:v["integration_manifest"]["physical_identity"].__setitem__("st_mtime_ns",1))
  subset_mutation("subset_numerical_qualification_claim",lambda v:v.__setitem__("original35_numerically_qualified",True))
  altered=copy.deepcopy(model);altered["files"][component_name]["physical_identity"]["st_mtime_ns"]=float(altered["files"][component_name]["physical_identity"]["st_mtime_ns"])
  reject("manifest_rejects_rounded_physical_timestamp",lambda:receipt.validate_manifest(altered))
  altered=copy.deepcopy(model);names=sorted(altered["files"]);altered["files"][names[1]]["physical_identity"]["st_ino"]=altered["files"][names[0]]["physical_identity"]["st_ino"]
  reject("manifest_rejects_duplicate_file_entity",lambda:receipt.validate_manifest(altered))
  for path,row in bound.items():need(f.stable(Path(path))==(row["raw"],row["physical"]),"every complete fixed control input unchanged")
  need(len(report["positives"])==2 and len(report["refusals"])==37,"all explicit finite controls executed")
  report.update(status="PASS_FINITE_INPUT_CONTROLS_ONLY",elapsed_seconds=time.monotonic()-started,
   complete_inputs={path:dict(bytes=len(row["raw"]),sha256=sha(row["raw"]),git_blob_sha1=git(row["raw"]),physical_identity=row["physical"])
    for path,row in bound.items()})
 except BaseException:report["error"]=traceback.format_exc()
 write(a.output/"report.json",encoded(report));print(json.dumps(dict(status=report["status"],positives=len(report["positives"]),
  refusals=len(report["refusals"]),actual_deployment_performed=False,source_gates_executed=False),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_FINITE_INPUT_CONTROLS_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
