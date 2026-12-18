#!/usr/bin/env python3
"""Replace only the F32 tanh VJP factor with the existing integer fused operation."""
import argparse,ast,hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10970693,sha256="8677fb3bd0043aabaa9f3aff6a8ce15f374ff91166ac1cedaefa7d3c884f2053")
CHANGED="ranknf32nonleafmath_vjp_word"
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 raw=raw.encode() if isinstance(raw,str) else raw
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(name):
 s=importlib.util.spec_from_file_location(name,HERE/name);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(path,v):path.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source gate")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 C,S,K=(module(n) for n in ("basis-call-checker.py","basis-source-checker.py","basis-ssa-slot-checker.py"))
 index_raw=C.read(HERE/"source-index.json");index=json.loads(index_raw)
 need(all(f.is_file() and not f.is_symlink() for f in HERE.iterdir()) and {f.name for f in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"entire source inventory")
 for name,want in index["files"].items():
  b=C.read(HERE/name);need(pin(b)==want,"whole source input "+name)
  if name.endswith(".py"):ast.parse(b)
 parent=C.read(a.parent);need(pin(parent)==PARENT,"entire exact3351 parent")
 original=C.functions(parent.decode());need(len(original)==3351,"complete parent census")
 change=json.loads(C.read(HERE/"whole-change.json"));need(change["function"]==CHANGED,"only F32 unary VJP")
 before,after=change["whole_before"],change["whole_after"];e=change["edit"]
 need(original[CHANGED]==before and pin(before)==change["before"] and pin(after)==change["after"],"whole original/replacement identity")
 need(before.count(e["before"])==1 and before.replace(e["before"],e["after"],1)==after and after.replace(e["after"],e["before"],1)==before,"one complete tanh factor change with inverse")
 need(before.split("block sigmoid(",1)[1]==after.split("block sigmoid(",1)[1],"all sigmoid SSA remains identical")
 need('call(tanh_saved_output) {"function":"negf"}' in after and 'call(tanh_negative,tanh_saved_output,tanh_one) {"function":"fmaf"}' in after and 'call(tanh_gradient,tanh_derivative) {"function":"mulf"}' in after,"fused factor then separately rounded gradient product")
 current=dict(original);current[CHANGED]=after
 closure_raw=C.read(HERE/"unchanged-math-closure.json");closure=json.loads(closure_raw)
 need(set(closure)=={"fmaf","negf","mulf","subf","packf","shrjam","addf"},"complete pure integer closure")
 for name,body in closure.items():
  need(original[name]==current[name]==body,"every original mathematical callee byte "+name)
  need(set(re.findall(r'"function":"([^"]+)"',body))<=set(closure),"all transitive mathematical calls frozen")
 need(pin(C.read(HERE/"official-BinaryOpsKernel.cpp"))==dict(bytes=57901,sha256="c0f2ca371d53453c95eb7cceb8bddf757ef32b56921595c2ecb2ae43ac5c9a4c"),"entire official fixed source")
 slots={}
 for name,body in current.items():
  S.check_function(name,body.encode());slots[name]=K.highest_slot(body.encode());need(slots[name]<=2047,"original SSA limit "+name)
 external=C.check_calls(original,current)
 need(parent.decode().count(before)==1,"one exact body in complete source");source=parent.decode().replace(before,after,1)
 need(C.functions(source)==current and len(current)==3351,"complete emitted source parsed")
 need(source.count(after)==1,"one body for inverse");recovered=source.replace(after,before,1)
 need(recovered.encode()==parent and all(current[n]==original[n] for n in original if n!=CHANGED),"entire parent restored and all3350 other bodies unchanged")
 for name,want in index["files"].items():need(pin(C.read(HERE/name))==want,"all source inputs unchanged")
 need(C.read(a.parent)==parent and C.read(HERE/"source-index.json")==index_raw,"parent and index unchanged")
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_text(source);(a.output/"complete-delta.hepta").write_text(after)
 inverse=dict(schema="heptatorch.f32-tanh-vjp-fma.whole-parent-inverse.v1",parent=PARENT,restored_parent=pin(recovered),source=pin(source),change=change,added=[],complete_parent_inverse=True)
 save(a.output/"whole-parent-inverse.json",inverse)
 report=dict(schema="heptatorch.f32-tanh-vjp-fma.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),functions=3351,added=[],changed=[CHANGED],untouched_functions=3350,source_inputs=index,source_index=pin(index_raw),whole_delta=pin(after),whole_parent_inverse=pin(C.read(a.output/"whole-parent-inverse.json")),complete_parent_inverse=True,all3351_function_SSA_checked=True,original_native_highest_SSA_slot_limit=2047,actual_source_highest_SSA_slot=max(slots.values()),whole_call_arities_and_DAG_checked=True,external_calls=external,complete_original_math_closure_unchanged=pin(closure_raw),all3350_other_function_bodies_unchanged=True,entire_sigmoid_branch_unchanged=True,all_graph_allocator_Saved_Version_Owner_and_57_58_functions_unchanged=True,all_F64_functions_unchanged=True,pure_integer_existing_fmaf_no_F64_cast=True,original16_cases_and_comparison_fields_unchanged=True,expected_tensor_words_embedded=False,fixed_CPU_binary_contraction_independently_confirmed=False,all_inputs_unchanged=True,native_built=False,native_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
 save(a.output/"source-admission.json",report);print(json.dumps({k:report[k] for k in ("status","source","functions","changed","whole_delta")}),flush=True)
if __name__=="__main__":main()
