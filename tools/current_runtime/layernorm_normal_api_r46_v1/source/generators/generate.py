import re
from emit import Fn
from numeric import nm,scalar_helpers,forward_rows,backward_rows
from forward import forwarding,forward_driver
from backward import backwards,step
from contracts import contracts,local64
from interfaces import interfaces

def route(body,helper,dtype=None,command=False,previous=None):
 text=body.decode();m=re.match(r"fn ([^(]+)\((.*?)\) -> \((.*?)\) effects\((.*?)\) entry\((.*?)\)\n",text);assert m and m[3]=="u64"and m[4]=="read,write,trap"
 fallback="ln_previous"if previous else m[5]
 name=m[1];types=[x.split(":")[1]for x in m[2].split(",")];params=",".join("ln_a"+str(i)+":"+t for i,t in enumerate(types));f=Fn(name,params,entry="ln_route");f.prefix="lnp_";p=f.block("ln_route",params);args=list(p.values())
 if command:
  value=f.call(helper,*args);f.branch(f.cmp("ne",value,f.c(0)),"ln_done",(value,),fallback,args)
 else:
  node=args[1];s=args[0];bounded=f.both(f.cmp("gt",node,f.c(0)),f.cmp("lt",node,f.get(s,f.c(8))));f.branch(bounded,"ln_probe",args,fallback,args)
  p=f.block("ln_probe",params);args=list(p.values());s,node=args[0],args[1];kind=f.field(s,node,40);selected=f.either(f.eq(kind,f.c(64161)),f.eq(kind,f.c(64163)))
  if dtype is not None:selected=f.both(selected,f.eq(f.field(s,node,576),f.c(dtype)))
  f.branch(selected,"ln_apply",args,fallback,args)
  p=f.block("ln_apply",params);value=f.call(helper,*list(p.values()));f.ret(value)
 if command:
  p=f.block("ln_done","value:u64");f.ret(p["value"])
 if previous:
  p=f.block("ln_previous",params);f.ret(f.call(previous,*list(p.values())));return f.finish()
 return ("\n".join(f.lines)+"\n"+text.split("\n",1)[1]).encode()

def add_query(old,new):
 f=Fn(nm("query_valid"),"s:mutbuf,node:u64");f.prefix="lnqv_";p=f.block("start",f.params);dtype=f.field(p["s"],p["node"],576);f.branch(f.eq(dtype,f.c(4)),"double",list(p.values()),"single",list(p.values()))
 p=f.block("double",f.params);f.ret(f.call(nm("local_valid64"),p["s"],p["node"]));p=f.block("single",f.params);f.ret(f.call(nm("contract"),p["s"],p["node"]));new[f.name]=f.finish()
 s=old.decode();needle="branch gmv_valid gradfn_copy_gate_r46(";assert s.count(needle)==1;s=s.replace(needle,"branch gmv_valid gradfn_layernorm_gate_r46(",1)
 types=["readbuf","mutbuf","mutbuf","mutbuf"]+["u64"]*9+["bool","u64"];params=",".join("lnq"+str(i)+":"+t for i,t in enumerate(types));f=Fn("unused",params,entry="gradfn_layernorm_gate_r46");f.prefix="lnqv_";p=f.block(f.entry,params);a=list(p.values());selected=f.eq(a[10],f.c(64161));f.branch(selected,"gradfn_layernorm_validate_r46",a,"gradfn_copy_gate_r46",a)
 p=f.block("gradfn_layernorm_validate_r46",params);a=list(p.values());checked=f.call(nm("query_valid"),a[2],a[7]);f.branch(f.eq(checked,f.c(1)),"gradfn_classified",a[:11]+[f.c(24),f.c(64161)],"gradfn_unsupported",a[:8])
 assert s.endswith("end\n");s=s[:-4]+"\n".join(f.lines[1:])+"\nend\n";return s.encode()

def add_saved(old):
 s=old.decode();a='{"function":"f64partial_saved_failure_source_r46_v1"}';b='{"function":"'+nm("saved_source_bridge")+'"}';assert s.count(a)==1;s=s.replace(a,b,1)
 a='  fs_leaf_code:u64 = const() {"value":6}\n';b='  ln_saved_kind:u64 = const() {"value":64161}\n  ln_saved_match:bool = compare.eq(fs_kind,ln_saved_kind)\n  ln_saved_code:u64 = const() {"value":278}\n  ln_saved_tag:u64 = select(ln_saved_match,ln_saved_code,fs_map20_tag)\n'+a
 assert s.count(a)==1;s=s.replace(a,b,1);a="fs_reduction_sum_tag:u64 = select(fs_global_sum,fs_global_sum_tag,fs_map20_tag)";b="fs_reduction_sum_tag:u64 = select(fs_global_sum,fs_global_sum_tag,ln_saved_tag)";assert s.count(a)==1;s=s.replace(a,b,1)
 a="  branch named capacity(ko,ks,kat,kop,kp,kr,ke,kc,tag) empty(ko,ks,kat,kop)\n"
 b='''  ln_msg_zero:u64 = const() {"value":0}
  ln_msg_req_offset:u64 = const() {"value":32}
  ln_msg_req_at:u64 = int.add.wrap(kp,ln_msg_req_offset)
  ln_msg_req:u64 = call(ks,ln_msg_req_at) {"function":"getw"}
  ln_msg_untracked:bool = compare.eq(ln_msg_req,ln_msg_zero)
  ln_msg_leaf:bool = compare.eq(kind,ln_msg_zero)
  ln_msg_no_history:bool = bool.or(ln_msg_leaf,ln_msg_untracked)
  ln_msg_event_at:u64 = const() {"value":4016}
  ln_msg_event:u64 = call(ks,ln_msg_event_at) {"function":"getw"}
  ln_msg_origin:u64 = call(ks,ln_msg_event) {"function":"layernorm_saved_source_r46_v1"}
  ln_msg_bound:bool = compare.eq(ln_msg_origin,kp)
  ln_msg_present:bool = compare.ne(ln_msg_origin,ln_msg_zero)
  ln_msg_owner:bool = bool.and(ln_msg_bound,ln_msg_present)
  ln_msg_leaf_scoped:bool = bool.and(ln_msg_owner,ln_msg_no_history)
  ln_msg_kind:u64 = const() {"value":64161}
  ln_msg_layernorm:bool = compare.eq(kind,ln_msg_kind)
  ln_msg_new:bool = bool.or(ln_msg_leaf_scoped,ln_msg_layernorm)
  ln_msg_named:bool = bool.or(named,ln_msg_new)
  ln_msg_none_tag:u64 = const() {"value":512}
  ln_msg_layernorm_tag:u64 = const() {"value":534}
  ln_msg_typed_tag:u64 = select(ln_msg_leaf_scoped,ln_msg_none_tag,ln_msg_layernorm_tag)
  ln_msg_tag:u64 = select(ln_msg_new,ln_msg_typed_tag,tag)
  branch ln_msg_named capacity(ko,ks,kat,kop,kp,kr,ke,kc,ln_msg_tag) empty(ko,ks,kat,kop)
'''
 assert s.count(a)==1;s=s.replace(a,b,1);return s.encode()

def delegate(body,name):
 text=body.decode();m=re.match(r"fn ([^(]+)\((.*?)\) -> \((.*?)\) effects\((.*?)\) entry\((.*?)\)\n",text)
 assert m and m[3]=="u64"and m[4]=="read,write,trap"
 f=Fn(m[1],m[2],entry="layernorm_delegate");f.prefix="lnd_";p=f.block(f.entry,f.params);f.ret(f.call(name,*list(p.values())));return f.finish()

def outline(new,body,original,alias):
 assert alias not in new
 b=body.replace(("fn "+original+"(").encode(),("fn "+alias+"(").encode(),1)
 assert b.replace(("fn "+alias+"(").encode(),("fn "+original+"(").encode(),1)==body
 new[alias]=b
 return delegate(body,alias)



def defer_core_row(body):
 text=body.decode();m=re.match(r"fn ([^(]+)\((.*?)\) -> \((.*?)\) effects\((.*?)\) entry\((.*?)\)\n",text)
 assert m and m[3]=="u64"and m[4]=="read,write,trap"
 f=Fn(m[1],"ln_s:mutbuf,ln_n:u64",entry="ln_core_row_gate");f.prefix="lnrow_";p=f.block(f.entry,f.params)
 ptr=f.call("dptr",p["ln_s"],p["ln_n"])
 kind=f.get(p["ln_s"],ptr,40);dtype=f.get(p["ln_s"],ptr,576);req=f.get(p["ln_s"],ptr,32)
 live=f.get(p["ln_s"],ptr,304);typed=f.get(p["ln_s"],ptr,240);public=f.get(p["ln_s"],ptr,200);refs=f.get(p["ln_s"],ptr,208)
 selected=f.both(f.eq(kind,f.c(64163)),f.either(f.eq(dtype,f.c(0)),f.eq(dtype,f.c(4))),f.eq(req,f.c(1)),f.eq(live,f.c(1)),f.eq(typed,f.c(1)),f.eq(public,f.c(0)),f.cmp("gt",refs,f.c(0)))
 f.branch(selected,"ln_core_row_held",(),m[5],list(p.values()));f.block("ln_core_row_held");f.ret(f.c(1))
 prefix="\n".join(f.lines)+"\n"
 prefix=prefix.replace('{"function":"getw"}','{"function":"r43_local_getw_scan3920v1_04"}')
 return(prefix+text.split("\n",1)[1]).encode()

def extend_binary_root(body):
 a=b"  rkresult:u64 = select(clone_or_previous,rkone,rkzero)\n"
 b=b'  ln_root_tag:u64 = const() {"value":64161}\n  ln_root_selected:bool = compare.eq(rkk,ln_root_tag)\n  ln_root_admitted:bool = bool.or(clone_or_previous,ln_root_selected)\n  rkresult:u64 = select(ln_root_admitted,rkone,rkzero)\n'
 assert body.count(a)==1
 return body.replace(a,b,1)


def generate(old):
 groups=[scalar_helpers(),forward_rows(),backward_rows(),forwarding(),forward_driver(),backwards(),step(),contracts(),local64(old),interfaces()];new={}
 for group in groups:
  assert not set(group)&set(new);new.update(group)
 changes={}
 for name,helper,dtype in (
 ("f64ad_node_valid","local_valid64",4),("f64dag_local_valid_v1","local_valid64",4),("f64dag_operand_header_v1","local_valid64",4),
 ("f64dag_local_saved_check_v1","saved_check",4),("f64dag_step_v1","step64",4),
 ("partial_check_node","saved_check",0),("partial_apply_node_gradient","backward32",0),("incoming_describe","incoming32",0)):
  changes[name]=route(old[name],nm(helper),dtype)
 changes["command"]=route(old["command"],nm("command"),command=True)
 changes["tensor_row_release"]=defer_core_row(old["tensor_row_release"])
 changes["f64binaryad_node_valid"]=extend_binary_root(old["f64binaryad_node_valid"])
 changes["publicinspect_typed_body_v1"]=add_query(old["publicinspect_typed_body_v1"],new)
 changes["runtime_saved_failure_command_v1"]=add_saved(old["runtime_saved_failure_command_v1"])
 old_clones=("valid","resize_inplace_geometry_admit_v1","graph_saved_check","so_saved_check","incoming_contiguous_layout","gadd","incoming_gadd","half_mul_float_priority","native_rsqrt_gradient_priority","f64mmad2806_shape_valid","f64linear_weight_transpose_v1")
 clones={n:nm("original_"+n)for n in old_clones}
 getw_aliases=("r43_local_getw_scan3920v1_02","r43_local_getw_scan3920v1_04","r43_local_getw_scan3920v1_15","r43_local_getw_scan3920v1_17","f64selection_state_word_v1")
 mapping={**clones,**{n:"getw"for n in getw_aliases}}
 records={}
 def targets(body,table):
  return re.sub(rb'\{"function":"([^"]+)"\}',lambda m:('{"function":"'+table.get(m[1].decode(),m[1].decode())+'"}').encode(),body)
 for original,alias in clones.items():
  before=old[original];after=targets(before.replace(("fn "+original+"(").encode(),("fn "+alias+"(").encode(),1),mapping)
  oldcalls=list(re.finditer(rb'\{"function":"([^"]+)"\}',before));newcalls=list(re.finditer(rb'\{"function":"([^"]+)"\}',after));assert len(oldcalls)==len(newcalls)
  inverse=after
  for a,b in reversed(list(zip(oldcalls,newcalls))):inverse=inverse[:b.start()]+a[0]+inverse[b.end():]
  inverse=inverse.replace(("fn "+alias+"(").encode(),("fn "+original+"(").encode(),1);assert inverse==before
  new[alias]=after;records[original]=dict(alias=alias,call_mapping={m[1].decode():mapping[m[1].decode()]for m in oldcalls if m[1].decode()in mapping},whole_body_and_all_call_positions_inverse=True)
 for name in list(new):
  if name not in clones.values():new[name]=targets(new[name],clones)
 for name in ("native_rsqrt_gradient_priority","f64mmad2806_shape_valid","f64linear_weight_transpose_v1"):changes[name]=delegate(old[name],clones[name])
 changes["runtime_saved_failure_command_v1"]=outline(new,changes["runtime_saved_failure_command_v1"],"runtime_saved_failure_command_v1",nm("dispatch_saved_failure"))
 for name,unit in (("f64ad_node_valid","04"),("partial_apply_node_gradient","15"),("partial_check_node","17"),("incoming_describe","02")):
  assert b'{"function":"getw"}'not in old[name]
  changes[name]=changes[name].replace(b'{"function":"getw"}',('{"function":"r43_local_getw_scan3920v1_'+unit+'"}').encode())
 incoming={nm("incoming32"),clones["incoming_contiguous_layout"]}
 low={nm(n)for n in("inner","requires","parameter","contract","local_valid64","saved_pair","saved_check","query_valid")}|{clones[n]for n in("valid","resize_inplace_geometry_admit_v1","graph_saved_check","so_saved_check","f64mmad2806_shape_valid")}
 interface=set(groups[9])|{nm("dispatch_saved_failure")}
 placement={}
 for n in new:
  placement[n]="scan3920v1_18"if n==nm("step64")else"layernorm_incoming_low_r46_v1"if n in incoming else"layernorm_contract_low_r46_v1"if n in low else"layernorm_interface_r46_v1"if n in interface else"layernorm_math_r46_v1"
 return new,changes,placement,records,getw_aliases
