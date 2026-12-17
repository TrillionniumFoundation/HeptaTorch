#!/usr/bin/env python3
"""Emit strict chained AD ownership, private-row retention and ordered destruction."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
HERE=Path(__file__).resolve().parent
PARENT_BYTES=7531684
PARENT_SHA256="ac218a0df6566a5c494a69177b67f2ba8577a3afc87cf0de744500f639d0396e"
PARENT_FUNCTIONS=2409
FUNCTIONS=2414
PREFIX="stridedchain2414_"
DSL=HERE.parent/"rankn_strided_autograd_v1/emit.py"
DSL_SHA256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
WRAPPERS={"stridedchain2409_chain_depth":PREFIX+"chain_depth","tensor_row_release":PREFIX+"tensor_row_release","dtype_original_graph_node_release":PREFIX+"graph_node_release","u1542_rankn_adview_or_original_descriptor_valid":PREFIX+"descriptor_valid"}
ALIASES={"stridedchain2409_chain_depth":PREFIX+"previous_chain_depth","tensor_row_release":PREFIX+"previous_tensor_row_release","dtype_original_graph_node_release":PREFIX+"previous_graph_node_release","u1542_rankn_adview_or_original_descriptor_valid":PREFIX+"previous_descriptor_valid"}
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def generate(parent_raw):
 need(identity(parent_raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),"whole exact failed2409 source")
 text=parent_raw.decode();matches=list(FUNCTION.finditer(text));originals={m[1]:m[0] for m in matches}
 need(len(originals)==len(matches)==PARENT_FUNCTIONS and PREFIX not in text,"whole unique parent function census")
 dsl_raw=DSL.read_bytes();need(identity(dsl_raw)["sha256"]==DSL_SHA256,"whole fixed original HIA DSL")
 spec=importlib.util.spec_from_file_location("chain2414_exact_hia_dsl",DSL)
 dsl=importlib.util.module_from_spec(spec);spec.loader.exec_module(dsl)
 class Function(dsl.Function):
  def __init__(self,suffix,arguments):
   super().__init__(suffix,arguments);self.name=PREFIX+suffix
  def own(self,suffix,*values):return self.call(PREFIX+suffix,*values)
 args=dsl.args;bodies={}
 f=Function("incoming_valid",args("s","node"));s,node=f.start
 p=f.call("dptr",s,node);internal=f.load(s,p,208);leaf_refs=f.load(s,p,88)
 valid=f.op("bool.and",f.op("compare.eq",leaf_refs,f.const(0)),f.op("compare.le",internal,f.const(4294967295)))
 f.branch(valid,"start_scan",[s,node,internal],"zero",[])
 s,node,internal=f.block("start_scan",args("s","node","internal"))
 end=f.call("getw",s,f.const(8))
 f.jump("scan",[s,node,internal,end,f.const(1),f.const(0)])
 s,node,internal,end,index,total=f.block("scan",args("s","node","internal","end","index","total"))
 f.branch(f.op("compare.lt",index,end),"descriptor",[s,node,internal,end,index,total],"done",[internal,total])
 s,node,internal,end,index,total=f.block("descriptor",args("s","node","internal","end","index","total"))
 p=f.call("dptr",s,index)
 active=f.op("bool.and",f.op("compare.eq",f.load(s,p,304),f.const(1)),
                       f.op("compare.eq",f.load(s,p,32),f.const(1)))
 f.branch(active,"parents",[s,node,internal,end,index,total],"next",[s,node,internal,end,index,total])
 s,node,internal,end,index,total=f.block("parents",args("s","node","internal","end","index","total"))
 count=f.call("gradient_parent_count",s,index)
 f.jump("edges",[s,node,internal,end,index,total,count,f.const(0)])
 s,node,internal,end,index,total,count,edge=f.block("edges",args("s","node","internal","end","index","total","count","edge"))
 f.branch(f.op("compare.lt",edge,count),"edge",[s,node,internal,end,index,total,count,edge],
          "next",[s,node,internal,end,index,total])
 s,node,internal,end,index,total,count,edge=f.block("edge",args("s","node","internal","end","index","total","count","edge"))
 parent=f.call("graph_parent_at",s,index,edge)
 add=f.choose(f.op("compare.eq",parent,node),f.const(1),f.const(0))
 updated=f.op("int.add.wrap",total,add)
 f.branch(f.op("compare.le",updated,internal),"edges",
          [s,node,internal,end,index,updated,count,f.op("int.add.wrap",edge,f.const(1))],"zero",[])
 s,node,internal,end,index,total=f.block("next",args("s","node","internal","end","index","total"))
 f.jump("scan",[s,node,internal,end,f.op("int.add.wrap",index,f.const(1)),total])
 internal,total=f.block("done",args("internal","total"))
 f.ret(f.choose(f.op("compare.eq",internal,total),f.const(1),f.const(0)))
 dsl.result(f,"zero",0);bodies[f.name]=f.done()
 old=originals["stridedchain2409_chain_depth"]
 edits=[
  ("fn stridedchain2409_chain_depth(","fn "+PREFIX+"chain_depth("),
  ('  v33:bool = compare.eq(v29,v32)\n',
   '  chain_incoming_valid:u64 = call(edge_s,edge_node) {"function":"'+PREFIX+'incoming_valid"}\n'
   '  chain_incoming_one:u64 = const() {"value":1}\n'
   '  v33:bool = compare.eq(chain_incoming_valid,chain_incoming_one)\n')]
 current=old
 for before,after in edits:
  need(current.count(before)==1 and after not in current,"whole exact chain-depth specialization")
  current=current.replace(before,after)
 inverse=current
 for before,after in reversed(edits):
  need(inverse.count(after)==1,"whole chain-depth inverse cardinality")
  inverse=inverse.replace(after,before)
 need(inverse==old,"every original chain-depth instruction restored")
 bodies[PREFIX+"chain_depth"]=current
 f=Function("tensor_row_release",args("s","node"));s,node=f.start
 family=f.call("ua_family",s)
 native=f.op("bool.and",f.op("compare.ne",family,f.const(217)),f.op("compare.ne",family,f.const(220)))
 f.branch(native,"bounded",[s,node],"original",[s,node])
 s,node=f.block("bounded",args("s","node"))
 bounded=f.op("bool.and",f.op("compare.gt",node,f.const(0)),f.op("compare.lt",node,f.call("getw",s,f.const(8))))
 f.branch(bounded,"classify",[s,node],"original",[s,node])
 s,node=f.block("classify",args("s","node"))
 p=f.call("dptr",s,node);internal=f.load(s,p,208);rank=f.call("getw",s,p)
 selected=f.op("compare.gt",internal,f.const(0))
 for offset,value in ((304,1),(240,1),(40,44),(576,0)):
  selected=f.op("bool.and",selected,f.op("compare.eq",f.load(s,p,offset),f.const(value)))
 selected=f.op("bool.and",selected,f.op("compare.ge",rank,f.const(5)))
 selected=f.op("bool.and",selected,f.op("compare.le",rank,f.const(64)))
 f.branch(selected,"validate",[s,node],"original",[s,node])
 s,node=f.block("validate",args("s","node"))
 depth=f.call("stridedchain2409_chain_depth",s,node)
 f.branch(f.op("compare.gt",depth,f.const(0)),"retained",[],"original",[s,node])
 dsl.result(f,"retained",1)
 s,node=f.block("original",args("s","node"))
 f.ret(f.own("previous_tensor_row_release",s,node));bodies[f.name]=f.done()
 f=Function("graph_node_release",args("s","node"));s,node=f.start
 family=f.call("ua_family",s)
 native=f.op("bool.and",f.op("compare.ne",family,f.const(217)),f.op("compare.ne",family,f.const(220)))
 f.branch(native,"classify",[s,node],"original",[s,node])
 s,node=f.block("classify",args("s","node"))
 depth=f.call("stridedchain2409_chain_depth",s,node)
 f.branch(f.op("compare.gt",depth,f.const(1)),"ordered",[s,node],"original",[s,node])
 s,node=f.block("ordered",args("s","node"))
 f.ret(f.call("tb221_graph_node_release_ordered",s,node))
 s,node=f.block("original",args("s","node"))
 f.ret(f.own("previous_graph_node_release",s,node));bodies[f.name]=f.done()
 f=Function("descriptor_valid",args("s","node"));s,node=f.start
 prior=f.own("previous_descriptor_valid",s,node)
 f.branch(f.op("compare.eq",prior,f.const(1)),"one",[],"classify",[s,node])
 s,node=f.block("classify",args("s","node"))
 family=f.call("ua_family",s)
 native=f.op("bool.and",f.op("compare.ne",family,f.const(217)),f.op("compare.ne",family,f.const(220)))
 f.branch(native,"validate",[s,node],"zero",[])
 s,node=f.block("validate",args("s","node"))
 depth=f.call("stridedchain2409_chain_depth",s,node)
 f.ret(f.choose(f.op("compare.gt",depth,f.const(1)),f.const(1),f.const(0)))
 dsl.result(f,"one",1);dsl.result(f,"zero",0);bodies[f.name]=f.done()
 generated="".join(bodies.values())
 calls=set(re.findall(r'"function":"([^"]+)"',generated))
 need(calls<=set(originals)|set(bodies)|set(ALIASES.values()),"all native dependency symbols resolved")
 need(len(bodies)==5 and DSL.read_bytes()==dsl_raw,"five actual native functions and unchanged DSL")
 report=dict(schema="heptatorch.strided-chained-autograd-fix.native-emission.v1",
  status="SOURCE_ONLY_NATIVE_CHAIN_REFERENCE_CENSUS_WITH_COMPLETE_INVERSE",
  parent=identity(parent_raw),parent_functions=PARENT_FUNCTIONS,source=identity(generated),
  functions={n:identity(b) for n,b in bodies.items()},
  complete_function_inverses=[dict(original_name="stridedchain2409_chain_depth",
   emitted_name=PREFIX+"chain_depth",original=identity(old),emitted=identity(current),
   edits=[dict(before=a,after=b,count=1) for a,b in edits],complete_original_inverse=True)],
  original_hia_dsl=dict(repository_path="tools/current_runtime/rankn_strided_autograd_v1/emit.py",**identity(dsl_raw)),
  wrapper_names=list(WRAPPERS),deferred_exact_parent_aliases=list(ALIASES.values()),
  existing_opcodes_preserved=[60015,60016],new_opcodes=[],
  nonleaf_leaf_reference_counter_must_be_zero=True,
  complete_incoming_parent_edges_counted_in_native=True,
  private_nonleaf_tensor_rows_retained_while_valid_incoming_refs_exist=True,
  original_tensor_row_release_used_after_reference_count_reaches_zero=True,
  original_parent_enumeration_unchanged=True,
  chained_destruction_admission_requires_complete_live_graph_validation=True,
  chained_row_released_before_its_parent_edges=True,
  existing_ordered_native_release_reused_without_instruction_changes=True,
  original_families217_220_routes_unchanged=True,
  native_gradient_arithmetic_unchanged=True,original60015_contract_unchanged=True,
  native_executed=False,torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 return generated,report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();source,report=generate(a.parent.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"kernels.hepta").write_text(source);(a.output/"emission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],functions=len(report["functions"]),source=report["source"])))
if __name__=="__main__":main()
