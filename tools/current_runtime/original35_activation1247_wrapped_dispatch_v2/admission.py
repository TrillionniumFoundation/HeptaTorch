#!/usr/bin/env python3
"""Strict explicit complete source admission for the original35 preparation repair."""
import ast,hashlib,json,re
from pathlib import Path
DIRECTORY=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_wrapped_dispatch_v2")
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
IMAGE="f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b"
FILES=frozenset(["README.md","admission.py","declaration-domain-inverse.json","derivation.json","origin-v1/README.md","origin-v1/admission.py","origin-v1/derivation.json","origin-v1/origin/prepare35.py","origin-v1/origin/prepare_execution.py","origin-v1/origin/route_controls.py","origin-v1/origin/run.py","origin-v1/prepare35.py","origin-v1/prepare_execution.py","origin-v1/route_controls.py","origin-v1/routes_adapter.py","origin-v1/run.py","origin-v1/source-contract.json","origin-v1/source_controls.py","origin/prepare35.py","origin/prepare_execution.py","origin/route_controls.py","origin/run.py","prepare35.py","prepare_execution.py","route_controls.py","routes_adapter.py","run.py","source_controls.py"])
DERIVED={"prepare_execution.py":"19df964e7ad7b2a260b27fea3413a330310246c8390842d9ba5b8b99a6423aed","prepare35.py":"adb5621deea40d0795fe246644bfc8a5cbf560e175a86f688c4b9830f26b72a1","run.py":"916ebe5412e2dcfd20fac7973a9949fcd303f1ee7f9c391db61e4faf1a03e9db","route_controls.py":"a3968c7ec45b528cbe90fc077374dcb9b84fc71073de7a6e8972ccc90a0ac60c","routes_adapter.py":"6b57c571a137f45f97eed08a32896776d38928b6148deb1812bd74b44e78e884","derivation.json":"1cb0c31aec3af682c74b291fdfe41df90edbcc2850e89d71cd17b9ee1fe8320b"}
ORIGINS={"prepare_execution.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_v2/prepare_execution.py","sha256":"3d150d9f4be3b62a808b1dd325141d3162e573fd06a9e1d0daf3efd2533999f6"},"prepare35.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_execution_v2/prepare35.py","sha256":"f7c80dcf0bbfc890bc2c3de7dada4496dcc456080e596c285ac1ad87b07ae717"},"run.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_after_mode_readback_v1/run.py","sha256":"af254ca70d65e2a0f83fad30c7efd70641b6e390f6afd4d8452dc5c0e335c5fd"},"route_controls.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/check-original35-exact1247-wrapped-dispatch-v3.py","sha256":"66af73ffe95a807a2c81d0c77743f8d077043a48105e2db976d38067d8d61409"}}
DEPENDENCIES={"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/canonical933_admission/command_routes.py":"75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_v2/source-contract.json":"ab9cf81401f5edfda687c21579f3cfbf23b0fa2b46753bae42db4d6a4f236721","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_execution_v2/source-contract.json":"2af75550db0183c9a3060e01e6dfeead0a0d3f6aca3340acb24303f7f016b648","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_after_mode_readback_v1/source-contract.json":"3ec9961ebd26b51c7cf81688ff6a4754f1495aa24d7d09ee9254e3db4e21f95a","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_after_mode_readback_v1/prefix_admission.py":"85f1777a41ec09870201e8c42d49e62c658a06e45f93cfbe510e763042f14d1f","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_wrapped_dispatch_v1/source-contract.json":"99d25862d70e71071bd29e68b98f67d0636cfa6254b370e13931f02ea220bbf7","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/original35-b13a-original-terminal-and-output-observation-v2.json":"57131b179dda97840ab9c53d2406f3b178c8ab603e589b38d61068e1d11688ff","/home/qq/heptatorch-work/20261210-96be4b2d/exact1247-original35-wrapped-dispatch-continuation-v1/original35-source-preparation/all206-original-inverses-and-full-validation-tree.stderr":"e004e82534b0ab85ad13263a8780ebc5046ef765e01726aacdd221606745c60b","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/canonical972_admission/metadata/rewrite.py":"0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df","/home/qq/heptatorch-work/20261210-96be4b2d/original35-rewrite-declaration-preflight-v2/report.json":"22aa97a12df1a6c7c45634adbf9b8d3c16de3cd43c727fac40683cd6d4e85344","/home/qq/heptatorch-work/20261210-96be4b2d/original35-rewrite-declaration-preflight-v2/actual-terminal-and-output-v1.json":"3adf68cabb34d17404520f3432781734026192a88f8795ab611ffa06d3481989"}
CHANGED={"prepare_execution.py":["prepare"],"prepare35.py":["main"],"run.py":["full35_followup","main"],"route_controls.py":["main"]}
DECLARATION_DOMAIN=json.loads("{\"predecessor_directory\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_wrapped_dispatch_v1\",\"predecessor_source_contract_sha256\":\"99d25862d70e71071bd29e68b98f67d0636cfa6254b370e13931f02ea220bbf7\",\"preserved_failure_job_id\":\"1a2678363fc-10ced-b13a\",\"preserved_failure_authority\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/original35-b13a-original-terminal-and-output-observation-v2.json\",\"bytes\":26002,\"sha256\":\"57131b179dda97840ab9c53d2406f3b178c8ab603e589b38d61068e1d11688ff\"},\"preserved_inner_stderr\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/exact1247-original35-wrapped-dispatch-continuation-v1/original35-source-preparation/all206-original-inverses-and-full-validation-tree.stderr\",\"bytes\":1734,\"sha256\":\"e004e82534b0ab85ad13263a8780ebc5046ef765e01726aacdd221606745c60b\"},\"original_rewrite\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/canonical972_admission/metadata/rewrite.py\",\"bytes\":5584,\"sha256\":\"0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df\"},\"actual_preflight_job_id\":\"1a267e1d509-10ced-b54a\",\"actual_preflight_report\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/original35-rewrite-declaration-preflight-v2/report.json\",\"bytes\":6856,\"sha256\":\"22aa97a12df1a6c7c45634adbf9b8d3c16de3cd43c727fac40683cd6d4e85344\"},\"actual_preflight_authority\":{\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/original35-rewrite-declaration-preflight-v2/actual-terminal-and-output-v1.json\",\"bytes\":5115,\"sha256\":\"3adf68cabb34d17404520f3432781734026192a88f8795ab611ffa06d3481989\"},\"original_declarations\":24,\"derived_declarations\":24,\"changed_original_definitions\":[\"command_guard\",\"prove_routes\"],\"whole_original_rewrite_unchanged\":true,\"old_failure_preserved\":true,\"original800_and206_still_required\":true,\"source_gate_grants_numerical_qualification\":false}")
PREDECESSOR=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_wrapped_dispatch_v1")
PREDECESSOR_CONTRACT="99d25862d70e71071bd29e68b98f67d0636cfa6254b370e13931f02ea220bbf7"
LAYER_CHANGES={"routes_adapter.py":{"changed":["adaptation","derive"],"added":["verify_declarations"],"removed":[]},"prepare_execution.py":{"changed":["prepare"],"added":[],"removed":[]},"origin/prepare_execution.py":{"changed":[],"added":[],"removed":[]},"prepare35.py":{"changed":[],"added":[],"removed":[]},"origin/prepare35.py":{"changed":[],"added":[],"removed":[]},"run.py":{"changed":[],"added":[],"removed":[]},"origin/run.py":{"changed":[],"added":[],"removed":[]},"route_controls.py":{"changed":["main"],"added":[],"removed":[]},"origin/route_controls.py":{"changed":[],"added":[],"removed":[]},"derivation.json":{"changed":[],"added":[],"removed":[]},"README.md":{"changed":[],"added":[],"removed":[]},"admission.py":{"changed":["validate_contract","verify"],"added":["verify_previous_layer"],"removed":[]},"source_controls.py":{"changed":["main"],"added":[],"removed":[]}}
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
  "original_counts","stage_budgets","previous_failure","original_callback_unchanged","original_completed_prefix_unchanged","native_executed","qualification_transferred","declaration_domain"},
  "complete exact repair contract keys")
 need(c["schema"]=="heptatorch.original35.exact1247.wrapped-preparation-repair.v2"and c["source_sha256"]==SOURCE and c["native_sha256"]==IMAGE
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
 need(type(c["declaration_domain"])is dict and c["declaration_domain"]==DECLARATION_DOMAIN,"entire explicit declaration-domain successor contract")
 need(all(c["declaration_domain"][k]is True for k in("whole_original_rewrite_unchanged","old_failure_preserved","original800_and206_still_required")) and c["declaration_domain"]["source_gate_grants_numerical_qualification"]is False,"no bypass, lost failure or numerical credit")
 return c
def verify_previous_layer(directory,c,files,capture):
 old_raw=files["origin-v1/source-contract.json"]
 need(sha(old_raw)==PREDECESSOR_CONTRACT and old_raw==capture(PREDECESSOR/"source-contract.json",PREDECESSOR_CONTRACT),"entire frozen failed predecessor contract")
 old=json.loads(old_raw)
 inherited=("source_sha256","native_sha256","functions","units","originals","original_counts","stage_budgets","previous_failure","original_callback_unchanged","original_completed_prefix_unchanged","native_executed","qualification_transferred")
 need(all(c[k]==old[k]for k in inherited),"all original roles, denominators, budgets and numerical boundaries unchanged")
 proof=json.loads(files["declaration-domain-inverse.json"])
 need(set(proof)=={"schema","predecessor_directory","predecessor_contract_sha256","source_sha256","native_sha256","files","native_executed","qualification_transferred"}
  and proof["schema"]=="heptatorch.original35.declaration-domain-full-package-inverse.v2"
  and proof["predecessor_directory"]==str(PREDECESSOR) and proof["predecessor_contract_sha256"]==PREDECESSOR_CONTRACT
  and proof["source_sha256"]==SOURCE and proof["native_sha256"]==IMAGE and set(proof["files"])==set(old["local_inputs"])
  and proof["native_executed"]is proof["qualification_transferred"]is False,"complete preceding source package inverse declaration")
 summary={}
 for name,pin in old["local_inputs"].items():
  before=files["origin-v1/"+name];after=files[name]
  need(sha(before)==pin and before==capture(PREDECESSOR/name,pin),"all original predecessor source bytes kept and reread")
  row=proof["files"][name]
  need(set(row)=={"original_sha256","derived_sha256","edits","changed_definitions","added_definitions","removed_definitions","whole_byte_inverse"}
   and row["original_sha256"]==pin and row["derived_sha256"]==sha(after) and row["whole_byte_inverse"]is True,"exact predecessor and successor full-file identities")
  restored=after.decode()
  for e in reversed(row["edits"]):
   need(set(e)=={"label","before","after"} and type(e["before"])is str and type(e["after"])is str and e["before"]!=e["after"] and restored.count(e["after"])==1,"one unambiguous full predecessor edit")
   restored=restored.replace(e["after"],e["before"],1)
  need(restored.encode()==before,"every preceding source byte restored")
  expected=LAYER_CHANGES[name]
  need(row["changed_definitions"]==expected["changed"] and row["added_definitions"]==expected["added"] and row["removed_definitions"]==expected["removed"],"all source definition roles explicitly declared")
  if name.endswith(".py"):
   a,b=definitions(before),definitions(after)
   need(sorted(set(b)-set(a))==expected["added"] and sorted(set(a)-set(b))==expected["removed"] and sorted(n for n in set(a)&set(b)if a[n]!=b[n])==expected["changed"],"only exact declared preparation/verification definitions changed")
   compile(after,str(directory/name),"exec",dont_inherit=True,optimize=0)
  summary[name]=dict(original_sha256=pin,derived_sha256=sha(after),whole_byte_inverse=True)
 failure_spec=DECLARATION_DOMAIN["preserved_failure_authority"]
 failure=json.loads(capture(Path(failure_spec["path"]),failure_spec["sha256"]))
 terminal=json.loads(failure["terminal"]["content"][0]["text"])
 need(terminal["job_id"]==DECLARATION_DOMAIN["preserved_failure_job_id"] and terminal["state"]=="failed" and terminal["exit_code"]==1
  and terminal["output_complete"]is terminal["output_durable"]is terminal["terminal_publication_confirmed"]is True
  and terminal["timed_out"]is terminal["cancelled"]is False,"actual failed b13a terminal retained without reclassification")
 stderr=DECLARATION_DOMAIN["preserved_inner_stderr"]
 raw=capture(Path(stderr["path"]),stderr["sha256"])
 need(len(raw)==stderr["bytes"] and raw.endswith(b"ValueError: a declaration was added or removed\n"),"exact original declaration-domain failure")
 preflight=DECLARATION_DOMAIN["actual_preflight_report"];actual=json.loads(capture(Path(preflight["path"]),preflight["sha256"]))
 need(actual["status"]=="PASS_ACTUAL_ORIGINAL_REWRITE_DECLARATION_DOMAIN_AND_COMPLETE_ROUTE_EQUIVALENCE_ONLY" and actual["adapter_sha256"]==c["local_inputs"]["routes_adapter.py"]
  and actual["original_rewrite_sha256"]==DECLARATION_DOMAIN["original_rewrite"]["sha256"] and actual["original_b13a_failure_reproduced"]is actual["original_positive_route_proofs_equal"]is True
  and actual["complete_declaration_domain"]["original_declarations"]==actual["complete_declaration_domain"]["derived_declarations"]==24
  and len(actual["negative_controls"])==8 and all(x["rejected"]is True for x in actual["negative_controls"])
  and actual["native_executed"]is actual["Torch_executed"]is actual["original206_executed"]is actual["complete800_reexecuted"]is actual["qualification_transferred"]is False,"actual bounded original rewrite preflight, no numerical credit")
 preflight_authority=DECLARATION_DOMAIN["actual_preflight_authority"]
 envelope=json.loads(capture(Path(preflight_authority["path"]),preflight_authority["sha256"]))
 state=json.loads(envelope["terminal"]["content"][0]["text"])
 need(state["job_id"]==DECLARATION_DOMAIN["actual_preflight_job_id"] and state["state"]=="succeeded" and state["exit_code"]==0
  and state["output_complete"]is state["output_durable"]is state["terminal_publication_confirmed"]is True
  and state["timed_out"]is state["cancelled"]is False,"actual original rewrite preflight full terminal")
 return summary
def verify(directory,expected,capture):
 directory=Path(directory).resolve(strict=True);need(directory==DIRECTORY,"one explicit repair directory")
 raw=capture(directory/"source-contract.json",expected);need(sha(raw)==expected,"complete externally pinned repair contract")
 c=validate_contract(json.loads(raw))
 actual={p.relative_to(directory).as_posix()for p in directory.rglob("*")if p.is_file()}
 need(actual==FILES|{"source-contract.json"},"complete physical repair directory census")
 files={n:capture(directory/n,h)for n,h in c["local_inputs"].items()}
 need(all(sha(b)==c["local_inputs"][n]for n,b in files.items()),"all full local source identities")
 for path,h in DEPENDENCIES.items():need(sha(capture(Path(path),h))==h,"all fixed previous dependencies")
 preceding_inverse=verify_previous_layer(directory,c,files,capture)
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
 need(sha(derived)=="aca9d1fb80800adac1caabbf80f04551605df22c8051f547e3729d69e936cc48","actual complete route source derived from original")
 route={"__name__":"original35_complete_current_route_proof","__file__":str(directory/"command_routes.py")}
 exec(compile(derived,route["__file__"],"exec",dont_inherit=True,optimize=0),route)
 source=capture(Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmax-exact1247-recovery-unique-cold-v2/two-cold/native-1/runtime.hepta"),SOURCE)
 canonical=capture(Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/source/runtime.hepta"),"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
 positives={g:route["prove_routes"](source,canonical,g)for g in("asstrided16","resource7")}
 rewrite_path=Path(DECLARATION_DOMAIN["original_rewrite"]["path"])
 rewrite_raw=capture(rewrite_path,DECLARATION_DOMAIN["original_rewrite"]["sha256"])
 rewrite_ns={"__name__":"original35_unchanged_canonical_rewrite","__file__":str(rewrite_path)}
 exec(compile(rewrite_raw,str(rewrite_path),"exec",dont_inherit=True,optimize=0),rewrite_ns)
 rewrite=type("OriginalRewrite",(),{"derive":staticmethod(rewrite_ns["derive"])})
 actual_derived,actual_rewrite_proof,target=adapter["derive"](rewrite,original,source,canonical)
 need(actual_derived==derived and target=="native_parameterized_elu_unary" and actual_rewrite_proof["complete_actual_command_route_proofs"]==positives
  and actual_rewrite_proof["original_rewrite_derive_executed"]is True and actual_rewrite_proof["complete_declaration_domain"]["domain_unchanged"]is True,"actual unchanged canonical rewrite precedes every long source/native stage")
 return dict(status="PASS_EXPLICIT_WRAPPED_PREPARATION_SOURCE_ADMISSION_ONLY",source_contract_sha256=expected,
  source_sha256=SOURCE,native_sha256=IMAGE,whole_original_module_inverses=inverse_summary,derived_routes_sha256=sha(derived),
  original_denominators=c["original_counts"],original_stage_budgets=c["stage_budgets"],
  complete_original_routes_proved=True,whole_preceding_package_inverses=preceding_inverse,actual_original_rewrite_proof=actual_rewrite_proof,preserved_b13a_failure=True,old_public_held_domain=[0,1],registered_wrapper_domain_excluded=[140,141],
  original_completed_prefix_unchanged=True,original_callback_unchanged=True,all_native_predicates_unchanged=True,
  native_executed=False,numerical_qualification_transferred=False)
