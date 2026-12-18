"""Execute the whole original37 source join on actual final3485, never a cold profile."""
from pathlib import Path
import ast,gzip,hashlib,importlib.util,json,stat,sys,types
ROOT=Path(__file__).resolve().parent
PACKAGE=ROOT/"repository/tools/current_runtime/f64_factory3485_resource37_v1"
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
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original isolated Python source gate")
 out=Path(sys.argv[1]).absolute();need(not out.exists(),"fresh join output");out.mkdir(parents=True)
 source_path=ROOT/"source-inputs/actual3485.hepta";canonical_path=ROOT/"source-inputs/canonical800.hepta"
 paths=join.source_paths()+[ROOT/"source-join-inputs"/n for n in FIXED]+[source_path,canonical_path,Path(__file__).resolve()]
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
 proof=join.prove_resource_sources(source,canonical,runtime,bind,inverse)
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
  normal_result_and_owner_and_family_conditions_preserved=True)
 result=join.write_report(out/"report.json.gz",report)
 write(out/"summary.json",encoded(dict(status=proof["status"],source_only=True,
  obligations=37,changed=10,unchanged=27,actual_command_domains=12,complete_actual_audit_executed=True,
  original_five_fusion_relations_preserved=True,complete_original_transition_executed=True,
  all_inputs_unchanged=True,input_paths=len(paths),report=result,
  actual_cold_profile_supplied=False,native_executed=False,Torch_executed=False,
  original7_qualified=False,original35_qualified=False)))
 print(json.dumps(dict(status=proof["status"],obligations=37,changed=10,unchanged=27,
  actual_command_domains=12,complete_actual_audit_executed=True,inputs=len(paths),
  source_only=True,actual_cold_profile_supplied=False,report=result),sort_keys=True))
if __name__=="__main__":main()

