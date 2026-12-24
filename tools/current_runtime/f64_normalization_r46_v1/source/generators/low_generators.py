import re
from emit import Fn
P="f64norm_";S="_r46_v1"
def nm(n):return P+n+S
def replace_one(raw,a,b):
 a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
 assert raw.count(a)==1,(a,raw.count(a));return raw.replace(a,b,1)
def insert_wrapper(raw,helper,kind="admit",target=None):
 header=raw.split(b"\n",1)[0].decode();m=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)",header);assert m
 name,params,results,effects,entry=m.groups();assert results=="u64";newparams=",".join("norm_arg_"+n+":"+t for n,t in(x.split(":")for x in params.split(",")));f=Fn(name,newparams,entry="norm_entry");f.prefix="norm_gate_"
 v=f.block("norm_entry",newparams);args=list(v.values())
 if kind=="admit":
  got=f.call(helper,*args[:2]);ok=f.eq(got,f.c(1));f.branch(ok,"norm_accepted",[got],entry,args);v=f.block("norm_accepted","value:u64");f.ret(v["value"])
 elif kind=="dtype":
  s=args[0];node=args[2]if target=="softmax"else args[1];dtype=f.field(s,node,576);ok=f.eq(dtype,f.c(4));f.branch(ok,"norm_dispatch",args,entry,args)
  v=f.block("norm_dispatch",params);f.ret(f.call(helper,*v.values()))
 else:raise AssertionError(kind)
 body=f.finish().decode();newheader=header.replace("("+params+")","("+newparams+")",1).replace("entry("+entry+")","entry(norm_entry)")
 blocktext=body.split("\n",1)[1][:-4]
 return newheader.encode()+b"\n"+blocktext.encode()+raw.split(b"\n",1)[1]
def low_functions(old):
 out={};base=old["f64mmad2806_previous_f64ad_node_valid"];newname=nm("local_valid");b=replace_one(base,"fn f64mmad2806_previous_f64ad_node_valid(","fn "+newname+"(")
 # Keep all original descriptor and Saved/retained checks; only the new normalized axis field is admitted then checked.
 b=replace_one(b,"  v21:u64 = bit.or(v17,v20)\n","  v21:u64 = bit.or(v17,v5)\n")
 b=replace_one(b,'  v251:u64 = const() {"value":11}\n','  v251:u64 = const() {"value":20}\n')
 b=replace_one(b,'  v253:u64 = const() {"value":15}\n','  v253:u64 = const() {"value":21}\n')
 b=replace_one(b,'  unary_relu_tag:u64 = const() {"value":5}\n','  unary_relu_tag:u64 = const() {"value":6}\n')
 b=replace_one(b,"  rg_leaf:bool = compare.eq(rg_kind,rg_zero)\n","  rg_leaf:bool = compare.ge(rg_kind,rg_one)\n")
 b=replace_one(b,"  branch v290 parent(unary_s,unary_node,unary_p,unary_op,v250) no()\n","  branch v290 norm_axis(unary_s,unary_node,unary_p,unary_op,v250) no()\n")
 b=replace_one(b,"  branch v308 freed(v300,v303) live(saved_s,saved_node,saved_op,saved_parent,v300,v303)\n",
 '''  norm_six:u64 = const() {"value":6}
  norm_negative:bool = compare.eq(saved_op,norm_six)
  branch norm_negative norm_negative_saved(v300,v303,v306) norm_original_saved(saved_s,saved_node,saved_op,saved_parent,v300,v303,v308)
''')
 extra=Fn("unused","");extra.prefix="norm_axis_";v=extra.block("norm_axis","s:mutbuf,node:u64,p:u64,op:u64,parent:u64");s,n,p,op,par=[v[k]for k in("s","node","p","op","parent")];rank=extra.get(s,p);axis=extra.get(s,p,176);rr=extra.select(extra.eq(rank,extra.c(0)),extra.c(1),rank);bound=extra.cmp("lt",axis,rr);negative=extra.eq(op,extra.c(6));negaxis=extra.eq(axis,extra.c(0));axisok=extra.either(extra.op("bool.not",negative,kind="bool"),negaxis);layout=extra.call("is_contiguous",s,n);storage=extra.get(s,p,216);version=extra.get(s,p,224);pp=extra.call("dptr",s,par);different=extra.both(extra.cmp("ne",storage,extra.get(s,pp,216)),extra.cmp("ne",version,extra.get(s,pp,224)));ok=extra.both(bound,axisok,extra.eq(layout,extra.c(1)),different);extra.branch(ok,"parent",[s,n,p,op,par],"no",[])
 v=extra.block("norm_negative_saved","a:u64,b:u64,freed:u64");whole=extra.bor(extra.bor(v["a"],v["b"]),v["freed"]);extra.ret(extra.select(extra.eq(whole,extra.c(0)),extra.c(1),extra.c(0)))
 v=extra.block("norm_original_saved","s:mutbuf,node:u64,op:u64,parent:u64,a:u64,b:u64,freed:bool");extra.branch(v["freed"],"freed",[v["a"],v["b"]],"live",[v[k]for k in("s","node","op","parent","a","b")])
 ext=extra.finish().split(b"\n",1)[1][:-4];b=b[:-4]+ext+b"end\n"
 # Filter exact kinds before the inherited geometry checks; ordinary nodes fall through untouched at callers.
 header=b.split(b"\n",1)[0].decode();b=b.replace(b"entry(start)\n",b"entry(norm_kind)\n",1)
 b=replace_one(b,"fn "+newname+"(start_s:mutbuf,start_node:u64)","fn "+newname+"(norm_in_s:mutbuf,norm_in_node:u64)")
 f=Fn(newname,"norm_in_s:mutbuf,norm_in_node:u64",entry="norm_kind");f.prefix="norm_kind_";v=f.block("norm_kind","norm_in_s:mutbuf,norm_in_node:u64");s,n=v.values();k=f.field(s,n,40);selected=f.either(f.eq(k,f.c(6)),f.eq(k,f.c(20)),f.eq(k,f.c(21)));f.branch(selected,"start",[s,n],"no",[]);ext=f.finish().split(b"\n",1)[1][:-4];b=b.split(b"\n",1)[0]+b"\n"+ext+b.split(b"\n",1)[1]
 out[newname]=b
 f=Fn(nm("graph_leaf"),"s:mutbuf,node:u64");v=f.block("start","s:mutbuf,node:u64");s,n=v.values();k=f.field(s,n,40);f.branch(f.eq(k,f.c(0)),"leaf",[s,n],"no",[])
 v=f.block("leaf","s:mutbuf,node:u64");f.ret(f.call("f64mmad2806_previous_f64ad_node_valid",v["s"],v["node"]));f.block("no");f.ret(f.c(0));out[f.name]=f.finish()
 return out
def existing_changes(old):
 changed={}
 for name in("f64dag_local_valid_v1","f64ad_node_valid"):changed[name]=insert_wrapper(old[name],nm("local_valid"))
 changed["f64linear_graph_leaf_v1"]=insert_wrapper(old["f64linear_graph_leaf_v1"],nm("graph_leaf"))
 b=old["f64dag_operand_header_v1"];b=replace_one(b,"  dagv27:bool = bool.and(copy_or_previous,dagv26)\n",'''  norm_header20:u64 = const() {"value":20}
  norm_header21:u64 = const() {"value":21}
  norm_header_ge:bool = compare.ge(dagv15,norm_header20)
  norm_header_le:bool = compare.le(dagv15,norm_header21)
  norm_header_selected:bool = bool.and(norm_header_ge,norm_header_le)
  norm_header_all:bool = bool.or(copy_or_previous,norm_header_selected)
  dagv27:bool = bool.and(norm_header_all,dagv26)
''');changed["f64dag_operand_header_v1"]=b
 b=old["f64dag_local_saved_check_v1"];b=replace_one(b,"  branch relu_selected relu_live(relu_s,relu_pointer) live(relu_s,relu_pointer)\n",'''  norm_saved20:u64 = const() {"value":20}
  norm_saved21:u64 = const() {"value":21}
  norm_saved_ge:bool = compare.ge(relu_kind,norm_saved20)
  norm_saved_le:bool = compare.le(relu_kind,norm_saved21)
  norm_saved_kind:bool = bool.and(norm_saved_ge,norm_saved_le)
  norm_saved_output:bool = bool.or(relu_selected,norm_saved_kind)
  branch norm_saved_output relu_live(relu_s,relu_pointer) live(relu_s,relu_pointer)
''');changed["f64dag_local_saved_check_v1"]=b
 changed["softmax"]=insert_wrapper(old["softmax"],nm("softmax"),kind="dtype",target="softmax")
 changed["native_softmin_protocol_mode"]=insert_wrapper(old["native_softmin_protocol_mode"],nm("softmin"),kind="dtype")
 b=old["publicinspect_typed_body_v1"];b=replace_one(b,"  gcl_norm_inline_f32:bool = bool.and(gcl_f32,gcl_norm_inline_rank)\n","  gcl_norm_real:bool = bool.or(gcl_f32,gcl_f64)\n  gcl_norm_inline_f32:bool = bool.and(gcl_norm_real,gcl_norm_inline_rank)\n");changed["publicinspect_typed_body_v1"]=b
 b=old["f64dag_step_v1"]
 # Reuse the existing retain/route/Saved release path after computing the normalization VJP.
 b=replace_one(b,"  branch alpha_clone_selected alpha_clone_retain(w64ks,w64kn,w64kg,w64kr,w64kt,w64kc) alpha_previous_unary(w64ks,w64kn,w64kg,w64kr,w64kt,w64kc,alpha_original_unary)\n",
 '''  norm_step20:u64 = const() {"value":20}
  norm_step21:u64 = const() {"value":21}
  norm_step_ge:bool = compare.ge(w64kk,norm_step20)
  norm_step_le:bool = compare.le(w64kk,norm_step21)
  norm_step_selected:bool = bool.and(norm_step_ge,norm_step_le)
  branch norm_step_selected norm_retain(w64ks,w64kn,w64kg,w64kr,w64kt,w64kc) norm_clone(w64ks,w64kn,w64kg,w64kr,w64kt,w64kc,alpha_clone_selected,alpha_original_unary)
''')
 ext=Fn("unused","");ext.prefix="norm_step_";spec="s:mutbuf,node:u64,gradient:u64,retain:u64,table:u64,count:u64";v=ext.block("norm_retain",spec);args=[v[k]for k in("s","node","gradient","retain","table","count")];held=ext.call("f64binaryad_retain",v["s"],v["node"],v["gradient"]);ext.branch(ext.eq(held,ext.c(1)),"norm_compute",args,"zero",[])
 v=ext.block("norm_compute",spec);s,n,g,r,t,c=[v[k]for k in("s","node","gradient","retain","table","count")];gradient=ext.call(nm("backward"),s,n,g);ext.branch(ext.cmp("ne",gradient,ext.c(0)),"square_parent",[s,n,r,t,c,gradient],"zero",[])
 v=ext.block("norm_clone",spec+",clone:bool,original:bool");args=[v[k]for k in("s","node","gradient","retain","table","count")];ext.branch(v["clone"],"alpha_clone_retain",args,"alpha_previous_unary",args+[v["original"]])
 b=b[:-4]+ext.finish().split(b"\n",1)[1][:-4]+b"end\n";changed["f64dag_step_v1"]=b
 b=old["f64partial_saved_failure_source_r46_v1"];b=replace_one(b,"  branch v75 g76(v69,v70) corrupt(v69)\n",'''  norm_witness20:u64 = const() {"value":20}
  norm_witness21:u64 = const() {"value":21}
  norm_witness_ge:bool = compare.ge(v73,norm_witness20)
  norm_witness_le:bool = compare.le(v73,norm_witness21)
  norm_witness_normal:bool = bool.and(norm_witness_ge,norm_witness_le)
  norm_witness_output:bool = bool.or(v75,norm_witness_normal)
  branch norm_witness_output g76(v69,v70) corrupt(v69)
''');changed["f64partial_saved_failure_source_r46_v1"]=b
 b=old["unifiedhalf2876_previous_command_argument"];b=replace_one(b,'  v132:bool = bool.and(v123,axis_not_admitted)\n','''  norm_argument_opcode:u64 = const() {"value":21}
  norm_argument_not_selected:bool = compare.ne(v73,norm_argument_opcode)
  norm_argument_not_admitted:bool = bool.and(axis_not_admitted,norm_argument_not_selected)
  v132:bool = bool.and(v123,norm_argument_not_admitted)
''');changed["unifiedhalf2876_previous_command_argument"]=b
 b=old["f64inplacead_step"];b=replace_one(b,'"function":"f64elementary3112_local_node_valid"','"function":"f64dag_local_valid_v1"');changed["f64inplacead_step"]=b
 return changed
