#!/usr/bin/env python3
"""Emit retained nonleaf F32 chained AsStrided gradients in native HIA."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
HERE=Path(__file__).resolve().parent
PARENT_BYTES=7753187
PARENT_SHA256="d7665cd46ac8cc62f1296e0647e5306de8dae781e3d9331dae49e6fa0effc0fb"
PARENT_FUNCTIONS=2448
FUNCTIONS=2478
PREFIX="stridedretain60018_"
DSL=HERE.parent/"rankn_strided_autograd_v1/emit.py"
DSL_SHA256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
WRAPPERS={"strided60015_node_valid":PREFIX+"node_valid","tensor_row_release":PREFIX+"tensor_row_release",
 "dtype_original_graph_node_release":PREFIX+"graph_node_release",
 "u1542_rankn_adview_or_original_descriptor_valid":PREFIX+"descriptor_valid","command":PREFIX+"dispatch",
 "strided60015_backward":PREFIX+"legacy15_backward",
 "stridedchain2409_backward":PREFIX+"legacy16_backward",
 "stridedlayout60017_backward":PREFIX+"legacy17_backward",
 "strided60015_drop":PREFIX+"drop"}
ALIASES={name:PREFIX+"previous_"+target.removeprefix(PREFIX) for name,target in WRAPPERS.items()}
ALIASES["command"]=PREFIX+"previous_command"
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def generate(parent_raw):
 need(identity(parent_raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),"entire frozen2448 source")
 text=parent_raw.decode();matches=list(FUNCTION.finditer(text));originals={m[1]:m[0] for m in matches}
 need(len(matches)==len(originals)==PARENT_FUNCTIONS and PREFIX not in text
      and not re.search(r'"value"\s*:\s*60018\b',text),"all2448 unique functions and globally unused60018")
 dsl_raw=DSL.read_bytes();need(identity(dsl_raw)["sha256"]==DSL_SHA256,"entire fixed HIA emission primitives")
 spec=importlib.util.spec_from_file_location("retained60018_exact_hia_dsl",DSL)
 dsl=importlib.util.module_from_spec(spec);spec.loader.exec_module(dsl)
 class Function(dsl.Function):
  def __init__(self,suffix,arguments):
   super().__init__(suffix,arguments);self.name=PREFIX+suffix
  def own(self,suffix,*values):return self.call(PREFIX+suffix,*values)
 args=dsl.args;bodies={};inverses=[]
 def add(f):
  need(f.name not in bodies,"unique complete new native function");bodies[f.name]=f.done()
 def clone(original_name,suffix,changes):
  before=originals[original_name];name=PREFIX+suffix;current=before;edits=[]
  for left,right,count in [("fn "+original_name+"(","fn "+name+"(",1),*changes]:
   need(current.count(left)==count and left!=right and right not in current,
        ("exact original native function specialization",original_name,left,current.count(left),count))
   current=current.replace(left,right);edits.append(dict(before=left,after=right,count=count))
  inverse=current
  for e in reversed(edits):
   need(inverse.count(e["after"])==e["count"],"complete function inverse occurrence")
   inverse=inverse.replace(e["after"],e["before"])
  need(inverse==before and name not in bodies,"every original native function byte recovered")
  bodies[name]=current
  inverses.append(dict(original_name=original_name,emitted_name=name,original=identity(before),emitted=identity(current),
   edits=edits,complete_original_inverse=True))
 def call(before,after,count=1):return ('"function":"'+before+'"','"function":"'+after+'"',count)

 # Preserve every geometric, lifetime, dtype, root and reserved-word predicate.
 # Only the three pre-existing gradient binding words move to their complete
 # original binding validator. Retention uses the established Tensor-row bit.
 clone("stridedchain2409_root_view_valid","root_structure",[
  ("  av92:u64 = bit.or(av88,av91)\n","  av92:u64 = bit.or(av88,av8)\n",1),
  ("  av104:u64 = bit.or(av100,av103)\n","  av104:u64 = bit.or(av100,av8)\n",1),
  ("  av108:u64 = bit.or(av104,av107)\n","  av108:u64 = bit.or(av104,av8)\n",1)])
 f=Function("root_valid",args("s","view"));s,view=f.start
 structure=f.own("root_structure",s,view)
 f.branch(f.op("compare.eq",structure,f.const(1)),"binding",[s,view],"zero",[])
 s,view=f.block("binding",args("s","view"))
 binding=f.call("strided60015_binding_valid",s,view)
 f.branch(f.op("compare.eq",binding,f.const(1)),"row",[s,view],"zero",[])
 s,view=f.block("row",args("s","view"))
 row=f.call("retained_row",s,view)
 f.branch(f.op("compare.ne",row,f.const(0)),"flag",[s,view,row],"zero",[])
 s,view,row=f.block("flag",args("s","view","row"))
 flag=f.call("so_uget",s,f.op("int.add.wrap",row,f.const(56)))
 p=f.call("dptr",s,view);gradient=f.load(s,p,384)
 bounded=f.op("compare.le",flag,f.const(1))
 bound=f.op("bool.or",f.op("compare.eq",gradient,f.const(0)),f.op("compare.eq",flag,f.const(1)))
 f.ret(f.choose(f.op("bool.and",bounded,bound),f.const(1),f.const(0)))
 dsl.result(f,"zero",0);add(f)
 clone("stridedlayout60017_chain_depth","chain_depth",[
  call("stridedchain2409_root_view_valid",PREFIX+"root_valid",2)])
 clone("stridedlayout60017_parent_valid","parent_valid",[
  call("stridedlayout60017_chain_depth",PREFIX+"chain_depth")])
 clone("stridedlayout60017_view_valid","view_valid",[
  call("stridedlayout60017_chain_depth",PREFIX+"chain_depth")])
 clone("stridedlayout60017_refresh","refresh",[
  call("stridedlayout60017_chain_depth",PREFIX+"chain_depth")])
 clone("stridedlayout60017_record","record",[
  call("stridedlayout60017_refresh",PREFIX+"refresh",2)])
 clone("stridedlayout60017_make","make",[
  call("stridedlayout60017_parent_valid",PREFIX+"parent_valid"),
  call("stridedlayout60017_view_valid",PREFIX+"view_valid"),
  call("stridedlayout60017_record",PREFIX+"record")])

 # The fixed Torch prehook first clones a contiguous gradient and subsequently
 # makes a fresh out-of-place sum. It never mutates the old retained Tensor.
 f=Function("gradient_allocate",args("s","view"));s,view=f.start
 p=f.call("dptr",s,view);rank=f.load(s,p);count=f.load(s,p,8)
 extent=f.op("int.add.wrap",f.const(64),f.op("int.mul.wrap",rank,f.const(16)))
 geometry=f.call("alloc",s,extent)
 f.branch(f.op("compare.ne",geometry,f.const(0)),"prepare",[s,view,rank,count,geometry],"zero",[])
 s,view,rank,count,geometry=f.block("prepare",args("s","view","rank","count","geometry"))
 hold=f.call("getw",s,f.const(80));dimensions=f.op("int.mul.wrap",rank,f.const(8))
 shape=f.op("int.add.wrap",geometry,f.const(64));strides=f.op("int.add.wrap",shape,dimensions)
 f.call("rankn_copy_same_buffer_bytes",s,f.call("rankn_shape_base",s,view),shape,dimensions)
 f.call("rankn_i64_binary_strides",s,rank,shape,strides)
 zero=f.const(0)
 node=f.call("rankn_make_descriptor",s,zero,rank,count,count,zero,geometry,hold,zero)
 f.ret(node);dsl.result(f,"zero",0);add(f)

 f=Function("gradient_fill",args("s","incoming","previous","output"));s,incoming,previous,output=f.start
 p=f.call("dptr",s,output);count=f.load(s,p,8)
 f.jump("loop",[s,incoming,previous,output,count,f.const(0)])
 s,incoming,previous,output,count,index=f.block("loop",args("s","incoming","previous","output","count","index"))
 f.branch(f.op("compare.lt",index,count),"element",[s,incoming,previous,output,count,index],"one",[])
 s,incoming,previous,output,count,index=f.block("element",args("s","incoming","previous","output","count","index"))
 address=f.call("u1524_rankn_fill_address",s,incoming,index);value=f.call("get4",s,address)
 f.branch(f.op("compare.eq",previous,f.const(0)),"store",[s,incoming,previous,output,count,index,value],
          "sum",[s,incoming,previous,output,count,index,value])
 s,incoming,previous,output,count,index,value=f.block("sum",args("s","incoming","previous","output","count","index","value"))
 old=f.call("get4",s,f.call("u1524_rankn_fill_address",s,previous,index))
 value=f.call("scalar_add_preserving_bits",old,value)
 f.jump("store",[s,incoming,previous,output,count,index,value])
 s,incoming,previous,output,count,index,value=f.block("store",args("s","incoming","previous","output","count","index","value"))
 destination=f.call("u1524_rankn_fill_address",s,output,index)
 f.call("put4",s,destination,value)
 f.jump("loop",[s,incoming,previous,output,count,f.op("int.add.wrap",index,f.const(1))])
 dsl.result(f,"one",1);add(f)

 f=Function("capture",args("s","view","incoming"));s,view,incoming=f.start
 valid=f.own("view_valid",s,view)
 f.branch(f.op("compare.eq",valid,f.const(1)),"enabled",[s,view,incoming],"corrupt",[s])
 s,view,incoming=f.block("enabled",args("s","view","incoming"))
 flag=f.call("retained_enabled",s,view)
 f.branch(f.op("compare.eq",flag,f.const(0)),"one",[],"incoming",[s,view,incoming])
 s,view,incoming=f.block("incoming",args("s","view","incoming"))
 structural=f.call("strided60015_gradient_structure",s,incoming)
 equal=f.call("strided60015_shape_equal",s,view,incoming)
 ready=f.op("bool.and",f.op("compare.eq",structural,f.const(1)),f.op("compare.eq",equal,f.const(1)))
 f.branch(ready,"allocate",[s,view,incoming],"corrupt",[s])
 s,view,incoming=f.block("allocate",args("s","view","incoming"))
 p=f.call("dptr",s,view);old=f.load(s,p,384);old_uid=f.load(s,p,392)
 output=f.own("gradient_allocate",s,view)
 f.branch(f.op("compare.ne",output,f.const(0)),"fill",[s,view,incoming,old,old_uid,output],"zero",[])
 s,view,incoming,old,old_uid,output=f.block("fill",args("s","view","incoming","old","old_uid","output"))
 filled=f.own("gradient_fill",s,incoming,old,output)
 f.branch(f.op("compare.eq",filled,f.const(1)),"retain",[s,view,old,old_uid,output],"zero",[])
 s,view,old,old_uid,output=f.block("retain",args("s","view","old","old_uid","output"))
 p=f.call("dptr",s,output);uid=f.load(s,p,320)
 retained=f.call("gradient_reference_retain",s,output,uid)
 f.branch(f.op("compare.eq",retained,f.const(1)),"switch",[s,view,old,old_uid,output,uid,p],"zero",[])
 s,view,old,old_uid,output,uid,output_pointer=f.block("switch",
  args("s","view","old","old_uid","output","uid","output_pointer"))
 p=f.call("dptr",s,view)
 f.put(s,output_pointer,200,f.const(0));f.put(s,p,384,output);f.put(s,p,392,uid);f.put(s,p,360,f.const(1))
 f.branch(f.op("compare.eq",old,f.const(0)),"verify",[s,view],"release",[s,view,old,old_uid])
 s,view,old,old_uid=f.block("release",args("s","view","old","old_uid"))
 released=f.call("gradient_reference_release",s,old,old_uid)
 f.branch(f.op("compare.eq",released,f.const(1)),"verify",[s,view],"zero",[])
 s,view=f.block("verify",args("s","view"))
 f.ret(f.call("strided60015_binding_valid",s,view))
 dsl.result(f,"one",1);dsl.result(f,"zero",0);dsl.error(f,"corrupt",9);add(f)

 # Capture the incoming gradient at each actually visited node, before its own
 # view backward. A shared-Version rebase can skip intermediate graph nodes;
 # such nodes do not acquire a fabricated gradient.
 clone("stridedlayout60017_chain_contribution","chain_contribution",[
  ("  branch v3 parent(loop_s,loop_view,loop_seed,loop_external,loop_remaining) corrupt(loop_s)\n",
   "  branch v3 retained_capture(loop_s,loop_view,loop_seed,loop_external,loop_remaining) corrupt(loop_s)\n"
   "block retained_capture(rs:mutbuf,rv:u64,ri:u64,re:u64,rr:u64)\n"
   "  rc:u64 = call(rs,rv,ri) {\"function\":\""+PREFIX+"capture\"}\n"
   "  ro:u64 = const() {\"value\":1}\n"
   "  rok:bool = compare.eq(rc,ro)\n"
   "  branch rok parent(rs,rv,ri,re,rr) zero()\n",1)])
 clone("stridedlayout60017_contribution","contribution",[
  call("stridedlayout60017_refresh",PREFIX+"refresh"),
  call("stridedlayout60017_chain_contribution",PREFIX+"chain_contribution")])
 clone("stridedlayout60017_backward","backward",[
  call("stridedlayout60017_view_valid",PREFIX+"view_valid"),
  call("stridedlayout60017_contribution",PREFIX+"contribution")])

 f=Function("target_valid",args("s","node"));s,node=f.start
 leaf=f.call("strided60015_leaf_valid",s,node)
 f.branch(f.op("compare.eq",leaf,f.const(1)),"one",[],"view",[s,node])
 s,node=f.block("view",args("s","node"));f.ret(f.own("view_valid",s,node))
 dsl.result(f,"one",1);add(f)
 clone("strided60015_grad_get","grad_get",[call("strided60015_leaf_valid",PREFIX+"target_valid")])
 f=Function("retain",args("s","node"));s,node=f.start
 leaf=f.call("strided60015_leaf_valid",s,node)
 f.branch(f.op("compare.eq",leaf,f.const(1)),"one",[],"view",[s,node])
 s,node=f.block("view",args("s","node"));valid=f.own("view_valid",s,node)
 f.branch(f.op("compare.eq",valid,f.const(1)),"enable",[s,node],"unsupported",[s])
 s,node=f.block("enable",args("s","node"));row=f.call("retained_row",s,node)
 f.call("so_uput",s,f.op("int.add.wrap",row,f.const(56)),f.const(1))
 f.jump("one",[])
 dsl.result(f,"one",1);dsl.error(f,"unsupported",7);add(f)
 f=Function("retains",args("s","node"));s,node=f.start
 valid=f.own("target_valid",s,node)
 f.branch(f.op("compare.eq",valid,f.const(1)),"query",[s,node],"unsupported",[s])
 s,node=f.block("query",args("s","node"));f.ret(f.call("retained_enabled",s,node))
 dsl.error(f,"unsupported",7);add(f)

 # Legacy60015/60016 admission remains explicit. Their old mathematical bodies
 # never silently ignore a newly enabled retained target.60017, whose complete
 # geometry is already the common parent, dispatches to the extended backward.
 f=Function("has_retention",args("s","view"));s,view=f.start
 depth=f.own("chain_depth",s,view)
 f.branch(f.op("compare.gt",depth,f.const(0)),"loop",[s,view,depth],"zero",[])
 s,node,remaining=f.block("loop",args("s","node","remaining"))
 enabled=f.call("retained_enabled",s,node)
 f.branch(f.op("compare.eq",enabled,f.const(1)),"one",[],"next",[s,node,remaining])
 s,node,remaining=f.block("next",args("s","node","remaining"))
 left=f.op("int.sub.wrap",remaining,f.const(1));p=f.call("dptr",s,node);parent_node=f.load(s,p,48)
 f.branch(f.op("compare.gt",left,f.const(0)),"loop",[s,parent_node,left],"zero",[])
 dsl.result(f,"one",1);dsl.result(f,"zero",0);add(f)
 for endpoint in (15,16,17):
  suffix="legacy"+str(endpoint)+"_backward"
  f=Function(suffix,args("s","view","seed","retain"));s,view,seed,retain=f.start
  enabled=f.own("has_retention",s,view)
  f.branch(f.op("compare.eq",enabled,f.const(1)),"retained",[s,view,seed,retain],"previous",[s,view,seed,retain])
  s,view,seed,retain=f.block("retained",args("s","view","seed","retain"))
  if endpoint==17:f.ret(f.own("backward",s,view,seed,retain))
  else:f.ret(f.call("terror",s,f.const(7)))
  s,view,seed,retain=f.block("previous",args("s","view","seed","retain"))
  f.ret(f.own("previous_"+suffix,s,view,seed,retain));add(f)

 f=Function("node_valid",args("s","node"));s,node=f.start
 original=f.own("previous_node_valid",s,node)
 f.branch(f.op("compare.eq",original,f.const(1)),"one",[],"retained",[s,node])
 s,node=f.block("retained",args("s","node"));f.ret(f.own("view_valid",s,node))
 dsl.result(f,"one",1);add(f)
 clone("tensor_row_release","tensor_row_release",[
  call("stridedlayout60017_chain_depth",PREFIX+"chain_depth"),
  call("stridedlayout60017_previous_tensor_row_release",ALIASES["tensor_row_release"])])
 # Keep every original family dispatch. Ordered destruction is also necessary
 # for a retained direct view, whose binding now belongs to its public Tensor.
 clone("dtype_original_graph_node_release","graph_node_release",[
  call("stridedlayout60017_chain_depth",PREFIX+"chain_depth"),
  call("stridedlayout60017_previous_graph_node_release",ALIASES["dtype_original_graph_node_release"]),
  ('  branch v9 ordered(classify_s,classify_node) original(classify_s,classify_node)\n',
   '  branch v9 ordered(classify_s,classify_node) retained_direct(classify_s,classify_node,v7)\n'
   'block retained_direct(rd_s:mutbuf,rd_node:u64,rd_depth:u64)\n'
   '  rd_one:u64 = const() {"value":1}\n'
   '  rd_direct:bool = compare.eq(rd_depth,rd_one)\n'
   '  rd_flag:u64 = call(rd_s,rd_node) {"function":"retained_enabled"}\n'
   '  rd_enabled:bool = compare.eq(rd_flag,rd_one)\n'
   '  rd_selected:bool = bool.and(rd_direct,rd_enabled)\n'
   '  branch rd_selected ordered(rd_s,rd_node) original(rd_s,rd_node)\n',1)])
 clone("u1542_rankn_adview_or_original_descriptor_valid","descriptor_valid",[
  call("stridedlayout60017_chain_depth",PREFIX+"chain_depth"),
  call("stridedlayout60017_previous_descriptor_valid",ALIASES["u1542_rankn_adview_or_original_descriptor_valid"]),
  ('  v11:u64 = const() {"value":1}\n','  v11:u64 = const() {"value":0}\n',1)])

 # The retained hook belongs to the public Tensor, not to a private graph edge.
 # Dropping the last public reference releases the retained gradient binding;
 # an intermediate still held by a child keeps its complete geometry and edge.
 f=Function("drop",args("s","handle"));s,handle=f.start
 node=f.call("strided60015_lookup",s,handle)
 f.branch(f.op("compare.ne",node,f.const(0)),"classify",[s,handle,node],"zero",[])
 s,handle,node=f.block("classify",args("s","handle","node"))
 valid=f.own("view_valid",s,node)
 f.branch(f.op("compare.eq",valid,f.const(1)),"public",[s,handle,node],"previous",[s,handle])
 s,handle,node=f.block("public",args("s","handle","node"))
 p=f.call("dptr",s,node);count=f.call("native_softmin_protocol_public_count",f.load(s,p,200))
 enabled=f.call("retained_enabled",s,node)
 selected=f.op("bool.and",f.op("compare.eq",count,f.const(1)),f.op("compare.eq",enabled,f.const(1)))
 f.branch(selected,"unbind",[s,handle,node],"previous",[s,handle])
 s,handle,node=f.block("unbind",args("s","handle","node"));ok=f.call("gradient_unbind",s,node)
 f.branch(f.op("compare.eq",ok,f.const(1)),"disable",[s,handle,node],"zero",[])
 s,handle,node=f.block("disable",args("s","handle","node"));row=f.call("retained_row",s,node)
 f.call("so_uput",s,f.op("int.add.wrap",row,f.const(56)),f.const(0))
 f.jump("previous",[s,handle])
 s,handle=f.block("previous",args("s","handle"));f.ret(f.own("previous_drop",s,handle))
 dsl.result(f,"zero",0);add(f)

 clone("stridedlayout60017_response","response",[('{"value":60017}','{"value":60018}',1)])
 clone("stridedlayout60017_command","command",[
  call("stridedlayout60017_make",PREFIX+"make"),call("stridedlayout60017_backward",PREFIX+"backward"),
  call("stridedlayout60017_response",PREFIX+"response"),
  call("strided60015_leaf_valid",PREFIX+"target_valid"),call("strided60015_grad_get",PREFIX+"grad_get"),
  ('  v21:u64 = const() {"value":7}\n','  v21:u64 = const() {"value":9}\n',1),
  ('  branch v87 values(last_o,last_s,last_at,last_node) drop(last_o,last_s,last_at,last_handle)\n',
   '  branch v87 values(last_o,last_s,last_at,last_node) retained_actions(last_o,last_s,last_at,last_action,last_handle,last_node)\n'
   'block retained_actions(ra_o:mutbuf,ra_s:mutbuf,ra_at:u64,ra_action:u64,ra_handle:u64,ra_node:u64)\n'
   '  ra_seven:u64 = const() {"value":7}\n'
   '  ra_drop:bool = compare.eq(ra_action,ra_seven)\n'
   '  branch ra_drop drop(ra_o,ra_s,ra_at,ra_handle) retained_route(ra_o,ra_s,ra_at,ra_action,ra_node)\n'
   'block retained_route(rr_o:mutbuf,rr_s:mutbuf,rr_at:u64,rr_action:u64,rr_node:u64)\n'
   '  rr_eight:u64 = const() {"value":8}\n'
   '  rr_enable:bool = compare.eq(rr_action,rr_eight)\n'
   '  branch rr_enable retained_enable(rr_o,rr_s,rr_at,rr_node) retained_query(rr_o,rr_s,rr_at,rr_node)\n'
   'block retained_enable(re_o:mutbuf,re_s:mutbuf,re_at:u64,re_node:u64)\n'
   '  re_result:u64 = call(re_s,re_node) {"function":"'+PREFIX+'retain"}\n'
   '  re_zero:u64 = const() {"value":0}\n'
   '  jump response(re_s,re_o,re_at,re_result,re_zero)\n'
   'block retained_query(rq_o:mutbuf,rq_s:mutbuf,rq_at:u64,rq_node:u64)\n'
   '  rq_result:u64 = call(rq_s,rq_node) {"function":"'+PREFIX+'retains"}\n'
   '  rq_zero:u64 = const() {"value":0}\n'
   '  jump response(rq_s,rq_o,rq_at,rq_result,rq_zero)\n',1)])
 f=Function("dispatch",args("r","o","s","rec","at","floor"));r,o,s,rec,at,floor=f.start
 opcode=f.call("getr",r,rec)
 f.branch(f.op("compare.eq",opcode,f.const(60018)),"selected",[r,o,s,rec,at,floor],"previous",[r,o,s,rec,at,floor])
 r,o,s,rec,at,floor=f.block("selected",args("r","o","s","rec","at","floor"))
 f.ret(f.own("command",r,o,s,rec,at,floor))
 r,o,s,rec,at,floor=f.block("previous",args("r","o","s","rec","at","floor"))
 f.ret(f.own("previous_command",r,o,s,rec,at,floor));add(f)

 generated="".join(bodies.values());calls=set(re.findall(r'"function":"([^"]+)"',generated))
 need(calls<=set(originals)|set(bodies)|set(ALIASES.values()),
      ("all native direct symbols resolve",sorted(calls-set(originals)-set(bodies)-set(ALIASES.values()))))
 need(len(bodies)==FUNCTIONS-PARENT_FUNCTIONS==30 and DSL.read_bytes()==dsl_raw,
      "exact30 native additions and unchanged complete original HIA DSL")
 report=dict(schema="heptatorch.strided-retained-gradient.native-emission.v1",
  status="SOURCE_ONLY_NATIVE_RETAINED_NONLEAF_GRADIENT_WITH_COMPLETE_PARENT_IDENTITIES",
  parent=identity(parent_raw),parent_functions=PARENT_FUNCTIONS,source=identity(generated),
  functions={name:identity(body) for name,body in bodies.items()},complete_function_inverses=inverses,
  original_hia_dsl=dict(repository_path="tools/current_runtime/rankn_strided_autograd_v1/emit.py",**identity(dsl_raw)),
  wrapper_names=list(WRAPPERS),deferred_exact_parent_aliases=list(ALIASES.values()),
  existing_opcodes_preserved=[60015,60016,60017],new_opcodes=[60018],opcode_unused_in_complete_parent=True,
  dtype_ids=[0],ranks=[5,64],root_contiguous_leaf=True,leaf_elements_limit=256,
  intermediate_contiguous_required=False,intermediate_elements_limit=256,view_elements_limit=4096,maximum_view_depth=8,
  existing_tensor_row_retention_bit_used=True,new_descriptor_words=False,
  native_contiguous_nonleaf_gradient_clone=True,native_out_of_place_nonleaf_gradient_sum=True,
  captures_only_actually_visited_graph_nodes=True,actual_graph_edge_retain_switch_release=True,
  original_incoming_edge_census_unchanged=True,original_leaf_gradient_layout_contract_unchanged=True,
  legacy60015_60016_retained_backward_explicitly_refused=True,legacy60017_retained_backward_dispatched=True,
  create_graph=False,retained_nonleaf_gradient=True,
  native_executed=False,torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 return generated,report

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();source,report=generate(a.parent.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"kernels.hepta").write_text(source);(a.output/"emission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],functions=len(report["functions"]),source=report["source"])))
if __name__=="__main__":main()
