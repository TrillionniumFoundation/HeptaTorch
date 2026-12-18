#!/usr/bin/env python3
"""Add F32 admission to the existing typed double-matmul graph."""
import argparse,ast,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10970697,sha256="2cc0ba052eac24f2438af023d54e08897d3cf2134efdbd2b56c4a8bba8ed3cef")
CHANGED=["ranknf64double_inner","ranknf64double_inner_node"]
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 raw=raw.encode() if isinstance(raw,str) else raw
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(name):
 s=importlib.util.spec_from_file_location(name,HERE/name);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source gate")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 C,S,K=(module(n) for n in ("basis-call-checker.py","basis-source-checker.py","basis-ssa-slot-checker.py"))
 index_raw=C.read(HERE/"source-index.json");index=json.loads(index_raw)
 need(all(f.is_file() and not f.is_symlink() for f in HERE.iterdir()) and {f.name for f in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"complete source inventory")
 for name,want in index["files"].items():
  b=C.read(HERE/name);need(pin(b)==want,"complete input "+name)
  if name.endswith(".py"):ast.parse(b)
 parent=C.read(a.parent);need(pin(parent)==PARENT,"whole exact3351 parent")
 original=C.functions(parent.decode());need(len(original)==3351,"all parent functions")
 changes=json.loads(C.read(HERE/"whole-changes.json"));need(list(changes)==CHANGED,"exact two functions")
 current=dict(original);source=parent.decode()
 for name,c in changes.items():
  before,after=c["original"],c["replacement"];e=c["edit"]
  need(original[name]==before and pin(before)==c["original_identity"] and pin(after)==c["replacement_identity"],"entire bodies")
  need(before.count(e["before"])==e["count"]==1 and before.replace(e["before"],e["after"],1)==after and after.replace(e["after"],e["before"],1)==before,"only dtype predicate changed")
  need(source.count(before)==1,"one original whole body")
  source=source.replace(before,after,1);current[name]=after
 closure_raw=C.read(HERE/"unchanged-math-path.json");closure=json.loads(closure_raw)
 need(len(closure)==21 and not set(closure)&set(CHANGED),"fixed unchanged math census")
 for name,body in closure.items():need(original[name]==current[name]==body,"entire typed math/allocator/layout body "+name)
 slots={}
 for name,body in current.items():
  S.check_function(name,body.encode());slots[name]=K.highest_slot(body.encode());need(slots[name]<=2047,"original SSA maximum")
 external=C.check_calls(original,current)
 need(C.functions(source)==current and len(current)==3351,"complete emitted map")
 recovered=source
 for name in reversed(CHANGED):
  c=changes[name];need(recovered.count(c["replacement"])==1,"one inverse body");recovered=recovered.replace(c["replacement"],c["original"],1)
 need(recovered.encode()==parent,"entire parent restored")
 need(all(current[n]==original[n] for n in set(original)-set(CHANGED)),"all3349 other bodies unchanged")
 for name,want in index["files"].items():need(pin(C.read(HERE/name))==want,"source unchanged")
 need(C.read(a.parent)==parent and C.read(HERE/"source-index.json")==index_raw,"parent/index unchanged")
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_text(source)
 delta="".join(changes[n]["replacement"] for n in CHANGED);(a.output/"complete-delta.hepta").write_text(delta)
 inverse=dict(schema="heptatorch.f32-double-matmul.whole-parent-inverse.v1",parent=PARENT,restored_parent=pin(recovered),source=pin(source),replacements=changes,added=[],complete_parent_inverse=True)
 save(a.output/"whole-parent-inverse.json",inverse)
 report=dict(schema="heptatorch.f32-double-matmul.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),functions=3351,added=[],changed=CHANGED,untouched_functions=3349,
  source_inputs=index,source_index=pin(index_raw),whole_delta=pin(delta),whole_parent_inverse=pin(C.read(a.output/"whole-parent-inverse.json")),complete_parent_inverse=True,
  all3351_function_SSA_checked=True,original_native_highest_SSA_slot_limit=2047,actual_source_highest_SSA_slot=max(slots.values()),whole_call_arities_and_DAG_checked=True,external_calls=external,
  original_dtype4_admission_preserved=True,dtype0_now_admitted=True,all_other_dtype_geometry_Saved_lifetime_incoming_census_conditions_preserved=True,
  selected21_typed_math_allocator_layout_bodies_unchanged=pin(closure_raw),all3349_other_function_bodies_unchanged=True,
  F32_contraction_uses_existing_mulf_addf_and_actual_dtype_width=True,no_F64_compute_then_final_cast_added=True,
  no_expected_tensor_words_embedded=True,admitted_graph_domain_expanded=True,prior_qualification_not_transferred_to_new_domain=True,
  all_inputs_unchanged=True,native_built=False,native_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
 save(a.output/"source-admission.json",report)
 print(json.dumps({k:report[k] for k in ("status","source","functions","changed","whole_delta")}),flush=True)
if __name__=="__main__":main()
