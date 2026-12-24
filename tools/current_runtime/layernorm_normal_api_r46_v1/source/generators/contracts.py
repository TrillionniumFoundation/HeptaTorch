from emit import Fn
from numeric import nm,init,end
def contracts():
 out={}
 f,p=init("s:mutbuf,node:u64","contract");v=f.call("typed_autograd217_gradient_structure",p["s"],p["node"]);f.branch(f.eq(v,f.c(1)),"header",list(p.values()),"no",())
 p=f.block("header","s:mutbuf,node:u64");s,n=p["s"],p["node"];ptr=f.call("dptr",s,n);rank=f.get(s,ptr);dtype=f.get(s,ptr,576);kind=f.get(s,ptr,40);a=f.get(s,ptr,48);b=f.get(s,ptr,56);k=f.get(s,ptr,176);eps=f.get(s,ptr,184);req=f.get(s,ptr,32)
 good=f.both(f.either(f.eq(kind,f.c(64161)),f.eq(kind,f.c(64163))),f.eq(req,f.c(1)),f.cmp("ge",rank,f.c(1)),f.cmp("le",rank,f.c(4)),f.cmp("ge",k,f.c(1)),f.cmp("le",k,rank),f.either(f.eq(dtype,f.c(0)),f.eq(dtype,f.c(4))),f.either(f.eq(dtype,f.c(4)),f.cmp("le",eps,f.c(4294967295))),f.cmp("gt",a,f.c(0)),f.cmp("lt",a,n),f.cmp("lt",b,n))
 ps="s:mutbuf,node:u64,p:u64,kind:u64,a:u64,b:u64,k:u64,dtype:u64";keys=[x.split(":")[0]for x in ps.split(",")];args=[s,n,ptr,kind,a,b,k,dtype];f.branch(good,"parent",args,"no",())
 p=f.block("parent",ps);s,n=p["s"],p["node"];v=f.call("typed_autograd217_gradient_structure",s,p["a"]);ap=f.call("dptr",s,p["a"]);d=f.get(s,ap,576);shape=f.call("gradient_shape_matches",s,n,p["a"]);contig=f.call("is_contiguous",s,n);good=f.both(f.eq(v,f.c(1)),f.eq(d,p["dtype"]),f.eq(shape,f.c(1)),f.eq(contig,f.c(1)),f.cmp("ne",f.get(s,p["p"],216),f.get(s,ap,216)),f.cmp("ne",f.get(s,p["p"],224),f.get(s,ap,224)),f.cmp("le",f.get(s,p["p"],72),f.c(1)),f.cmp("le",f.get(s,p["p"],80),f.c(1)),f.eq(f.get(s,p["p"],88),f.c(0)),f.eq(f.get(s,p["p"],664),f.c(0)),f.cmp("le",f.get(s,p["p"],328),f.c(1)))
 f.branch(good,"right",list(p.values()),"no",())
 p=f.block("right",ps);f.branch(f.eq(p["b"],f.c(0)),"no_right",list(p.values()),"right_shape",list(p.values()))
 p=f.block("no_right",ps);good=f.eq(f.get(p["s"],p["p"],80),f.c(0));f.branch(good,"kind",list(p.values()),"no",())
 p=f.block("right_shape",ps);r=f.call(nm("parameter"),p["s"],p["a"],p["b"],p["k"]);bp=f.call("dptr",p["s"],p["b"]);good=f.both(f.eq(r,f.c(1)),f.cmp("ne",f.get(p["s"],p["p"],216),f.get(p["s"],bp,216)),f.cmp("ne",f.get(p["s"],p["p"],224),f.get(p["s"],bp,224)));f.branch(good,"kind",list(p.values()),"no",())
 p=f.block("kind",ps);f.branch(f.eq(p["kind"],f.c(64161)),"core_link",list(p.values()),"saved",list(p.values()))
 p=f.block("core_link",ps);ap=f.call("dptr",p["s"],p["a"]);good=f.both(f.eq(f.get(p["s"],ap,40),f.c(64163)),f.eq(f.get(p["s"],ap,176),p["k"]),f.eq(f.get(p["s"],ap,184),f.get(p["s"],p["p"],184)),f.eq(f.get(p["s"],p["p"],72),f.c(1)));f.branch(good,"saved",list(p.values()),"no",())
 p=f.block("saved",ps);sa=f.get(p["s"],p["p"],280);sb=f.get(p["s"],p["p"],288);so=f.get(p["s"],p["p"],296);freed=f.get(p["s"],p["p"],328);f.branch(f.eq(so,f.c(0)),"saved_kind",(p["s"],p["a"],p["b"],sa,sb,freed),"no",())
 p=f.block("saved_kind","s:mutbuf,a:u64,b:u64,sa:u64,sb:u64,freed:u64");f.branch(f.eq(p["freed"],f.c(1)),"freed",(p["sa"],p["sb"]),"live",(p["s"],p["a"],p["b"],p["sa"],p["sb"]))
 p=f.block("freed","sa:u64,sb:u64");good=f.eq(f.bor(p["sa"],p["sb"]),f.c(0));f.ret(f.select(good,f.c(1),f.c(0)))
 p=f.block("live","s:mutbuf,a:u64,b:u64,sa:u64,sb:u64");r=f.call("f64ad_saved_valid",p["s"],p["sa"],p["a"]);f.branch(f.eq(r,f.c(1)),"saved_right",(p["s"],p["b"],p["sb"]),"no",())
 p=f.block("saved_right","s:mutbuf,b:u64,sb:u64");f.branch(f.eq(p["b"],f.c(0)),"saved_none",(p["sb"],),"saved_bound",list(p.values()))
 p=f.block("saved_none","sb:u64");good=f.eq(p["sb"],f.c(0));f.ret(f.select(good,f.c(1),f.c(0)))
 p=f.block("saved_bound","s:mutbuf,b:u64,sb:u64");f.ret(f.call("f64ad_saved_valid",p["s"],p["sb"],p["b"]));f.block("no");f.ret(f.c(0));out[f.name]=end(f)
 # Validate both original input and weight before a main-node gradient can reach bias.
 f,p=init("s:mutbuf,node:u64","saved_pair");v=f.call(nm("contract"),p["s"],p["node"]);f.branch(f.eq(v,f.c(1)),"alive",list(p.values()),"bad",(p["s"],))
 p=f.block("alive","s:mutbuf,node:u64");freed=f.field(p["s"],p["node"],328);f.branch(f.eq(freed,f.c(0)),"left",list(p.values()),"freed",list(p.values()))
 p=f.block("left","s:mutbuf,node:u64");r=f.call("graph_saved_check",p["s"],f.field(p["s"],p["node"],280));f.branch(f.eq(r,f.c(1)),"right",list(p.values()),"zero",())
 p=f.block("right","s:mutbuf,node:u64");f.ret(f.call("graph_saved_check",p["s"],f.field(p["s"],p["node"],288)))
 p=f.block("freed","s:mutbuf,node:u64");d=f.field(p["s"],p["node"],576);code=f.select(f.eq(d,f.c(4)),f.c(5),f.c(10));f.ret(f.call("terror",p["s"],code))
 p=f.block("bad","s:mutbuf");f.ret(f.call("terror",p["s"],f.c(9)));f.block("zero");f.ret(f.c(0));out[f.name]=end(f)
 f,p=init("s:mutbuf,node:u64","saved_check");kind=f.field(p["s"],p["node"],40);f.branch(f.eq(kind,f.c(64161)),"core",list(p.values()),"own",list(p.values()))
 p=f.block("core","s:mutbuf,node:u64");core=f.field(p["s"],p["node"],48);r=f.call(nm("saved_pair"),p["s"],core);f.branch(f.eq(r,f.c(1)),"own",list(p.values()),"zero",())
 p=f.block("own","s:mutbuf,node:u64");f.ret(f.call(nm("saved_pair"),p["s"],p["node"]));f.block("zero");f.ret(f.c(0));out[f.name]=end(f)
 return out

def local64(old):
 source=old["f64norm_local_valid_r46_v1"].decode()
 common=source[source.index("block start("):source.index("block kind(")]
 assert common.count("v25:u64 = bit.or(v21,v24)")==1 and common.count("v45:u64 = bit.or(v41,v44)")==1
 common=common.replace("v25:u64 = bit.or(v21,v24)","v25:u64 = bit.or(v21,v5)").replace("v45:u64 = bit.or(v41,v44)","v45:u64 = bit.or(v41,v5)")
 f=Fn(nm("local_valid64"),"norm_in_s:mutbuf,norm_in_node:u64",entry="norm_kind");f.prefix="lnv_";p=f.block("norm_kind",f.params);kind=f.field(p["norm_in_s"],p["norm_in_node"],40);selected=f.either(f.eq(kind,f.c(64161)),f.eq(kind,f.c(64163)));f.branch(selected,"start",list(p.values()),"no",())
 body="\n".join(f.lines)+"\n"+common
 body+='block kind(kind_s:mutbuf,kind_node:u64,kind_p:u64)\n  ln_valid:u64 = call(kind_s,kind_node) {"function":"'+nm("contract")+'"}\n  ret(ln_valid)\nblock no()\n  ln_zero:u64 = const() {"value":0}\n  ret(ln_zero)\nend\n'
 return {nm("local_valid64"):body.encode()}
