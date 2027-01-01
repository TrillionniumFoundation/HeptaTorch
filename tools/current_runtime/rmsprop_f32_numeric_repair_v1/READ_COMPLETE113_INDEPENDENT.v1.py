#!/usr/bin/env python3
"""New read-only admission of completed candidate bytes after preserved resource failure."""
import argparse,copy,hashlib,json,os,resource,signal,time,traceback,types
from pathlib import Path
PREPARE={"bytes":12279,"sha256":"3ac7b2f709b0eff7656b91d3cff5d3d5498071972c4d50394bee945770336705"}
OLD_ENTRY={"bytes":11422,"sha256":"ee404c0bbbaa0725d417dfaf6d7b88f68b42941b814caf5badb3efb80bf2648b"}
NEW_ENTRY={"bytes":11422,"sha256":"5a0775e21e04c3848ca927d4fd9fbc0b344a65a3b0d9622221da116567cc9043"}
NEW_PROFILE={"bytes":140349,"sha256":"d53dc65879f5fa74d082d18713328515264522bf0f235f42487f869e41b89334"}
NEW_RUNTIME={"bytes":15889856,"sha256":"de372dbbb3ab0b1cb195887f28742aab4cc7d2abb6d928b070be6505c4090edd"}
FAILED={"bytes":1713,"sha256":"d9284d740a694c379053d18bdcacd4c1081ffcc59bfc07ef51575f21aaf84e30"}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("parent","candidate","parent_entry","candidate_entry","prepare","frozen","failed_terminal","output"):
  ap.add_argument("--"+name.replace("_","-"),type=Path,required=True)
 a=ap.parse_args();start=time.monotonic();cpu=time.process_time()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 prep=a.prepare.read_bytes()
 if len(prep)!=PREPARE["bytes"]or hashlib.sha256(prep).hexdigest()!=PREPARE["sha256"]:raise ValueError("exact prepare")
 P=types.ModuleType("_original_prepare_helpers");P.__file__=str(a.prepare);exec(compile(prep,str(a.prepare),"exec"),P.__dict__)
 P.need(not a.output.exists(),"new readonly identity");a.output.mkdir(parents=True)
 report={"schema":"heptatorch.rmsprop.denominator.independent-complete113-read.v1","status":"FAIL","original_atomic_preparation_PASS":False,"original_preparation_failure_preserved":True,"source_VM_executed":False,"native_executed":False,"Torch_executed":False,"runtime_qualified":False}
 try:
  old_entry,oev=P.read(a.parent_entry,OLD_ENTRY);new_entry,nev=P.read(a.candidate_entry,NEW_ENTRY)
  failed,ftv=P.read(a.failed_terminal,FAILED);failure=json.loads(failed)
  P.need(failure["exit_code"]==1 and failure["original_resource_gate_pass"] is False,"actual original resource failure")
  E=P.module(old_entry,a.parent_entry,"_original_parent_source");N=P.module(new_entry,a.candidate_entry,"_original_candidate_source")
  P.need(E.EXPECTED_PROFILE==P.PARENT_PROFILE and N.EXPECTED_PROFILE==NEW_PROFILE,"exact profiles")
  c=E.load(a.parent);nc=N.load(a.candidate)
  P.need(len(c["data"])==len(nc["data"])==113 and set(c["data"])==set(nc["data"]),"both whole113 sets")
  controls={n:P.read(a.frozen/n,w)[0]for n,w in P.FROZEN.items()}
  relation=E.parse(controls["COMPLETE_DENOMINATOR_RELATION.json"]);observed=E.parse(controls["COMPONENT_REPORT.json"])
  old=relation["before"].encode();new=relation["after"].encode()
  P.need(observed["status"]=="PASS_ALL34_SIX_INTERMEDIATES_EXACT_FIXED_TORCH","whole actual legal numeric component")
  P.need(P.pin(c["data"][P.RUNTIME])==P.PARENT_RUNTIME and P.pin(nc["data"][P.RUNTIME])==NEW_RUNTIME,"whole aggregate pins")
  P.need(P.replace_once(c["data"][P.RUNTIME],old,new)==nc["data"][P.RUNTIME],"whole aggregate inverse")
  P.need(P.replace_once(c["data"][P.UNIT],old,new)==nc["data"][P.UNIT],"whole unit inverse")
  manifest=E.parse(c["data"][P.MANIFEST]);name="current4543-rmsprop-f32-mkl-denominator-v1"
  manifest["name"]=name;manifest["runtime"]["sha256"]=NEW_RUNTIME["sha256"]
  matches=[x for x in manifest["units"]if x["path"]=="units/integration3941_partition_r40_v1.hepta"]
  P.need(len(matches)==1,"one original unit");matches[0]["sha256"]=P.pin(nc["data"][P.UNIT])["sha256"]
  P.need(P.js(manifest)==nc["data"][P.MANIFEST],"entire manifest inverse")
  profile=copy.deepcopy(c["profile"]);profile["name"]=name
  profile["source_derivation"]={"schema":"heptatorch.rmsprop-f32-fixed-MKL-denominator-source.v1",
   "parent_profile":P.PARENT_PROFILE,"parent_runtime":P.PARENT_RUNTIME,"parent_source_derivation":c["profile"]["source_derivation"],
   "complete_function_relation":P.pin(controls["COMPLETE_DENOMINATOR_RELATION.json"]),"complete_observed_component":P.pin(controls["COMPONENT_REPORT.json"]),
   "generator":PREPARE,"changed_original_functions":["rmsprop_math_denominator"],"new_functions":[],
   "parameter_dtype":"F32","rank_range":[0,64],"scalar_step_dtype":"F32","original14_limits_unchanged":True,
   "all_other4542_functions_unchanged":True,"global_sqrtf_unchanged":True,"existing_Adam_sqrt_provider_unchanged":True,
   "whole_Owner_qualification":False,"native_qualification_inherited":False}
  for key in (P.RUNTIME,P.UNIT,P.MANIFEST):profile["files"][key]=P.pin(nc["data"][key])
  P.need(P.js(profile)==nc["data"]["PROFILE.json"],"entire type-sensitive profile inverse")
  changed={P.RUNTIME,P.UNIT,P.MANIFEST,"PROFILE.json"};unchanged=sorted(set(c["data"])-changed)
  P.need(len(unchanged)==109 and all(c["data"][n]==nc["data"][n]for n in unchanged),"109 whole bytes unchanged")
  oldline=("EXPECTED_PROFILE = "+json.dumps(P.PARENT_PROFILE,separators=(",",":"))+"\n").encode()
  newline=("EXPECTED_PROFILE = "+json.dumps(NEW_PROFILE,separators=(",",":"))+"\n").encode()
  P.need(P.replace_once(old_entry,oldline,newline)==new_entry,"entire entry only profile")
  report["original64_source_gate"]=N.check(nc)
  E.recheck(c);N.recheck(nc)
  for path,expect,prior,version in ((a.parent_entry,OLD_ENTRY,old_entry,oev),(a.candidate_entry,NEW_ENTRY,new_entry,nev),(a.failed_terminal,FAILED,failed,ftv)):
   value,current=P.read(path,expect);P.need(value==prior and current==version,"all control final physical read")
  P.need(a.prepare.read_bytes()==prep and all(P.read(a.frozen/n,w)[0]==controls[n]for n,w in P.FROZEN.items()),"whole frozen final read")
  full={"schema":"heptatorch.rmsprop.denominator.complete-independent-inverses.v1","functions":relation,"parent_runtime":P.PARENT_RUNTIME,"candidate_runtime":NEW_RUNTIME,
    "unit_before":c["data"][P.UNIT].decode(),"unit_after":nc["data"][P.UNIT].decode(),
    "manifest_before":c["data"][P.MANIFEST].decode(),"manifest_after":nc["data"][P.MANIFEST].decode(),
    "profile_before":c["data"]["PROFILE.json"].decode(),"profile_after":nc["data"]["PROFILE.json"].decode(),
    "entry_before":old_entry.decode(),"entry_after":new_entry.decode(),"unchanged_package_members":unchanged,
    "all4543_ABI_unchanged":True,"all4542_other_bodies_equal":True,"unit_imports_exports_unchanged":True,
    "original14_limits":profile["original14_limits"],"actual_original_failed_terminal":failure,"original_atomic_preparation_PASS":False}
  inverse=P.put(a.output/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",P.js(full))
  total=time.process_time()-cpu;wall=time.monotonic()-start;P.need(total<=10 and wall<=15,"original10CPU15wall")
  report.update(status="PASS_NEW_INDEPENDENT_COMPLETE113_ORIGINAL64_SOURCE_ONLY",parent_profile=P.PARENT_PROFILE,profile=NEW_PROFILE,runtime=NEW_RUNTIME,
    source_counts=profile["source_counts"],complete_inverse=inverse,all113_final_physical_rereads=True,original14_limits=profile["original14_limits"],
    parent_input_versions=c["versions"],candidate_input_versions=nc["versions"],observed_CPU_seconds=total,observed_wall_seconds=wall,unchanged_files=109)
 except BaseException as ex:report.update(error={"type":type(ex).__name__,"message":str(ex),"traceback":traceback.format_exc()},observed_CPU_seconds=time.process_time()-cpu,observed_wall_seconds=time.monotonic()-start)
 P.put(a.output/"REPORT.json",P.js(report));print(json.dumps({"status":report["status"],"CPU":report["observed_CPU_seconds"],"wall":report["observed_wall_seconds"],"error":report.get("error")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
