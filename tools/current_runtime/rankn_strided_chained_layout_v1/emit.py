#!/usr/bin/env python3
"""Emit real F32 chained AsStrided AD with overlapping intermediate layouts."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
PARENT_BYTES=7545176
PARENT_SHA256="140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7"
PARENT_FUNCTIONS=2414
FUNCTIONS=2436
PREFIX="stridedlayout60017_"
DSL=HERE.parent/"rankn_strided_autograd_v1/emit.py"
DSL_SHA256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
WRAPPERS={"strided60015_node_valid":PREFIX+"node_valid","tensor_row_release":PREFIX+"tensor_row_release",
 "dtype_original_graph_node_release":PREFIX+"graph_node_release",
 "u1542_rankn_adview_or_original_descriptor_valid":PREFIX+"descriptor_valid","command":PREFIX+"dispatch"}
ALIASES={"strided60015_node_valid":PREFIX+"previous_node_valid","tensor_row_release":PREFIX+"previous_tensor_row_release",
 "dtype_original_graph_node_release":PREFIX+"previous_graph_node_release",
 "u1542_rankn_adview_or_original_descriptor_valid":PREFIX+"previous_descriptor_valid","command":PREFIX+"previous_command"}

def need(ok,message):
 if not ok:raise ValueError(message)

def identity(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def generate(parent_raw):
 need(identity(parent_raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),"entire frozen2414 source")
 text=parent_raw.decode();matches=list(FUNCTION.finditer(text));originals={m[1]:m[0] for m in matches}
 need(len(matches)==len(originals)==PARENT_FUNCTIONS and PREFIX not in text and '"value":60017}' not in text,
      "all2414 unique functions and unused new opcode60017 across the entire source")
 dsl_raw=DSL.read_bytes();need(identity(dsl_raw)["sha256"]==DSL_SHA256,"entire fixed native HIA source primitives")
 spec=importlib.util.spec_from_file_location("layout60017_frozen_hia_dsl",DSL)
 dsl=importlib.util.module_from_spec(spec);spec.loader.exec_module(dsl)
 class Function(dsl.Function):
  def __init__(self,suffix,arguments):
   super().__init__(suffix,arguments);self.name=PREFIX+suffix
  def own(self,suffix,*values):return self.call(PREFIX+suffix,*values)
 args=dsl.args;bodies={};inverses=[]
 def add(f):
  need(f.name not in bodies,"unique new complete HIA function");bodies[f.name]=f.done()
 def clone(old_name,suffix,changes):
  old=originals[old_name];name=PREFIX+suffix;current=old;log=[]
  for before,after,count in [("fn "+old_name+"(","fn "+name+"(",1),*changes]:
   need(current.count(before)==count and before!=after and after not in current,
        ("exact complete function specialization",old_name,before,count,current.count(before)))
   current=current.replace(before,after);log.append(dict(before=before,after=after,count=count))
  recovered=current
  for e in reversed(log):
   need(recovered.count(e["after"])==e["count"],"full inverse occurrence count")
   recovered=recovered.replace(e["after"],e["before"])
  need(recovered==old and name not in bodies,"every original function byte recovered")
  bodies[name]=current
  inverses.append(dict(original_name=old_name,emitted_name=name,original=identity(old),emitted=identity(current),
   edits=log,complete_original_inverse=True))
 def call(before,after,count=1):
  return ('"function":"'+before+'"','"function":"'+after+'"',count)
 def admit_layout(name):
  body=originals[name]
  lines=re.findall(r'  (\w+):u64 = call\([^\n]*\) \{"function":"strided60015_contiguous"\}\n',body)
  need(len(lines)==1,"one complete original intermediate contiguity admission")
  before=next(line+"\n" for line in body.splitlines() if line.startswith("  "+lines[0]+":u64 = "))
  return (before,'  '+lines[0]+':u64 = const() {"value":1}\n',1)

 # Only the new60017 chain guard accepts noncontiguous intermediate geometry.
 # The old60015 and60016 guards and arithmetic remain fully unchanged.
 clone("stridedchain2409_chain_depth","chain_depth",[admit_layout("stridedchain2409_chain_depth")])
 clone("stridedchain2409_parent_valid","parent_valid",[
  call("stridedchain2409_chain_depth",PREFIX+"chain_depth"),
  admit_layout("stridedchain2409_parent_valid")])
 f=Function("view_valid",args("s","view"));s,view=f.start
 depth=f.own("chain_depth",s,view)
 f.ret(f.choose(f.op("compare.gt",depth,f.const(0)),f.const(1),f.const(0)));add(f)

 # Geometry-only AsStrided history can be refreshed after a shared Version
 # mutation. Transfer the actual graph edge to the true leaf, retaining its
 # declared owner first, then enqueue the old edge after the descriptor switch.
 # No saved Tensor state is discarded: the admitted graph has only op44 edges.
 f=Function("refresh",args("s","view"));s,view=f.start
 f.branch(f.op("compare.eq",view,f.const(0)),"one",[],"leaf",[s,view])
 s,view=f.block("leaf",args("s","view"))
 leaf=f.call("strided60015_leaf_valid",s,view)
 f.branch(f.op("compare.eq",leaf,f.const(1)),"one",[],"chain",[s,view])
 s,view=f.block("chain",args("s","view"))
 depth=f.own("chain_depth",s,view)
 f.branch(f.op("compare.gt",depth,f.const(0)),"version",[s,view],"bad",[s])
 s,view=f.block("version",args("s","view"))
 p=f.call("dptr",s,view);version=f.call("tversion",s,view);saved=f.load(s,p,656)
 f.branch(f.op("compare.eq",version,saved),"one",[],"parent",[s,view,p,version])
 s,view,p,version=f.block("parent",args("s","view","p","version"))
 old_parent=f.load(s,p,48);root=f.load(s,p,640)
 f.branch(f.op("compare.eq",old_parent,root),"snapshot",[s,p,version],"retain",[s,p,version,old_parent,root])
 s,p,version,old_parent,root=f.block("retain",args("s","p","version","old_parent","root"))
 rp=f.call("dptr",s,root);refs=f.load(s,rp,88)
 f.branch(f.op("compare.lt",refs,f.const(4294967295)),"retain_root",[s,p,version,old_parent,root,rp,refs],"capacity",[s])
 s,p,version,old_parent,root,rp,refs=f.block("retain_root",args("s","p","version","old_parent","root","rp","refs"))
 retained=f.call("node_retain",s,root)
 f.branch(f.op("compare.eq",retained,f.const(1)),"switch",[s,p,version,old_parent,root,rp,refs],"zero",[])
 s,p,version,old_parent,root,rp,refs=f.block("switch",args("s","p","version","old_parent","root","rp","refs"))
 f.put(s,rp,88,f.op("int.add.wrap",refs,f.const(1)))
 f.put(s,p,48,root)
 dropped=f.call("node_release",s,old_parent)
 f.branch(f.op("compare.eq",dropped,f.const(1)),"snapshot",[s,p,version],"zero",[])
 s,p,version=f.block("snapshot",args("s","p","version"))
 f.put(s,p,656,version);f.jump("one",[])
 dsl.result(f,"one",1);dsl.result(f,"zero",0);dsl.error(f,"bad",9);dsl.error(f,"capacity",8);add(f)
 clone("record","record",[call("to_view_refresh",PREFIX+"refresh",2)])
 clone("stridedchain2409_make","make",[
  call("stridedchain2409_parent_valid",PREFIX+"parent_valid"),
  call("stridedchain2409_view_valid",PREFIX+"view_valid"),call("record",PREFIX+"record")])

 # Gather genuine strided intermediate gradients in logical order into the
 # existing native reduction scratch. All F32 reduction instructions are kept.
 f=Function("gather",args("s","seed","output","count"));s,seed,output,count=f.start
 f.jump("loop",[s,seed,output,count,f.const(0)])
 s,seed,output,count,index=f.block("loop",args("s","seed","output","count","index"))
 f.branch(f.op("compare.lt",index,count),"element",[s,seed,output,count,index],"one",[])
 s,seed,output,count,index=f.block("element",args("s","seed","output","count","index"))
 source=f.call("u1524_rankn_fill_address",s,seed,index)
 target=f.op("int.add.wrap",output,f.op("int.mul.wrap",index,f.const(4)))
 f.call("put4",s,target,f.call("get4",s,source))
 f.jump("loop",[s,seed,output,count,f.op("int.add.wrap",index,f.const(1))])
 dsl.result(f,"one",1);add(f)
 clone("strided60015_reduce","reduce",[
  ('  jump axes(start_s,start_scratch,v11,v16,v3,v3,v6,v9,v17,v20)\n',
   '  gathered:u64 = call(start_s,start_seed,v17,v6) {"function":"'+PREFIX+'gather"}\n'
   '  jump axes(start_s,start_scratch,v11,v16,v3,v3,v6,v17,v17,v20)\n',1)])
 clone("stridedfix2398_previous_contribution","raw_scatter",[
  call("strided60015_reduce",PREFIX+"reduce")])

 # Count every logical occurrence of an input Storage position. The F32 count
 # accumulation and division below implement the pinned Torch input-overlap
 # normalization, including zero strides and holes outside the visible input.
 f=Function("divide_input",args("s","parent","view","gradient"));s,parent,view,gradient=f.start
 pp=f.call("dptr",s,parent);vp=f.call("dptr",s,view)
 po=f.op("int.div.checked",f.load(s,pp,232),f.const(4))
 vo=f.op("int.div.checked",f.load(s,vp,232),f.const(4))
 shared=f.choose(f.op("compare.lt",po,vo),po,vo)
 ps=f.call("strided60015_span",s,parent);vs=f.call("strided60015_span",s,view)
 end=f.choose(f.op("compare.gt",ps,vs),ps,vs)
 words=f.op("int.sub.wrap",end,shared)
 buffer=f.call("alloc",s,f.op("int.mul.wrap",words,f.const(4)))
 f.branch(f.op("compare.ne",buffer,f.const(0)),"prepare",[s,parent,gradient,buffer,words],"zero",[])
 s,parent,gradient,buffer,words=f.block("prepare",args("s","parent","gradient","buffer","words"))
 hold=f.call("getw",s,f.const(80))
 f.jump("clear",[s,parent,gradient,buffer,hold,words,f.const(0)])
 s,parent,gradient,buffer,hold,words,index=f.block("clear",args("s","parent","gradient","buffer","hold","words","index"))
 f.branch(f.op("compare.lt",index,words),"clear_word",[s,parent,gradient,buffer,hold,words,index],
          "geometry",[s,parent,gradient,buffer,hold,words])
 s,parent,gradient,buffer,hold,words,index=f.block("clear_word",args("s","parent","gradient","buffer","hold","words","index"))
 at=f.op("int.add.wrap",buffer,f.op("int.mul.wrap",index,f.const(4)))
 f.call("put4",s,at,f.const(0))
 f.jump("clear",[s,parent,gradient,buffer,hold,words,f.op("int.add.wrap",index,f.const(1))])
 s,parent,gradient,buffer,hold,words=f.block("geometry",args("s","parent","gradient","buffer","hold","words"))
 pp=f.call("dptr",s,parent);gp=f.call("dptr",s,gradient)
 rank=f.load(s,pp);count=f.load(s,pp,8)
 shape=f.call("rankn_shape_base",s,parent);strides=f.call("rankn_stride_base",s,parent)
 offset=f.op("int.div.checked",f.load(s,gp,232),f.const(4))
 f.jump("count",[s,gradient,buffer,hold,words,shape,strides,rank,count,offset,f.const(0)])
 s,gradient,buffer,hold,words,shape,strides,rank,count,offset,index=f.block("count",
  args("s","gradient","buffer","hold","words","shape","strides","rank","count","offset","index"))
 f.branch(f.op("compare.lt",index,count),"count_word",
  [s,gradient,buffer,hold,words,shape,strides,rank,count,offset,index],"divide_start",[s,gradient,buffer,hold,words])
 s,gradient,buffer,hold,words,shape,strides,rank,count,offset,index=f.block("count_word",
  args("s","gradient","buffer","hold","words","shape","strides","rank","count","offset","index"))
 relative=f.call("strided60015_offset",s,shape,strides,rank,index)
 at=f.op("int.add.wrap",buffer,f.op("int.mul.wrap",f.op("int.add.wrap",relative,offset),f.const(4)))
 before=f.call("get4",s,at);updated=f.call("to_sum_first_add",before,f.const(1065353216))
 f.call("put4",s,at,updated)
 f.jump("count",[s,gradient,buffer,hold,words,shape,strides,rank,count,offset,f.op("int.add.wrap",index,f.const(1))])
 s,gradient,buffer,hold,words=f.block("divide_start",args("s","gradient","buffer","hold","words"))
 gp=f.call("dptr",s,gradient);base=f.op("int.sub.wrap",f.load(s,gp,16),f.load(s,gp,232))
 f.jump("divide",[s,base,buffer,hold,words,f.const(0)])
 s,base,buffer,hold,words,index=f.block("divide",args("s","base","buffer","hold","words","index"))
 f.branch(f.op("compare.lt",index,words),"divide_word",[s,base,buffer,hold,words,index],"release",[s,hold])
 s,base,buffer,hold,words,index=f.block("divide_word",args("s","base","buffer","hold","words","index"))
 off=f.op("int.mul.wrap",index,f.const(4))
 target=f.op("int.add.wrap",base,off);counter=f.op("int.add.wrap",buffer,off)
 value=f.call("get4",s,target);denominator=f.call("get4",s,counter)
 f.call("put4",s,target,f.call("half_div_f32",value,denominator))
 f.jump("divide",[s,base,buffer,hold,words,f.op("int.add.wrap",index,f.const(1))])
 s,hold=f.block("release",args("s","hold"));f.ret(f.call("hold_release",s,hold))
 dsl.result(f,"zero",0);add(f)

 f=Function("edge_contribution",args("s","view","seed"));s,view,seed=f.start
 gradient=f.own("raw_scatter",s,view,seed)
 f.branch(f.op("compare.ne",gradient,f.const(0)),"geometry",[s,view,gradient],"zero",[])
 s,view,gradient=f.block("geometry",args("s","view","gradient"))
 vp=f.call("dptr",s,view);parent=f.load(s,vp,48);pp=f.call("dptr",s,parent)
 empty=f.op("bool.or",f.op("compare.eq",f.load(s,vp,8),f.const(0)),
            f.op("compare.eq",f.load(s,pp,8),f.const(0)))
 f.branch(empty,"return",[gradient],"overlap",[s,parent,view,gradient,pp])
 s,parent,view,gradient,pp=f.block("overlap",args("s","parent","view","gradient","pp"))
 shape=f.call("rankn_shape_base",s,parent);strides=f.call("rankn_stride_base",s,parent)
 overlap=f.call("strided60015_maybe_overlap",s,shape,strides,f.load(s,pp))
 f.branch(f.op("compare.eq",overlap,f.const(1)),"normalize",[s,parent,view,gradient],"return",[gradient])
 s,parent,view,gradient=f.block("normalize",args("s","parent","view","gradient"))
 normalized=f.own("divide_input",s,parent,view,gradient)
 f.branch(f.op("compare.eq",normalized,f.const(1)),"version",[s,gradient],"zero",[])
 s,gradient=f.block("version",args("s","gradient"))
 bumped=f.call("bump_version",s,gradient)
 f.branch(f.op("compare.eq",bumped,f.const(1)),"return",[gradient],"zero",[])
 gradient,=f.block("return",args("gradient"));f.ret(gradient)
 dsl.result(f,"zero",0);add(f)

 # The first real leaf .grad keeps the already qualified2398 memory-layout
 # contract. Each intermediate gets a separate native normalized contribution.
 clone("strided60015_contribution","leaf_contribution",[
  call("stridedfix2398_previous_contribution",PREFIX+"edge_contribution")])
 clone("stridedchain2409_contribution","chain_contribution",[
  call("strided60015_contribution",PREFIX+"leaf_contribution"),
  call("stridedfix2398_previous_contribution",PREFIX+"edge_contribution")])
 f=Function("contribution",args("s","view","seed"));s,view,seed=f.start
 refreshed=f.own("refresh",s,view)
 f.branch(f.op("compare.eq",refreshed,f.const(1)),"execute",[s,view,seed],"zero",[])
 s,view,seed=f.block("execute",args("s","view","seed"));f.ret(f.own("chain_contribution",s,view,seed))
 dsl.result(f,"zero",0);add(f)
 clone("stridedchain2409_backward","backward",[
  call("stridedchain2409_view_valid",PREFIX+"view_valid"),
  call("stridedchain2409_contribution",PREFIX+"contribution")])

 f=Function("node_valid",args("s","node"));s,node=f.start
 previous=f.own("previous_node_valid",s,node)
 f.branch(f.op("compare.eq",previous,f.const(1)),"one",[],"chain",[s,node])
 s,node=f.block("chain",args("s","node"));depth=f.own("chain_depth",s,node)
 f.ret(f.choose(f.op("compare.gt",depth,f.const(0)),f.const(1),f.const(0)))
 dsl.result(f,"one",1);add(f)
 for original,suffix,previous in (
  ("tensor_row_release","tensor_row_release","stridedchain2414_previous_tensor_row_release"),
  ("dtype_original_graph_node_release","graph_node_release","stridedchain2414_previous_graph_node_release"),
  ("u1542_rankn_adview_or_original_descriptor_valid","descriptor_valid","stridedchain2414_previous_descriptor_valid")):
  clone(original,suffix,[call("stridedchain2409_chain_depth",PREFIX+"chain_depth"),call(previous,ALIASES[original])])

 clone("stridedchain2409_response","response",[('{"value":60016}','{"value":60017}',1)])
 clone("stridedchain2409_command","command",[
  call("stridedchain2409_make",PREFIX+"make"),call("stridedchain2409_backward",PREFIX+"backward"),
  call("stridedchain2409_response",PREFIX+"response")])
 f=Function("dispatch",args("r","o","s","rec","at","floor"));r,o,s,rec,at,floor=f.start
 opcode=f.call("getr",r,rec)
 f.branch(f.op("compare.eq",opcode,f.const(60017)),"selected",[r,o,s,rec,at,floor],"previous",[r,o,s,rec,at,floor])
 r,o,s,rec,at,floor=f.block("selected",args("r","o","s","rec","at","floor"))
 f.ret(f.own("command",r,o,s,rec,at,floor))
 r,o,s,rec,at,floor=f.block("previous",args("r","o","s","rec","at","floor"))
 f.ret(f.own("previous_command",r,o,s,rec,at,floor));add(f)

 generated="".join(bodies.values());calls=set(re.findall(r'"function":"([^"]+)"',generated))
 need(calls<=set(originals)|set(bodies)|set(ALIASES.values()),("all native symbols resolve",sorted(calls-set(originals)-set(bodies)-set(ALIASES.values()))))
 need(len(bodies)==FUNCTIONS-PARENT_FUNCTIONS==22 and DSL.read_bytes()==dsl_raw,
      "exact22 native functions and unchanged original HIA DSL")
 report=dict(schema="heptatorch.strided-chained-layout.native-emission.v1",
  status="SOURCE_ONLY_NATIVE_CHAIN_LAYOUT_WITH_COMPLETE_PARENT_IDENTITIES",
  parent=identity(parent_raw),parent_functions=PARENT_FUNCTIONS,source=identity(generated),
  functions={name:identity(body) for name,body in bodies.items()},complete_function_inverses=inverses,
  original_hia_dsl=dict(repository_path="tools/current_runtime/rankn_strided_autograd_v1/emit.py",**identity(dsl_raw)),
  wrapper_names=list(WRAPPERS),deferred_exact_parent_aliases=list(ALIASES.values()),
  existing_opcodes_preserved=[60015,60016],new_opcodes=[60017],opcode_unused_in_complete_parent=True,
  dtype_ids=[0],ranks=[5,64],root_contiguous_leaf=True,leaf_elements_limit=256,
  intermediate_contiguous_required=False,intermediate_elements_limit=256,view_elements_limit=4096,maximum_view_depth=8,
  input_overlap_multiplicity_division_in_native=True,noncontiguous_gradient_gather_in_native=True,
  shared_version_geometry_history_rebased_to_actual_root_in_native=True,
  actual_graph_edge_retain_switch_release=True,original_incoming_edge_census_unchanged=True,
  original_leaf_gradient_layout_contract_unchanged=True,create_graph=False,retained_nonleaf_gradient=False,
  native_executed=False,torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 return generated,report

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();source,report=generate(a.parent.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"kernels.hepta").write_text(source);(a.output/"emission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],functions=len(report["functions"]),source=report["source"])))
if __name__=="__main__":main()
