#!/usr/bin/env python3
"""Full-source and actual routing negative controls; no compilation or native execution."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(p,name):
 path=HERE/name;return p.module(path,p.sha(p.read(path)),"softmin_"+name.replace(".","_"))
def changed(p,body,before,after):
 return p.once(body,before.encode(),after.encode())
def local_variants(p,parent,candidate):
 rows=p.bodies(candidate);variants=[]
 def add(label,name,before,after):
  body=changed(p,rows[name],before,after);variants.append((label,p.once(candidate,rows[name],body)))
 for label,before,after in(
  ("wrong_neg_graph",'neg_operation:u64 = const() {"value":6}','neg_operation:u64 = const() {"value":5}'),
  ("wrong_normalization_graph",'softmax_operation:u64 = const() {"value":20}','softmax_operation:u64 = const() {"value":21}'),
  ("dimension_replaced_by_negative","negative_s,dimension_s","negative_s,negative_s"),
  ("skip_early_refresh","branch invalid failure() refresh(s,input,dimension)","branch invalid failure() negate(s,input,dimension)"),
  ("reversed_input_guard","branch invalid failure() refresh(s,input,dimension)","branch invalid refresh(s,input,dimension) failure()"),
  ("reversed_refresh_guard","branch refresh_failed failure() negate(sr,xr,dr)","branch refresh_failed negate(sr,xr,dr) failure()"),
  ("reversed_neg_refusal","branch negative_failed failure() normalize(sn,negative,dn)","branch negative_failed normalize(sn,negative,dn) failure()"),
  ("return_hidden_temp","ret(result)","ret(negative_s)"),
  ("return_nonzero_after_refusal",'failed:u64 = const() {"value":0}','failed:u64 = const() {"value":1}'),
  ("refresh_wrong_node",'call(sr,xr) {"function":"to_view_refresh"}','call(sr,dr) {"function":"to_view_refresh"}'),
  ("negate_dimension_instead_input",'call(sn,neg_operation,xn)','call(sn,neg_operation,dn)'),
  ("return_wrong_parent_object",'call(ss,softmax_operation,negative_s,dimension_s)','call(ss,softmax_operation,dimension_s,dimension_s)'),
  ("extra_manual_node_release","  ret(result)","  released:u64 = call(ss,negative_s) {\"function\":\"node_release\"}\n  ret(result)"),
  ("refresh_removed_from_entry",'call(sr,xr) {"function":"to_view_refresh"}','call(sr,xr) {"function":"valid_f32"}'),
 ):
  add(label,"native_f32_softmin",before,after)
 for label,before,after in(
  ("wrong_selector",'softmin_code:u64 = const() {"value":65563}','softmin_code:u64 = const() {"value":65562}'),
  ("reverse_selector","branch selected reserved(request,s,record_offset,input) previous(request,s,record_offset,operation,input)",
   "branch selected previous(request,s,record_offset,operation,input) reserved(request,s,record_offset,input)"),
  ("discard_other_operation","call(rp,sp,ap,op,xp)","call(rp,sp,ap,xp,xp)"),
  ("reverse_reserved_guard","branch reserved_valid dimension(rr,sr,ar,xr) bad_reserved(sr)",
   "branch reserved_valid bad_reserved(sr) dimension(rr,sr,ar,xr)"),
  ("skip_reserved_validation","branch selected reserved(request,s,record_offset,input) previous(request,s,record_offset,operation,input)",
   "branch selected dimension(request,s,record_offset,input) previous(request,s,record_offset,operation,input)"),
  ("wrong_reserved_error",'error:u64 = const() {"value":7}','error:u64 = const() {"value":1}'),
  ("wrong_dim_word",'dim_offset:u64 = const() {"value":24}','dim_offset:u64 = const() {"value":32}'),
  ("wrong_input_forwarded","call(sd,xd,raw_dimension)","call(sd,raw_dimension,raw_dimension)"),
  ("lose_raw_dimension","call(sd,xd,raw_dimension)","call(sd,xd,xd)"),
  ("return_input_not_output","ret(output)","ret(xd)"),
  ("reserved32_ignored","compare.eq(word32,zero_reserved)","compare.eq(word40,zero_reserved)"),
  ("reserved40_ignored","compare.eq(word40,zero_reserved)","compare.eq(word32,zero_reserved)"),
  ("reserved48_ignored","compare.eq(word48,zero_reserved)","compare.eq(word56,zero_reserved)"),
  ("reserved56_ignored","compare.eq(word56,zero_reserved)","compare.eq(word48,zero_reserved)"),
  ("second_pair_ignored","bool.and(first_pair,second_pair)","bool.and(first_pair,first_pair)"),
 ):
  add(label,"native_parameterized_elu_unary",before,after)
 for name in sorted(p.ADDED|p.CHANGED):
  body=rows[name];variants.append(("missing_"+name,p.once(candidate,body,b"")))
  variants.append(("duplicate_"+name,candidate+body))
 variants.append(("unknown_extra_complete_function",candidate+b"fn softmin_unknown(x:u64) -> (u64) effects(read) entry(a)\nblock a(x:u64)\n  ret(x)\nend\n"))
 variants.append(("changed_parent_entry",p.once(candidate,rows["entry"],rows["entry"].replace(b"\n",b"\n\n",1))))
 p.need(len({name for name,_ in variants})==len(variants)and len({p.sha(raw)for _,raw in variants})==len(variants),"unique complete negative candidates")
 return variants
def run(p,parent,candidate,output):
 output=Path(output);output.mkdir(parents=True,exist_ok=False)
 p.need(p.recover_parent(candidate)==parent and p.apply_extension(parent)==candidate,"two independent positive source directions")
 parsed=p.generic_parse(candidate);model=load(p,"source_model.py")
 kernels=p.bodies(p.kernel_bytes(),False);positive=model.exercise(kernels)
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
   try:model.exercise({n:bad[n]for n in kernels})
   except(ValueError,KeyError,AssertionError)as e:semantic=dict(error=type(e).__name__,message=str(e));model_rejected+=1
   else:raise ValueError("actual routing predicate accepted "+label)
  rows.append(dict(name=label,damaged_source_sha256=p.sha(damaged),damaged_source_bytes=len(damaged),
   production_refusals=refusals,routing_model_refusal=semantic))
 result=dict(status="PASS_SOFTMIN_COMPLETE_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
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
