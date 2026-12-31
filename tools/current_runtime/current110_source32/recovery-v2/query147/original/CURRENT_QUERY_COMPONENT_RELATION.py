"""Bind four complete original Query populations to exact current source bodies.
This pure relation starts no model and grants no standalone qualification.
"""
import hashlib,json,re
SPEC={"bytes":24811,"sha256":"7dced99f1d116d864fc6f418e8844c14e3932c847f1f18ef291ced6ba084b8d3"}
TARGET="native_f32_graph_external_owner_r46_v1"
AFTER={"bytes":13750,"sha256":"ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6"}
POPULATION={"seven_controls":1302,"seven_mutations":8,"unroll_controls":202,"unroll_mutations":5,
 "loop_concrete_controls":2304,"loop_mutations":6,"directory_controls":338,
 "directory_successful":192,"directory_trapping":146,"directory_mutations":6}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete immutable bytes")
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 out={}
 for n,v in rows:
  need(n not in out,"duplicate JSON key");out[n]=v
 return out
def verify(spec_raw,legacy_result,current_parsed,before,after):
 need(pin(spec_raw)==SPEC,"complete original14 specification")
 spec=json.loads(spec_raw,object_pairs_hook=unique)
 need(spec["schema"]=="r54.c8fd.query.original14-executed-body-specification.v1"
  and spec["populations"]==POPULATION,"all original population counts")
 expected=spec["functions"];original=legacy_result["all_actual_model_bodies_and_ABI_exact"]
 need(set(original)==set(expected)and len(original)==14 and TARGET in original,"all original14 complete body bindings")
 need(legacy_result["status"]=="PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS"
  and all(legacy_result[k]==v for k,v in POPULATION.items()),"all four complete original model result populations")
 for key in("reference_all110_equal_independent_corner","original_complete_callables_and_VM_unchanged",
  "whole_proofs_equal_original","all163_inputs_unchanged","physical_source_not_projected"):
  need(legacy_result[key]is True,"original result predicate: "+key)
 need(legacy_result["qualification_transferred"]is False and legacy_result["native_qualification"]is None
  and legacy_result["outer_SOURCE_budget"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),
  "original component scope/resources preserved")
 need((len(current_parsed["definitions"]),current_parsed["blocks"],current_parsed["instructions"])==(4470,44361,211340),
  "complete current physical source shape")
 need(pin(after)==AFTER and before==expected[TARGET]["whole_utf8"].encode()
  and before.splitlines()[0]==after.splitlines()[0],"exact whole page target endpoints/ABI")
 rows={}
 readers=set(expected)-{TARGET}
 for n,e in expected.items():
  old=e["whole_utf8"].encode();ident={k:e[k]for k in("bytes","sha256")}
  need(pin(old)==ident and original[n]==dict(physical=ident,reference=ident,whole_utf8=e["whole_utf8"]),
   "entire original body result exactly matches complete specification: "+n)
  current=current_parsed["definitions"][n]
  need(current==(after if n==TARGET else old),"complete actual current body: "+n)
  if n in readers:
   targets={x.decode()for x in re.findall(rb'"function":"([A-Za-z_][A-Za-z_0-9]*)"',current)}
   need(targets==set(current_parsed["calls"][n])and targets<=readers,
    "complete unchanged reader namespace/call closure: "+n)
  rows[n]=dict(original=pin(old),current=pin(current),
   original_whole_utf8=old.decode(),current_whole_utf8=current.decode(),
   relation="separate_same_process_current67_SSA_and_exact12_step_relation_required"if n==TARGET else"whole_body_ABI_and_calls_identical")
 return dict(schema="r54.c8fd.query-original-four-groups-current-binding.v1",
  status="BOUND_COMPLETE_CURRENT_COMPONENT_BODIES_WITH_CURRENT67_STILL_REQUIRED",
  original_specification=SPEC,populations=POPULATION,all14_complete_bindings=rows,
  full13_reader_namespace_closed_and_byte_identical=True,
  complete_original_four_group_result_retained=True,current_target_67_execution_required=True,
  loop_full_owner_lifecycle_claim=False,directory_full_owner_lifecycle_claim=False,
  original163_inputs_retained=True,original_total_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),
  full_SOURCE_admission=None,native_qualification=None)
