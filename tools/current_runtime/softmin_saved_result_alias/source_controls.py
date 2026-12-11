#!/usr/bin/env python3
"""Full-source Saved-output alias controls; original numerical and audit functions stay frozen."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(p,name):
 path=HERE/name;return p.module(path,p.sha(p.read(path)),"softmin_saved_alias_"+name.replace(".","_"))
def changed(p,body,before,after):
 return p.once(body,before.encode(),after.encode())
def local_variants(p,parent,candidate):
 rows=p.bodies(candidate);variants=[]
 def add(label,name,before,after):
  body=changed(p,rows[name],before,after);variants.append((label,p.once(candidate,rows[name],body)))
 semantic=[
 ("origin_live_guard","native_softmin_saved_alias_origin","compare.eq(v16,v17)","compare.ne(v16,v17)"),
 ("origin_input_requires","native_softmin_saved_alias_origin","compare.eq(v27,v28)","compare.ne(v27,v28)"),
 ("origin_private_guard","native_softmin_saved_alias_origin","compare.eq(v47,v48)","compare.ne(v47,v48)"),
 ("origin_missing_parent_guard","native_softmin_saved_alias_origin","compare.gt(v56,v57)","compare.ge(v56,v57)"),
 ("origin_second_edge_guard","native_softmin_saved_alias_origin","compare.eq(v77,v57)","compare.eq(v57,v57)"),
 ("origin_parent_order","native_softmin_saved_alias_origin","compare.lt(v96,v97)","compare.ge(v96,v97)"),
 ("origin_storage_field","native_softmin_saved_alias_origin",'v112:u64 = const() {"value":216}','v112:u64 = const() {"value":224}'),
 ("origin_stride_guard","native_softmin_saved_alias_origin","compare.eq(v170,v173)","compare.eq(v170,v170)"),
 ("origin_rank_guard","native_softmin_saved_alias_origin","compare.eq(v100,v101)","compare.eq(v100,v100)"),
 ("origin_version_guard","native_softmin_saved_alias_origin","compare.eq(v122,v125)","compare.eq(v122,v122)"),
 ("origin_error","native_softmin_saved_alias_origin",'v185:u64 = const() {"value":9}','v185:u64 = const() {"value":1}'),
 ("getter_freed_gate","native_softmin_saved_result_get","branch v48 freed(v39) saved_handle(v39,v40,v41,v42,v43)","branch v48 saved_handle(v39,v40,v41,v42,v43) freed(v39)"),
 ("getter_saved_version","native_softmin_saved_result_get",'{"function":"graph_saved_check"}','{"function":"native_softmin_saved_alias_origin"}'),
 ("getter_freed_error","native_softmin_saved_result_get",'v119:u64 = const() {"value":10}','v119:u64 = const() {"value":6}'),
 ("getter_capture_failure","native_softmin_saved_result_get","branch v79 zero() bind_original(v74,v75,v77,v76)","branch v79 bind_original(v74,v75,v77,v76) zero()"),
 ("getter_wrong_public_result","native_softmin_saved_result_get","ret(v117)","ret(v116)"),
 ("getter_wrong_alias_selector","binary_saved_get",'const() {"value":2}','const() {"value":1}'),
 ("backward_bypass_shared_root","history_backward_root","ret(v15)","ret(v14)"),
 ("route_bypass_alias","history_route_new_edges","compare.eq(v24,v25)","compare.ne(v24,v25)"),
 ("route_wrong_canonical_node","history_route_new_edges",'{"function":"native_softmin_saved_alias_origin"}','{"function":"dptr"}'),
 ("retain_first_registration_gate","retained_enable","compare.eq(v37,v40)","compare.ne(v37,v40)"),
 ("retain_weak_target_encoding","retained_enable",'v51:u64 = const() {"value":65536}','v51:u64 = const() {"value":32768}'),
 ("retain_wrong_public_bit","retained_enable",'v62:u64 = const() {"value":131072}','v62:u64 = const() {"value":65536}'),
 ("unpack_requires_grad","native_softmin_saved_result_unpack",'softmin_requires_one:u64 = const() {"value":1}','softmin_requires_one:u64 = const() {"value":0}'),
 ("unpack_shared_graph","native_softmin_saved_result_unpack","call(v162,v166,softmin_alias_graph,softmin_origin_b13,softmin_second_parent)","call(v162,v166,softmin_alias_graph,v166,softmin_second_parent)"),
 ("unpack_internal_saved_admission","native_softmin_saved_result_unpack",'{"function":"so_saved_live"}','{"function":"public_saved"}'),
 ("unpack_storage_retention","native_softmin_saved_result_unpack",'v54:u64 = call(v41,v50) {"function":"so_storage_retain"}','v54:u64 = const() {"value":0}'),
 ("unpack_version_retention","native_softmin_saved_result_unpack",'v75:u64 = call(v57,v64) {"function":"so_version_retain"}','v75:u64 = const() {"value":0}'),
 ]
 for label,name,before,after in semantic:add(label,name,before,after)
 for name in sorted(p.ADDED|p.CHANGED):
  body=rows[name];variants.append(("missing_"+name,p.once(candidate,body,b"")))
  variants.append(("duplicate_"+name,candidate+body))
 variants.append(("unknown_extra_complete_function",candidate+b"fn softmin_saved_alias_unknown(x:u64) -> (u64) effects(read) entry(a)\nblock a(x:u64)\n  ret(x)\nend\n"))
 for name in ("entry","record_body","binary_saved_audit","saved_create","so_audit","gradient_apply","partial_apply_node","unpack_saved"):
  variants.append(("changed_parent_"+name,p.once(candidate,rows[name],rows[name].replace(b"\n",b"\n\n",1))))
 p.need(len({name for name,_ in variants})==len(variants)and len({p.sha(raw)for _,raw in variants})==len(variants),"unique complete negative candidates")
 return variants
def run(p,parent,candidate,output):
 output=Path(output);output.mkdir(parents=True,exist_ok=False)
 p.need(p.recover_parent(candidate)==parent and p.apply_extension(parent)==candidate,"two independent positive source directions")
 parsed=p.generic_parse(candidate);model=load(p,"source_model.py")
 kernels=p.bodies(p.kernel_bytes(),False);positive=model.exercise(p.bodies(candidate))
 rows=[];model_rejected=0
 for label,damaged in local_variants(p,parent,candidate):
  refusals=[]
  for path in("entire_parent_inverse","entire_forward_projection"):
   try:
    if path=="entire_parent_inverse":p.recover_parent(damaged)
    else:p.need(p.apply_extension(parent)==damaged,"entire candidate equals independently constructed projection")
   except(ValueError,KeyError,AssertionError)as e:refusals.append(dict(path=path,error=type(e).__name__,message=str(e)))
   else:raise ValueError("production source accepted "+label)
  need_model=not label.startswith(("missing_","duplicate_","unknown_","changed_parent_"))
  semantic=None
  if need_model:
   bad=p.bodies(damaged)
   try:model.exercise(bad)
   except(ValueError,KeyError,AssertionError)as e:semantic=dict(error=type(e).__name__,message=str(e));model_rejected+=1
   else:raise ValueError("actual routing predicate accepted "+label)
  rows.append(dict(name=label,damaged_source_sha256=p.sha(damaged),damaged_source_bytes=len(damaged),
   production_refusals=refusals,routing_model_refusal=semantic))
 result=dict(status="PASS_SOFTMIN_SAVED_ALIAS_COMPLETE_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  corrupted_candidates=len(rows),production_refusals=sum(len(x["production_refusals"])for x in rows),
  semantic_corruptions_rejected=model_rejected,actual_HIA_routing_positive_cases=positive["cases"],
  all_function_SSA_and_original_ABI_verified=True,blocks=parsed["blocks"],
  original_functions_byte_identical=p.PARENT_FUNCTIONS-len(p.CHANGED),
  complete_original_parent_byte_inverse=True,controls=rows,
  native_execution_performed=False,compiler_executed=False,numerical_qualification_transferred=False)
 for name,value in(("routing-model.json",positive),("report.json",result)):
  with(output/name).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
 print(json.dumps({k:result[k]for k in("status","corrupted_candidates","production_refusals","semantic_corruptions_rejected","actual_HIA_routing_positive_cases")}),flush=True)
 return result
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in("parent-source","candidate-source","output"):ap.add_argument("--"+name,type=Path,required=True)
 a=ap.parse_args();path=HERE/"project.py";spec=importlib.util.spec_from_file_location("softmin_controls_project",path);p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile(path.read_bytes(),str(path),"exec"),p.__dict__)
 run(p,p.read(a.parent_source.resolve(strict=True),p.PARENT),p.read(a.candidate_source.resolve(strict=True),p.source_sha256()),a.output)
if __name__=="__main__":main()
