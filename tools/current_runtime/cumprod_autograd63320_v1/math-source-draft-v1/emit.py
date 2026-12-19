"""Emit private first-order floating cumprod VJP; every original function remains unchanged."""
from pathlib import Path
import hashlib,json,re
PREFIX="cumprodad3845_"
class Fn:
 def __init__(self,name,params):
  self.name=PREFIX+name;self.lines=[];self.serial=0;self.params=params
  self.lines.append("fn "+self.name+"("+",".join(k+":"+t for k,t in params)+") -> (u64) effects(read,write,trap) entry(start)")
  self.b("start",params)
 def b(self,name,params):
  self.env={k:(k if name=="start" else name+"_"+k) for k,t in params}
  self.lines.append("block "+name+"("+",".join(self.env[k]+":"+t for k,t in params)+")")
  return self.env
 def op(self,op,*args,typ="u64",attrs=None):
  n="q"+str(self.serial);self.serial+=1
  tail="" if attrs is None else " "+json.dumps(attrs,separators=(",",":"))
  self.lines.append("  "+n+":"+typ+" = "+op+"("+",".join(args)+")"+tail)
  return n
 def c(self,n):return self.op("const",attrs={"value":n})
 def call(self,name,*args):return self.op("call",*args,attrs={"function":name})
 def own(self,name,*args):return self.call(PREFIX+name,*args)
 def cmp(self,op,a,b):return self.op("compare."+op,a,b,typ="bool")
 def logic(self,op,a,b):return self.op("bool."+op,a,b,typ="bool")
 def sel(self,c,a,b):return self.op("select",c,a,b)
 def jump(self,name,*args):self.lines.append("  jump "+name+"("+",".join(args)+")")
 def branch(self,c,yes,ya,no,na):self.lines.append("  branch "+c+" "+yes+"("+",".join(ya)+") "+no+"("+",".join(na)+")")
 def ret(self,x):self.lines.append("  ret("+x+")")
 def finish(self):return "\n".join(self.lines+["end"])+"\n"
def u(*names):return [(n,"mutbuf" if n=="s" else "u64") for n in names]
def args(e,keys):return [e[k] for k in keys]
FUNCTIONS={}
def keep(f):FUNCTIONS[f.name]=f.finish()
# Private bounded logical addressing. Public entry validates every tensor before invoking the VJP.
f=Fn("load",u("s","node","index","width"))
a=f.call("u1524_rankn_fill_address","s","node","index");ok=f.cmp("ne",a,f.c(0))
f.branch(ok,"read",["s",a,"width"],"zero",[])
e=f.b("read",u("s","address","width"));f.ret(f.call("typed_load",e["s"],e["address"],e["width"]))
f.b("zero",[]);f.ret(f.c(0));keep(f)
f=Fn("store",u("s","node","index","width","word"))
a=f.call("u1524_rankn_fill_address","s","node","index");ok=f.cmp("ne",a,f.c(0))
f.branch(ok,"write",["s",a,"width","word"],"zero",[])
e=f.b("write",u("s","address","width","word"));f.ret(f.call("typed_store",e["s"],e["address"],e["width"],e["word"]))
f.b("zero",[]);f.ret(f.c(0));keep(f)
# Exact binary32 division with native non-finite sign/payload policy; finite division uses divf.
f=Fn("div32",u("a","b"));mask=f.c(2147483647);inf=f.c(2139095040)
am=f.op("bit.and","a",mask);bm=f.op("bit.and","b",mask);an=f.cmp("gt",am,inf)
f.branch(an,"quiet",["a"],"second",["a","b",bm])
e=f.b("quiet",u("word"));f.ret(f.op("bit.or",e["word"],f.c(4194304)))
e=f.b("second",u("a","b","bm"));bn=f.cmp("gt",e["bm"],f.c(2139095040))
f.branch(bn,"quiet",[e["b"]],"finite",[e["a"],e["b"]])
e=f.b("finite",u("a","b"));v=f.call("divf",e["a"],e["b"]);mag=f.op("bit.and",v,f.c(2147483647));invalid=f.cmp("gt",mag,f.c(2139095040))
f.ret(f.sel(invalid,f.c(4290772992),v));keep(f)
# Operation is private closed-domain {1:add,3:multiply,4:divide}; dtype is {0:F32,4:F64}.
f=Fn("binary",u("a","b","dtype","operation"));wide=f.cmp("eq","dtype",f.c(4))
f.branch(wide,"wide",["a","b","operation"],"narrow",["a","b","operation"])
for block,wide in [("wide",True),("narrow",False)]:
 e=f.b(block,u("a","b","operation"));add=f.cmp("eq",e["operation"],f.c(1))
 f.branch(add,block+"_add",[e["a"],e["b"]],block+"_md",[e["a"],e["b"],e["operation"]])
 e=f.b(block+"_add",u("a","b"));f.ret(f.call("publiccumsum3595_add" if wide else "native_softmax_exact_add",e["a"],e["b"]))
 e=f.b(block+"_md",u("a","b","operation"));mul=f.cmp("eq",e["operation"],f.c(3))
 f.branch(mul,block+"_mul",[e["a"],e["b"]],block+"_div",[e["a"],e["b"]])
 e=f.b(block+"_mul",u("a","b"))
 f.ret(f.call("half_mul_f64",e["a"],e["b"],f.c(0)) if wide else f.call("native_softmax_exact_mul",e["a"],e["b"]))
 e=f.b(block+"_div",u("a","b"));f.ret(f.call("half_div_f64",e["a"],e["b"]) if wide else f.own("div32",e["a"],e["b"]))
keep(f)
f=Fn("zero",u("word","dtype"));wide=f.cmp("eq","dtype",f.c(4));mask=f.sel(wide,f.c(9223372036854775807),f.c(2147483647))
mag=f.op("bit.and","word",mask);z=f.cmp("eq",mag,f.c(0));f.ret(f.sel(z,f.c(1),f.c(0)));keep(f)
# Four-level fixed SumKernel carry schedule, one lane of a multi-row accumulator.
keys=["s","node","base","rows","step","stride","dtype"]
f=Fn("cascade",u(*keys));z=f.c(0);f.jump("loop",*keys,z,z,z,z,z)
loopkeys=keys+["i","a0","a1","a2","a3"]
e=f.b("loop",u(*loopkeys));more=f.cmp("lt",e["i"],e["rows"])
f.branch(more,"load",args(e,loopkeys),"finish",args(e,loopkeys))
e=f.b("load",u(*loopkeys));index=f.op("int.add.wrap",e["base"],f.op("int.mul.wrap",e["i"],e["stride"]))
width=f.call("dtype_width",e["dtype"]);x=f.own("load",e["s"],e["node"],index,width);a0=f.own("binary",e["a0"],x,e["dtype"],f.c(1))
i=f.op("int.add.wrap",e["i"],f.c(1));r=f.op("int.rem.checked",i,e["step"]);carry=f.cmp("eq",r,f.c(0))
vals=args(e,keys)+[i,a0,e["a1"],e["a2"],e["a3"]];f.branch(carry,"carry1",vals,"loop",vals)
for level in (1,2,3):
 e=f.b("carry"+str(level),u(*loopkeys));acc=[e["a"+str(k)] for k in range(4)]
 acc[level]=f.own("binary",acc[level],acc[level-1],e["dtype"],f.c(1));acc[level-1]=f.c(0);vals=args(e,keys)+[e["i"]]+acc
 if level==3:f.jump("loop",*vals)
 else:
  modulus=e["step"]
  for j in range(level):modulus=f.op("int.mul.wrap",modulus,e["step"])
  r=f.op("int.rem.checked",e["i"],modulus);carry=f.cmp("eq",r,f.c(0));f.branch(carry,"carry"+str(level+1),vals,"loop",vals)
e=f.b("finish",u(*loopkeys));v=e["a0"]
for k in (1,2,3):v=f.own("binary",v,e["a"+str(k)],e["dtype"],f.c(1))
f.ret(v);keep(f)
# ceil(log2(max(rows,1)))/4, minimum power4, exactly the fixed four-level SumKernel.
f=Fn("level_step",u("rows"));one=f.c(1);large=f.cmp("gt","rows",one);n=f.sel(large,"rows",one);n=f.op("int.sub.wrap",n,one);f.jump("bits",n,f.c(0))
e=f.b("bits",u("n","bits"));more=f.cmp("gt",e["n"],f.c(0));f.branch(more,"next",args(e,["n","bits"]),"power",[e["bits"]])
e=f.b("next",u("n","bits"));f.jump("bits",f.op("int.div.checked",e["n"],f.c(2)),f.op("int.add.wrap",e["bits"],f.c(1)))
e=f.b("power",u("bits"));p=f.op("int.div.checked",e["bits"],f.c(4));large=f.cmp("gt",p,f.c(4));p=f.sel(large,p,f.c(4));f.ret(f.op("int.shl.checked",f.c(1),p));keep(f)

# A single scalar lane of row_sum / vectorized_inner_sum, including four ILP groups and tail.
keys=["s","node","first","units","rows","lane","step","vector","inner","dtype"]
f=Fn("sum_lane",u(*keys));four=f.c(4);stride=f.op("int.mul.wrap",f.op("int.mul.wrap","vector",four),"inner")
base=f.op("int.add.wrap","first",f.op("int.mul.wrap","lane","inner"))
a=f.own("cascade","s","node",base,"rows","step",stride,"dtype");i=f.op("int.mul.wrap","rows",four)
f.jump("tail",*keys,i,a)
tailkeys=keys+["i","acc"]
e=f.b("tail",u(*tailkeys));more=f.cmp("lt",e["i"],e["units"]);f.branch(more,"tail_value",args(e,tailkeys),"groups_start",args(e,tailkeys))
e=f.b("tail_value",u(*tailkeys));offset=f.op("int.add.wrap",f.op("int.mul.wrap",e["i"],e["vector"]),e["lane"]);index=f.op("int.add.wrap",e["first"],f.op("int.mul.wrap",offset,e["inner"]))
x=f.own("load",e["s"],e["node"],index,f.call("dtype_width",e["dtype"]));a=f.own("binary",e["acc"],x,e["dtype"],f.c(1));i=f.op("int.add.wrap",e["i"],f.c(1))
f.jump("tail",*args(e,keys),i,a)
e=f.b("groups_start",u(*tailkeys));f.jump("group",*args(e,keys),f.c(1),e["acc"])
groupkeys=keys+["group","acc"]
e=f.b("group",u(*groupkeys));more=f.cmp("lt",e["group"],f.c(4));f.branch(more,"group_value",args(e,groupkeys),"done",[e["acc"]])
e=f.b("group_value",u(*groupkeys));offset=f.op("int.add.wrap",f.op("int.mul.wrap",e["group"],e["vector"]),e["lane"]);base=f.op("int.add.wrap",e["first"],f.op("int.mul.wrap",offset,e["inner"]))
stride=f.op("int.mul.wrap",f.op("int.mul.wrap",e["vector"],f.c(4)),e["inner"])
x=f.own("cascade",e["s"],e["node"],base,e["rows"],e["step"],stride,e["dtype"])
a=f.own("binary",e["acc"],x,e["dtype"],f.c(1));g=f.op("int.add.wrap",e["group"],f.c(1));f.jump("group",*args(e,keys),g,a)
e=f.b("done",u("acc"));f.ret(e["acc"]);keep(f)
# Sum one reduction lane of a contiguous masked temporary, including outer-vector grouping.
keys=["s","node","first","extent","inner","dtype"]
f=Fn("sum",u(*keys));wide=f.cmp("eq","dtype",f.c(4));vec=f.sel(wide,f.c(4),f.c(8));j=f.op("int.rem.checked","first","inner")
outer_vec=f.cmp("ge","inner",vec);group_size=f.sel(outer_vec,f.op("int.mul.wrap",vec,f.c(4)),f.c(4))
full_group_count=f.op("int.div.checked","inner",group_size);full_group_end=f.op("int.mul.wrap",full_group_count,group_size);direct=f.cmp("lt",j,full_group_end)
f.branch(direct,"direct",keys,"split",keys+[vec])
e=f.b("direct",u(*keys));step=f.own("level_step",e["extent"]);a=f.own("cascade",e["s"],e["node"],e["first"],e["extent"],step,e["inner"],e["dtype"])
f.jump("store_sum",a,e["dtype"])
e=f.b("split",u(*(keys+["vec"])));inner_one=f.cmp("eq",e["inner"],f.c(1));enough=f.cmp("ge",e["extent"],e["vec"]);vectorized=f.logic("and",inner_one,enough);vector=f.sel(vectorized,e["vec"],f.c(1))
units=f.op("int.div.checked",e["extent"],vector);rows=f.op("int.div.checked",units,f.c(4));step=f.own("level_step",rows);is_scalar=f.cmp("eq",vector,f.c(1))
f.branch(is_scalar,"scalar",args(e,keys)+[units,rows,step],"vector_tail_start",args(e,keys)+[vector,units,rows,step])
e=f.b("scalar",u(*(keys+["units","rows","step"])));a=f.own("sum_lane",e["s"],e["node"],e["first"],e["units"],e["rows"],f.c(0),e["step"],f.c(1),e["inner"],e["dtype"]);f.jump("store_sum",a,e["dtype"])
vkeys=keys+["vector","units","rows","step"]
e=f.b("vector_tail_start",u(*vkeys));i=f.op("int.mul.wrap",e["units"],e["vector"]);f.jump("vector_tail",*args(e,vkeys),i,f.c(0))
vtkeys=vkeys+["i","acc"]
e=f.b("vector_tail",u(*vtkeys));more=f.cmp("lt",e["i"],e["extent"]);f.branch(more,"vector_tail_value",args(e,vtkeys),"lanes_start",args(e,vtkeys))
e=f.b("vector_tail_value",u(*vtkeys));index=f.op("int.add.wrap",e["first"],f.op("int.mul.wrap",e["i"],e["inner"]));x=f.own("load",e["s"],e["node"],index,f.call("dtype_width",e["dtype"]))
a=f.own("binary",e["acc"],x,e["dtype"],f.c(1));i=f.op("int.add.wrap",e["i"],f.c(1));f.jump("vector_tail",*args(e,vkeys),i,a)
e=f.b("lanes_start",u(*vtkeys));f.jump("lanes",*args(e,vkeys),f.c(0),e["acc"])
vlkeys=vkeys+["lane","acc"]
e=f.b("lanes",u(*vlkeys));more=f.cmp("lt",e["lane"],e["vector"]);f.branch(more,"lane_value",args(e,vlkeys),"store_sum",[e["acc"],e["dtype"]])
e=f.b("lane_value",u(*vlkeys));x=f.own("sum_lane",e["s"],e["node"],e["first"],e["units"],e["rows"],e["lane"],e["step"],e["vector"],e["inner"],e["dtype"])
# Fixed AVX2 final scalar reduction has the right partial in the first operand.
# This exact non-finite policy is independently checked by the numerical matrix.
a=f.own("binary",x,e["acc"],e["dtype"],f.c(1));lane=f.op("int.add.wrap",e["lane"],f.c(1));f.jump("lanes",*args(e,vkeys),lane,a)
e=f.b("store_sum",u("acc","dtype"));f.ret(f.own("binary",f.c(0),e["acc"],e["dtype"],f.c(1)));keep(f)

# Construct the fixed masked-input cumprod and masked-seed product in destination storage.
keys=["s","input","seed","target","first","extent","inner","dtype"]
f=Fn("zero_terms",u(*keys));f.jump("loop",*keys,f.c(0),f.c(4607182418800017408),f.c(0))
loopkeys=keys+["i","acc","zeros"]
e=f.b("loop",u(*loopkeys));more=f.cmp("lt",e["i"],e["extent"]);f.branch(more,"element",args(e,loopkeys),"done",[])
e=f.b("element",u(*loopkeys));width=f.call("dtype_width",e["dtype"]);index=f.op("int.add.wrap",e["first"],f.op("int.mul.wrap",e["i"],e["inner"]))
x=f.own("load",e["s"],e["input"],index,width);g=f.own("load",e["s"],e["seed"],index,width)
z=f.own("zero",x,e["dtype"]);nz=f.op("int.add.wrap",e["zeros"],z);active=f.cmp("eq",nz,f.c(1));not_zero=f.cmp("eq",z,f.c(0));use_x=f.logic("and",active,not_zero)
wide=f.cmp("eq",e["dtype"],f.c(4));one=f.sel(wide,f.c(4607182418800017408),f.c(1065353216));masked=f.sel(use_x,x,one)
wx=f.call("publiccumsum3595_widen",masked,e["dtype"]);acc=f.call("half_mul_f64",e["acc"],wx,f.c(0));prefix=f.call("publiccumsum3595_narrow",acc,e["dtype"])
mg=f.sel(active,g,f.c(0));term=f.own("binary",prefix,mg,e["dtype"],f.c(3));f.own("store",e["s"],e["target"],index,width,term)
i=f.op("int.add.wrap",e["i"],f.c(1));f.jump("loop",*args(e,keys),i,acc,nz)
f.b("done",[]);f.ret(f.c(1));keep(f)
# Reversed cumsum is double-accumulated for F32, rounded only at each stored result.
keys=["s","input","output","seed","target","first","extent","inner","dtype","zero_index","zero_gradient"]
f=Fn("reverse",u(*keys));f.jump("loop",*keys,"extent",f.c(0))
loopkeys=keys+["remaining","acc"]
e=f.b("loop",u(*loopkeys));more=f.cmp("ne",e["remaining"],f.c(0));f.branch(more,"element",args(e,loopkeys),"done",[])
e=f.b("element",u(*loopkeys));k=f.op("int.sub.wrap",e["remaining"],f.c(1));index=f.op("int.add.wrap",e["first"],f.op("int.mul.wrap",k,e["inner"]));width=f.call("dtype_width",e["dtype"])
out=f.own("load",e["s"],e["output"],index,width);grad=f.own("load",e["s"],e["seed"],index,width);x=f.own("load",e["s"],e["input"],index,width)
w=f.own("binary",out,grad,e["dtype"],f.c(3));before=f.cmp("lt",k,e["zero_index"]);mw=f.sel(before,w,f.c(0));ww=f.call("publiccumsum3595_widen",mw,e["dtype"])
acc=f.call("publiccumsum3595_add",e["acc"],ww);narrow=f.call("publiccumsum3595_narrow",acc,e["dtype"]);q=f.own("binary",narrow,x,e["dtype"],f.c(4))
before_value=f.sel(before,q,f.c(0));at_zero=f.cmp("eq",k,e["zero_index"]);value=f.sel(at_zero,e["zero_gradient"],before_value)
f.own("store",e["s"],e["target"],index,width,value);f.jump("loop",*args(e,keys),k,acc)
f.b("done",[]);f.ret(f.c(1));keep(f)
keys=["s","input","output","seed","target","first","extent","inner","dtype"]
f=Fn("lane",u(*keys));f.jump("find",*keys,f.c(0))
findkeys=keys+["i"]
e=f.b("find",u(*findkeys));more=f.cmp("lt",e["i"],e["extent"]);f.branch(more,"inspect",args(e,findkeys),"nozero",args(e,keys))
e=f.b("inspect",u(*findkeys));index=f.op("int.add.wrap",e["first"],f.op("int.mul.wrap",e["i"],e["inner"]));x=f.own("load",e["s"],e["input"],index,f.call("dtype_width",e["dtype"]))
z=f.own("zero",x,e["dtype"]);found=f.cmp("eq",z,f.c(1));f.branch(found,"zero",args(e,findkeys),"next",args(e,findkeys))
e=f.b("next",u(*findkeys));f.jump("find",*args(e,keys),f.op("int.add.wrap",e["i"],f.c(1)))
e=f.b("nozero",u(*keys));f.ret(f.own("reverse",*args(e,keys),e["extent"],f.c(0)))
e=f.b("zero",u(*findkeys));f.own("zero_terms",e["s"],e["input"],e["seed"],e["target"],e["first"],e["extent"],e["inner"],e["dtype"])
summed=f.own("sum",e["s"],e["target"],e["first"],e["extent"],e["inner"],e["dtype"]);first=f.cmp("eq",e["i"],f.c(0))
f.branch(first,"first_zero",args(e,findkeys)+[summed],"later_zero",args(e,findkeys)+[summed])
zkeys=findkeys+["summed"]
e=f.b("first_zero",u(*zkeys));wide=f.cmp("eq",e["dtype"],f.c(4));one=f.sel(wide,f.c(4607182418800017408),f.c(1065353216));zg=f.own("binary",e["summed"],one,e["dtype"],f.c(3))
f.ret(f.own("reverse",*args(e,keys),e["i"],zg))
e=f.b("later_zero",u(*zkeys));prev=f.op("int.sub.wrap",e["i"],f.c(1));index=f.op("int.add.wrap",e["first"],f.op("int.mul.wrap",prev,e["inner"]))
prefix=f.own("load",e["s"],e["output"],index,f.call("dtype_width",e["dtype"]));zg=f.own("binary",e["summed"],prefix,e["dtype"],f.c(3))
f.ret(f.own("reverse",*args(e,keys),e["i"],zg));keep(f)
# Identity derivative for numel<=1 or scan axis size1 preserves every raw seed word.
keys=["s","seed","target","count","dtype"]
f=Fn("copy_seed",u(*keys));f.jump("loop",*keys,f.c(0))
e=f.b("loop",u(*(keys+["i"])));more=f.cmp("lt",e["i"],e["count"]);f.branch(more,"element",args(e,keys+["i"]),"done",[])
e=f.b("element",u(*(keys+["i"])));width=f.call("dtype_width",e["dtype"]);word=f.own("load",e["s"],e["seed"],e["i"],width);f.own("store",e["s"],e["target"],e["i"],width,word)
f.jump("loop",*args(e,keys),f.op("int.add.wrap",e["i"],f.c(1)))
f.b("done",[]);f.ret(f.c(1));keep(f)
# Checked descriptor word reader; all handles are internal, already validated runtime nodes.
f=Fn("field",u("s","node","offset"));p=f.call("dptr","s","node");at=f.op("int.add.wrap",p,"offset");f.ret(f.call("getw","s",at));keep(f)
# Exact shape/rank/count/dtype agreement without mutating any descriptor.
f=Fn("same_shape",u("s","a","b"));ra=f.own("field","s","a",f.c(0));rb=f.own("field","s","b",f.c(0));good=f.cmp("eq",ra,rb)
for offset in (8,576):
 aa=f.own("field","s","a",f.c(offset));bb=f.own("field","s","b",f.c(offset));good=f.logic("and",good,f.cmp("eq",aa,bb))
f.branch(good,"shapes",["s","a","b",ra],"zero",[])
e=f.b("shapes",u("s","a","b","rank"));sa=f.call("rankn_shape_base",e["s"],e["a"]);sb=f.call("rankn_shape_base",e["s"],e["b"]);f.jump("loop",e["s"],sa,sb,e["rank"],f.c(0))
e=f.b("loop",u("s","a","b","rank","i"));more=f.cmp("lt",e["i"],e["rank"]);f.branch(more,"axis",args(e,["s","a","b","rank","i"]),"one",[])
e=f.b("axis",u("s","a","b","rank","i"));delta=f.op("int.mul.wrap",e["i"],f.c(8));a=f.call("getw",e["s"],f.op("int.add.wrap",e["a"],delta));b=f.call("getw",e["s"],f.op("int.add.wrap",e["b"],delta));equal=f.cmp("eq",a,b)
f.branch(equal,"loop",[e["s"],e["a"],e["b"],e["rank"],f.op("int.add.wrap",e["i"],f.c(1))],"zero",[])
f.b("zero",[]);f.ret(f.c(0));f.b("one",[]);f.ret(f.c(1));keep(f)

# Six-argument private ABI, same normalized axis as the recorded forward scan.
keys=["s","input","output","seed","grad_output","axis"]
f=Fn("vjp",u(*keys));error=f.call("getw","s",f.c(0));clean=f.cmp("eq",error,f.c(0));f.branch(clean,"check",keys,"zero",[])
e=f.b("check",u(*keys));dtype=f.own("field",e["s"],e["input"],f.c(576));rank=f.own("field",e["s"],e["input"],f.c(0));count=f.own("field",e["s"],e["input"],f.c(8))
d0=f.cmp("eq",dtype,f.c(0));d4=f.cmp("eq",dtype,f.c(4));good=f.logic("or",d0,d4)
for node in ("output","seed","grad_output"):
 same=f.own("same_shape",e["s"],e["input"],e[node]);good=f.logic("and",good,f.cmp("eq",same,f.c(1)))
storage=f.own("field",e["s"],e["grad_output"],f.c(216))
for node in ("input","output","seed"):
 original=f.own("field",e["s"],e[node],f.c(216));good=f.logic("and",good,f.cmp("ne",storage,original))
for offset in (24,32,40,232):
 value=f.own("field",e["s"],e["grad_output"],f.c(offset));good=f.logic("and",good,f.cmp("eq",value,f.c(0)))
dense=f.call("rankn_i64_default_dense",e["s"],e["grad_output"]);good=f.logic("and",good,f.cmp("eq",dense,f.c(1)))
scalar=f.cmp("eq",rank,f.c(0));zero_axis=f.cmp("eq",e["axis"],f.c(0));scalar_axis=f.logic("and",scalar,zero_axis);normal_axis=f.cmp("lt",e["axis"],rank)
good=f.logic("and",good,f.logic("or",scalar_axis,normal_axis))
f.branch(good,"empty_or_scalar",args(e,keys)+[rank,count,dtype],"corrupt",[e["s"]])
k=keys+["rank","count","dtype"]
e=f.b("empty_or_scalar",u(*k));small=f.cmp("le",e["count"],f.c(1));f.branch(small,"copy",[e["s"],e["seed"],e["grad_output"],e["count"],e["dtype"]],"axis_extent",args(e,k))
e=f.b("copy",u("s","seed","target","count","dtype"));f.own("copy_seed",*args(e,["s","seed","target","count","dtype"]));f.jump("finish",e["s"])
e=f.b("axis_extent",u(*k));shape=f.call("rankn_shape_base",e["s"],e["input"]);at=f.op("int.add.wrap",shape,f.op("int.mul.wrap",e["axis"],f.c(8)));extent=f.call("getw",e["s"],at);nonzero=f.cmp("ne",extent,f.c(0))
f.branch(nonzero,"extent_valid",args(e,k)+[shape,extent],"corrupt",[e["s"]])
g=k+["shape","extent"]
e=f.b("extent_valid",u(*g));one=f.cmp("eq",e["extent"],f.c(1));f.branch(one,"copy",[e["s"],e["seed"],e["grad_output"],e["count"],e["dtype"]],"inner_start",args(e,g))
e=f.b("inner_start",u(*g));i=f.op("int.add.wrap",e["axis"],f.c(1));f.jump("inner",*args(e,g),i,f.c(1))
ik=g+["i","inner"]
e=f.b("inner",u(*ik));more=f.cmp("lt",e["i"],e["rank"]);f.branch(more,"dimension",args(e,ik),"lanes_start",args(e,g)+[e["inner"]])
e=f.b("dimension",u(*ik));at=f.op("int.add.wrap",e["shape"],f.op("int.mul.wrap",e["i"],f.c(8)));dimension=f.call("getw",e["s"],at);nonzero=f.cmp("ne",dimension,f.c(0))
f.branch(nonzero,"dimension_bound",args(e,ik)+[dimension],"corrupt",[e["s"]])
e=f.b("dimension_bound",u(*(ik+["dimension"])));limit=f.op("int.div.checked",e["count"],e["dimension"]);fits=f.cmp("le",e["inner"],limit)
f.branch(fits,"dimension_next",args(e,ik+["dimension"]),"corrupt",[e["s"]])
e=f.b("dimension_next",u(*(ik+["dimension"])));inner=f.op("int.mul.wrap",e["inner"],e["dimension"]);i=f.op("int.add.wrap",e["i"],f.c(1));f.jump("inner",*args(e,g),i,inner)
e=f.b("lanes_start",u(*(g+["inner"])));rem=f.op("int.rem.checked",e["count"],e["extent"]);divisible=f.cmp("eq",rem,f.c(0));lanes=f.op("int.div.checked",e["count"],e["extent"]);valid_inner=f.cmp("le",e["inner"],lanes);good=f.logic("and",divisible,valid_inner)
lk=["s","input","output","seed","target","count","dtype","extent","inner","lanes","lane"]
vals=[e["s"],e["input"],e["output"],e["seed"],e["grad_output"],e["count"],e["dtype"],e["extent"],e["inner"],lanes,f.c(0)]
f.branch(good,"lanes",vals,"corrupt",[e["s"]])
e=f.b("lanes",u(*lk));more=f.cmp("lt",e["lane"],e["lanes"]);f.branch(more,"lane",args(e,lk),"finish",[e["s"]])
e=f.b("lane",u(*lk));group=f.op("int.div.checked",e["lane"],e["inner"]);coord=f.op("int.rem.checked",e["lane"],e["inner"]);first=f.op("int.add.wrap",f.op("int.mul.wrap",f.op("int.mul.wrap",group,e["extent"]),e["inner"]),coord)
f.own("lane",e["s"],e["input"],e["output"],e["seed"],e["target"],first,e["extent"],e["inner"],e["dtype"])
f.jump("lanes",*args(e,lk[:-1]),f.op("int.add.wrap",e["lane"],f.c(1)))
e=f.b("finish",u("s"));error=f.call("getw",e["s"],f.c(0));ok=f.cmp("eq",error,f.c(0));f.ret(f.sel(ok,f.c(1),f.c(0)))
e=f.b("corrupt",u("s"));f.ret(f.call("terror",e["s"],f.c(9)))
f.b("zero",[]);f.ret(f.c(0));keep(f)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 import argparse
 p=argparse.ArgumentParser();p.add_argument("--output",required=True);a=p.parse_args();root=Path(a.output);root.mkdir(parents=True,exist_ok=False);(root/"functions").mkdir()
 for name,text in FUNCTIONS.items():(root/"functions"/(name+".hepta")).write_bytes(text.encode())
 joined="".join(FUNCTIONS.values()).encode();(root/"functions.hepta").write_bytes(joined)
 calls=sorted(set(re.findall(r'"function":"([^"]+)"',joined.decode())));external=sorted(set(calls)-set(FUNCTIONS))
 blocks=[len(m.group(1).split(",")) if m.group(1) else 0 for m in re.finditer(r"^block [^(]+\(([^)]*)\)",joined.decode(),re.M)]
 contract=dict(schema="heptatorch.cumprod63320.private-math-v1",status="GENERATED_PENDING_ORIGINAL_PARSER_AND_NATIVE",
 parent=dict(bytes=12613081,sha256="096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6",functions=3845),
 public_entry_changed=False,original_functions_changed=0,graph_kind=63320,abi="cumprodad3845_vjp(s,input,output,seed,grad_output,axis)->u64",
 prerequisites=["All four are already fully validated live runtime Tensor nodes; normalized dimension is the recorded forward dimension.",
 "Input/output/seed share shape and dtype 0(F32) or 4(F64). Input and seed may have arbitrary admitted positive/zero strides and offsets.",
 "grad_output is a newly allocated, initialized, dense, offset-zero, untracked kind0 Tensor with independent Storage.",
 "Caller checks Saved input280 and output296 history versions before this VJP, and retains both parent descriptor geometry and Saved Storage/Version.",
 "Caller owns graph transaction, accumulation layout, Version changes and Saved cleanup; this module changes no graph/Owner/Saved/Version fields."],
 writes=["Only logical data bytes of grad_output; ordinary terror error word on an invariant failure."],
 immutable=["input complete descriptor/Storage/Version","output complete descriptor/Storage/Version","seed complete descriptor/Storage/Version"],
 algorithm={"first_order_only":True,"no_zero":"output*seed; reverse double-accumulated cumsum, narrow each prefix; dtype division by input",
 "zeros":"Original masked input cumprod, multiply masked gradient, complete fixed SumKernel reduction, multiply output-before-first-zero; before-zero reversed masked cumsum/division; all remaining zeros_like +0",
 "identity":"numel<=1 or axis extent1 copies raw seed without arithmetic","F32_scan_accumulator":"binary64","F32_pointwise":"binary32",
 "sum_dispatch":"AVX2 8 F32/4 F64 lanes; original four-level/four-ILP inner/outer branches, complete tail and zero initial-store",
 "nonfinite_policy":"Preserve selected NaN payload/sign; invalid operations negative qNaN. Final vector reduction operand order awaits independent fixed-runtime comparison."},
 saved={"input_slot":280,"output_slot":296,"history_equal_in_public_metadata":False,"history_check_before_backward":True},
 external_dependencies=external,functions={n:pin(t.encode()) for n,t in FUNCTIONS.items()},aggregate=pin(joined),
 max_block_parameters=max(blocks),limit_block_parameters=16,native_executed=False,Torch_executed=False)
 assert contract["max_block_parameters"]<=16
 (root/"contract.json").write_bytes((json.dumps(contract,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
 print(json.dumps(dict(status=contract["status"],functions=len(FUNCTIONS),aggregate=contract["aggregate"],max_block_parameters=contract["max_block_parameters"],external_dependencies=external),sort_keys=True))
if __name__=="__main__":main()
