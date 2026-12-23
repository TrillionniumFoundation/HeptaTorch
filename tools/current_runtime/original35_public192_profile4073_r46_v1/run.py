#!/usr/bin/env python3
"""Execute original192 plus its complete196-child physical evidence reader."""
import ast, hashlib, importlib.util, json, os, stat, struct, sys, traceback, types
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
C=Path("/home/qq/HeptaTorch-work/r40-original35-joint-admission-resume3-v1/execution-prepared-resume4-v44-f846-complete-control-order/candidate")
P=Path(__file__).resolve().parent
D=R/"build/original35-public192-full4073-r46-v1"
D.mkdir(parents=True,exist_ok=False)
sys.path[:0]=[str(C/"tests/public_f64_logical"),str(C/"tests")]
import common
import native as logical_native
import run736 as original_run
from f64_view import native as view_native, evidence
from f64_view.legacy_binding import StrictInputs
from f64_view.legacy_successors import Successor
sha=lambda b:hashlib.sha256(b).hexdigest()
def require(v,label):
 if not v: raise AssertionError(label)
def physical(p):
 s=p.stat()
 return {n:str(getattr(s,n)) for n in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
class Inputs(common.Inputs):
 def __init__(self):super().__init__();self.physical={}
 def bind(self,path,expected=None):
  p=Path(path).absolute();before=physical(p);raw=super().bind(p,expected);after=physical(p)
  require(before==after,"all nine physical input fields stable while reading")
  key=str(p);require(key not in self.physical or self.physical[key]==after,"all nine physical fields stable across reads: "+key)
  self.physical[key]=after
  return raw
def module(path,name,inputs,package=None):
 raw=inputs.bind(path);m=types.ModuleType(name);m.__file__=str(path);m.__package__=package
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
inputs=Inputs()
state={}
report=dict(schema="heptatorch.original192.current-profile-full.r46.v1",status="RUNNING",
 full_original35_qualified=False,full_pytorch_rewrite_complete=False,
 original_main_code_object_unchanged=True,original_Native_methods_unchanged=True,
 original_reference_admission_function_unchanged=True,Torch_executed_by_this_run=False,
 compiler_executed_by_this_run=False,original_outer_qualifier_process_executed=False,native_attempted=False)
b1=R/"build/native-copy-owned-saved-seed-lifetime-r46-v1"
b2=R/"build/native-copy-owned-saved-seed-lifetime-r46-v1-independent2"
s1=R/"build/source-copy-owned-saved-seed-lifetime-r46-v1"
profile_path=R/"tools/current_runtime/original35_current_profile4073_r46_v1/qualification.py"
refbase=Path("/home/qq/HeptaTorch-work/r40-original35-joint-admission-resume3-v1/original35-complete-final44-resume4-v1/actual/native/references/public-f64-logical192")
viewroot=Path("/home/qq/HeptaTorch-work/r40-original35-joint-admission-resume3-v1/f64-original1124-final44-resume4-v1/actual/native/reference")
args=types.SimpleNamespace(repository=C,build_directory=b1,binary=b1/"heptatorch",
 expected_build_sha256="20676b419b85a3ec17aea0c9e80c0010ac0ea4bcaee281f880a67328cf4bab2e",
 reference=refbase/"public-dtype4-reference192-report.json",
 expected_reference_sha256="fa7e876bad6c7ade4d096bf8819f1d5cbb0482dc8f81388f458c35ab88d44610",
 reference_execution=refbase/"public-dtype4-reference192-execution.public.json",
 expected_execution_sha256="7f236625bae0da2a06109a53682a769d031a5f716b77f24b3434fde44fd4e25c",
 f64_view_reference=viewroot,f64_view_reference_execution=viewroot.with_name("reference-execution"),
 output=D/"native",prepare_only=False)
def current_admit(selected,bound):
 require(selected is args and bound is inputs,"one explicit actual admission context")
 bound.bind(profile_path,"cac5e3cc14f1ab6ad3cac366c7a3a18ec796b1ba5ebdb9fc0e20e7f7c7d2b222")
 profile=module(profile_path,"original192_actual4073_profile",bound)
 built=profile.admit_build(b1,bound.bind,args.expected_build_sha256)
 second=profile.admit_build(b2,bound.bind,"39a986b521286c607898a8a75b17d694acaa7bb4528b71ff32105dde2a49b855")
 require(built["source_sha256"]=="8c4edf3db9c821f5b31fa3911ac2a02325814f1e94849365a3e65b53134d01b0"
   and built["native_sha256"]=="4cd4d40ac4c5decbdf4bad00a5668012c1cd9e2deb2bbf46eb8bb679c188b96e","exact current source/image")
 require(built["functions"]==second["functions"]==4073 and len(built["units"])==len(second["units"])==43,"two complete43-unit builds")
 for u in built["units"]:
  name=u["name"];require(bound.bind(b1/(name+".o"))==bound.bind(b2/(name+".o")),"all43 actual objects equal")
 for name in ("link.request.bin","heptatorch"):
  require(bound.bind(b1/name)==bound.bind(b2/name),"complete cold product equal: "+name)
 prefixes=[str(p)+"/" for p in (s1,b1,b2)]
 cold={p:v for p,v in bound.records.items() if p==str(profile_path) or any(p.startswith(s) for s in prefixes)}
 expected_cold=json.loads(bound.bind(P/"CURRENT_COLD_INPUTS.json","adf83194a1937288fc6ec3f5ad3fe22a6ab465b68bd22266a298a4b39684f585"))
 require(cold==expected_cold and len(cold)==322,"all exact322 pinned physical cold inputs")
 reference,execution=original_run.admit_reference(args,bound)
 view=evidence.read_reference(viewroot,args.f64_view_reference_execution,StrictInputs(bound))
 successor=Successor(view,built,bound,C/"tests/f64_view/legacy_successors.py")
 leaf_package=R/"tools/current_runtime/original35_reference_custody_r46_v1/signed_zero_v2"
 leaf_directory=R/"build/original35-signed-zero-full-custody-v2"
 bound.bind(leaf_package/"reader.py","6f4885367c0adf9dfeb1f775ee2fa23b493d7ef32d4c0dff336f8c5828f4b616")
 bound.bind(leaf_package/"SOURCE_INPUTS.json","48d5ddc8505f1d20039592c73bf1c43c355b612035c206a5c25ee52a22691ac4")
 leaf_reader=module(leaf_package/"reader.py","original192_strict_signed_zero_reader",bound)
 leaf=leaf_reader.read_reference(leaf_directory,bound.bind)
 qualified=json.loads(bound.bind(leaf_directory/"qualified-reference.json","0558abfb6c5618fbdcfe1808964c5f67a038e4efad9aa7cafedd2fe42b5d0dd8"))
 require(leaf==qualified,"entire independently reread strict reference equals frozen actual report")
 proof=leaf["full_custody_proof"]
 require(proof["status"]=="PASS" and all(proof[k] is True for k in (
 "original_eleven_checks_recomputed_from_raw_inputs","full_installation_provenance_verified",
 "complete_official_wheel_archive_verified","independent_official_wheel_member_anchor_verified",
 "complete_installed_raw_snapshot_verified","actual_mapped_torch_cpu_code_verified",
 "all_actual_installed_inputs_unchanged","complete_original_custody_inverse",
 "complete_original_producer_inverse","original_observation_ast_unchanged",
 "original_observation_and_public_observation_equal")),"every original full provenance and source predicate")
 require(proof["installed_wheel_members_verified"]==12567 and proof["installed_wheel_bytes_verified"]==751277549
   and proof["torch_shared_libraries_verified"]==12,"full wheel/library denominator")
 leaf_raw=bound.bind(leaf_directory/"reference/reference.json","68a8c73b023d33038c26f31fed898c39878353563c353e738aea98b02acf8727")
 require(leaf["oracle"]["version"]=="2.15.0+cpu"
   and leaf["oracle"]["git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","actual installed Torch build")
 successor.leaf_factory_reference=leaf
 successor.leaf_factory_reference_sha256=sha(leaf_raw)
 args.f64_view_successor=successor
 args.current_scope_module=module(P/"scope_after.py","f64_view.original192_strict_leaf_scope_r46_v1",bound,"f64_view")
 state.update(built=built,reference=reference,execution=execution,cold_inputs=cold,leaf=leaf)
 report.update(source_sha256=built["source_sha256"],native_sha256=built["native_sha256"],
  two_actual_cold_builds_rechecked=True,all43_object_bytes_equal=True,
  exact_cold_inputs=322,strict_original188_reference_qualified=view["strict_reference_qualified"],
  new_leaf_full_installation_census_reexecuted=True,new_leaf_full_custody_proof=proof)
 return built,reference,execution,cold
def current_scope(selected,wire,folder):
 require(selected is args,"one actual scope context")
 return args.current_scope_module.scope_controls(args,wire,folder,logical_native,args.f64_view_successor)
code=0
try:
 for folder in ("f64_view","numeric_predicates","half_logical","public_f64_logical"):
  for p in sorted((C/"tests"/folder).glob("*.py")):inputs.bind(p)
 for p in sorted(P.iterdir()):
  if p.is_file():inputs.bind(p)
 source_index=json.loads(inputs.bind(P/"SOURCE_INPUTS.json"))
 for path,row in source_index["original_files"].items():
  raw=inputs.bind(path,row["sha256"]);require(len(raw)==row["bytes"],"complete original source")
 for path,row in source_index["derived_files"].items():
  raw=inputs.bind(P/path,row["sha256"]);require(len(raw)==row["bytes"],"complete derived source")
 derivation=json.loads(inputs.bind(P/"DERIVATION.json"))
 for spec in derivation["transitions"]:
  restored=inputs.bind(P/spec["after_file"]).decode()
  for h in reversed(spec["hunks"]):
   require(restored.count(h["after"])==1,"unique complete module inverse")
   restored=restored.replace(h["after"],h["before"],1)
  require(restored.encode()==inputs.bind(spec["original_path"],spec["original_sha256"]),"whole original source restored")
 scope_derivation=json.loads(inputs.bind(R/"tools/current_runtime/original35_public_f64_leaf_factory_r46_v1/scope-v1/DERIVATION.json"))
 scope_restored=inputs.bind(R/"tools/current_runtime/original35_public_f64_leaf_factory_r46_v1/scope-v1/after.py",scope_derivation["after"]["sha256"]).decode()
 for h in reversed(scope_derivation["hunks"]):
  require(scope_restored.count(h["after"])==1,"unique original scope inverse")
  scope_restored=scope_restored.replace(h["after"],h["before"],1)
 require(scope_restored.encode()==inputs.bind(C/"tests/f64_view/legacy_successors.py",scope_derivation["before"]["sha256"]),"complete original scope predecessor restored")
 native_methods={name:getattr(logical_native.Native,name).__code__ for name in ("check","one","create","view","setup","tensor","command","issue","finish")}
 run_globals=dict(original_run.main.__globals__)
 run_globals.update(arguments=lambda:args,common=types.SimpleNamespace(Inputs=lambda:inputs),
                    admit=current_admit,scope_controls=current_scope)
 actual_main=types.FunctionType(original_run.main.__code__,run_globals,original_run.main.__name__,
                               original_run.main.__defaults__,original_run.main.__closure__)
 require(actual_main.__code__ is original_run.main.__code__,"unchanged original main code object")
 report["native_attempted"]=True
 native_code=actual_main()
 report["original_main_exit_code"]=native_code
 require(native_code==0,"original192 actual main failed; original report and partial raw retained")
 qualifier=module(P/"qualifier_after.py","original192_current_readback",inputs)
 readback=qualifier.read_back(args,inputs,state["built"],state["reference"],state["cold_inputs"],args.output)
 require(readback["native_children"]==196 and readback["cases"]==192 and readback["packet_controls"]==18
   and readback["allocation_controls"]==2 and readback["native_boundary_controls"]==2
   and readback["all_native_EOF"] is True and readback["complete_raw_frames_reparsed"] is True
   and readback["full_owner_archives_rechecked"] is True,"complete original196-child readback")
 require(all(getattr(logical_native.Native,name).__code__ is old for name,old in native_methods.items()),"all original Native methods unchanged through execution and replay")
 for mod in list(sys.modules.values()):
  file=getattr(mod,"__file__",None)
  if file:
   p=Path(file)
   if p.suffix==".py" and p.is_relative_to(C):inputs.bind(p)
 report.update(status="PASS_ORIGINAL192_COMPLETE_CURRENT_PROFILE",readback=readback,
  full_original192_qualified=True,original_main_source_sha256=source_index["original_files"][str(C/"tests/public_f64_logical/run736.py")]["sha256"],
  original_qualifier_all_other_functions_unchanged=True,complete_scope_source_inverse=True)
except BaseException as error:
 code=1;report.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
finally:
 errors=inputs.recheck()
 report.update(inputs=inputs.records,input_physical_nine_fields=inputs.physical,
  all_inputs_unchanged=not errors,input_recheck_errors=errors)
 if errors:code=1;report["status"]="FAIL"
 (D/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
summary={k:report.get(k) for k in ("status","full_original192_qualified","source_sha256","native_sha256","original_main_exit_code","error")}
summary["inputs"]=len(inputs.records)
if "readback" in report:summary.update({k:report["readback"][k] for k in ("cases","native_children","frames","total_checks")})
print(json.dumps(summary),flush=True)
sys.exit(code)
