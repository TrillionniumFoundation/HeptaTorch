#!/usr/bin/env python3
"""Actual-source rejection controls for bounded F32 rsqrt; no native execution."""
import argparse,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def variants(p,candidate):
 rows=p.bodies(candidate)
 def changed(name,a,b):
  return p.replace(candidate,rows[name],p.replace(rows[name],a,b))
 result=[("truncated-source",candidate[:-1]),("extra-byte",candidate+b"\n"),("wrong-envelope",candidate.replace(b"heptatorch_runtime",b"incorrect_runtime",1))]
 edits=[
 ("omit-cube-channels-last-normalization","native_rsqrt_cube_stride",b'call(scl,pcl) {"function":"native_rsqrt_result_channels_last"}',b'const() {"value":0}'),
 ("wrong-cube-stride-role","native_rsqrt_cube_stride",b'saved_offset:u64 = const() {"value":128}',b'saved_offset:u64 = const() {"value":496}'),
 ("priority-uses-unmaterialized-cube","native_rsqrt_gradient_priority",b'call(ss,ps,axs) {"function":"native_rsqrt_cube_stride"}',b'call(ss,right_at) {"function":"getw"}'),
 ("wrong-selector","unary",b'{"value":65562}',b'{"value":65561}'),
 ("wrong-backward-graph","partial_apply_node",b'{"value":83}',b'{"value":82}'),
 ("wrong-forward-graph","native_f32_rsqrt",b'{"value":83}',b'{"value":82}'),
 ("wrong-description-graph","to_original_incoming_describe",b'{"value":83}',b'{"value":82}'),
 ("missing-f32-admission","unary",b'call(sa,xa) {"function":"valid_f32"}',b'const() {"value":1}'),
 ("recursive-dispatch","unary",b'{"function":"rsqrt_previous_unary"}',b'{"function":"unary"}'),
 ("missing-view-refresh","native_f32_rsqrt",b'call(s0,x0) {"function":"to_view_refresh"}',b'const() {"value":1}'),
 ("wrong-forward-layout","native_f32_rsqrt",b'call(sl,yl,xl,xl)',b'call(sl,yl,yl,yl)'),
 ("missing-real-parent","native_f32_rsqrt",b'call(sr,yr2,graph_operation,xr,zr)',b'call(sr,yr2,graph_operation,zr,zr)'),
 ("spurious-second-parent","native_f32_rsqrt",b'call(sr,yr2,graph_operation,xr,zr)',b'call(sr,yr2,graph_operation,xr,xr)'),
 ("forward-returns-root","native_rsqrt_word",b'call(one,root) {"function":"divf"}',b'call(root,one) {"function":"divf"}'),
 ("forward-loses-nan-payload","native_rsqrt_word",b'quieted:u64 = bit.or(qword,quiet_bit)',b'quieted:u64 = const() {"value":2143289344}'),
 ("forward-loses-invalid-sign","native_rsqrt_word",b'{"value":4290772992}',b'{"value":2143289344}'),
 ("forward-rejects-negative-zero","native_rsqrt_word",b'bool.and(negative,nonzero)',b'bool.or(negative,nonzero)'),
 ("wrong-gradient-half","native_rsqrt_gradient_word",b'{"value":3204448256}',b'{"value":1056964608}'),
 ("gradient-omits-cube","native_rsqrt_gradient_word",b'call(square,saved_result,left_priority)',b'call(square,left_priority,left_priority)'),
 ("gradient-reassociated-rounding","native_rsqrt_gradient_word",b'call(scaled_seed,cube,priority)',b'call(seed,cube,priority)'),
 ("gradient-recomputed-from-input","native_f32_rsqrt_backward",b'call(se,ye,ie) {"function":"tget"}',b'call(se,xe,ie) {"function":"tget"}'),
 ("wrong-gradient-target","native_f32_rsqrt_backward",b'call(se,xe,ie,contribution)',b'call(se,ye,ie,contribution)'),
 ("reversed-gradient-inputs","native_f32_rsqrt_backward",b'call(g,x,priority)',b'call(x,g,priority)'),
 ("wrong-nan-priority","native_rsqrt_multiply_words",b'compare.eq(pp,right_priority)',b'compare.ne(pp,right_priority)'),
 ("wrong-nan-quiet-bit","native_rsqrt_multiply_words",b'{"value":4194304}',b'{"value":0}'),
 ("missing-invalid-zero-infinity","native_rsqrt_multiply_words",b'bool.or(invalid_left,invalid_right)',b'bool.and(invalid_left,invalid_right)'),
 ("wrong-edge","to_original_incoming_describe",b'compare.ne(ve,zero_v)',b'compare.eq(ve,zero_v)'),
 ("wrong-parent","to_original_incoming_describe",b'compare.ne(vt,input_id)',b'compare.eq(vt,input_id)'),
 ("borrowed-gradient","to_original_incoming_describe",b'owned:u64 = const() {"value":2}',b'owned:u64 = const() {"value":1}'),
 ("wrong-scratch-span","to_original_incoming_describe",b'work_bytes:u64 = const() {"value":88}',b'work_bytes:u64 = const() {"value":80}'),
 ("use-raw-seed-layout","native_rsqrt_gradient_priority",b'call(ss,ps,axs) {"function":"native_rsqrt_scaled_seed_stride"}',b'call(ss,left_at) {"function":"getw"}'),
 ("wrong-scaled-seed-stride-source","native_rsqrt_scaled_seed_stride",b'offset:u64 = const() {"value":496}',b'offset:u64 = const() {"value":128}'),
 ("wrong-scaled-seed-axis-order","native_rsqrt_scaled_seed_stride",b'call(s,p,base,base)',b'call(s,p,p,p)'),
 ("wrong-scaled-seed-size-source","native_rsqrt_ordered_stride",b'shape_offset:u64 = const() {"value":96}',b'shape_offset:u64 = const() {"value":128}'),
 ("wrong-direct-seed-layout","native_rsqrt_incoming_layout",b'call(sss,ssp,ssa) {"function":"native_rsqrt_scaled_seed_stride"}',b'call(sss,incoming_at) {"function":"getw"}'),
 ("wrong-mul-order","native_rsqrt_incoming_layout",b'call(gs,gp,gg,gi)',b'call(gs,gp,gi,gg)'),
 ("wrong-scaled-seed-empty-product","native_rsqrt_ordered_stride",b'int.mul.wrap(strides,size_s)',b'int.add.wrap(strides,size_s)'),
 ]
 for label,name,a,b in edits:result.append((label,changed(name,a,b)))
 for name,before,after in p.HOOKS:result.append(("missing-hook/"+name,p.replace(candidate,after,before)))
 for name in sorted(p.ADDED|p.CHANGED):result.append(("missing-function/"+name,p.replace(candidate,rows[name],b"")))
 p.need(len(result)==len({name for name,_ in result})==len({p.sha(raw) for _,raw in result}),"distinct complete source mutations")
 return result
def local_variants(p,parent,candidate):
 p.need(p.sha(parent)==p.PARENT,"fixed original parent")
 return [(n,b,{"actual_complete_source_mutation":True,"scope":"rsqrt-local"}) for n,b in variants(p,candidate)]
def interpret(raw,env):
 env=dict(env)
 for line in raw.decode().splitlines():
  m=re.fullmatch(r'  (\w+):\w+ = ([\w.]+)\((.*?)\)(?: (\{.*\}))?',line);assert m,line
  name,op,operands,attrs=m.groups();v=[] if not operands else [env[a] for a in operands.split(",")]
  if op=="const":value=json.loads(attrs)["value"]
  elif op=="compare.eq":value=v[0]==v[1]
  elif op=="bool.or":value=bool(v[0] or v[1])
  elif op=="select":value=v[1] if v[0] else v[2]
  else:raise ValueError(op)
  env[name]=value
 return env
def membership(p,candidate):
 rows=p.bodies(candidate);cases=0
 for name,before,after in p.HOOKS:
  p.need(rows[name].count(after)==1,"full actual hook")
  for graph in range(86):
   for previous in (False,True):
    for other in (False,True):
     env={"v357":graph,"v6":graph,"v61":graph,"save_output":previous,"rrelu_or_previous":previous,"v11":other,"v377":37,"v365":19,"rrelu_preserve_previous":previous,"rrelu_preserve_selected":other}
     actual=interpret(after,env)
     if name=="record_body":p.need(actual["v402"]==(37 if previous or graph==83 else 19),"Saved-result membership")
     elif name=="gradient_direct":p.need(actual["direct_edge"]==bool(previous or other or graph==83),"direct-edge membership")
     else:p.need(actual["v63"]==bool(previous or other or graph==83),"pre-allocation preserve membership")
     cases+=1
 old=p.bodies(p.recover_parent(candidate))["record_body"]
 p.need(rows["record_body"].split(p.HOOKS[0][2])[0]==old.split(p.HOOKS[0][1])[0],"all earlier Saved-input membership byte-identical")
 return {"cases":cases,"saved_input_membership_unchanged":True,"saved_result_graph":83,"preserve_graph":83}
def run_local(p,parent,candidate):
 derivation=load(HERE/"derive_native.py","rsqrt_derivation").observe(p,parent)
 abi=load(HERE/"check_source_abi.py","rsqrt_static_abi").observe(p,candidate)
 predicates=membership(p,candidate);controls=[]
 for label,bad,origin in local_variants(p,parent,candidate):
  count=0
  for verifier in (lambda:p.recover_parent(bad),lambda:p.verify_parent(parent,bad)):
   try:verifier()
   except (ValueError,KeyError):count+=1
   else:raise AssertionError("corrupted actual source admitted: "+label)
  p.need(count==2,"both production source readers reject")
  controls.append({"name":label,"sha256":p.sha(bad),"refusals":count,"origin":origin})
 return {"status":"PASS_LOCAL_SOURCE_CONTROLS_ONLY","functions":p.FUNCTIONS,"source_sha256":p.sha(candidate),"local_corrupted_sources":len(controls),"production_refusals":2*len(controls),"controls":controls,"static_interfaces":abi,"shared_membership":predicates,"tensor_derivation":derivation,"inherited_numeric_PASS_transferred":False,"native_executed":False}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--parent-source",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 p=load(HERE/"project.py","rsqrt_production");watched=p.verify_inputs();parent=p.read(args.parent_source.resolve(),p.PARENT);candidate=p.apply_extension(parent)
 result=run_local(p,parent,candidate)
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all inputs unchanged")
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({k:result[k] for k in ("status","functions","source_sha256","local_corrupted_sources","production_refusals")},sort_keys=True),flush=True)
if __name__=="__main__":main()
