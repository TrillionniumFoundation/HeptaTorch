#!/usr/bin/env python3
"""Add HTOPT066 F32/F64 parameters with full binary64 optimizer scalar options."""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
PARENT_SHA="6b017e067262d460fd415c6475ba78f9ee10a88cfcbc3155277f2595001c3887"
HELPER_SHA="2789ee1f5d25166cbfb08f1e35d3d743b98e2f2061da3c06e71386bca87ca05c"
GENERATOR_SHA="1f79fa6921add7b1850e79d006096fb20a162832672f2ae9d49ce44150191928"
MAGIC=int.from_bytes(b"HTOPT066","little")
OLD_MAGIC=int.from_bytes(b"HTOPT065","little")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec);sys.modules[name]=obj;spec.loader.exec_module(obj);return obj
def helpers(Fn):
 class StateFn(Fn):
  def get(self,s,at,read=False):return self.call("getr" if read else "getw",s,self.const(at) if type(at) is int else at)
 result=[]
 f=StateFn("adam_scalar66_f32_gradient",["mutbuf","u64","u64","u64"]);s,parameter,gradient,cfg=f.start
 maximize=f.get(s,f.add(cfg,64));gradient=f.sel(f.cmp("ne",maximize,0),f.call("negf",gradient),gradient)
 decay=f.get(s,f.add(cfg,32));magnitude=f.call("adam_scalar65_abs",decay);kind=f.get(s,f.add(cfg,40))
 active=f.op("bool.and",[f.cmp("ne",magnitude,0),f.cmp("eq",kind,0)],"bool")
 f.branch(active,"coupled",[parameter,gradient,decay],"unchanged",[gradient])
 parameter,gradient,decay=f.block("coupled",["u64","u64","u64"])
 alpha=f.call("narrow64",decay);f.ret(f.call("fmaf",alpha,parameter,gradient))
 gradient,=f.block("unchanged",["u64"]);f.ret(gradient);result.append(f)
 f=StateFn("adam_scalar66_element",["mutbuf","u64","u64","u64","u64","u64","u64"])
 args=f.start;dtype=f.call("tensor_dtype",args[0],args[1]);f.branch(f.cmp("eq",dtype,0),"f32",args,"f64",args)
 args=f.block("f64",["mutbuf","u64","u64","u64","u64","u64","u64"]);f.ret(f.call("adam_scalar65_amsgrad_element",*args))
 args=f.block("f32",["mutbuf","u64","u64","u64","u64","u64","u64"]);f.branch(f.cmp("ne",args[6],0),"maximum",args,"ordinary",args[:6])
 args=f.block("maximum",["mutbuf","u64","u64","u64","u64","u64","u64"]);f.ret(f.call("adam_scalar66_f32_amsgrad_element",*args))
 args=f.block("ordinary",["mutbuf","u64","u64","u64","u64","u64"]);f.ret(f.call("adam_scalar66_f32_element",*args));result.append(f)
 f=StateFn("adam_scalar66_preflight",["mutbuf","u64","mutbuf"]);s,blob,work=f.start
 size=f.cast(f.op("buffer.len",[work],"usize"),"u64");f.branch(f.cmp("ge",size,128),"begin",[s,blob],"capacity",[s])
 s,=f.block("capacity",["mutbuf"]);f.ret(f.call("terror",s,f.const(3)))
 s,blob=f.block("begin",["mutbuf","u64"]);count=f.get(s,f.add(blob,8));f.jump("loop",s,blob,count,f.const(0))
 s,blob,count,i=f.block("loop",["mutbuf","u64","u64","u64"]);f.branch(f.cmp("lt",i,count),"parameter",[s,blob,count,i],"done",[])
 s,blob,count,i=f.block("parameter",["mutbuf","u64","u64","u64"]);entry=f.call("owned_adam_entry_at",s,blob,i)
 node=f.get(s,entry);incarnation=f.get(s,f.add(entry,8));valid=f.call("private_tensor",s,node,incarnation)
 f.branch(f.cmp("ne",valid,0),"dtype",[s,blob,count,i,node],"invalid",[s])
 s,blob,count,i,node=f.block("dtype",["mutbuf","u64","u64","u64","u64"]);dtype=f.call("tensor_dtype",s,node)
 accepted=f.op("bool.or",[f.cmp("eq",dtype,0),f.cmp("eq",dtype,4)],"bool")
 f.branch(accepted,"next",[s,blob,count,i],"unsupported",[s])
 s,blob,count,i=f.block("next",["mutbuf","u64","u64","u64"]);f.jump("loop",s,blob,count,f.add(i,1))
 f.block("done");f.ret(f.const(1))
 s,=f.block("invalid",["mutbuf"]);f.ret(f.call("terror",s,f.const(9)))
 s,=f.block("unsupported",["mutbuf"]);f.ret(f.call("terror",s,f.const(4)));result.append(f)
 for name,types,results,selected,previous in (
  ("entry",["readbuf","mutbuf","mutbuf","mutbuf"],["u32"],"adam_scalar66_versioned_entry","adam_scalar66_previous_entry"),
  ("frame_valid",["readbuf"],["u64"],"adam_scalar66_frame_valid","adam_scalar66_previous_frame_valid"),
 ):
  f=StateFn(name,types,results);args=f.start
  size=f.op("buffer.len",[args[0]],"usize");enough=f.op("compare.ge",[size,f.const(8,"usize")],"bool")
  f.branch(enough,"identify",args,"previous",args)
  args=f.block("identify",types);magic=f.get(args[0],0,True);f.branch(f.cmp("eq",magic,MAGIC),"selected",args,"previous",args)
  args=f.block("selected",types);f.ret(f.call(selected,*args,ty=results[0]))
  args=f.block("previous",types);f.ret(f.call(previous,*args,ty=results[0]));result.append(f)
 return {f.name:f.text().encode() for f in result}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("parent","source-helpers","math-generator","checkers","output"):ap.add_argument("--"+name,type=Path,required=True)
 a=ap.parse_args()
 parent=a.parent.read_bytes();helperraw=a.source_helpers.read_bytes();generatorraw=a.math_generator.read_bytes()
 assert pin(parent)["sha256"]==PARENT_SHA and pin(helperraw)["sha256"]==HELPER_SHA and pin(generatorraw)["sha256"]==GENERATOR_SHA
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"originals").mkdir();(a.output/"functions").mkdir()
 H=module(a.source_helpers,"scalar66_parent_full_inverse_helpers");G=module(a.math_generator,"scalar66_original_hia_generator")
 B=module(a.checkers/"basis-dense-builder.py","scalar66_dense")
 C=module(a.checkers/"basis-source-checker.py","scalar66_source")
 S=module(a.checkers/"basis-ssa-slot-checker.py","scalar66_ssa")
 old=B.parse_source(parent)["definitions"];assert len(old)==3786
 added=helpers(G.Fn);clones=[]
 def clone(original,new,body=None):
  assert new not in old and new not in added,(original,new)
  before=old[original];after=H.rename(before if body is None else body,new)
  added[new]=after
  clones.append(dict(original=original,derived=new,before=pin(before),after=pin(after),edits=H.full_diff(before,after)))
  (a.output/"originals"/(original+".hepta")).write_bytes(before)
 def replace(body,before,after):return H.replace_once(body,before,after)
 preflight=added.pop("adam_scalar66_preflight")
 clone("adam_scalar65_preflight","adam_scalar66_preflight",preflight)
 clone("entry","adam_scalar66_previous_entry");clone("frame_valid","adam_scalar66_previous_frame_valid")
 clone("adam_scalar65_frame_valid","adam_scalar66_frame_valid",replace(old["adam_scalar65_frame_valid"],str(OLD_MAGIC),str(MAGIC)))
 clone("adam_scalar65_versioned_entry","adam_scalar66_versioned_entry",H.replace_calls(old["adam_scalar65_versioned_entry"],{"adam_scalar65_frame_valid":"adam_scalar66_frame_valid","adam_scalar65_ua_entry":"adam_scalar66_ua_entry"}))
 clone("adam_scalar65_ua_entry","adam_scalar66_ua_entry",H.replace_calls(old["adam_scalar65_ua_entry"],{"adam_scalar65_frame_valid":"adam_scalar66_frame_valid","adam_scalar65_optimizer_command":"adam_scalar66_optimizer_command"}))
 clone("adam_scalar65_optimizer_command","adam_scalar66_optimizer_command",H.replace_calls(old["adam_scalar65_optimizer_command"],{"adam_scalar65_command":"adam_scalar66_command"}))
 clone("adam_scalar65_command","adam_scalar66_command",H.replace_calls(old["adam_scalar65_command"],{"adam_scalar65_step":"adam_scalar66_step"}))
 clone("adam_scalar65_step","adam_scalar66_step",H.replace_calls(old["adam_scalar65_step"],{"adam_scalar65_preflight":"adam_scalar66_preflight","adam_scalar65_step_loop":"adam_scalar66_step_loop"}))
 clone("adam_scalar65_step_loop","adam_scalar66_step_loop",H.replace_calls(old["adam_scalar65_step_loop"],{"adam_scalar65_apply":"adam_scalar66_apply"}))
 clone("adam_scalar65_apply","adam_scalar66_apply",H.replace_calls(old["adam_scalar65_apply"],{"adam_scalar65_amsgrad_element":"adam_scalar66_element"}))
 parameter=replace(old["adam_scalar65_parameter"],'  v36:u64 = call(v25,v35) {"function":"mul64"}',
   '  s66_factor32:u64 = call(v35) {"function":"narrow64"}\n  v36:u64 = call(v25,s66_factor32) {"function":"mulf"}')
 clone("adam_scalar65_parameter","adam_scalar66_f32_parameter",parameter)
 for original,new in (("owned_adam_element","adam_scalar66_f32_element"),("owned_amsgrad_element4","adam_scalar66_f32_amsgrad_element")):
  body=old[original]
  body=H.replace_calls(body,{"owned_adam_gradient":"adam_scalar66_f32_gradient","adam_parameter":"adam_scalar66_f32_parameter"})
  edits=[
   ('  v32:u64 = const() {"value":1065353216}','  v32:u64 = const() {"value":4607182418800017408}'),
   ('  v33:u64 = call(v32,v28) {"function":"subf"}','  s66_complement1_64:u64 = call(v32,v28) {"function":"sub64"}\n  v33:u64 = call(s66_complement1_64) {"function":"narrow64"}'),
   ('  v35:u64 = call(v32,v30) {"function":"subf"}','  s66_complement2_64:u64 = call(v32,v30) {"function":"sub64"}\n  v35:u64 = call(s66_complement2_64) {"function":"narrow64"}'),
   ('  v38:u64 = call(v30,v37) {"function":"mulf"}','  s66_beta2_32:u64 = call(v30) {"function":"narrow64"}\n  v38:u64 = call(s66_beta2_32,v37) {"function":"mulf"}'),
   ('  v50:u64 = call(v49) {"function":"sqrtf"}','  s66_sqrt_correction2_64:u64 = call(v49) {"function":"l9_f64_sqrt_word"}\n  v50:u64 = call(s66_sqrt_correction2_64) {"function":"narrow64"}'),
   ('  v54:u64 = call(v51,v53) {"function":"addf"}','  s66_epsilon32:u64 = call(v53) {"function":"narrow64"}\n  v54:u64 = call(v51,s66_epsilon32) {"function":"addf"}'),
   ('  v55:u64 = call(v45,v44) {"function":"divf"}','  s66_step_size64:u64 = call(v45,v44) {"function":"div64"}\n  v55:u64 = call(s66_step_size64) {"function":"narrow64"}'),
  ]
  for before,after in edits:body=replace(body,before,after)
  clone(original,new,body)
 current=dict(old);current["entry"]=added.pop("entry");current["frame_valid"]=added.pop("frame_valid")
 assert len(added)==16 and not(set(current)&set(added));current.update(added)
 source=b"hia-asm.v1 hepta.hia.program.v8 combined_scalar66_storage_v1\n"+b"".join(current.values())
 (a.output/"aggregate.hepta").write_bytes(source)
 parsed=B.parse_source(source);definitions=parsed["definitions"];assert len(definitions)==3802
 for name,body in definitions.items():C.check_function(name,body)
 slots=S.inspect_source(source,B)
 assert all(definitions[name]==body for name,body in old.items() if name not in ("entry","frame_valid"))
 restored={name:(H.rename(definitions["adam_scalar66_previous_"+name],name) if name in ("entry","frame_valid") else definitions[name]) for name in old}
 assert parent.split(b"\n",1)[0]+b"\n"+b"".join(restored.values())==parent
 external={}
 for name,body in definitions.items():
  for match in re.finditer(rb'call\(([^()]*)\) \{"function":"([^"]+)"\}',body):
   callee=match[2].decode();argc=len(match[1].split(b",")) if match[1] else 0
   if callee in definitions:
    params=definitions[callee].split(b"\n",1)[0].split(b"(",1)[1].split(b")",1)[0]
    assert argc==(len(params.split(b",")) if params else 0),(name,callee,argc)
   else:external.setdefault(callee,set()).add(argc)
 for name in [*added,"entry","frame_valid"]:(a.output/"functions"/(name+".hepta")).write_bytes(definitions[name])
 report=dict(schema="heptatorch.scalar66.f32-wide.complete-source.v1",status="PASS_COMPLETE_SOURCE_GRAMMAR_SSA_INVERSES",parent=pin(parent),source=pin(source),source_helpers=pin(helperraw),math_generator=pin(generatorraw),functions=3802,unchanged_parent_functions=3784,added_functions=sorted(added),changed_functions=["entry","frame_valid"],highest_ssa_slot=max(row["highest_ssa_slot"] for row in slots),whole_parent_inverse=True,whole_clones=clones,external_calls={k:sorted(v) for k,v in sorted(external.items())},protocol="HTOPT066",protocol_version=1,old_HTOPT065_F32_refusal_preserved=True,new_preflight_parameter_dtypes=[0,4],power_scratch_minimum_bytes=128,old_temporary_disk_output_recovered=False,native_executed=False,numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)
 (a.output/"derivation.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in report.items() if k!="whole_clones"},sort_keys=True),flush=True)
if __name__=="__main__":main()
