#!/usr/bin/env python3
"""Seal the original shared-gradient and original24 artifacts without rerunning native or Torch work."""
from pathlib import Path
import hashlib,json,os,stat,sys
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link file: "+str(p))
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete file: "+str(p));return b
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated archive controller")
 os.umask(0o022);control=Path("/data/heptatorch-r128-shared16-complete-archive-controller-v2")
 proof_pins=json.loads("{\"qualification.json\":{\"bytes\":3830,\"sha256\":\"c4fbabb40ea750eaef54e4292e12f93b9bc11a2f94fe2ab58c724ec2e2a9c024\"},\"strict-shared16.json\":{\"bytes\":82784,\"sha256\":\"8589268b9c25b45449ca9cfb595db685ecfc2e93e4f6a5378999f71a3796f83f\"},\"regression24-strict.json\":{\"bytes\":94469,\"sha256\":\"63f2443d678d82dd7f705a31dea3afb711b50a282c8f3878c23425498ba046d2\"},\"complete-terminals.json\":{\"bytes\":38564,\"sha256\":\"0492f07d2afe575b918fd78ae7dac2312ed5afbebd1dee4e3c582779d5f745dd\"},\"archive-launch-unknown-v1.json\":{\"bytes\":4513,\"sha256\":\"19f6e689c81997507d88bf2e4bc4bb8b9bc04ad12e00c168b23f2b86f27067da\"}}")
 proofs={}
 for name,want in proof_pins.items():
  raw=read(control/name);need(pin(raw)==want,"complete frozen Git proof: "+name);proofs[name]=json.loads(raw)
 archive_history=proofs["archive-launch-unknown-v1.json"]
 need(archive_history["historical_execution"]=="UNKNOWN" and archive_history["fence"]["future_original_launch_fenced"] and not archive_history["PASS_credit"],"initial archive launch remains unknown and fenced")
 qualification=proofs["qualification.json"]
 need(qualification["status"]=="PASS_SHARED16_AND_ORIGINAL24_ON_EXACT_3236_IMAGE" and qualification["functions"]==3236,"completed exact3236 scope")
 need(qualification["source"]==dict(bytes=10659424,sha256="5c27228d380057008f0a40e9202bbb089b6dc1953c772a6de351b6332e3e40cf"),"complete source identity")
 need(qualification["native"]==dict(bytes=12091392,sha256="c60265e37e9faf73889fb1eb3444c529830cbb81d20d908a84c11afcabfb8c0b"),"complete native identity")
 roots=qualification["runtime_roots"];root=Path(roots["shared_native"])
 extra_roots=[Path(v) for k,v in roots.items() if k!="shared_native"]
 extra_roots.extend([Path("/data/heptatorch-root-rankn-shared3235-r128-v1"),Path("/data/heptatorch-root-sharedgrad16-native-r128-v1"),Path("/data/heptatorch-root-gradassign24-fixed-r127-v1")])
 unknown=Path("/data/heptatorch-root-shared3236-gradassign24-regression-r128-v1")
 unknown_present=unknown.exists()
 if unknown_present:extra_roots.append(unknown)
 unknown_record=dict(path=str(unknown),present=unknown_present,historical_execution="UNKNOWN",PASS_credit=False)
 if not unknown_present:unknown_record["missing_unknown"]=True
 frozen_unknown=proofs["complete-terminals.json"]["single24_original_unknown"]
 need(frozen_unknown["historical_execution"]=="UNKNOWN" and frozen_unknown["no_PASS_credit"] and frozen_unknown["fence"]["future_original_launch_fenced"],"original unknown launch and fence retained")
 output=Path("/data/HeptaTorch_SharedGradients16_Complete_r128_v1.zip")
 archive=Path("/data/heptatorch-root-unified3227-original48-r126-v2/observer48/archive.py")
 archive_raw=read(archive);need(pin(archive_raw)==dict(bytes=3880,sha256="555fde8fa7066697560a6ad98953d369d8be335e5b0447d5e563f6b07661b128"),"unchanged full original archive implementation")
 for p in (output,output.with_suffix(".manifest.json"),output.with_suffix(".readback.json")):need(not p.exists(),"fresh archive destination")
 for scope in (root,*extra_roots):
  need(scope.is_dir() and not scope.is_symlink(),"existing original scope: "+str(scope))
  need(control!=scope and scope not in control.parents,"archive controller outside every recursive raw scope")
 expected={};origins={};manifests={}
 def add(origin,items):
  need(isinstance(items,dict) and items,"nonempty declared ordinary inputs: "+origin)
  for path,wanted in items.items():
   need(isinstance(path,str) and path.startswith("/") and isinstance(wanted,dict),"absolute pinned ordinary file: "+origin)
   need(isinstance(wanted.get("bytes"),int) and wanted["bytes"]>=0 and isinstance(wanted.get("sha256"),str) and len(wanted["sha256"])==64,"whole input identity: "+path)
   p={k:wanted[k] for k in ("bytes","sha256")};need(path not in expected or expected[path]==p,"consistent input identity: "+path)
   expected[path]=p;origins.setdefault(path,[]).append(origin)
 for name,casecount,status in [("strict-shared16.json",16,"PASS_EXACT_ALL16_SHARED_GRAD_TENSOR_FIELDS"),("regression24-strict.json",24,"PASS_EXACT_ALL24_TENSOR_FIELDS")]:
  p=proofs[name];need(p["status"]==status and p["cases"]==casecount and p["all_inputs_unchanged"] and p["mismatches"]==[],"completed original strict proof: "+name)
  add("Git8dc900ca/"+name+"#inputs",p["inputs"])
 for pair in [Path(roots["paired"]),Path("/data/heptatorch-root-rankn-shared3235-r128-v1")]:
  path=pair/"inputs.json";raw=read(path);manifests[str(path)]=pin(raw);add(str(path),json.loads(raw))
 for fixedroot,count in [(Path(roots["fixed_reference"]),16),(Path("/data/heptatorch-root-gradassign24-fixed-r127-v1"),24)]:
  path=fixedroot/"actual/report.json";raw=read(path);j=json.loads(raw);manifests[str(path)]=pin(raw)
  need(j["cases"]==count and j["private_files"]==17467 and j["official_members"]==12567 and j["entire_before_after_custody_equal"] and j["all_inputs_unchanged"],"original fixed suite full custody")
  for field in ("inputs","fixed_sources"):add(str(path)+"#"+field,j[field])
 checked={}
 for path,want in sorted(expected.items()):
  got=pin(read(path));need(got==want,"whole declared file unchanged: "+path);checked[path]=got
 for path,want in manifests.items():need(pin(read(path))==want,"whole original manifest unchanged")
 includes=sorted({*map(str,extra_roots),*expected,str(archive)})
 plan=dict(schema="heptatorch.sharedgrad16.complete-original-archive-inputs.r128.v2",root=str(root),output=str(output),recursive_extra_roots=list(map(str,extra_roots)),unknown_original_directory=unknown_record,includes=includes,original_archive=dict(path=str(archive),**pin(archive_raw)),input_manifests=manifests,declared_ordinary_inputs=checked,declared_input_origins=origins,qualification_commit="8dc900ca6c986f058a5f8b6e80f7a1cda995aa83",proof_pins=proof_pins,whole_Torch_installation_included=False,business_application_rerun=False,runtime_qualification_transferred=False)
 save(control/"include-plan.json",plan)
 includes.extend(str(control/n) for n in ("controller.py","request.json","include-plan.json",*proof_pins))
 argv=[str(archive),"--root",str(root)]
 for path in includes:argv.extend(["--include",path])
 argv.extend(["--output",str(output)])
 print(json.dumps(dict(phase="all_declared_input_files_verified",files=len(checked),manifests=len(manifests),unknown_original_directory=unknown_record,original_archive=pin(archive_raw)),sort_keys=True),flush=True)
 saved_argv=sys.argv
 try:
  sys.argv=argv;namespace={"__name__":"unchanged_original_physical_archive","__file__":str(archive)}
  exec(compile(archive_raw,str(archive),"exec"),namespace);namespace["main"]()
 finally:sys.argv=saved_argv
 need(read(archive)==archive_raw,"whole original archive program unchanged")
 for path,want in manifests.items():need(pin(read(path))==want,"whole original manifest unchanged after archive")
 for path,want in checked.items():need(pin(read(path))==want,"whole declared file unchanged after archive")
 for name,want in proof_pins.items():need(pin(read(control/name))==want,"whole frozen proof unchanged")
 proofpath=output.with_suffix(".readback.json");raw=read(proofpath);proof=json.loads(raw)
 need(proof["status"]=="PASS_COMPLETE_FINISHED_COHORT_ARCHIVE_READBACK" and proof["independent_verify_original_paths_opened"]==0 and proof["all_CRC_SHA_modes_verified"] and not proof["physical_restore_claimed"] and not proof["runtime_qualified"],"complete original independent readback")
 report=dict(schema="heptatorch.sharedgrad16.complete-original-archive.r128.v2",status="PASS_COMPLETE_RAW_ARCHIVE_AND_ORIGINAL_READBACK",root=str(root),archive=proof["archive"],manifest=proof["manifest"],readback=dict(path=str(proofpath),**pin(raw)),files=proof["files"],logical_bytes=proof["logical_bytes"],declared_ordinary_input_files=len(checked),whole_declared_inputs_unchanged=True,original_archive_program=pin(archive_raw),unknown_original_directory=unknown_record,native_qualification_commit="8dc900ca6c986f058a5f8b6e80f7a1cda995aa83",runtime_qualification_transferred=False,business_application_rerun=False,physical_restore_claimed=False,Library_uploaded=False)
 save(control/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
