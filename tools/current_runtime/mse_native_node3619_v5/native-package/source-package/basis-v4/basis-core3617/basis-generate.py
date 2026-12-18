#!/usr/bin/env python3
"""Build a dedicated MSE graph node from the complete admitted 3608 parent."""
from pathlib import Path
import hashlib,json,re
ROOT=Path("/tmp/HeptaTorch-root-recovery-v1")
PARENT=ROOT/"mse3608-source-actual-v1/aggregate.hepta"
OUT=ROOT/"mse-native-node-v2-preparation/generated-v3"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
raw=PARENT.read_bytes()
need(pin(raw)==dict(bytes=11638206,sha256="99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b"),"complete original source")
text=raw.decode();marks=list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\(",text))
OLD={m.group(1):text[m.start():marks[i+1].start() if i+1<len(marks) else len(text)] for i,m in enumerate(marks)}
need(len(OLD)==3608,"whole parent population")
for n in (63280,63281,63282):need(not re.search(r'\{"value"\s*:\s*'+str(n)+r'\}',text),"unused graph node tag")
OUT.mkdir(parents=True,exist_ok=False)
NEW={};INV={}
def args(p,keys):return [p[k] for k in keys.split()]
class F:
 def __init__(self,name,keys):
  self.name=name;self.lines=[];self.counter=0;self.keys=keys
  signature=",".join("start_"+k+(":"+("mutbuf" if k=="s" else "u64")) for k in keys.split())
  self.lines.append("fn "+name+"("+signature+") -> (u64) effects(read,write,trap) entry(start)")
  self.p=self.block("start",keys)
 def block(self,name,keys):
  p={k:name+"_"+k for k in keys.split()}
  self.lines.append("block "+name+"("+",".join(p[k]+":"+("mutbuf" if k=="s" else "u64") for k in keys.split())+")")
  return p
 def op(self,op,values=(),attrs=None,typ="u64"):
  self.counter+=1;v="m"+str(self.counter)
  line="  "+v+":"+typ+" = "+op+"("+",".join(values)+")"
  if attrs is not None:line+=" "+json.dumps(attrs,separators=(",",":"))
  self.lines.append(line);return v
 def c(self,value):return self.op("const",attrs={"value":value})
 def call(self,name,values):return self.op("call",values,{"function":name})
 def add(self,a,b):return self.op("int.add.wrap",[a,b])
 def mul(self,a,b):return self.op("int.mul.wrap",[a,b])
 def cmp(self,name,a,b):return self.op("compare."+name,[a,b],typ="bool")
 def sel(self,c,a,b):return self.op("select",[c,a,b])
 def jump(self,name,values):self.lines.append("  jump "+name+"("+",".join(values)+")")
 def branch(self,c,yes,yargs,no,nargs):self.lines.append("  branch "+c+" "+yes+"("+",".join(yargs)+") "+no+"("+",".join(nargs)+")")
 def ret(self,v):self.lines.append("  ret("+v+")")
 def finish(self):
  self.lines.append("end");body="\n".join(self.lines)+"\n";NEW[self.name]=body;return body
def field(f,s,p,offset):return f.call("getw",[s,f.add(p,f.c(offset))])
def derived(name,old_name,changes):
 original=OLD[old_name];body=original;edits=[]
 for before,after in [("fn "+old_name+"(","fn "+name+"(")]+changes:
  if before==after:continue
  count=body.count(before);need(count>0,"complete clone substitution "+before)
  body=body.replace(before,after);edits.append(dict(before=before,after=after,count=count))
 back=body
 for e in reversed(edits):
  need(back.count(e["after"])==e["count"],"unambiguous clone inverse "+name);back=back.replace(e["after"],e["before"])
 need(back==original,"entire original helper inverse")
 NEW[name]=body;INV[name]=dict(original_name=old_name,original=pin(original.encode()),derived=pin(body.encode()),changes=edits,complete_original_inverse=True)
f=F("mse3608_selected","op");p=f.p
lo=f.c(63280);hi=f.c(63282);a=f.cmp("ge",p["op"],lo);b=f.cmp("le",p["op"],hi);c=f.op("bool.and",[a,b],typ="bool")
f.ret(f.sel(c,f.c(1),f.c(0)));f.finish()
f=F("mse3608_shape_count","s rank");p=f.p
f.jump("loop",[p["s"],p["rank"],f.c(0),f.c(1)])
p=f.block("loop","s rank i count");more=f.cmp("lt",p["i"],p["rank"]);f.branch(more,"element",args(p,"s rank i count"),"done",[p["count"]])
p=f.block("element","s rank i count");at=f.add(f.c(128),f.mul(p["i"],f.c(8)));dim=f.call("getw",[p["s"],at]);n=f.mul(p["count"],dim);i=f.add(p["i"],f.c(1));f.jump("loop",[p["s"],p["rank"],i,n])
p=f.block("done","count");f.ret(p["count"]);f.finish()
f=F("mse3608_gradient_word","norm a b g");p=f.p
d=f.call("native_softmax_exact_sub",args(p,"a b"));scaled=f.call("native_softmax_exact_mul",[p["norm"],d]);v=f.call("native_softmax_exact_mul",[scaled,p["g"]]);f.ret(v);f.finish()
derived("mse3608_bindex","bindex",[
 ('  v4:u64 = call(v0,v1) {"function":"dptr"}','  v4:u64 = const() {"value":32}'),
 ('  v6:u64 = call(v0,v4) {"function":"getw"}','  v6:u64 = bit.or(v1,v1)')])
derived("mse3608_raw_binary","mse3602_binary",[
 ('  v54:u64 = call(v38,v44,v53,v52) {"function":"tnew"}','  raw_no_grad:u64 = const() {"value":0}\n  v54:u64 = call(v38,v44,v53,raw_no_grad) {"function":"tnew"}'),
 ('  v139:u64 = call(v120,v126,v121,v122,v123) {"function":"record"}\n  ret(v139)','  ret(v126)')])

f=F("mse3608_backward","s node");p=f.p
descriptor=f.call("dptr",args(p,"s node"));a=field(f,p["s"],descriptor,48);b=field(f,p["s"],descriptor,56)
op=field(f,p["s"],descriptor,40);g=field(f,p["s"],descriptor,160)
rank=f.call("bshape",[p["s"],a,b]);count=f.call("mse3608_shape_count",[p["s"],rank]);two=f.c(1073741824)
mean=f.cmp("eq",op,f.c(63281))
f.branch(mean,"mean",[p["s"],a,b,g,op,count,two],"loop",[p["s"],a,b,g,op,two,count,f.c(0)])
p=f.block("mean","s a b g op count two")
n=f.call("fromu",[p["count"]]);norm=f.call("native_softmax_exact_div",[p["two"],n])
f.jump("loop",[p["s"],p["a"],p["b"],p["g"],p["op"],norm,p["count"],f.c(0)])
p=f.block("loop","s a b g op norm count i")
more=f.cmp("lt",p["i"],p["count"]);f.branch(more,"element",args(p,"s a b g op norm count i"),"done",[p["s"]])
p=f.block("element","s a b g op norm count i")
rank=f.call("bshape",args(p,"s a b"))
ai=f.call("mse3608_bindex",[p["s"],rank,p["a"],p["i"]]);bi=f.call("mse3608_bindex",[p["s"],rank,p["b"],p["i"]])
aw=f.call("tget",[p["s"],p["a"],ai]);bw=f.call("tget",[p["s"],p["b"],bi])
none=f.cmp("eq",p["op"],f.c(63280));gi=f.sel(none,p["i"],f.c(0));ga=f.add(p["g"],f.mul(gi,f.c(4)))
gw=f.call("get4",[p["s"],ga])
av=f.call("mse3608_gradient_word",[p["norm"],aw,bw,gw]);bv=f.call("mse3608_gradient_word",[p["norm"],bw,aw,gw])
f.call("gadd",[p["s"],p["a"],ai,av]);f.call("gadd",[p["s"],p["b"],bi,bv])
f.jump("loop",args(p,"s a b g op norm count")+[f.add(p["i"],f.c(1))])
p=f.block("done","s");zero=f.c(0);error=f.call("getw",[p["s"],zero]);ok=f.cmp("eq",error,zero);f.ret(f.sel(ok,f.c(1),zero));f.finish()
derived("mse3608_previous_partial_apply_node","partial_apply_node",[])
f=F("partial_apply_node","s node");p=f.p
d=f.call("dptr",args(p,"s node"));op=field(f,p["s"],d,40);chosen=f.call("mse3608_selected",[op]);test=f.cmp("ne",chosen,f.c(0))
f.branch(test,"mse",args(p,"s node"),"previous",args(p,"s node"))
p=f.block("mse","s node");f.ret(f.call("mse3608_backward",args(p,"s node")))
p=f.block("previous","s node");f.ret(f.call("mse3608_previous_partial_apply_node",args(p,"s node")));f.finish()
oldblock='''  v220:u64 = const() {"value":0}
  v221:u64 = const() {"value":3}
  v222:bool = compare.eq(v214,v221)
  branch v222 b26(v212,v213,v214,v215,v216,v217,v218,v219,v219,v218,v220) b26(v212,v213,v214,v215,v216,v217,v218,v219,v220,v220,v220)
'''
newblock='''  v220:u64 = const() {"value":0}
  v221:u64 = const() {"value":3}
  v222:bool = compare.eq(v214,v221)
  mse_graph_tag:u64 = call(v214) {"function":"mse3608_selected"}
  mse_graph_selected:bool = compare.ne(mse_graph_tag,v220)
  mse_graph_requires:u64 = bit.or(v218,v219)
  mse_save_left:u64 = select(mse_graph_selected,mse_graph_requires,v219)
  mse_save_right:u64 = select(mse_graph_selected,mse_graph_requires,v218)
  mse_or_multiply:bool = bool.or(v222,mse_graph_selected)
  branch mse_or_multiply b26(v212,v213,v214,v215,v216,v217,v218,v219,mse_save_left,mse_save_right,v220) b26(v212,v213,v214,v215,v216,v217,v218,v219,v220,v220,v220)
'''
derived("record_body","record_body",[(oldblock,newblock)])

f=F("mse3602_tensor","s x y red");p=f.p
accepted=f.cmp("le",p["red"],f.c(2));f.branch(accepted,"input",args(p,"s x y red"),"bad_reduction",[p["s"]])
p=f.block("input","s x y red");v=f.call("valid_f32",args(p,"s x"));ok=f.cmp("ne",v,f.c(0));f.branch(ok,"target",args(p,"s x y red"),"failure",[])
p=f.block("target","s x y red");v=f.call("valid_f32",args(p,"s y"));ok=f.cmp("ne",v,f.c(0));f.branch(ok,"difference",args(p,"s x y red"),"failure",[])
p=f.block("difference","s x y red");d=f.call("mse3608_raw_binary",[p["s"],f.c(2),p["x"],p["y"]]);ok=f.cmp("ne",d,f.c(0));f.branch(ok,"square",args(p,"s x y red")+[d],"failure",[])
p=f.block("square","s x y red diff");sq=f.call("mse3608_raw_binary",[p["s"],f.c(3),p["diff"],p["diff"]]);ok=f.cmp("ne",sq,f.c(0));f.branch(ok,"allocate",args(p,"s x y red")+[sq],"failure",[])
p=f.block("allocate","s x y red sq")
xd=f.call("dptr",args(p,"s x"));yd=f.call("dptr",args(p,"s y"));xr=field(f,p["s"],xd,32);yr=field(f,p["s"],yd,32);req=f.op("bit.or",[xr,yr])
sd=f.call("dptr",args(p,"s sq"));count=field(f,p["s"],sd,8);none=f.cmp("eq",p["red"],f.c(0));common=args(p,"s x y red sq")+[count,req]
f.branch(none,"none",common,"reduced",common)
p=f.block("none","s x y red sq count requires")
sd=f.call("dptr",args(p,"s sq"));rank=f.call("getw",[p["s"],sd]);shape=f.add(sd,f.c(96));out=f.call("tnew",[p["s"],rank,shape,p["requires"]])
ok=f.cmp("ne",out,f.c(0));f.branch(ok,"layout",args(p,"s x y red sq count")+[out],"failure",[])
p=f.block("layout","s x y red sq count out")
ready=f.call("pointwise_layout",[p["s"],p["out"],p["x"],p["y"]]);ok=f.cmp("ne",ready,f.c(0))
f.branch(ok,"copy",[p["s"],p["x"],p["y"],p["red"],p["sq"],p["out"],p["count"],f.c(0)],"failure",[])
p=f.block("reduced","s x y red sq count requires")
mean=f.cmp("eq",p["red"],f.c(1));op=f.sel(mean,f.c(8),f.c(7));reduced=f.call("l1loss3595_reduce",[p["s"],op,p["sq"]])
ok=f.cmp("ne",reduced,f.c(0));f.branch(ok,"scalar",args(p,"s x y red count requires")+[reduced],"failure",[])
p=f.block("scalar","s x y red count requires reduced")
out=f.call("mse3608_scalar_capacity",[p["s"],p["requires"],p["count"]]);ok=f.cmp("ne",out,f.c(0))
f.branch(ok,"copy",[p["s"],p["x"],p["y"],p["red"],p["reduced"],out,f.c(1),f.c(0)],"failure",[])
p=f.block("copy","s x y red src out count i")
more=f.cmp("lt",p["i"],p["count"]);f.branch(more,"element",args(p,"s x y red src out count i"),"record",args(p,"s x y red out"))
p=f.block("element","s x y red src out count i")
word=f.call("tget",[p["s"],p["src"],p["i"]]);at=f.call("taddr",[p["s"],p["out"],p["i"]]);f.call("put4",[p["s"],at,word])
f.jump("copy",args(p,"s x y red src out count")+[f.add(p["i"],f.c(1))])
p=f.block("record","s x y red out");tag=f.add(f.c(63280),p["red"]);f.ret(f.call("record",[p["s"],p["out"],tag,p["x"],p["y"]]))
p=f.block("bad_reduction","s");f.ret(f.call("terror",[p["s"],f.c(7)]))
p=f.block("failure","");f.ret(f.c(0));f.finish()
capacity_path=Path("/tmp/heptatorch-mse-scalar-capacity-v1/package/scalar-capacity.hepta")
capacity=capacity_path.read_bytes()
need(pin(capacity)==dict(bytes=18053,sha256="7a8a188f30e3f87c214da04ec28010d4bc46c57e0b32f3ecff99db86b027a6db"),"entire independently reviewed capacity helpers")
ct=capacity.decode();cm=list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\(",ct))
need([m.group(1) for m in cm]==["mse3608_capacity_descriptor","mse3608_scalar_capacity"],"complete capacity function population")
for i,m in enumerate(cm):NEW[m.group(1)]=ct[m.start():cm[i+1].start() if i+1<len(cm) else len(ct)]
source=text
for name,body in NEW.items():
 if name in OLD:
  need(source.count(OLD[name])==1,"unique complete replaced body")
  source=source.replace(OLD[name],body)
added=[n for n in NEW if n not in OLD]
source=source+"".join(NEW[n] for n in added)
# Preserve and prove the exact previous aggregate, including original whitespace.
back=source
suffix="".join(NEW[n] for n in added)
need(back.endswith(suffix),"whole appended function suffix")
back=back[:-len(suffix)]
for name in reversed(list(NEW)):
 if name in OLD:
  need(back.count(NEW[name])==1,"unique complete changed function inverse")
  back=back.replace(NEW[name],OLD[name])
need(back==text,"entire original aggregate byte inverse")
for name,body in NEW.items():(OUT/(name+".hepta")).write_text("hia-asm.v1 hepta.hia.program.v8 mse_native_node_v2\n"+body)
(OUT/"aggregate.hepta").write_text(source)
(OUT/"capacity-source.hepta").write_bytes(capacity)
proof=dict(schema="heptatorch.mse-native-node-v2.preparation.v1",parent=pin(raw),source=pin(source.encode()),
 functions=3608+len(added),added_functions=sorted(added),changed_functions=sorted(n for n in NEW if n in OLD),
 unchanged_parent_functions=3608-sum(n in OLD for n in NEW),whole_parent_byte_inverse=True,
 complete_cloned_helper_inverses=INV,capacity_helpers=pin(capacity),graph_tags=[63280,63281,63282],
 public_opcode=60121,original_reference_and_matrix_unchanged=True,native_executed=False,numerically_qualified=False)
(OUT/"preparation.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in proof.items() if k!="complete_cloned_helper_inverses"},sort_keys=True))
