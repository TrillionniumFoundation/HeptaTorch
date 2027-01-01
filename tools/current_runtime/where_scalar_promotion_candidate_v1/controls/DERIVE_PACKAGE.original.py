#!/usr/bin/env python3
"""Bind the new source into the original110/113 package and unchanged native entry policy."""
import copy,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
BASE=Path("/tmp/heptatorch-empty-sgd-zero-native-cp156-v1/fixture-repo/runtime/current4483_empty_sgd_zero_strides_native_v1")
ORIGINAL_ENTRY=Path("/tmp/heptatorch-precision-sgd-package-propagation-v1/controls/candidate/ENTRY.py")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(d):return(json.dumps(d,sort_keys=True,indent=2)+"\n").encode()
def fixed(p,n,h):
 b=p.read_bytes();assert pin(b)=={"bytes":n,"sha256":h},str(p);return b
def module(name,path):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(90,90));signal.alarm(120);os.nice(19-os.nice(0))
 entryraw=fixed(ORIGINAL_ENTRY,11421,"20935db543c8eafe3a6e5825d6dc8bb23e00a9a919a8a8a2225f5d6af7c56320")
 oldprofile=fixed(BASE/"PROFILE.json",26534,"bc98e5e293a014633570d8125b4715729844e8bc8557b57f582ca5d2b9f7ca2a");p=json.loads(oldprofile);assert len(p)==17 and len(p["files"])==110
 E=module("fixed_original_sgd_package_entry",ORIGINAL_ENTRY);loaded=E.load(BASE);oldcheck=E.check(loaded)
 assert oldcheck["status"]=="PASS_COMPLETE110_SOURCE_ONLY" and len(loaded["data"])==113
 source_prefix="source82/tools/current_runtime/source/"
 replacement={
 source_prefix+"runtime.hepta":fixed(ROOT/"full64-source/runtime.hepta",15675098,"0151913fa733f93d2b6c40aaa20d94d6e96d6b8fb4e784ca71875151b04665c0"),
 source_prefix+"manifest.json":fixed(ROOT/"full64-source/manifest.json",12359,"656f1b171baedde39e80eec4167f1a4c48b18a77fd313f2345525627795b0586"),
 source_prefix+"units/scan3920v1_12.hepta":fixed(ROOT/"full64-source/units/scan3920v1_12.hepta",527775,"4ebceeb48da34a5b94a64b6e1839705fbf90273c6ad0fee81a1bb0842c22840e")}
 np=copy.deepcopy(p);np["name"]="current4483-where-scalar-promotion-explicit-source-v1"
 for name,b in replacement.items():assert name in np["files"];np["files"][name]=pin(b)
 np["source_counts"]["instructions"]+=3
 np["source_derivation"]={"schema":"heptatorch.where-scalar-promotion.fixed-source-derivation.v1","parent_profile":pin(oldprofile),"parent_source_derivation":p["source_derivation"],"runtime_chain":p["source_derivation"]["runtime_chain"]+[pin(replacement[source_prefix+"runtime.hepta"])],"changed_functions":["u1524_rankn_where_promoted_dtype"],"changed_source_members":sorted(replacement),"unchanged_source_members":107,"complete_core_population":4483,"whole_runtime_and_unit_inverse_required":True,"original14_limits_unchanged":True,"parent_native_qualification_inherited":False,"native_qualification":False,"full_SOURCE_admission":False,"Core_gate_grant_issued":False,"Owner_transaction_qualification":False,"public_scope":"command200 Tensor/Tensor Float(nonzero-rank) with Double(0-d); no Python Scalar or AD implementation claim","fixed_finite_population":{"bytes":27581,"sha256":"960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090"},"source_application_report":{"bytes":85082,"sha256":"444a95b0860e55f6860c87f5bd925e606842348529be2e92e277ab04d4b2cf81"}}
 assert set(np)==set(p) and len(np)==17 and np["runtime_qualified"] is False and np["full_pytorch_rewrite_complete"] is False and np["expected_native_sha256"] is None
 for k in set(p)-{"name","files","source_counts","source_derivation"}:assert p[k]==np[k],k
 profile=enc(np);oldline=b'EXPECTED_PROFILE = {"bytes":26534,"sha256":"bc98e5e293a014633570d8125b4715729844e8bc8557b57f582ca5d2b9f7ca2a"}'
 newline=("EXPECTED_PROFILE = "+json.dumps(pin(profile),separators=(",",":"))).encode()
 assert entryraw.count(oldline)==1;newentry=entryraw.replace(oldline,newline);assert newentry.replace(newline,oldline)==entryraw
 out=ROOT/"native-package";out.mkdir(mode=0o700)
 for name,b in loaded["data"].items():
  body=profile if name=="PROFILE.json" else replacement.get(name,b)
  target=out/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body);assert target.read_bytes()==body
 (out/"ENTRY.py").write_bytes(newentry)
 N=module("fixed_new_where_package_entry",out/"ENTRY.py");newloaded=N.load(out);newcheck=N.check(newloaded)
 assert newcheck["status"]=="PASS_COMPLETE110_SOURCE_ONLY" and len(newloaded["data"])==113
 assert newcheck["source"]["functions"]==oldcheck["source"]["functions"]==4483
 assert newcheck["source"]["blocks"]==oldcheck["source"]["blocks"] and newcheck["source"]["instructions"]==oldcheck["source"]["instructions"]+3
 assert newcheck["source"]["module_dependencies"]==oldcheck["source"]["module_dependencies"] and newcheck["source"]["global_exports"]==oldcheck["source"]["global_exports"]
 changes=[name for name in p["files"] if loaded["data"][name]!=newloaded["data"][name]];assert sorted(changes)==sorted(replacement)
 wrong=[]
 for name,mod,path in [("old_entry_new_profile",E,out),("new_entry_old_profile",N,BASE)]:
  try:mod.load(path)
  except ValueError as err:wrong.append({"name":name,"rejected":True,"type":type(err).__name__,"message":str(err)})
  else:raise AssertionError("cross-profile accepted: "+name)
 E.recheck(loaded);N.recheck(newloaded)
 report={"schema":"heptatorch.where-scalar-promotion.complete113-package.v1","status":"PASS_COMPLETE113_BINDING_FULL64_AND2_CROSS_PROFILE_REFUSALS","old_profile":pin(oldprofile),"new_profile":pin(profile),"old_entry":pin(entryraw),"new_entry":pin(newentry),"source_files":110,"complete_bound_inputs":113,"changed_source_members":changes,"unchanged_source_members":107,"original_builder_and_stack_inspector_unchanged":True,"whole_ENTRY_inverse":True,"ENTRY_edits":[{"old":oldline.decode(),"new":newline.decode()}],"old_check":oldcheck,"new_check":newcheck,"cross_profile_controls":wrong,"native_compiler_linker_or_models_executed":False,"cgroup_qualification":False,"runtime_qualified":False,"full_SOURCE_admission":False,"hard_resource_enforcement_claimed":False,"original4GiB600s_gate":np["original_supervised_gate"],"all14_original_limits":np["original14_limits"],"wall_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,"program":pin(Path(__file__).read_bytes())}
 assert report["wall_seconds"]<=120 and report["cpu_seconds"]<=90
 r=ROOT/"actual/package-v1";r.mkdir();(r/"REPORT.json").write_bytes(enc(report));(r/"OLD_PROFILE.json").write_bytes(oldprofile);(r/"OLD_ENTRY.py").write_bytes(entryraw)
 signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(enc(report)),"profile":pin(profile),"entry":pin(newentry),"wall_seconds":report["wall_seconds"],"cpu_seconds":report["cpu_seconds"]}),flush=True)
if __name__=="__main__":main()
