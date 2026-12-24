from emit import Fn,bits
import struct
def nm(n):return "layernorm_"+n+"_r46_v1"
def fc(f,value,dtype):return f.d(value)if dtype==4 else f.c(struct.unpack("<I",struct.pack("<f",value))[0])
def ar(f,op,a,b,dtype):return f.call({"add":"add64","sub":"sub64","mul":"mul64","div":"div64"}[op]if dtype==4 else {"add":"addf","sub":"subf","mul":"mulf","div":"divf"}[op],a,b)
def iw(f,n,dtype):
 x=f.call("integer_i64_to_f64",n)
 return x if dtype==4 else f.call("wrapped_f64_to_f32",x)
def init(params,name,results="u64"):
 f=Fn(nm(name),params,results=results);return f,f.block("start",params)
def end(f):return f.finish()
def dtypeword(f,s,node):return f.field(s,node,576)
def val(f,s,x,i,default):return f.call(nm("optional"),s,x,i,default)
def dyread(f,s,node,gradient,i,dtype):
 if dtype==4:return f.call("tget",s,gradient,i)
 at=f.field(s,node,160);return f.call("get4",s,f.iadd(at,f.imul(i,f.c(4))))
def storeword(f,s,y,i,v,dtype):return f.call("putw"if dtype==4 else"put4",s,f.call("taddr",s,y,i),v)
def scalar_helpers():
 out={}
 f,p=init("s:mutbuf,x:u64,i:u64,default:u64","optional");s,x,i,d=(p[k]for k in("s","x","i","default"));f.branch(f.eq(x,f.c(0)),"none",(d,),"some",(s,x,i))
 p=f.block("none","v:u64");f.ret(p["v"]);p=f.block("some","s:mutbuf,x:u64,i:u64");f.ret(f.call("tget",p["s"],p["x"],p["i"]));out[f.name]=end(f)
 for dtype in(0,4):
  suffix="64"if dtype==4 else"32"
  f,p=init("s:mutbuf,x:u64,start:u64,n:u64,eps:u64,which:u64","stats"+suffix);ps="s:mutbuf,x:u64,start:u64,n:u64,eps:u64,which:u64,i:u64,total:u64"
  f.jump("sum",*(p[k]for k in("s","x","start","n","eps","which")),f.c(0),fc(f,0,dtype))
  p=f.block("sum",ps);args=[p[k]for k in("s","x","start","n","eps","which","i","total")];f.branch(f.cmp("lt",p["i"],p["n"]),"sum_element",args,"mean",args[:6]+[p["total"]])
  p=f.block("sum_element",ps);word=f.call("tget",p["s"],p["x"],f.iadd(p["start"],p["i"]));total=ar(f,"add",p["total"],word,dtype);f.jump("sum",*(p[k]for k in("s","x","start","n","eps","which")),f.iadd(p["i"],f.c(1)),total)
  p=f.block("mean","s:mutbuf,x:u64,start:u64,n:u64,eps:u64,which:u64,total:u64");mean=ar(f,"div",p["total"],iw(f,p["n"],dtype),dtype);f.branch(f.eq(p["which"],f.c(0)),"done",(mean,),"variance",(p["s"],p["x"],p["start"],p["n"],p["eps"],mean,f.c(0),fc(f,0,dtype)))
  vs="s:mutbuf,x:u64,start:u64,n:u64,eps:u64,mean:u64,i:u64,total:u64";p=f.block("variance",vs);args=[p[k]for k in("s","x","start","n","eps","mean","i","total")];f.branch(f.cmp("lt",p["i"],p["n"]),"variance_element",args,"inverse",(p["n"],p["eps"],p["total"]))
  p=f.block("variance_element",vs);v=f.call("tget",p["s"],p["x"],f.iadd(p["start"],p["i"]));d=ar(f,"sub",v,p["mean"],dtype);total=ar(f,"add",p["total"],ar(f,"mul",d,d,dtype),dtype);f.jump("variance",*(p[k]for k in("s","x","start","n","eps","mean")),f.iadd(p["i"],f.c(1)),total)
  p=f.block("inverse","n:u64,eps:u64,total:u64");v=ar(f,"div",p["total"],iw(f,p["n"],dtype),dtype);v=ar(f,"add",v,p["eps"],dtype);v=f.call("l9_f64_sqrt_word"if dtype==4 else"sqrtf",v);v=ar(f,"div",fc(f,1,dtype),v,dtype);f.ret(v)
  p=f.block("done","value:u64");f.ret(p["value"]);out[f.name]=end(f)
 return out

def forward_rows():
 out={}
 for dtype in(0,4):
  suffix="64"if dtype==4 else"32";f,p=init("s:mutbuf,x:u64,w:u64,b:u64,y:u64,start:u64,n:u64,eps:u64","forward_row"+suffix)
  mean=f.call(nm("stats"+suffix),p["s"],p["x"],p["start"],p["n"],p["eps"],f.c(0));inv=f.call(nm("stats"+suffix),p["s"],p["x"],p["start"],p["n"],p["eps"],f.c(1))
  ps="s:mutbuf,x:u64,w:u64,b:u64,y:u64,start:u64,n:u64,mean:u64,inv:u64,j:u64";f.jump("loop",*(p[k]for k in("s","x","w","b","y","start","n")),mean,inv,f.c(0))
  p=f.block("loop",ps);args=[p[k]for k in("s","x","w","b","y","start","n","mean","inv","j")];f.branch(f.cmp("lt",p["j"],p["n"]),"element",args,"done",())
  p=f.block("element",ps);i=f.iadd(p["start"],p["j"]);x=f.call("tget",p["s"],p["x"],i);v=ar(f,"mul",ar(f,"sub",x,p["mean"],dtype),p["inv"],dtype);w=val(f,p["s"],p["w"],p["j"],fc(f,1,dtype));b=val(f,p["s"],p["b"],p["j"],fc(f,0,dtype));v=ar(f,"add",ar(f,"mul",v,w,dtype),b,dtype);storeword(f,p["s"],p["y"],i,v,dtype);f.jump("loop",*(p[k]for k in("s","x","w","b","y","start","n","mean","inv")),f.iadd(p["j"],f.c(1)))
  f.block("done");f.ret(f.c(1));out[f.name]=end(f)
 return out

def backward_rows():
 out={}
 for dtype in(0,4):
  suffix="64"if dtype==4 else"32";params="s:mutbuf,node:u64,dy:u64,start:u64,n:u64,side:u64,out:u64"
  f,p=init(params,"backward_row"+suffix)
  s,node=p["s"],p["node"];x=f.field(s,node,48);w=f.field(s,node,56);eps=f.field(s,node,184)
  mean=f.call(nm("stats"+suffix),s,x,p["start"],p["n"],eps,f.c(0));inv=f.call(nm("stats"+suffix),s,x,p["start"],p["n"],eps,f.c(1))
  core=["s","node","dy","start","n","side","out","x","w","mean","inv"];base=params+",x:u64,w:u64,mean:u64,inv:u64";vs=base+",j:u64,total:u64,center:u64";common=[p[k]for k in("s","node","dy","start","n","side","out")]+[x,w,mean,inv]
  f.jump("sum",*common,f.c(0),fc(f,0,dtype),fc(f,0,dtype));p=f.block("sum",vs);args=[p[k]for k in core+["j","total","center"]];f.branch(f.cmp("lt",p["j"],p["n"]),"sum_element",args,"prepare",[p[k]for k in core+["total","center"]])
  p=f.block("sum_element",vs);i=f.iadd(p["start"],p["j"]);dy=dyread(f,p["s"],p["node"],p["dy"],i,dtype);ww=val(f,p["s"],p["w"],p["j"],fc(f,1,dtype));d=ar(f,"mul",dy,ww,dtype);xx=f.call("tget",p["s"],p["x"],i);center=ar(f,"sub",xx,p["mean"],dtype);total=ar(f,"add",p["total"],d,dtype);dcenter=ar(f,"add",p["center"],ar(f,"mul",d,center,dtype),dtype);f.jump("sum",*(p[k]for k in core),f.iadd(p["j"],f.c(1)),total,dcenter)
  p=f.block("prepare",base+",total:u64,center:u64");count=iw(f,p["n"],dtype);av=ar(f,"div",p["total"],count,dtype);cv=ar(f,"div",ar(f,"mul",ar(f,"mul",p["center"],p["inv"],dtype),p["inv"],dtype),count,dtype);ps=base+",average:u64,coefficient:u64,j:u64"
  f.jump("write",*(p[k]for k in core),av,cv,f.c(0));p=f.block("write",ps);args=[p[k]for k in core+["average","coefficient","j"]];f.branch(f.cmp("lt",p["j"],p["n"]),"element",args,"done",())
  p=f.block("element",ps);i=f.iadd(p["start"],p["j"]);dy=dyread(f,p["s"],p["node"],p["dy"],i,dtype);xx=f.call("tget",p["s"],p["x"],i);center=ar(f,"sub",xx,p["mean"],dtype);ww=val(f,p["s"],p["w"],p["j"],fc(f,1,dtype));weighted=ar(f,"mul",dy,ww,dtype);dx=ar(f,"mul",p["inv"],ar(f,"sub",ar(f,"sub",weighted,p["average"],dtype),ar(f,"mul",center,p["coefficient"],dtype),dtype),dtype);dw=ar(f,"mul",ar(f,"mul",center,p["inv"],dtype),dy,dtype)
  if dtype==4:
   keep=[p[k]for k in core+["average","coefficient","j"]];f.branch(f.eq(p["side"],f.c(0)),"store_x",keep+[i,dx],"store_w",keep+[dw])
   p=f.block("store_x",ps+",i:u64,value:u64");storeword(f,p["s"],p["out"],p["i"],p["value"],dtype);f.jump("next",*(p[k]for k in core+["average","coefficient","j"]))
   p=f.block("store_w",ps+",value:u64");old=f.call("tget",p["s"],p["out"],p["j"]);storeword(f,p["s"],p["out"],p["j"],ar(f,"add",old,p["value"],dtype),dtype);f.jump("next",*(p[k]for k in core+["average","coefficient","j"]))
  else:
   # gadd addresses the existing logical incoming-buffer ownership, including inactive edges.
   f.call("gadd",p["s"],p["x"],i,dx);f.branch(f.cmp("ne",p["w"],f.c(0)),"store_w",[p[k]for k in core+["average","coefficient","j"]]+[dw],"next",[p[k]for k in core+["average","coefficient","j"]])
   p=f.block("store_w",ps+",value:u64");f.call("gadd",p["s"],p["w"],p["j"],p["value"]);f.jump("next",*(p[k]for k in core+["average","coefficient","j"]))
  p=f.block("next",ps);f.jump("write",*(p[k]for k in core+["average","coefficient"]),f.iadd(p["j"],f.c(1)))
  f.block("done");f.ret(f.c(1));out[f.name]=end(f)
 return out
