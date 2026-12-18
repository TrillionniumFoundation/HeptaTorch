#!/usr/bin/env python3
"""Whole-function MSE gradient contribution hooks; no numerical execution."""
import hashlib,json
HEADER=b"hia-asm.v1 hepta.hia.program.v8 mse_gradient_contribution_v1\n"
ALIASES={"gradient_direct":"mse3608_previous_gradient_direct","incoming_describe":"mse3608_previous_incoming_describe"}
ORIGINALS={"gradient_direct":{"bytes":716,"sha256":"c8460e75db17221333552c574b7fe0a6f4e657a06c662a174bf425bf9a7c34d1"},"incoming_describe":{"bytes":1767,"sha256":"a4e6a5c5de824c2a82d36babb37a163c5c722b49d38c1dd46c7c3c4040a69d37"}}
def need(ok,why):
 if not ok:raise ValueError(why)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
class F:
 def __init__(self,name,keys):
  self.lines=[];self.counter=0
  self.lines.append("fn "+name+"("+self.params("start",keys)+") -> (u64) effects(read,write,trap) entry(start)")
  self.p=self.block("start",keys)
 @staticmethod
 def params(label,keys):return ",".join(label+"_"+k+":"+("mutbuf" if k=="s" else "u64") for k in keys.split())
 def block(self,label,keys):
  self.lines.append("block "+label+"("+self.params(label,keys)+")")
  return {k:label+"_"+k for k in keys.split()}
 def op(self,name,args=(),attrs=None,typ="u64"):
  self.counter+=1;v="mh"+str(self.counter);line="  "+v+":"+typ+" = "+name+"("+",".join(args)+")"
  if attrs is not None:line+=" "+json.dumps(attrs,separators=(",",":"))
  self.lines.append(line);return v
 def c(self,n):return self.op("const",attrs={"value":n})
 def call(self,name,args):return self.op("call",args,{"function":name})
 def add(self,a,b):return self.op("int.add.wrap",[a,b])
 def mul(self,a,b):return self.op("int.mul.wrap",[a,b])
 def cmp(self,kind,a,b):return self.op("compare."+kind,[a,b],typ="bool")
 def sel(self,c,a,b):return self.op("select",[c,a,b])
 def jump(self,label,args):self.lines.append("  jump "+label+"("+",".join(args)+")")
 def branch(self,c,yes,yargs,no,nargs):self.lines.append("  branch "+c+" "+yes+"("+",".join(yargs)+") "+no+"("+",".join(nargs)+")")
 def ret(self,v):self.lines.append("  ret("+v+")")
 def finish(self):return ("\n".join(self.lines+["end"])+"\n").encode()
def args(p,keys):return [p[k] for k in keys.split()]
def field(f,s,ptr,offset):return f.call("getw",[s,f.add(ptr,f.c(offset))])
def wrappers():
 f=F("gradient_direct","s node parent");p=f.p
 nd=f.call("dptr",args(p,"s node"));op=field(f,p["s"],nd,40);selected=f.call("mse3608_selected",[op]);test=f.cmp("ne",selected,f.c(0))
 f.branch(test,"mse",args(p,"s node parent"),"previous",args(p,"s node parent"))
 p=f.block("previous","s node parent");f.ret(f.call(ALIASES["gradient_direct"],args(p,"s node parent")))
 p=f.block("mse","s node parent")
 nd=f.call("dptr",args(p,"s node"));left=field(f,p["s"],nd,48);right=field(f,p["s"],nd,56)
 a=f.cmp("eq",p["parent"],left);b=f.cmp("eq",p["parent"],right);member=f.op("bool.or",[a,b],typ="bool")
 f.branch(member,"parent",args(p,"s parent")+[left,right],"not_direct",[])
 p=f.block("parent","s parent left right");pd=f.call("dptr",args(p,"s parent"));rank=f.call("getw",[p["s"],pd]);low=f.cmp("le",rank,f.c(4))
 f.branch(low,"broadcast",args(p,"s parent left right"),"not_direct",[])
 p=f.block("broadcast","s parent left right");rank=f.call("bshape",args(p,"s left right"));zero=f.c(0);error=f.call("getw",[p["s"],zero]);ok=f.cmp("eq",error,zero)
 f.branch(ok,"count",args(p,"s parent")+[rank],"not_direct",[])
 p=f.block("count","s parent rank");count=f.call("mse3608_shape_count",args(p,"s rank"));pd=f.call("dptr",args(p,"s parent"));pn=field(f,p["s"],pd,8)
 once=f.cmp("eq",pn,count);f.branch(once,"overlap",args(p,"s parent"),"not_direct",[])
 p=f.block("overlap","s parent");maybe=f.call("dview_input_maybe_overlap",args(p,"s parent"));safe=f.cmp("eq",maybe,f.c(0));f.ret(f.sel(safe,f.c(1),f.c(0)))
 p=f.block("not_direct","");f.ret(f.c(0));direct=f.finish()

 f=F("incoming_describe","s node target edge");p=f.p
 original=f.call(ALIASES["incoming_describe"],args(p,"s node target edge"));ok=f.cmp("ne",original,f.c(0))
 f.branch(ok,"kind",args(p,"s node target edge")+[original],"failed",[])
 p=f.block("kind","s node target edge original");nd=f.call("dptr",args(p,"s node"));op=field(f,p["s"],nd,40);selected=f.call("mse3608_selected",[op]);test=f.cmp("ne",selected,f.c(0))
 f.branch(test,"edge",args(p,"s node target edge original"),"done",[p["original"]])
 p=f.block("edge","s node target edge original");bounded=f.cmp("lt",p["edge"],f.c(2))
 f.branch(bounded,"parent",args(p,"s node target edge original"),"corrupt",[p["s"]])
 p=f.block("parent","s node target edge original");actual=f.call("graph_parent_at",args(p,"s node edge"));same=f.cmp("eq",actual,p["target"]);live=f.cmp("ne",actual,f.c(0));valid=f.op("bool.and",[same,live],typ="bool")
 f.branch(valid,"owned",args(p,"s target original"),"corrupt",[p["s"]])
 p=f.block("owned","s target original");f.call("putw",[p["s"],f.c(3848),f.c(2)]);dense=f.call("is_dense",args(p,"s target"));test=f.cmp("ne",dense,f.c(0))
 f.branch(test,"dense",args(p,"s target original"),"done",[p["original"]])
 p=f.block("dense","s target original");pd=f.call("dptr",args(p,"s target"));rank=f.call("getw",[p["s"],pd]);bounded=f.cmp("le",rank,f.c(4))
 f.branch(bounded,"axes",[p["s"],pd,rank,p["original"],f.c(0)],"corrupt",[p["s"]])
 p=f.block("axes","s descriptor rank original axis");more=f.cmp("lt",p["axis"],p["rank"])
 f.branch(more,"axis",args(p,"s descriptor rank original axis"),"done",[p["original"]])
 p=f.block("axis","s descriptor rank original axis");off=f.mul(p["axis"],f.c(8));shape_at=f.add(f.add(p["descriptor"],f.c(96)),off);stride_at=f.add(f.add(p["descriptor"],f.c(128)),off)
 size=f.call("getw",[p["s"],shape_at]);stride=f.call("getw",[p["s"],stride_at]);singleton=f.cmp("eq",size,f.c(1));zero_stride=f.cmp("eq",stride,f.c(0));normalize=f.op("bool.and",[singleton,zero_stride],typ="bool")
 chosen=f.sel(normalize,f.c(1),stride);destination=f.add(f.c(3856),off);f.call("putw",[p["s"],destination,chosen])
 f.jump("axes",args(p,"s descriptor rank original")+[f.add(p["axis"],f.c(1))])
 p=f.block("done","original");f.ret(p["original"])
 p=f.block("failed","");f.ret(f.c(0))
 p=f.block("corrupt","s");f.ret(f.call("terror",[p["s"],f.c(9)]))
 return {"gradient_direct":direct,"incoming_describe":f.finish()}
def generate(originals):
 need(set(originals)==set(ALIASES),"exact two original functions")
 aliases={};records={}
 for name,alias in ALIASES.items():
  raw=originals[name];need(type(raw) is bytes and pin(raw)==ORIGINALS[name],"whole original hook "+name)
  before=("fn "+name+"(").encode();after=("fn "+alias+"(").encode();need(raw.count(before)==1 and after not in raw,"unique full declaration")
  derived=raw.replace(before,after,1);need(derived.replace(after,before,1)==raw,"entire original hook inverse")
  aliases[alias]=derived;records[name]={"alias":alias,"original":pin(raw),"derived":pin(derived),"edits":[{"before":before.decode(),"after":after.decode(),"count":1}],"whole_original_inverse":True}
 generated=wrappers();need(not set(aliases).intersection(generated),"fresh alias names")
 return HEADER+b"".join(aliases.values())+b"".join(generated.values()),records

