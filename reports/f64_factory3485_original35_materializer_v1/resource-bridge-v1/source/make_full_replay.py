"""Derive a source-only replay of the actual generated resource entry."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def change(raw,rows):
 current=raw
 for name,before,after in rows:
  assert before!=after and current.count(before.encode())==1 and after.encode() not in current,name
  current=current.replace(before.encode(),after.encode(),1)
 inverse=current
 for name,before,after in reversed(rows):
  assert inverse.count(after.encode())==1,name
  inverse=inverse.replace(after.encode(),before.encode(),1)
 assert inverse==raw
 compile(current,"<complete-generated-resource-source-replay>","exec")
 return current,dict(original_sha256=sha(raw),derived_sha256=sha(current),whole_inverse_exact=True,
  edits=[dict(label=n,before=a,after=b,count=1) for n,a,b in rows])
def main():
 original=(ROOT/"basis/resource37-full_join.py").read_bytes()
 rows=[]
 rows.append(("use whole unchanged isolated139-file source basis",
  'PACKAGE=ROOT/"repository/tools/current_runtime/f64_factory3485_resource37_v1"\n',
  'LIVE=ROOT/"repository/tools/current_runtime/f64_factory3485_original35_materializer_v1"\n'
  'PACKAGE=LIVE/"resource-basis/repository/tools/current_runtime/f64_factory3485_resource37_v1"\n'))
 rows.append(("add the whole generated adapter and real generated call to the bound closure",
  ' paths=join.source_paths()+[ROOT/"source-join-inputs"/n for n in FIXED]+[source_path,canonical_path,Path(__file__).resolve()]\n',
  ''' bridge_path=LIVE/"resource_bridge.py"
 bridge=module(bridge_path,c.read(bridge_path),"_materialized_resource_current_adapter")
 generated_path=ROOT/"repository/tools/current_runtime/successor_admission/command_routes.py"
 paths=bridge.source_paths()+[ROOT/"source-join-inputs"/n for n in FIXED]+[source_path,canonical_path,Path(__file__).resolve(),generated_path]
'''))
 replacement=''' # The original runtime cold loader is deliberately not executed in this
 # source-only test. Its generated call remains exact. The test's explicit
 # source facade supplies real whole files and recomputes the original full
 # transition; it has no profile, native image or positive cold receipt.
 calls={"runtime":0,"actual_source":0,"restore_canonical":0}
 class SourceFiles:
  read=staticmethod(runtime.read)
  def actual_source(self,reader):
   need(reader is bind,"the original input reader reaches actual_source")
   calls["actual_source"]+=1
   return bind(source_path,c.SOURCE)
  def restore_canonical(self,current,reader):
   need(reader is bind and current==source,"whole actual source reaches independent restore")
   calls["restore_canonical"]+=1
   canonical_now=bind(canonical_path,c.CANONICAL)
   contract_now,delta_now,inverse_now=prepare.source_transition(
       canonical_now,current,declaration,transition)
   need(contract_now==contract and delta_now==delta and inverse_now==inverse,
        "complete unchanged original source_transition reexecutes, no supplied proof")
   return canonical_now,inverse_now
 facade=SourceFiles()
 def source_runtime(reader):
  need(reader is bind,"generated entry preserves the input callback")
  calls["runtime"]+=1
  return facade
 generated_raw=bind(generated_path)
 generated=module(generated_path,generated_raw,"_materialized_resource_complete_generated_module")
 entry_body=definition(generated_raw,"resource_original_domain")
 audit_body=definition(generated_raw,"resource_half_audit_path")
 entry_space=dict(generated.__dict__)
 entry_space["runtime"]=source_runtime
 exec(compile(entry_body,str(generated_path)+":whole-source-entry","exec",dont_inherit=True,optimize=0),entry_space)
 proof=entry_space["resource_original_domain"](bind)
 need(calls=={"runtime":1,"actual_source":1,"restore_canonical":1},
      "the exact generated function resolves and restores the entire actual source once")
 bridge.validate_result(proof)
 generated_calls=dict(
  whole_generated_file=c.identity(generated_raw),
  full_resource_entry=c.identity(entry_body),full_audit_entry=c.identity(audit_body),
  original_runtime_loader_executed=False,source_file_facade_used=True,
  original_runtime_read_definition_unchanged=True,
  real_source_and_canonical_files_bound=True,
  original_transition_restore_reexecuted=True,calls=calls,
  actual_cold_profile_supplied=False,synthetic_positive_profile_used=False)
 # The direct audit wrapper's complete bytes and explicit actual/canonical/rt/bind
 # order are checked from the emitted AST. Its fixed implementation executes
 # inside the full37 join above; it is not rerun with a cached proof.
 tree=ast.parse(audit_body)
 audit_calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call)
  and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name)
  and n.func.value.id=="implementation" and n.func.attr=="resource_half_audit_path"]
 need(len(audit_calls)==1
  and [ast.unparse(n) for n in audit_calls[0].args]==["actual","canonical","rt","bind"]
  and audit_calls[0].keywords==[],"complete direct-audit argument order")
 refusals=refusal_controls(bridge,proof,out)
'''
 rows.append(("execute the entire generated public entry into the current full37 implementation",
  ' proof=join.prove_resource_sources(source,canonical,runtime,bind,inverse)\n',replacement))
 rows.append(("record precisely the source execution boundary and all refusals",
  '  normal_result_and_owner_and_family_conditions_preserved=True)\n',
  '''  normal_result_and_owner_and_family_conditions_preserved=True,
  actual_generated_resource_entry=generated_calls,
  semantic_and_physical_refusals=refusals,
  old_cold_runtime_loader_not_executed=True)\n'''))
 rows.append(("report complete entry and negative coverage without cold credit",
  '  original7_qualified=False,original35_qualified=False)))\n',
  '''  original7_qualified=False,original35_qualified=False,
  exact_generated_resource_entry_executed=True,
  original_runtime_cold_loader_executed=False,
  source_file_facade_used=True,rejected_controls=len(refusals))))\n'''))
 controls='''def refusal_controls(bridge,proof,out):
 rows=[]
 def reject(label,call):
  try:call()
  except (ValueError,AssertionError,KeyError) as error:
   rows.append(dict(label=label,rejected=True,error=type(error).__name__,message=str(error)))
  else:raise ValueError("source refusal unexpectedly accepted: "+label)
 def replace_path(value,path,replacement):
  if not path:return replacement
  result=dict(value);result[path[0]]=replace_path(value[path[0]],path[1:],replacement);return result
 mutations=[
  ("partial-source-status",["status"],"PASS_COMPONENTS_ONLY"),
  ("wrong-actual-source",["source_sha256"],"0"*64),
  ("old-function-population",["functions"],800),
  ("removed-full37-obligation-promise",["all_original37_source_obligations_preserved"],False),
  ("changed-whole-inverse-source",["actual_current_source_inverse","source_sha256"],"0"*64),
  ("missing-exact-roundtrip",["actual_current_source_inverse","whole_round_trip_exact"],False),
  ("missing-definition-order",["actual_current_source_inverse","all_definitions_and_order_accounted_for"],False),
  ("36-of37-census",["complete_actual_original37_obligations","original_obligations"],36),
  ("9-of10-relations",["complete_actual_original37_obligations","explicitly_admitted_changed_bodies"],9),
  ("26-of27-whole-bodies",["complete_actual_original37_obligations","unchanged_complete_original_bodies"],26),
  ("missing-actual-audit",["actual_dtype_audit_original_domain","audit_source_proof_complete"],False),
  ("audit-family-premise-removed",["actual_dtype_audit_original_domain","actual_family_state_proof_separately_required"],False),
  ("audit-claims-original7",["actual_dtype_audit_original_domain","full_resource7_qualification_complete"],True),
  ("missing-fusion-relation",["historical_canonical800_changed_R4_obligations"],proof["historical_canonical800_changed_R4_obligations"][:-1]),
  ("only11-command-domains",["actual_original_command_route","complete_actual_dispatch_source_proof","complete_domains"],11),
  ("new-dtype-coverage-without-proof",["original_dtype_domain"],[0,1,2,3,5,6]),
  ("missing-unary-exclusion",["original_resource_requests_must_exclude_unary_opcode"],None),
  ("missing-actual-Owner-readback",["every_complete_actual_owner_requires_independent_domain_readback"],False),
  ("family-trace-removed",["family_trace_required"],False),
  ("fabricated-full-family-proof",["universal_family_word_noninterference_proved"],True),
  ("source-input-readback-removed",["source_inputs_after"],{}),
  ("assertions-modified",["original_numeric_or_resource_assertions_modified"],True),
  ("historical-body-substitution",["historical_bodies_substituted_for_actual_bodies"],True),
  ("source-credit-promoted-to-native",["native_executed"],True),
  ("source-credit-promoted-to-Torch",["Torch_executed"],True),
  ("old-runtime-credit-transferred",["runtime_qualification_transferred"],True),
  ("source-credit-promoted-to-resource7",["full_resource7_qualification_complete"],True),
  ("source-credit-promoted-to-original35",["full_original35_qualified"],True),
 ]
 for label,path,value in mutations:
  changed=replace_path(proof,path,value)
  reject(label,lambda changed=changed:bridge.validate_result(changed))
  rows[-1]["changed_field"]=path
 # These are actual small filesystem inputs, never an invented Owner or native result.
 import os
 physical=out/"physical-refusals";physical.mkdir()
 regular=physical/"regular.py";write(regular,b"source_only = True\\n")
 link=physical/"symlink.py";link.symlink_to(regular)
 reject("symlink-input",lambda:bridge.read(link))
 hard=physical/"hardlink.py";os.link(regular,hard)
 reject("multiply-linked-input",lambda:bridge.read(regular))
 reject("directory-instead-of-file",lambda:bridge.read(physical))
 hard.unlink()
 reject("wrong-entire-file-sha256",lambda:bridge.read(regular,"0"*64))
 need(len(rows)==32 and all(r["rejected"] for r in rows),"all32 semantic and physical refusals")
 return rows

'''
 rows.append(("additional strict semantic and real physical input controls",
  'def main():\n',controls+'def main():\n'))
 current,inverse=change(original,rows)
 (ROOT/"full_generated_join.py").write_bytes(current)
 (ROOT/"source-check-v1/full-generated-replay-inverse.json").write_text(json.dumps(inverse,sort_keys=True,indent=2)+"\n")
 controller=(ROOT/"basis/resource37-run_full_join.py").read_bytes()
 updates=[
 ("new exclusive generated-entry report","OUT=ROOT/\"actual-v1\"","OUT=ROOT/\"generated-join-process-v1\""),
 ("full current generated entry producer","full_join.py","full_generated_join.py"),
 ("whole source adapter derivation record","ROOT/\"audit-binding-inverse.json\"","ROOT/\"source-check-v1/full-generated-replay-inverse.json\""),
 ]
 ctr=controller
 for label,a,b in updates:
  # The fixed producer basename appears in source custody and in the actual argv.
  count=ctr.count(a.encode());assert count==(2 if label=="full current generated entry producer" else 1),(label,count)
  ctr=ctr.replace(a.encode(),b.encode())
 compile(ctr,"<source-only-controller>","exec")
 restored=ctr
 for label,a,b in reversed(updates):restored=restored.replace(b.encode(),a.encode())
 assert restored==controller
 (ROOT/"run_generated_join.py").write_bytes(ctr)
 (ROOT/"source-check-v1/generated-controller-inverse.json").write_text(json.dumps(dict(
  whole_inverse_exact=True,original_sha256=sha(controller),derived_sha256=sha(ctr),
  edits=[dict(label=n,before=a,after=b,count=2 if n=="full current generated entry producer" else 1) for n,a,b in updates]),sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status="PASS_COMPLETE_GENERATED_SOURCE_REPLAY_PRODUCER_INVERSE_ONLY",
  source=dict(bytes=len(current),sha256=sha(current)),controller=dict(bytes=len(ctr),sha256=sha(ctr)),
  original300seconds4GiBCPU1_budget_unchanged=True,native_executed=False),sort_keys=True))
if __name__=="__main__":main()
