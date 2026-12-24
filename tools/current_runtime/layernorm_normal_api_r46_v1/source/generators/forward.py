from emit import Fn
from numeric import nm,init,end,fc,ar,storeword
def forwarding():
 out={}
 f,p=init("s:mutbuf,x:u64,k:u64","inner");ptr=f.call("dptr",p["s"],p["x"]);rank=f.get(p["s"],ptr);start=f.isub(rank,p["k"]);f.jump("loop",p["s"],ptr,start,rank,f.c(1))
 ps="s:mutbuf,p:u64,i:u64,rank:u64,total:u64";p=f.block("loop",ps);args=[p[k]for k in("s","p","i","rank","total")];f.branch(f.cmp("lt",p["i"],p["rank"]),"element",args,"done",(p["total"],))
 p=f.block("element",ps);size=f.get(p["s"],f.iadd(p["p"],f.iadd(f.c(96),f.imul(p["i"],f.c(8)))));f.jump("loop",p["s"],p["p"],f.iadd(p["i"],f.c(1)),p["rank"],f.imul(p["total"],size));p=f.block("done","n:u64");f.ret(p["n"]);out[f.name]=end(f)
 f,p=init("s:mutbuf,x:u64,a:u64,k:u64","parameter");f.branch(f.eq(p["a"],f.c(0)),"yes",(),"check",(p["s"],p["x"],p["a"],p["k"]))
 p=f.block("check","s:mutbuf,x:u64,a:u64,k:u64");ok=f.call("valid",p["s"],p["a"]);xp=f.call("dptr",p["s"],p["x"]);ap=f.call("dptr",p["s"],p["a"]);xr=f.get(p["s"],xp);arank=f.get(p["s"],ap);dt=f.get(p["s"],xp,576);ad=f.get(p["s"],ap,576);good=f.both(f.eq(ok,f.c(1)),f.eq(arank,p["k"]),f.eq(dt,ad));f.branch(good,"loop",(p["s"],xp,ap,f.isub(xr,p["k"]),p["k"],f.c(0)),"no",())
 ps="s:mutbuf,x:u64,a:u64,base:u64,k:u64,i:u64";p=f.block("loop",ps);args=[p[n]for n in("s","x","a","base","k","i")];f.branch(f.cmp("lt",p["i"],p["k"]),"dimension",args,"yes",())
 p=f.block("dimension",ps);xoff=f.iadd(f.c(96),f.imul(f.iadd(p["base"],p["i"]),f.c(8)));aoff=f.iadd(f.c(96),f.imul(p["i"],f.c(8)));xv=f.get(p["s"],f.iadd(p["x"],xoff));av=f.get(p["s"],f.iadd(p["a"],aoff));f.branch(f.eq(xv,av),"next",[p[n]for n in("s","x","a","base","k","i")],"no",())
 p=f.block("next",ps);f.jump("loop",*(p[n]for n in("s","x","a","base","k")),f.iadd(p["i"],f.c(1)));f.block("yes");f.ret(f.c(1));f.block("no");f.ret(f.c(0));out[f.name]=end(f)
 f,p=init("s:mutbuf,x:u64,w:u64,b:u64,k:u64,eps:u64,track:u64","guard");ok=f.call("valid",p["s"],p["x"]);xp=f.call("dptr",p["s"],p["x"]);rank=f.get(p["s"],xp);dtype=f.get(p["s"],xp,576);good=f.both(f.eq(ok,f.c(1)),f.cmp("ge",rank,f.c(1)),f.cmp("le",rank,f.c(4)),f.cmp("ge",p["k"],f.c(1)),f.cmp("le",p["k"],rank),f.cmp("le",p["track"],f.c(1)),f.either(f.eq(dtype,f.c(0)),f.eq(dtype,f.c(4))));f.branch(good,"parameters",list(p.values()),"no",())
 p=f.block("parameters","s:mutbuf,x:u64,w:u64,b:u64,k:u64,eps:u64,track:u64");w=f.call(nm("parameter"),p["s"],p["x"],p["w"],p["k"]);b=f.call(nm("parameter"),p["s"],p["x"],p["b"],p["k"]);d=f.field(p["s"],p["x"],576);widthok=f.either(f.eq(d,f.c(4)),f.cmp("le",p["eps"],f.c(4294967295)));good=f.both(f.eq(w,f.c(1)),f.eq(b,f.c(1)),widthok);f.ret(f.select(good,f.c(1),f.c(0)));f.block("no");f.ret(f.c(0));out[f.name]=end(f)
 # A new node uses the ordinary two-parent ownership and Saved slots.
 f,p=init("s:mutbuf,x:u64,other:u64,kind:u64,k:u64,eps:u64,requires:u64","node")
 xp=f.call("dptr",p["s"],p["x"]);rank=f.get(p["s"],xp);dtype=f.get(p["s"],xp,576);y=f.call("typed_descriptor",p["s"],rank,f.iadd(xp,f.c(96)),p["requires"],f.c(1),dtype);f.branch(f.cmp("ne",y,f.c(0)),"record",list(p.values())+[y],"zero",())
 ps="s:mutbuf,x:u64,other:u64,kind:u64,k:u64,eps:u64,requires:u64,y:u64";p=f.block("record",ps);done=f.call("record",p["s"],p["y"],p["kind"],p["x"],p["other"]);f.branch(f.cmp("ne",done,f.c(0)),"saved",list(p.values()),"zero",())
 p=f.block("saved",ps);f.branch(f.eq(p["requires"],f.c(0)),"done",(p["y"],),"metadata",list(p.values()))
 p=f.block("metadata",ps);yp=f.call("dptr",p["s"],p["y"]);f.put(p["s"],yp,176,p["k"]);f.put(p["s"],yp,184,p["eps"]);f.jump("left",p["s"],p["x"],p["other"],p["y"])
 p=f.block("left","s:mutbuf,x:u64,other:u64,y:u64");yp=f.call("dptr",p["s"],p["y"]);token=f.call("saved_create",p["s"],p["x"],f.c(0));f.put(p["s"],yp,280,token);f.branch(f.cmp("ne",p["other"],f.c(0)),"right",(p["s"],p["other"],p["y"]),"done",(p["y"],))
 p=f.block("right","s:mutbuf,other:u64,y:u64");token=f.call("saved_create",p["s"],p["other"],f.c(0));f.put(p["s"],f.call("dptr",p["s"],p["y"]),288,token);f.jump("done",p["y"])
 p=f.block("done","y:u64");f.ret(p["y"]);f.block("zero");f.ret(f.c(0));out[f.name]=end(f)
 return out

def forward_driver():
 out={}
 f,p=init("s:mutbuf,x:u64","requires");f.branch(f.eq(p["x"],f.c(0)),"zero",(),"read",(p["s"],p["x"]));p=f.block("read","s:mutbuf,x:u64");f.ret(f.field(p["s"],p["x"],32));f.block("zero");f.ret(f.c(0));out[f.name]=end(f)
 f,p=init("s:mutbuf,x:u64,w:u64,b:u64,y:u64,k:u64,eps:u64","fill");n=f.call(nm("inner"),p["s"],p["x"],p["k"]);count=f.field(p["s"],p["x"],8);dtype=f.field(p["s"],p["x"],576);args=list(p.values())+[n,count,dtype,f.c(0)];ps="s:mutbuf,x:u64,w:u64,b:u64,y:u64,k:u64,eps:u64,n:u64,count:u64,dtype:u64,start:u64";f.branch(f.eq(n,f.c(0)),"done",(),"loop",args)
 p=f.block("loop",ps);keys=[x.split(":")[0]for x in ps.split(",")];args=[p[k]for k in keys];f.branch(f.cmp("lt",p["start"],p["count"]),"dtype",args,"done",())
 p=f.block("dtype",ps);f.branch(f.eq(p["dtype"],f.c(4)),"row64",[p[k]for k in keys],"row32",[p[k]for k in keys])
 for typ in("64","32"):
  p=f.block("row"+typ,ps);f.call(nm("forward_row"+typ),*(p[k]for k in("s","x","w","b","y","start","n","eps")));f.jump("loop",*(p[k]for k in keys[:-1]),f.iadd(p["start"],p["n"]))
 f.block("done");f.ret(f.c(1));out[f.name]=end(f)
 f,p=init("s:mutbuf,x:u64,b:u64,y:u64,k:u64","affine_copy");n=f.call(nm("inner"),p["s"],p["x"],p["k"]);count=f.field(p["s"],p["x"],8);dtype=f.field(p["s"],p["x"],576);ps="s:mutbuf,x:u64,b:u64,y:u64,n:u64,count:u64,dtype:u64,i:u64";keys=[z.split(":")[0]for z in ps.split(",")];f.jump("loop",p["s"],p["x"],p["b"],p["y"],n,count,dtype,f.c(0))
 p=f.block("loop",ps);f.branch(f.cmp("lt",p["i"],p["count"]),"dtype",[p[k]for k in keys],"done",())
 p=f.block("dtype",ps);f.branch(f.eq(p["dtype"],f.c(4)),"element64",[p[k]for k in keys],"element32",[p[k]for k in keys])
 for dtype in(0,4):
  p=f.block("element"+("64"if dtype==4 else"32"),ps);x=f.call("tget",p["s"],p["x"],p["i"]);j=f.op("int.rem.checked",p["i"],p["n"]);b=f.call(nm("optional"),p["s"],p["b"],j,fc(f,0,dtype));storeword(f,p["s"],p["y"],p["i"],ar(f,"add",x,b,dtype),dtype);f.jump("loop",*(p[k]for k in keys[:-1]),f.iadd(p["i"],f.c(1)))
 f.block("done");f.ret(f.c(1));out[f.name]=end(f)
 params="s:mutbuf,x:u64,w:u64,b:u64,k:u64,eps:u64,track:u64";keys=[x.split(":")[0]for x in params.split(",")]
 f,p=init(params,"forward");good=f.call(nm("guard"),*(p[k]for k in keys));f.branch(f.eq(good,f.c(1)),"refresh",list(p.values()),"bad",(p["s"],))
 p=f.block("refresh",params);a=f.call("to_view_refresh",p["s"],p["x"]);b=f.call("to_view_refresh",p["s"],p["w"]);c=f.call("to_view_refresh",p["s"],p["b"]);ok=f.both(f.cmp("ne",a,f.c(0)),f.cmp("ne",b,f.c(0)),f.cmp("ne",c,f.c(0)));f.branch(ok,"tracking",list(p.values()),"zero",())
 p=f.block("tracking",params);required=f.bor(f.call(nm("requires"),p["s"],p["x"]),f.bor(f.call(nm("requires"),p["s"],p["w"]),f.call(nm("requires"),p["s"],p["b"])));mode=f.get(p["s"],f.c(4080));enabled=f.eq(mode,f.c(0));req=f.band(required,p["track"]);req=f.select(enabled,req,f.c(0));f.branch(f.eq(req,f.c(0)),"plain",list(p.values()),"core",list(p.values()))
 p=f.block("plain",params);y=f.call(nm("node"),p["s"],p["x"],f.c(0),f.c(64161),p["k"],p["eps"],f.c(0));f.branch(f.cmp("ne",y,f.c(0)),"plain_fill",list(p.values())+[y],"zero",())
 p=f.block("plain_fill",params+",y:u64");f.call(nm("fill"),p["s"],p["x"],p["w"],p["b"],p["y"],p["k"],p["eps"]);f.ret(p["y"])
 p=f.block("core",params);y=f.call(nm("node"),p["s"],p["x"],p["w"],f.c(64163),p["k"],p["eps"],f.c(1));f.branch(f.cmp("ne",y,f.c(0)),"core_fill",list(p.values())+[y],"zero",())
 p=f.block("core_fill",params+",core:u64");f.call(nm("fill"),p["s"],p["x"],p["w"],f.c(0),p["core"],p["k"],p["eps"]);y=f.call(nm("node"),p["s"],p["core"],p["b"],f.c(64161),p["k"],p["eps"],f.c(1));f.branch(f.cmp("ne",y,f.c(0)),"finish",(p["s"],p["core"],p["b"],y,p["k"]),"zero",())
 p=f.block("finish","s:mutbuf,core:u64,b:u64,y:u64,k:u64");f.call(nm("affine_copy"),p["s"],p["core"],p["b"],p["y"],p["k"]);f.ret(p["y"])
 p=f.block("bad","s:mutbuf");f.ret(f.call("terror",p["s"],f.c(2)));f.block("zero");f.ret(f.c(0));out[f.name]=end(f)
 return out
