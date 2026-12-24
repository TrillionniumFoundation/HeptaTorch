from emit import Fn
from numeric import nm,init,end,storeword,dyread
def backwards():
 out={}
 f,p=init("s:mutbuf,node:u64","backward32");n=f.call(nm("inner"),p["s"],p["node"],f.field(p["s"],p["node"],176));count=f.field(p["s"],p["node"],8);kind=f.field(p["s"],p["node"],40);f.branch(f.eq(kind,f.c(64161)),"main_loop",(p["s"],p["node"],n,count,f.c(0)),"core_loop",(p["s"],p["node"],n,count,f.c(0)))
 ps="s:mutbuf,node:u64,n:u64,count:u64,i:u64";keys=["s","node","n","count","i"]
 p=f.block("main_loop",ps);f.branch(f.cmp("lt",p["i"],p["count"]),"main_element",list(p.values()),"done",(p["s"],))
 p=f.block("main_element",ps);g=dyread(f,p["s"],p["node"],f.c(0),p["i"],0);x=f.field(p["s"],p["node"],48);b=f.field(p["s"],p["node"],56);f.call("gadd",p["s"],x,p["i"],g);f.branch(f.cmp("ne",b,f.c(0)),"bias",list(p.values())+[b,g],"next",list(p.values()))
 p=f.block("bias",ps+",bias:u64,value:u64");j=f.op("int.rem.checked",p["i"],p["n"]);f.call("gadd",p["s"],p["bias"],j,p["value"]);f.jump("next",*(p[k]for k in keys))
 p=f.block("next",ps);f.jump("main_loop",*(p[k]for k in keys[:-1]),f.iadd(p["i"],f.c(1)))
 p=f.block("core_loop",ps);f.branch(f.cmp("lt",p["i"],p["count"]),"core_row",list(p.values()),"done",(p["s"],))
 p=f.block("core_row",ps);f.call(nm("backward_row32"),p["s"],p["node"],f.c(0),p["i"],p["n"],f.c(0),f.c(0));f.jump("core_loop",*(p[k]for k in keys[:-1]),f.iadd(p["i"],p["n"]))
 p=f.block("done","s:mutbuf");ok=f.eq(f.get(p["s"],f.c(0)),f.c(0));f.ret(f.select(ok,f.c(1),f.c(0)));out[f.name]=end(f)
 f,p=init("s:mutbuf,node:u64,dy:u64,side:u64","gradient64");parent=f.field(p["s"],p["node"],48);other=f.field(p["s"],p["node"],56);target=f.select(f.eq(p["side"],f.c(0)),parent,other);ptr=f.call("dptr",p["s"],target);rank=f.get(p["s"],ptr);z=f.call("typed_descriptor",p["s"],rank,f.iadd(ptr,f.c(96)),f.c(0),f.c(1),f.c(4));f.branch(f.cmp("ne",z,f.c(0)),"initial",list(p.values())+[z],"zero",())
 p=f.block("initial","s:mutbuf,node:u64,dy:u64,side:u64,out:u64");n=f.field(p["s"],p["out"],8);f.jump("clear",*list(p.values()),n,f.c(0))
 clear="s:mutbuf,node:u64,dy:u64,side:u64,out:u64,count:u64,i:u64";p=f.block("clear",clear);f.branch(f.cmp("lt",p["i"],p["count"]),"clear_element",list(p.values()),"route",[p[k]for k in("s","node","dy","side","out")])
 p=f.block("clear_element",clear);storeword(f,p["s"],p["out"],p["i"],f.c(0),4);f.jump("clear",*(p[k]for k in("s","node","dy","side","out","count")),f.iadd(p["i"],f.c(1)))
 p=f.block("route","s:mutbuf,node:u64,dy:u64,side:u64,out:u64");n=f.call(nm("inner"),p["s"],p["node"],f.field(p["s"],p["node"],176));count=f.field(p["s"],p["node"],8);kind=f.field(p["s"],p["node"],40);args=list(p.values())+[n,count,f.c(0)];ps="s:mutbuf,node:u64,dy:u64,side:u64,out:u64,n:u64,count:u64,i:u64";keys=[x.split(":")[0]for x in ps.split(",")];f.branch(f.eq(kind,f.c(64161)),"main_loop",args,"core_loop",args)
 p=f.block("main_loop",ps);f.branch(f.cmp("lt",p["i"],p["count"]),"main_element",list(p.values()),"done",(p["out"],))
 p=f.block("main_element",ps);g=f.call("tget",p["s"],p["dy"],p["i"]);f.branch(f.eq(p["side"],f.c(0)),"direct",list(p.values())+[g],"bias",list(p.values())+[g])
 p=f.block("direct",ps+",g:u64");storeword(f,p["s"],p["out"],p["i"],p["g"],4);f.jump("next",*(p[k]for k in keys))
 p=f.block("bias",ps+",g:u64");j=f.op("int.rem.checked",p["i"],p["n"]);old=f.call("tget",p["s"],p["out"],j);v=f.call("add64",old,p["g"]);storeword(f,p["s"],p["out"],j,v,4);f.jump("next",*(p[k]for k in keys))
 p=f.block("next",ps);f.jump("main_loop",*(p[k]for k in keys[:-1]),f.iadd(p["i"],f.c(1)))
 p=f.block("core_loop",ps);f.branch(f.cmp("lt",p["i"],p["count"]),"core_row",list(p.values()),"done",(p["out"],))
 p=f.block("core_row",ps);f.call(nm("backward_row64"),p["s"],p["node"],p["dy"],p["i"],p["n"],p["side"],p["out"]);f.jump("core_loop",*(p[k]for k in keys[:-1]),f.iadd(p["i"],p["n"]))
 p=f.block("done","out:u64");f.ret(p["out"]);f.block("zero");f.ret(f.c(0));out[f.name]=end(f)
 return out


def step():
 out={};params="s:mutbuf,node:u64,dy:u64,retain:u64,table:u64,count:u64";keys=[x.split(":")[0]for x in params.split(",")]
 f,p=init(params,"step64");r=f.call("f64binaryad_retain",p["s"],p["node"],p["dy"]);f.branch(f.eq(r,f.c(1)),"left",list(p.values()),"zero",())
 p=f.block("left",params);active=f.field(p["s"],p["node"],72);f.branch(f.eq(active,f.c(1)),"left_compute",list(p.values()),"right",list(p.values()))
 p=f.block("left_compute",params);g=f.call(nm("gradient64"),p["s"],p["node"],p["dy"],f.c(0));f.branch(f.cmp("ne",g,f.c(0)),"left_route",list(p.values())+[g],"zero",())
 p=f.block("left_route",params+",g:u64");parent=f.field(p["s"],p["node"],48);r=f.call("f64dag_route_v1",p["s"],p["table"],p["count"],parent,p["g"]);f.branch(f.eq(r,f.c(1)),"right",[p[k]for k in keys],"zero",())
 p=f.block("right",params);active=f.field(p["s"],p["node"],80);f.branch(f.eq(active,f.c(1)),"right_compute",list(p.values()),"release",(p["s"],p["node"],p["retain"]))
 p=f.block("right_compute",params);g=f.call(nm("gradient64"),p["s"],p["node"],p["dy"],f.c(1));f.branch(f.cmp("ne",g,f.c(0)),"right_route",list(p.values())+[g],"zero",())
 p=f.block("right_route",params+",g:u64");parent=f.field(p["s"],p["node"],56);r=f.call("f64dag_route_v1",p["s"],p["table"],p["count"],parent,p["g"]);f.branch(f.eq(r,f.c(1)),"release",(p["s"],p["node"],p["retain"]),"zero",())
 p=f.block("release","s:mutbuf,node:u64,retain:u64");f.branch(f.eq(p["retain"],f.c(0)),"dispose",(p["s"],p["node"]),"yes",())
 p=f.block("dispose","s:mutbuf,node:u64");r=f.call("release_backward_saved",p["s"],p["node"]);f.ret(r);f.block("yes");f.ret(f.c(1));f.block("zero");f.ret(f.c(0));out[f.name]=end(f)
 return out
