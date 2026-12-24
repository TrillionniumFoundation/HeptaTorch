import re
from emit import Fn
P="hardswish_inplace_";S="_r46_v1"
def nm(x):return P+x+S
def replace(b,a,z):
 a=a.encode()if isinstance(a,str)else a;z=z.encode()if isinstance(z,str)else z
 assert b.count(a)==1,(a,b.count(a));return b.replace(a,z,1)
def rename(b,old,new):return replace(b,"fn "+old+"(","fn "+new+"(")
def pair(b,result,value,constant):
 line="  "+result+":bool = compare.eq("+value+","+constant+")";fresh="swish_pair_"+result
 out="  "+fresh+"_mask:u64 = const() {\"value\":18446744073709551614}\n  "+fresh+"_even:u64 = bit.and("+value+","+fresh+"_mask)\n  "+result+":bool = compare.eq("+fresh+"_even,"+constant+")"
 return replace(b,line,out)
def attach(b,f,params,oldentry,newentry):
 h,t=b.split(b"\n",1);h=re.sub(rb"\([^)]*\) ->",("("+params+") ->").encode(),h,count=1);h=replace(h,"entry("+oldentry+")","entry("+newentry+")");return h+b"\n"+f.finish().split(b"\n",1)[1][:-4]+t
def generate(old):
 new={};changed={};owners={}
 # Same TensorIterator axis coalescing, with the pinned AVX512 two-vector widths.
 for suffix,width in(("phase32",32),("phase64",16)):
  b=rename(old["native_parameterized_leaky_phase"],"native_parameterized_leaky_phase",nm(suffix))
  if width!=16:
   b=replace(b,'sixteen:u64 = const() {"value":16}','sixteen:u64 = const() {"value":32}')
   b=replace(b,'phase_mask:u64 = const() {"value":15}','phase_mask:u64 = const() {"value":31}')
   b=replace(b,'half_width:u64 = const() {"value":8}','half_width:u64 = const() {"value":16}')
  new[nm(suffix)]=b;owners[nm(suffix)]="hardswish_inplace_math_r46_v1"
 # Scalar binary64 forward, preserving the actual vector/scalar NaN operand order.
 f=Fn(nm("word64"),"x:u64,phase:u64");v=f.block("start","x:u64,phase:u64");x,p=v.values();mag=f.band(x,f.c((1<<63)-1));nan=f.cmp("gt",mag,f.c(0x7ff0000000000000));f.branch(nan,"nan",[x,p],"ordered",[x])
 v=f.block("nan","x:u64,phase:u64");quiet=f.bor(v["x"],f.c(1<<51));first=f.eq(v["phase"],f.c(1));f.ret(f.select(first,f.c((1<<64)-1),quiet))
 v=f.block("ordered","x:u64");x=v["x"];shift=f.add(x,f.d(3));negative=f.cmp("ne",f.band(shift,f.c(1<<63)),f.c(0));lower=f.select(negative,f.c(0),shift);upper=f.cmp("gt",lower,f.d(6));clamp=f.select(upper,f.d(6),lower);product=f.mul(x,clamp);pmag=f.band(product,f.c((1<<63)-1));invalid=f.cmp("gt",pmag,f.c(0x7ff0000000000000));f.branch(invalid,"product",[product],"divide",[product])
 v=f.block("product","value:u64");f.ret(f.c(0xfff8000000000000));v=f.block("divide","value:u64");f.ret(f.div(v["value"],f.d(6)));new[f.name]=f.finish();owners[f.name]="hardswish_inplace_math_r46_v1"
 # The exact pinned CPU VJP: <= -3 is zero, >= 3 is the incoming gradient.
 f=Fn(nm("backward_word64"),"x:u64,g:u64,phase:u64");v=f.block("start","x:u64,g:u64,phase:u64");x,g,p=v.values();mag=f.band(x,f.c((1<<63)-1));nan=f.cmp("gt",mag,f.c(0x7ff0000000000000));f.branch(nan,"nan",[x,g,p],"ordered",[x,g,mag])
 v=f.block("nan","x:u64,g:u64,phase:u64");x,g,p=v.values();vector=f.cmp("ne",p,f.c(0));quiet=f.bor(x,f.c(1<<51));f.ret(f.select(vector,quiet,g))
 v=f.block("ordered","x:u64,g:u64,mag:u64");x,g,m=v.values();sign=f.band(x,f.c(1<<63));negative=f.cmp("ne",sign,f.c(0));outer=f.cmp("ge",m,f.d(3));cut=f.both(negative,outer);f.branch(cut,"zero",[],"upper",[x,g,sign,outer])
 v=f.block("upper","x:u64,g:u64,sign:u64,outer:bool");x,g,sign,outer=v.values();upper=f.both(f.eq(sign,f.c(0)),outer);f.branch(upper,"identity",[g],"scale",[x,g])
 f.block("zero");f.ret(f.c(0));v=f.block("identity","g:u64");f.ret(v["g"]);v=f.block("scale","x:u64,g:u64");x,g=v.values();factor=f.add(f.div(x,f.d(3)),f.d(0.5));f.ret(f.mul(g,factor));new[f.name]=f.finish();owners[f.name]="hardswish_inplace_math_r46_v1"
 # Reuse the already qualified value-save, version, mask, and history ownership.
 for suffix in("view32","view64"):
  b=rename(old["hardsigmoid_inplace_"+suffix+S],"hardsigmoid_inplace_"+suffix+S,nm(suffix))
  b=replace(b,'silu_operation:u64 = const() {"value":64}','silu_operation:u64 = const() {"value":65}')
  new[nm(suffix)]=b;owners[nm(suffix)]="hardswish_inplace_r46_v1"
 b=rename(old["hardsigmoid_inplace_execute_r46_v1"],"hardsigmoid_inplace_execute_r46_v1",nm("execute"))
 for suffix in("view32","view64","word64","phase64"):
  b=replace(b,'"function":"hardsigmoid_inplace_'+suffix+S+'"','"function":"'+nm(suffix)+'"')
 b=replace(b,'"function":"native_parameterized_leaky_phase"','"function":"'+nm("phase32")+'"')
 for a,z in(('r47:u64 = const() {"value":64}','r47:u64 = const() {"value":65}'),('hard_track64_12:u64 = const() {"value":64}','hard_track64_12:u64 = const() {"value":65}'),('r64:u64 = const() {"value":0}','r64:u64 = const() {"value":1}')):b=replace(b,a,z)
 new[nm("execute")]=b;owners[nm("execute")]="hardswish_inplace_r46_v1"
 # Binary64 gradients retain the existing mask and fresh typed-gradient allocation.
 b=rename(old["hardsigmoid_inplace_backward64_r46_v1"],"hardsigmoid_inplace_backward64_r46_v1",nm("backward64"))
 a=b.index(b"block derivative(");z=b.index(b"block store(",a)
 f=Fn("unused","",entry="derivative");f.prefix="swish_vjp_";spec="derivative_s:mutbuf,derivative_parent:u64,derivative_mask:u64,derivative_g:u64,derivative_out:u64,derivative_n:u64,derivative_i:u64,derivative_incoming:u64"
 v=f.block("derivative",spec);s,parent,mask,g,out,n,i,incoming=v.values();word=f.call("tget",s,parent,i);pp=f.call("dptr",s,parent);gp=f.call("dptr",s,g);left=f.iadd(pp,f.c(128));right=f.iadd(gp,f.c(128));phase=f.call(nm("phase64"),s,pp,i,left,right);value=f.call(nm("backward_word64"),word,incoming,phase);f.jump("store",s,parent,mask,g,out,n,i,value)
 new[nm("backward64")]=b[:a]+f.finish().split(b"\n",1)[1][:-4]+b[z:];owners[nm("backward64")]="f64_normalization_kernel_r46_v1"
 # Existing operation-64 predicates admit exactly {64,65}; other fields are unchanged.
 table=[
 ("hardsigmoid_inplace_valid64_r46_v1","hard_valid_6","hard_valid_4","hard_valid_5"),
 ("hardsigmoid_inplace_valid64_r46_v1","v283","unary_op","clone_tag"),
 ("hardsigmoid_inplace_holds64_r46_v1","rg_leaf","rg_kind","hard_holds_kind"),
 ("hardsigmoid_inplace_snapshot64_r46_v1","hard_selected","kind","hard_kind"),
 ("hardsigmoid_inplace_history_pair64_r46_v1","r32","r30","r31"),
 ("f64norm_local_valid_r46_v1","hard_dispatch_6","hard_dispatch_4","hard_dispatch_5"),
 ("f64dag_operand_header_v1","hard_header_selected","dagv15","hard_header_kind"),
 ("f64dag_step_v1","hard_step_selected","w64kk","hard_step_kind"),
 ("f64viewdag_binary_root_v1","hard_root_selected","kind","hard_root_kind"),
 ("f64history_view_valid_v1","hk_hard_selected","hk_kind","hk_hard_tag"),
 ("f64binaryad_node_valid","hard_graph_selected","rkk","hard_graph_tag"),
 ("incoming_merge_edge","hard_selected","operation","hard_kind"),
 ("native_f32_hard_sigmoid_swish_backward","hard_mask_9","hard_mask_4","hard_mask_8")]
 for name,result,value,constant in table:changed[name]=pair(changed.get(name,old[name]),result,value,constant)
 # Route only the new public opcode; ordinary unary and operation-57 paths are retained.
 f=Fn("unused","",entry="swish_route");f.prefix="swish_route_";v=f.block("swish_route","ss:mutbuf,so:u64,sx:u64");s,op,x=v.values();f.branch(f.eq(op,f.c(64164)),"swish_execute",[s,x],"hard_route",[s,op,x]);v=f.block("swish_execute","s:mutbuf,x:u64");f.ret(f.call(nm("execute"),*v.values()))
 changed["unary"]=attach(old["unary"],f,"ss:mutbuf,so:u64,sx:u64","hard_route","swish_route")
 f=Fn("unused","",entry="swish_route");f.prefix="swish_route_";v=f.block("swish_route","ss:mutbuf,sn:u64,sg:u64");s,n,g=v.values();kind=f.field(s,n,40);f.branch(f.eq(kind,f.c(65)),"swish_execute",[s,n,g],"hard_dispatch",[s,n,g]);v=f.block("swish_execute","s:mutbuf,n:u64,g:u64");f.ret(f.call(nm("backward64"),*v.values()))
 changed["f64norm_backward_r46_v1"]=attach(old["f64norm_backward_r46_v1"],f,"ss:mutbuf,sn:u64,sg:u64","hard_dispatch","swish_route")
 # F32 masked CopySlices uses the saved input and preserves all unselected lanes.
 f=Fn("native_f32_silu_inplace_mask_backward_v1","s:mutbuf,y:u64,mask:u64");v=f.block("start","s:mutbuf,y:u64,mask:u64");s,y,m=v.values();p=f.call("dptr",s,y);x=f.get(s,p,48);g=f.get(s,p,160);n=f.get(s,p,8);kind=f.get(s,p,40);f.jump("loop",s,x,m,g,n,f.c(0),kind,y)
 spec="s:mutbuf,x:u64,mask:u64,gradient:u64,n:u64,i:u64,kind:u64,node:u64"
 v=f.block("loop",spec);s,x,m,g,n,i,k,y=v.values();f.branch(f.cmp("lt",i,n),"element",list(v.values()),"finish",[s])
 v=f.block("element",spec);s,x,m,g,n,i,k,y=v.values();inc=f.call("get4",s,f.iadd(g,f.imul(i,f.c(4))));mark=f.call("tget",s,m,i);f.branch(f.cmp("ne",mark,f.c(0)),"derivative",list(v.values())+[inc],"accumulate",list(v.values())+[inc])
 v=f.block("derivative",spec+",incoming:u64");s,x,m,g,n,i,k,y,inc=v.values();w=f.call("tget",s,x,i);hard=f.eq(k,f.c(64));f.branch(hard,"sigmoid",list(v.values())+[w],"other",list(v.values())+[w])
 v=f.block("sigmoid",spec+",incoming:u64,word:u64");s,x,m,g,n,i,k,y,inc,w=v.values();val=f.call("native_f32_hard_sigmoid_swish_backward_word",w,inc,f.c(0),f.c(0));f.jump("accumulate",s,x,m,g,n,i,k,y,val)
 v=f.block("other",spec+",incoming:u64,word:u64");s,x,m,g,n,i,k,y,inc,w=v.values();f.branch(f.eq(k,f.c(65)),"swish",list(v.values()),"silu",list(v.values()))
 v=f.block("swish",spec+",incoming:u64,word:u64");s,x,m,g,n,i,k,y,inc,w=v.values();phase=f.call("native_clamp_activation_vector_lane",s,y,i);val=f.call("native_f32_hard_sigmoid_swish_backward_word",w,inc,f.c(1),phase);f.jump("accumulate",s,x,m,g,n,i,k,y,val)
 v=f.block("silu",spec+",incoming:u64,word:u64");s,x,m,g,n,i,k,y,inc,w=v.values();val=f.call("native_f32_silu_backward_word",w,inc);f.jump("accumulate",s,x,m,g,n,i,k,y,val)
 v=f.block("accumulate",spec+",value:u64");s,x,m,g,n,i,k,y,value=v.values();f.call("gadd",s,x,i,value);f.jump("loop",s,x,m,g,n,f.iadd(i,f.c(1)),k,y)
 v=f.block("finish","s:mutbuf");error=f.get(v["s"],f.c(0));f.ret(f.select(f.eq(error,f.c(0)),f.c(1),f.c(0)))
 changed[f.name]=f.finish().replace(b'"function":"getw"',b'"function":"r43_local_getw_scan3920v1_15"')
 # An in-place node has a saved clone of a previous history with the same Storage
 # and Version. A newly allocated out-of-place node has distinct storage, so its
 # existing AVX2-qualified behavior stays unchanged.
 b=old["native_clamp_activation_vector_lane"]
 b=replace(b,"finish(nl,ls,rs,pos)","finish(sl,pl,nl,ls,rs,pos)")
 b=replace(b,"finish(nc,lsc,rsc,posc)","finish(sc,pc,nc,lsc,rsc,posc)")
 b=replace(b,"block finish(nf:u64,lf:u64,rf:u64,pf:u64)","block finish_width(nf:u64,lf:u64,rf:u64,pf:u64,swish_width:u64)")
 b=replace(b,'  sixteen:u64 = const() {"value":16}\n',"")
 b=replace(b,"int.div.checked(nf,sixteen)","int.div.checked(nf,swish_width)");b=replace(b,"int.mul.wrap(groups,sixteen)","int.mul.wrap(groups,swish_width)")
 f=Fn("unused","",entry="finish");f.prefix="swish_lane_"
 v=f.block("finish","phase_s:mutbuf,phase_p:u64,phase_n:u64,phase_left:u64,phase_right:u64,phase_pos:u64");s,p,n,l,r,pos=v.values();kind=f.get(s,p,40);f.branch(f.eq(kind,f.c(65)),"swish_parent",list(v.values()),"finish_width",[n,l,r,pos,f.c(16)])
 spec2="s:mutbuf,p:u64,n:u64,left:u64,right:u64,pos:u64"
 v=f.block("swish_parent",spec2);s,p,n,l,r,pos=v.values();parent=f.get(s,p,48);end=f.get(s,f.c(8));valid=f.both(f.cmp("gt",parent,f.c(0)),f.cmp("lt",parent,end));f.branch(valid,"swish_clone",list(v.values())+[parent,end],"finish_width",[n,l,r,pos,f.c(16)])
 v=f.block("swish_clone",spec2+",parent:u64,end:u64");s,p,n,l,r,pos,parent,end=v.values();pp=f.call("dptr",s,parent);kind=f.get(s,pp,40);origin=f.get(s,pp,48);valid=f.both(f.eq(kind,f.c(17)),f.cmp("gt",origin,f.c(0)),f.cmp("lt",origin,end));f.branch(valid,"swish_binding",list(v.values())[:6]+[origin],"finish_width",[n,l,r,pos,f.c(16)])
 v=f.block("swish_binding",spec2+",origin:u64");s,p,n,l,r,pos,origin=v.values();op=f.call("dptr",s,origin);same=f.both(f.eq(f.get(s,p,216),f.get(s,op,216)),f.eq(f.get(s,p,224),f.get(s,op,224)));width=f.select(same,f.c(32),f.c(16));f.jump("finish_width",n,l,r,pos,width)
 b=b[:-4]+f.finish().split(b"\n",1)[1];changed["native_clamp_activation_vector_lane"]=b.replace(b'"function":"getw"',b'"function":"r43_local_getw_scan3920v1_15"')
 # Public node names and Saved errors identify the actual activation kind.
 b=pair(old["publicinspect_typed_body_v1"],"gcl_hard_op","gcl_kind","gcl_hard_kind")
 b=replace(b,"  gcl_hard_name:u64 = select(gcl_hard_masked,gcl_slices_class,gcl_hard_class)",'''  gcl_swish_kind:u64 = const() {"value":65}
  gcl_swish_op:bool = compare.eq(gcl_kind,gcl_swish_kind)
  gcl_swish_class:u64 = const() {"value":26}
  gcl_activation_class:u64 = select(gcl_swish_op,gcl_swish_class,gcl_hard_class)
  gcl_hard_name:u64 = select(gcl_hard_masked,gcl_slices_class,gcl_activation_class)''')
 b=replace(b,"select(gcl_hard_selected,gcl_hard_kind,gcl_norm_prior_prov)","select(gcl_hard_selected,gcl_kind,gcl_norm_prior_prov)");changed["publicinspect_typed_body_v1"]=b
 b=old["runtime_saved_failure_command_v1"]
 for result,value,constant in(("fs_hard_selected","fs_kind","fs_hard_kind"),("hard","kind","hard_kind"),("hard_saved_name_22","hard_saved_name_14","hard_saved_name_21")):b=pair(b,result,value,constant)
 b=replace(b,'  fs_hard_code:u64 = const() {"value":320}','  fs_swish_base:u64 = const() {"value":256}\n  fs_hard_code:u64 = int.add.wrap(fs_swish_base,fs_kind)')
 b=replace(b,'  hard_tag:u64 = const() {"value":576}','  swish_f32_base:u64 = const() {"value":512}\n  hard_tag:u64 = int.add.wrap(swish_f32_base,kind)')
 b=replace(b,'  hard_saved_name_63:u64 = const() {"value":320}','''  swish_saved_kind_offset:u64 = const() {"value":40}
  swish_saved_kind_at:u64 = int.add.wrap(hard_saved_binding_p,swish_saved_kind_offset)
  swish_saved_kind:u64 = call(hard_saved_binding_s,swish_saved_kind_at) {"function":"getw"}
  swish_saved_base:u64 = const() {"value":256}
  hard_saved_name_63:u64 = int.add.wrap(swish_saved_base,swish_saved_kind)''');changed["runtime_saved_failure_command_v1"]=b
 # The prior F32 multiply node created by Tensor * scalar must retain a NaN
 # gradient payload. Use the already qualified bit-preserving multiplication
 # for its two multiplication VJP branches; division branches are unchanged.
 b=old["scalar_previous_back_binary"]
 b=replace(b,'v122:u64 = call(v105,v121) {"function":"mulf"}','v122:u64 = call(v105,v121) {"function":"wrapped_mul_f32"}')
 b=replace(b,'v301:u64 = call(v284,v300) {"function":"mulf"}','v301:u64 = call(v284,v300) {"function":"wrapped_mul_f32"}')
 changed["scalar_previous_back_binary"]=b
 assert len(new)==8 and len(changed)==19,(len(new),len(changed),list(changed))
 return new,changed,owners
