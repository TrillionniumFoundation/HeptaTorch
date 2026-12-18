"""Execute the whole original37 source join on actual final3485, never a cold profile."""
from pathlib import Path
import ast,gzip,hashlib,importlib.util,json,stat,sys,types
ROOT=Path(__file__).resolve().parent
LIVE=ROOT/"repository/tools/current_runtime/f64_factory3485_original35_materializer_v1"
PACKAGE=LIVE/"resource-basis/repository/tools/current_runtime/f64_factory3485_resource37_v1"
spec=importlib.util.spec_from_file_location("_whole_resource37_join",PACKAGE/"resource37.py")
join=importlib.util.module_from_spec(spec);sys.modules[spec.name]=join;spec.loader.exec_module(join)
c=join.c
FIELDS=c.FIELDS
FIXED={
 "prepare_execution.py":(29220,"6fcb3108c6176d491d6461e403ca7e23b65091de8be921fd725ac05a51159dd1"),
 "runtime.py":(12012,"faada9b76a78d3425960b7efdaea73f5d1757774047b43dfd2b0bc25beee2233"),
 "transition.py":(6898,"db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391"),
 "actual-source-partition.json":(16576,"f947953689770beb8fd72510581710436105265c8de7ed735c31888eb1c8582e")}
def need(v,m):
 if not v:raise ValueError("whole original37 source join: "+m)
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def snapshot(path):
 b=c.read(path);s=path.lstat()
 return dict(**c.identity(b),physical={k:getattr(s,k) for k in FIELDS})
def module(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 need(c.read(path)==raw,"whole imported original source")
 return m
def write(path,b):
 with path.open("xb") as f:f.write(b)
 need(path.read_bytes()==b,"complete output")
def definition(raw,name):
 return c.definition(raw,name)
def refusal_controls(bridge,proof,out):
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
 regular=physical/"regular.py";write(regular,b"source_only = True\n")
 link=physical/"symlink.py";link.symlink_to(regular)
 reject("symlink-input",lambda:bridge.read(link))
 hard=physical/"hardlink.py";os.link(regular,hard)
 reject("multiply-linked-input",lambda:bridge.read(regular))
 reject("directory-instead-of-file",lambda:bridge.read(physical))
 hard.unlink()
 reject("wrong-entire-file-sha256",lambda:bridge.read(regular,"0"*64))
 need(len(rows)==32 and all(r["rejected"] for r in rows),"all32 semantic and physical refusals")
 return rows

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original isolated Python source gate")
 out=Path(sys.argv[1]).absolute();need(not out.exists(),"fresh join output");out.mkdir(parents=True)
 source_path=ROOT/"source-inputs/actual3485.hepta";canonical_path=ROOT/"source-inputs/canonical800.hepta"
 bridge_path=LIVE/"resource_bridge.py"
 bridge=module(bridge_path,c.read(bridge_path),"_materialized_resource_current_adapter")
 generated_path=ROOT/"repository/tools/current_runtime/successor_admission/command_routes.py"
 paths=bridge.source_paths()+[ROOT/"source-join-inputs"/n for n in FIXED]+[source_path,canonical_path,Path(__file__).resolve(),generated_path]
 need(len(paths)==len(set(paths)),"complete unaliased source closure")
 before={str(p):snapshot(p) for p in paths};allowed=set(paths);observed={}
 def bind(path,expected=None):
  p=Path(path).absolute();need(p in allowed,"no undeclared complete source dependency: "+str(p))
  b=c.read(p,expected);row=snapshot(p)
  need(row==before[str(p)],"every bound whole file retains its original physical identity")
  need(p not in observed or observed[p]==row,"repeated whole input")
  observed[p]=row;return b
 source=bind(source_path,c.SOURCE);canonical=bind(canonical_path,c.CANONICAL)
 originals={}
 for name,(size,sha) in FIXED.items():
  p=ROOT/"source-join-inputs"/name;b=bind(p,sha);need(len(b)==size,"complete original input length");originals[name]=b
 part=json.loads(originals["actual-source-partition.json"])
 need(part["status"]=="PASS_COMPLETE_FINAL3485_DENSE_SOURCE_PARTITION_ONLY"
  and part["functions"]==3485 and part["units"]==30
  and part["source"]==c.identity(source)
  and part["all_inputs_unchanged"] is True and part["all_unit_sources_reconstructed_byte_exact"] is True
  and part["actual_cold_build_admitted"] is False and part["native_execution_performed"] is False,
  "actual source-only partition declaration; no fabricated positive cold profile")
 prepare=module(ROOT/"source-join-inputs/prepare_execution.py",originals["prepare_execution.py"],"_resource37_whole_original_prepare")
 transition=module(ROOT/"source-join-inputs/transition.py",originals["transition.py"],"_resource37_whole_original_transition")
 runtime=module(ROOT/"source-join-inputs/runtime.py",originals["runtime.py"],"_resource37_whole_original_runtime_read")
 declaration=dict(functions=part["functions"],units=part["units"],
  source_partition_proof_sha256=c.sha(originals["actual-source-partition.json"]))
 contract,delta,inverse=prepare.source_transition(canonical,source,declaration,transition)
 need(inverse["whole_round_trip_exact"] is True and inverse["all_definitions_and_order_accounted_for"] is True
  and inverse["source_sha256"]==c.SOURCE and inverse["canonical_source_sha256"]==c.CANONICAL,
  "actual unchanged whole transition restore")
 write(out/"source-declaration.json",encoded(dict(actual_source_fields=declaration,
  actual_partition_report=c.identity(originals["actual-source-partition.json"]),
  actual_cold_profile_supplied=False,source_only=True)))
 write(out/"source-transition.json",encoded(contract))
 write(out/"source-inverse.json",encoded(inverse))
 with gzip.open(out/"delta.hepta.gz","xb",compresslevel=6) as f:f.write(delta)
 h=hashlib.sha256();n=0
 with gzip.open(out/"delta.hepta.gz","rb") as f:
  while b:=f.read(1048576):n+=len(b);h.update(b)
 need(n==len(delta) and h.hexdigest()==c.sha(delta),"entire delta CRC EOF")
 # The original runtime cold loader is deliberately not executed in this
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
 need(proof["status"]=="PASS_COMPLETE_CURRENT37_RESOURCE_SOURCE_JOIN_ONLY"
  and proof["all_original37_source_obligations_preserved"] is True
  and proof["actual_dtype_audit_original_domain"]["audit_source_proof_complete"] is True
  and proof["full_resource7_qualification_complete"] is False and proof["full_original35_qualified"] is False,
  "whole source-only join retains all numerical and physical premises")
 census=proof["complete_actual_original37_obligations"]
 need(len(proof["actual_original_command_route"]["complete_actual_dispatch_source_proof"]["domains"])==12,"all actual command source domains")
 need(census["original_obligations"]==37 and census["explicitly_admitted_changed_bodies"]==10
  and census["unchanged_complete_original_bodies"]==27,"all original37 obligations")
 after={str(p):snapshot(p) for p in paths};need(after==before,"all complete source files physically unchanged")
 definitions={n:c.identity(definition(originals[file],n)) for n,file in [
  ("source_transition","prepare_execution.py"),("restore","transition.py"),("read","runtime.py")]}
 report=dict(schema="heptatorch.final3485.original37-complete-source-join.v1",
  status=proof["status"],source_only=True,original37_complete_source_join=proof,
  complete_source_inverse=inverse,actual_source_declaration=declaration,
  complete_original_definitions_executed=definitions,original_definition_bytes_modified=False,
  input_paths=len(paths),whole_inputs_before=before,whole_inputs_after=after,
  bound_paths=sorted(str(p) for p in observed),actual_cold_profile_supplied=False,
  numerical_qualification_transferred=False,native_executed=False,Torch_executed=False,
  original7_qualified=False,original35_qualified=False,
  normal_result_and_owner_and_family_conditions_preserved=True,
  actual_generated_resource_entry=generated_calls,
  semantic_and_physical_refusals=refusals,
  old_cold_runtime_loader_not_executed=True)
 result=join.write_report(out/"report.json.gz",report)
 write(out/"summary.json",encoded(dict(status=proof["status"],source_only=True,
  obligations=37,changed=10,unchanged=27,actual_command_domains=12,complete_actual_audit_executed=True,
  original_five_fusion_relations_preserved=True,complete_original_transition_executed=True,
  all_inputs_unchanged=True,input_paths=len(paths),report=result,
  actual_cold_profile_supplied=False,native_executed=False,Torch_executed=False,
  original7_qualified=False,original35_qualified=False,
  exact_generated_resource_entry_executed=True,
  original_runtime_cold_loader_executed=False,
  source_file_facade_used=True,rejected_controls=len(refusals))))
 print(json.dumps(dict(status=proof["status"],obligations=37,changed=10,unchanged=27,
  actual_command_domains=12,complete_actual_audit_executed=True,inputs=len(paths),
  source_only=True,actual_cold_profile_supplied=False,report=result),sort_keys=True))
if __name__=="__main__":main()

