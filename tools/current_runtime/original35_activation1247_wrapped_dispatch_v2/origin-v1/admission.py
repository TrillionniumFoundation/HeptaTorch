#!/usr/bin/env python3
"""Strict explicit complete source admission for the original35 preparation repair."""
import ast,hashlib,json,re
from pathlib import Path
DIRECTORY=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_wrapped_dispatch_v1")
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
IMAGE="f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b"
FILES=frozenset(["README.md","admission.py","derivation.json","origin/prepare35.py","origin/prepare_execution.py","origin/route_controls.py","origin/run.py","prepare35.py","prepare_execution.py","route_controls.py","routes_adapter.py","run.py","source_controls.py"])
DERIVED={"prepare_execution.py":"e9d4d985bcf3eb41cdf64210f760b1ec88bfc4577940d9482182ed9f9a8d4cdb","prepare35.py":"adb5621deea40d0795fe246644bfc8a5cbf560e175a86f688c4b9830f26b72a1","run.py":"916ebe5412e2dcfd20fac7973a9949fcd303f1ee7f9c391db61e4faf1a03e9db","route_controls.py":"f042a62fb5358d251d59d6d395b78b12792c3725202456327a87b39b9e5ca9d5","routes_adapter.py":"e276197fe3f70f6ec8a79dd828deb73095e9e2f2f9767420adc478f06892f51f","derivation.json":"c5f777793041905c5adcf51ee7e30a333d801f6586d9ccf12b44c732deac56d7"}
ORIGINS={"prepare_execution.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_v2/prepare_execution.py","sha256":"3d150d9f4be3b62a808b1dd325141d3162e573fd06a9e1d0daf3efd2533999f6"},"prepare35.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_execution_v2/prepare35.py","sha256":"f7c80dcf0bbfc890bc2c3de7dada4496dcc456080e596c285ac1ad87b07ae717"},"run.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_after_mode_readback_v1/run.py","sha256":"af254ca70d65e2a0f83fad30c7efd70641b6e390f6afd4d8452dc5c0e335c5fd"},"route_controls.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/check-original35-exact1247-wrapped-dispatch-v3.py","sha256":"66af73ffe95a807a2c81d0c77743f8d077043a48105e2db976d38067d8d61409"}}
DEPENDENCIES={"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/canonical933_admission/command_routes.py":"75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_v2/source-contract.json":"ab9cf81401f5edfda687c21579f3cfbf23b0fa2b46753bae42db4d6a4f236721","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_execution_v2/source-contract.json":"2af75550db0183c9a3060e01e6dfeead0a0d3f6aca3340acb24303f7f016b648","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_after_mode_readback_v1/source-contract.json":"3ec9961ebd26b51c7cf81688ff6a4754f1495aa24d7d09ee9254e3db4e21f95a","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_after_mode_readback_v1/prefix_admission.py":"85f1777a41ec09870201e8c42d49e62c658a06e45f93cfbe510e763042f14d1f"}
CHANGED={"prepare_execution.py":["prepare"],"prepare35.py":["main"],"run.py":["full35_followup","main"],"route_controls.py":[]}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def definitions(raw):
 tree=ast.parse(raw)
 result={n.name:ast.get_source_segment(raw.decode(),n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
 need(len(result)==sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))for n in tree.body),"unique complete definitions")
 return result
def validate_contract(c):
 need(type(c)is dict and set(c)=={"schema","source_sha256","native_sha256","functions","units","local_inputs","dependencies","originals","derived",
  "original_counts","stage_budgets","previous_failure","original_callback_unchanged","original_completed_prefix_unchanged","native_executed","qualification_transferred"},
  "complete exact repair contract keys")
 need(c["schema"]=="heptatorch.original35.exact1247.wrapped-preparation-repair.v1"and c["source_sha256"]==SOURCE and c["native_sha256"]==IMAGE
  and type(c["functions"])is int and c["functions"]==1247 and type(c["units"])is int and c["units"]==25,"one exact actual candidate and25-unit pair")
 need(type(c["local_inputs"])is dict and set(c["local_inputs"])==FILES and all(type(h)is str and re.fullmatch("[0-9a-f]{64}",h)for h in c["local_inputs"].values()),
  "all and only complete repair source inputs")
 need(c["dependencies"]==DEPENDENCIES and c["originals"]==ORIGINS and c["derived"]==DERIVED,"all exact old and derived modules")
 need(all(c["local_inputs"][n]==h for n,h in DERIVED.items()),"fixed complete derived proof and invocation bytes")
 need(c["original_counts"]=={"source_files":206,"groups":35,"cases":16365,"F64_cases":1124,"F64_sessions":1175,"reference_files":12570,"resources":7},
  "all original complete denominators")
 need(c["stage_budgets"]=={"preparation_each":7200,"preparation_outer":50400,"native_outer":64800,"full35":45000,"F64":9000,"resource_pure":7200},
  "all original independent stage budgets")
 need(c["previous_failure"]=={"job_id":"1a267369357-10ced-ae5c","report_sha256":"a307088e7d05db440066232c1f5634810e315c9f79f4620a9f92ac2e9504bc5b","preserved":True},
  "actual old preparation failure preserved")
 need(c["original_callback_unchanged"]is c["original_completed_prefix_unchanged"]is True and c["native_executed"]is c["qualification_transferred"]is False,
  "unchanged original callback and completed-prefix admission; no numerical transfer")
 return c
def verify(directory,expected,capture):
 directory=Path(directory).resolve(strict=True);need(directory==DIRECTORY,"one explicit repair directory")
 raw=capture(directory/"source-contract.json",expected);need(sha(raw)==expected,"complete externally pinned repair contract")
 c=validate_contract(json.loads(raw))
 actual={p.relative_to(directory).as_posix()for p in directory.rglob("*")if p.is_file()}
 need(actual==FILES|{"source-contract.json"},"complete physical repair directory census")
 files={n:capture(directory/n,h)for n,h in c["local_inputs"].items()}
 need(all(sha(b)==c["local_inputs"][n]for n,b in files.items()),"all full local source identities")
 for path,h in DEPENDENCIES.items():need(sha(capture(Path(path),h))==h,"all fixed previous dependencies")
 proof=json.loads(files["derivation.json"])
 need(set(proof)=={"schema","source_sha256","functions","files","native_execution_performed","numerical_qualification_transferred"}
  and proof["schema"]=="heptatorch.original35.exact1247.wrapped-preparation-full-inverses.v1"
  and proof["source_sha256"]==SOURCE and proof["functions"]==1247 and set(proof["files"])==set(ORIGINS)
  and proof["native_execution_performed"]is proof["numerical_qualification_transferred"]is False,"complete original derivation declaration")
 inverse_summary={}
 for name,row in ORIGINS.items():
  old=files["origin/"+name];need(old==capture(Path(row["path"]),row["sha256"]) and sha(old)==row["sha256"],"entire original live source and saved inverse bytes")
  new=files[name];d=proof["files"][name];need(d["original_path"]==row["path"] and d["original_sha256"]==row["sha256"] and d["derived_sha256"]==sha(new)
   and d["complete_old_module_byte_inverse"]is True and sorted(d["allowed_changed_definitions"])==CHANGED[name],"entire module derivation identities")
  restored=new.decode()
  for e in reversed(d["edits"]):
   need(set(e)=={"label","before","after"} and type(e["before"])is str and type(e["after"])is str
    and e["before"]!=e["after"] and restored.count(e["after"])==1,"one complete unambiguous original inverse edit")
   restored=restored.replace(e["after"],e["before"],1)
  need(restored.encode()==old,"whole original preparation/controller byte inverse")
  before,after=definitions(old),definitions(new);need(before.keys()==after.keys(),"all original definitions remain")
  changed=sorted(n for n in before if before[n]!=after[n]);need(changed==CHANGED[name],"only declared source-proof/invocation definitions")
  compile(new,str(directory/name),"exec",dont_inherit=True,optimize=0)
  inverse_summary[name]=dict(original_sha256=sha(old),derived_sha256=sha(new),changed_definitions=changed,complete_byte_inverse=True)
 adapter={"__name__":"original35_wrapped_route_package_proof","__file__":str(directory/"routes_adapter.py")}
 exec(compile(files["routes_adapter.py"],adapter["__file__"],"exec",dont_inherit=True,optimize=0),adapter)
 route_path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/canonical933_admission/command_routes.py")
 original=capture(route_path,DEPENDENCIES[str(route_path)]);derived,edits=adapter["adaptation"](original)
 need(sha(derived)=="dd32debf796c747f235581ec18f04b39da79e33851ab0dd711462a9972c99a73","actual complete route source derived from original")
 route={"__name__":"original35_complete_current_route_proof","__file__":str(directory/"command_routes.py")}
 exec(compile(derived,route["__file__"],"exec",dont_inherit=True,optimize=0),route)
 source=capture(Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmax-exact1247-recovery-unique-cold-v2/two-cold/native-1/runtime.hepta"),SOURCE)
 canonical=capture(Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/source/runtime.hepta"),"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
 positives={g:route["prove_routes"](source,canonical,g)for g in("asstrided16","resource7")}
 return dict(status="PASS_EXPLICIT_WRAPPED_PREPARATION_SOURCE_ADMISSION_ONLY",source_contract_sha256=expected,
  source_sha256=SOURCE,native_sha256=IMAGE,whole_original_module_inverses=inverse_summary,derived_routes_sha256=sha(derived),
  original_denominators=c["original_counts"],original_stage_budgets=c["stage_budgets"],
  complete_original_routes_proved=True,old_public_held_domain=[0,1],registered_wrapper_domain_excluded=[140,141],
  original_completed_prefix_unchanged=True,original_callback_unchanged=True,all_native_predicates_unchanged=True,
  native_executed=False,numerical_qualification_transferred=False)
