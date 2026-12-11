#!/usr/bin/env python3
"""Generate a real private F32 target-gradient executor; no native execution."""
import hashlib,json,re,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
P=B/"softmin-autograd-protocol-draft-v2/aggregate.hepta"
PSHA="ca97b9fc21a28a2e6cf8bd3fe6b53c92f68ba79c5f23ba667bb29f3b6a8137ea"
O=B/"targeted-grad-native-draft-v1/source-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(v):return hashlib.sha256(v).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n")
class V:
 def __init__(self,n,t):self.n=n;self.t=t
 def __str__(self):return self.n
class F:
 def __init__(self,name,params):
  self.name=name;self.i=0;self.lines=[];self.blocks={};self.effects="read,write,trap"
  e=[self.v(t)for t in params]
  args=",".join(x.n+":"+x.t for x in e)
  self.lines.append("fn "+name+"("+args+") -> (u64) effects("+self.effects+") entry(start)")
  self.lines.append("block start("+args+")");self.blocks["start"]=tuple(params);self.args=e
 def v(self,t="u64"):
  x=V("v"+str(self.i),t);self.i+=1;return x
 def op(self,op,args=(),attrs=None,t="u64"):
  x=self.v(t);s="  "+x.n+":"+t+" = "+op+"("+",".join(str(a)for a in args)+")"
  if attrs is not None:s+=" "+json.dumps(attrs,separators=(",",":"))
  self.lines.append(s);return x
 def c(self,v):return self.op("const",attrs={"value":v})
 def call(self,n,*a):return self.op("call",a,{"function":n})
 def add(self,a,b):return self.op("int.add.wrap",(a,b))
 def sub(self,a,b):return self.op("int.sub.wrap",(a,b))
 def mul(self,a,b):return self.op("int.mul.wrap",(a,b))
 def eq(self,a,b):return self.op("compare.eq",(a,b),t="bool")
 def ne(self,a,b):return self.op("compare.ne",(a,b),t="bool")
 def lt(self,a,b):return self.op("compare.lt",(a,b),t="bool")
 def le(self,a,b):return self.op("compare.le",(a,b),t="bool")
 def gt(self,a,b):return self.op("compare.gt",(a,b),t="bool")
 def ge(self,a,b):return self.op("compare.ge",(a,b),t="bool")
 def band(self,a,b):return self.op("bool.and",(a,b),t="bool")
 def bor(self,a,b):return self.op("bool.or",(a,b),t="bool")
 def select(self,c,a,b):return self.op("select",(c,a,b),t=a.t)
 def get(self,s,p,o=0):return self.call("getw",s,self.add(p,self.c(o))if o else p)
 def put(self,s,p,o,v):return self.call("putw",s,self.add(p,self.c(o))if o else p,v)
 def j(self,label,*a):self.lines.append("  jump "+label+"("+",".join(str(x)for x in a)+")")
 def br(self,c,yes,ya,no,na):self.lines.append("  branch "+str(c)+" "+yes+"("+",".join(str(x)for x in ya)+") "+no+"("+",".join(str(x)for x in na)+")")
 def block(self,label,types):
  need(label not in self.blocks,"duplicate block "+label);need(len(types)<=16,"block arity "+label)
  self.blocks[label]=tuple(types);a=[self.v(t)for t in types];self.lines.append("block "+label+"("+",".join(x.n+":"+x.t for x in a)+")");return a
 def ret(self,x):self.lines.append("  ret("+str(x)+")")
 def error(self,label,code):
  s,=self.block(label,["mutbuf"]);self.ret(self.call("terror",s,self.c(code)))
 def failure(self):
  self.block("failure",[]);self.ret(self.c(0))
 def finish(self):return ("\n".join(self.lines)+"\nend\n").encode()
def leaf_target():
 f=F("native_targeted_grad_leaf_target",["mutbuf","u64"]);s,n=f.args
 p=f.call("dptr",s,n);op=f.get(s,p,40);z=f.c(0)
 f.br(f.ne(op,z),"unsupported",[s],"map",[s,n])
 s,n=f.block("map",["mutbuf","u64"]);a=f.call("history_accumulator_target",s,n);z=f.c(0);err=f.get(s,z)
 f.br(f.ne(err,z),"failure",[],"mapped",[s,n,a])
 s,n,a=f.block("mapped",["mutbuf","u64","u64"]);v=f.select(f.ne(a,f.c(0)),a,n);p=f.call("dptr",s,v)
 req=f.get(s,p,32);pub=f.get(s,p,240);bad=f.bor(f.ne(req,f.c(1)),f.ne(pub,f.c(1)))
 f.br(bad,"unsupported",[s],"done",[v])
 v,=f.block("done",["u64"]);f.ret(v);f.error("unsupported",7);f.failure();return f.finish()
def cone():
 f=F("native_targeted_grad_cone",["mutbuf","mutbuf","u64","u64","u64"]);s,q,c,maxid,epoch=f.args
 t0=f.get(q,c);t1=f.get(q,c,8);count=f.get(q,c,24);z=f.c(0);one=f.c(1)
 f.j("loop",s,q,c,maxid,epoch,t0,t1,count,one,z)
 s,q,c,m,e,t0,t1,k,n,seen=f.block("loop",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64","u64"])
 f.br(f.le(n,m),"node",[s,q,c,m,e,t0,t1,k,n,seen],"finish",[s,k,seen])
 s,q,c,m,e,t0,t1,k,n,seen=f.block("node",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64","u64"])
 p=f.call("dptr",s,n);live=f.get(s,p,304);ep=f.get(s,p,168);active=f.band(f.ne(live,f.c(0)),f.eq(ep,e))
 f.br(active,"check",[s,q,c,m,e,t0,t1,k,n,seen,p],"next",[s,q,c,m,e,t0,t1,k,n,seen])
 s,q,c,m,e,t0,t1,k,n,seen,p=f.block("check",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64","u64","u64"])
 dtype=f.get(s,p,576);retained=f.call("history_retained_enabled",s,n);errno=f.get(s,f.c(0));bad=f.bor(f.ne(dtype,f.c(0)),f.ne(retained,f.c(0)))
 f.br(f.ne(errno,f.c(0)),"failure",[],"role",[s,q,c,m,e,t0,t1,k,n,seen,p,bad])
 s,q,c,m,e,t0,t1,k,n,seen,p,bad=f.block("role",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64","u64","u64","bool"])
 f.br(bad,"unsupported",[s],"operation",[s,q,c,m,e,t0,t1,k,n,seen,p])
 s,q,c,m,e,t0,t1,k,n,seen,p=f.block("operation",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64","u64","u64"])
 op=f.get(s,p,40);f.br(f.eq(op,f.c(0)),"leaf",[s,q,c,m,e,t0,t1,k,n,seen],"next",[s,q,c,m,e,t0,t1,k,n,seen])
 s,q,c,m,e,t0,t1,k,n,seen=f.block("leaf",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64","u64"])
 target=f.call("native_targeted_grad_leaf_target",s,n);f.br(f.eq(target,f.c(0)),"failure",[],"matches",[s,q,c,m,e,t0,t1,k,n,seen,target])
 s,q,c,m,e,t0,t1,k,n,seen,target=f.block("matches",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64","u64","u64"])
 z=f.c(0);one=f.c(1);two=f.c(2);a=f.select(f.eq(target,t0),one,z);b=f.select(f.band(f.eq(k,two),f.eq(target,t1)),two,z);bits=f.op("bit.or",(a,b));overlap=f.op("bit.and",(bits,seen));bad=f.bor(f.eq(bits,z),f.ne(overlap,z));new=f.op("bit.or",(bits,seen))
 f.br(bad,"unsupported",[s],"next",[s,q,c,m,e,t0,t1,k,n,new])
 s,q,c,m,e,t0,t1,k,n,seen=f.block("next",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64","u64"])
 f.j("loop",s,q,c,m,e,t0,t1,k,f.add(n,f.c(1)),seen)
 s,k,seen=f.block("finish",["mutbuf","u64","u64"]);required=f.select(f.eq(k,f.c(2)),f.c(3),f.c(1));f.br(f.eq(seen,required),"done",[],"unsupported",[s])
 f.block("done",[]);f.ret(f.c(1));f.error("unsupported",7);f.failure();return f.finish()
def mark():
 f=F("native_targeted_grad_mark",["mutbuf","u64","u64","mutbuf","u64","u64"]);s,n,e,q,c,m=f.args
 result=f.call("partial_mark",s,n,e);f.br(f.eq(result,f.c(0)),"failure",[],"cone",[s,q,c,m,e])
 s,q,c,m,e=f.block("cone",["mutbuf","mutbuf","u64","u64","u64"]);f.ret(f.call("native_targeted_grad_cone",s,q,c,m,e));f.failure();return f.finish()


def matches():
 f=F("native_targeted_grad_matches_tensor",["mutbuf","u64","u64"]);s,n,t=f.args
 p=f.call("dptr",s,n);tp=f.call("dptr",s,t);rank=f.get(s,p);tr=f.get(s,tp)
 bad=f.ne(rank,tr)
 for left,right in ((448,216),(456,224),(464,232)):
  bad=f.bor(bad,f.ne(f.get(s,p,left),f.get(s,tp,right)))
 f.br(bad,"different",[],"loop",[s,p,tp,rank,f.c(0)])
 s,p,tp,rank,i=f.block("loop",["mutbuf","u64","u64","u64","u64"])
 f.br(f.lt(i,rank),"axis",[s,p,tp,rank,i],"same",[])
 s,p,tp,rank,i=f.block("axis",["mutbuf","u64","u64","u64","u64"])
 off=f.mul(i,f.c(8));np=f.add(p,off);qp=f.add(tp,off)
 bad=f.bor(f.ne(f.get(s,np,96),f.get(s,qp,96)),f.ne(f.get(s,np,496),f.get(s,qp,128)))
 f.br(bad,"different",[],"loop",[s,p,tp,rank,f.add(i,f.c(1))])
 f.block("same",[]);f.ret(f.c(1));f.block("different",[]);f.ret(f.c(0));return f.finish()
def materialize():
 f=F("native_targeted_grad_materialize",["mutbuf","u64","u64","u64","u64"]);s,n,seed,previous,old_origin=f.args
 p=f.call("dptr",s,n);kind=f.get(s,p,472);z=f.c(0);one=f.c(1)
 f.br(f.eq(kind,one),"borrowed",[s,n,seed],"owned_check",[s,n,previous,old_origin,p,kind])
 s,n,seed=f.block("borrowed",["mutbuf","u64","u64"])
 same=f.call("native_targeted_grad_matches_tensor",s,n,seed)
 f.br(f.eq(same,f.c(1)),"acquire",[s,seed],"unsupported",[s])
 s,n,previous,old_origin,p,kind=f.block("owned_check",["mutbuf","u64","u64","u64","u64","u64"])
 f.br(f.eq(kind,f.c(2)),"previous_check",[s,n,previous,old_origin,p],"unsupported",[s])
 s,n,previous,old_origin,p=f.block("previous_check",["mutbuf","u64","u64","u64","u64"])
 origin=f.get(s,p,488);maybe=f.band(f.ne(previous,f.c(0)),f.eq(origin,old_origin))
 f.br(maybe,"previous",[s,n,previous],"fresh",[s,n])
 s,n,previous=f.block("previous",["mutbuf","u64","u64"]);pn=f.call("public_node",s,previous)
 f.br(f.eq(pn,f.c(0)),"failure",[],"previous_geometry",[s,n,pn])
 s,n,pn=f.block("previous_geometry",["mutbuf","u64","u64"]);same=f.call("native_targeted_grad_matches_tensor",s,n,pn)
 f.br(f.eq(same,f.c(1)),"acquire",[s,pn],"fresh",[s,n])
 s,pn=f.block("acquire",["mutbuf","u64"]);f.ret(f.call("native_softmin_protocol_public_acquire",s,pn,f.c(1)))
 s,n=f.block("fresh",["mutbuf","u64"]);p=f.call("dptr",s,n);rank=f.get(s,p);shape=f.add(p,f.c(96));z=f.c(0)
 created=f.call("descriptor",s,rank,shape,z,f.c(1))
 f.br(f.eq(created,z),"failure",[],"adopt",[s,n,created])
 s,n,result=f.block("adopt",["mutbuf","u64","u64"]);ok=f.call("incoming_adopt_gradient",s,n,result)
 f.br(f.eq(ok,f.c(0)),"failure",[],"publish",[s,result])
 s,result=f.block("publish",["mutbuf","u64"]);f.ret(f.call("publish_tensor",s,result))
 f.error("unsupported",7);f.failure();return f.finish()
def capture():
 f=F("native_targeted_grad_capture",["mutbuf","u64","mutbuf","u64"]);s,n,q,c=f.args
 target=f.call("native_targeted_grad_leaf_target",s,n)
 f.br(f.eq(target,f.c(0)),"failure",[],"locate",[s,n,q,c,target])
 s,n,q,c,target=f.block("locate",["mutbuf","u64","mutbuf","u64","u64"]);t0=f.get(q,c);t1=f.get(q,c,8);count=f.get(q,c,24)
 a=f.eq(target,t0);b=f.band(f.eq(count,f.c(2)),f.eq(target,t1));no=f.eq(f.select(f.bor(a,b),f.c(1),f.c(0)),f.c(0))
 f.br(no,"invariant",[s],"prepare",[s,n,q,c,a,b])
 s,n,q,c,a,b=f.block("prepare",["mutbuf","u64","mutbuf","u64","bool","bool"])
 r0=f.get(q,c,32);r1=f.get(q,c,40);old=f.select(f.ne(r0,f.c(0)),r0,r1);origin=f.select(f.ne(r0,f.c(0)),f.get(q,c,48),f.get(q,c,56))
 duplicate=f.bor(f.band(a,f.ne(r0,f.c(0))),f.band(b,f.ne(r1,f.c(0))))
 f.br(duplicate,"invariant",[s],"produce",[s,n,q,c,a,b,old,origin])
 s,n,q,c,a,b,old,origin=f.block("produce",["mutbuf","u64","mutbuf","u64","bool","bool","u64","u64"])
 seed=f.get(q,c,16);r=f.call("native_targeted_grad_materialize",s,n,seed,old,origin)
 f.br(f.eq(r,f.c(0)),"failure",[],"first",[s,n,q,c,a,b,r])
 s,n,q,c,a,b,r=f.block("first",["mutbuf","u64","mutbuf","u64","bool","bool","u64"])
 p=f.call("dptr",s,n);origin=f.get(s,p,488)
 f.br(a,"store_first",[s,q,c,a,b,r,origin],"second",[s,q,c,a,b,r,origin])
 s,q,c,a,b,r,origin=f.block("store_first",["mutbuf","mutbuf","u64","bool","bool","u64","u64"])
 f.put(q,c,32,r);f.put(q,c,48,origin);f.j("second",s,q,c,a,b,r,origin)
 s,q,c,a,b,r,origin=f.block("second",["mutbuf","mutbuf","u64","bool","bool","u64","u64"])
 f.br(b,"second_kind",[s,q,c,a,r,origin],"done",[])
 s,q,c,a,r,origin=f.block("second_kind",["mutbuf","mutbuf","u64","bool","u64","u64"])
 f.br(a,"duplicate_reference",[s,q,c,r,origin],"store_second",[q,c,r,origin])
 s,q,c,r,origin=f.block("duplicate_reference",["mutbuf","mutbuf","u64","u64","u64"])
 rn=f.call("public_node",s,r);f.br(f.eq(rn,f.c(0)),"failure",[],"acquire_second",[s,q,c,r,origin,rn])
 s,q,c,r,origin,rn=f.block("acquire_second",["mutbuf","mutbuf","u64","u64","u64","u64"])
 acquired=f.call("native_softmin_protocol_public_acquire",s,rn,f.c(1))
 f.br(f.eq(acquired,f.c(0)),"failure",[],"store_second",[q,c,acquired,origin])
 q,c,r,origin=f.block("store_second",["mutbuf","u64","u64","u64"])
 f.put(q,c,40,r);f.put(q,c,56,origin);f.j("done")
 f.block("done",[]);f.ret(f.c(1));f.error("invariant",9);f.failure();return f.finish()
def apply():
 f=F("native_targeted_grad_apply",["mutbuf","u64","u64","mutbuf","u64"]);s,n,work,q,c=f.args
 p=f.call("dptr",s,n);op=f.get(s,p,40)
 f.br(f.eq(op,f.c(0)),"leaf",[s,n,q,c],"regular",[s,n,work])
 s,n,work=f.block("regular",["mutbuf","u64","u64"]);f.ret(f.call("gradient_apply",s,n,work))
 s,n,q,c=f.block("leaf",["mutbuf","u64","mutbuf","u64"])
 captured=f.call("native_targeted_grad_capture",s,n,q,c);z=f.c(0);errno=f.get(s,z)
 f.br(f.eq(errno,z),"clear",[s,n],"reset",[s])
 s,n=f.block("clear",["mutbuf","u64"]);f.call("incoming_clear",s,n);f.j("reset",s)
 s,=f.block("reset",["mutbuf"]);z=f.c(0)
 for at in(3992,4000,4008):f.call("putw",s,f.c(at),z)
 f.call("memory_fill",s,f.c(3808),f.c(88),z);errno=f.get(s,z);f.ret(f.select(f.eq(errno,z),f.c(1),z));return f.finish()


def admit():
 f=F("native_targeted_grad_admit",["mutbuf","readbuf","u64"]);s,r,at=f.args
 count=f.call("native_softmin_protocol_word",r,at,f.c(5));retain=f.call("native_softmin_protocol_word",r,at,f.c(6));flags=f.call("native_softmin_protocol_word",r,at,f.c(7));second=f.call("native_softmin_protocol_word",r,at,f.c(4))
 bad=f.bor(f.lt(count,f.c(1)),f.gt(count,f.c(2)));bad=f.bor(bad,f.gt(retain,f.c(1)));bad=f.bor(bad,f.ne(flags,f.c(0)));bad=f.bor(bad,f.band(f.eq(count,f.c(1)),f.ne(second,f.c(0))))
 f.br(bad,"unsupported",[s],"output",[s,r,at,count])
 s,r,at,count=f.block("output",["mutbuf","readbuf","u64","u64"]);h=f.call("native_softmin_protocol_word",r,at,f.c(1));out=f.call("public_f32",s,h)
 f.br(f.eq(out,f.c(0)),"failure",[],"output_role",[s,r,at,count,out])
 s,r,at,count,out=f.block("output_role",["mutbuf","readbuf","u64","u64","u64"]);p=f.call("dptr",s,out);op=f.get(s,p,40)
 f.br(f.eq(op,f.c(0)),"unsupported",[s],"seed",[s,r,at,count,out])
 s,r,at,count,out=f.block("seed",["mutbuf","readbuf","u64","u64","u64"]);h=f.call("native_softmin_protocol_word",r,at,f.c(2));seed=f.call("public_f32",s,h)
 f.br(f.eq(seed,f.c(0)),"failure",[],"shape",[s,r,at,count,out,seed])
 s,r,at,count,out,seed=f.block("shape",["mutbuf","readbuf","u64","u64","u64","u64"]);ok=f.call("partial_admit",s,out,seed)
 f.br(f.eq(ok,f.c(0)),"failure",[],"targets",[s,r,at,count,out,f.c(0)])
 s,r,at,count,out,i=f.block("targets",["mutbuf","readbuf","u64","u64","u64","u64"])
 f.br(f.lt(i,count),"target",[s,r,at,count,out,i],"done",[out])
 s,r,at,count,out,i=f.block("target",["mutbuf","readbuf","u64","u64","u64","u64"]);slot=f.add(i,f.c(3));h=f.call("native_softmin_protocol_word",r,at,slot);n=f.call("public_f32",s,h)
 f.br(f.eq(n,f.c(0)),"failure",[],"leaf",[s,r,at,count,out,i,n])
 s,r,at,count,out,i,n=f.block("leaf",["mutbuf","readbuf","u64","u64","u64","u64","u64"]);mapped=f.call("native_targeted_grad_leaf_target",s,n)
 f.br(f.eq(mapped,f.c(0)),"failure",[],"targets",[s,r,at,count,out,f.add(i,f.c(1))])
 out,=f.block("done",["u64"]);f.ret(out);f.error("unsupported",7);f.failure();return f.finish()
def context():
 f=F("native_targeted_grad_context",["mutbuf","readbuf","u64","u64"]);s,r,at,c=f.args
 count=f.call("native_softmin_protocol_word",r,at,f.c(5));sh=f.call("native_softmin_protocol_word",r,at,f.c(2));seed=f.call("public_f32",s,sh);f.put(s,c,16,seed);f.put(s,c,24,count)
 f.j("loop",s,r,at,c,count,f.c(0))
 s,r,at,c,count,i=f.block("loop",["mutbuf","readbuf","u64","u64","u64","u64"])
 f.br(f.lt(i,count),"target",[s,r,at,c,count,i],"done",[s])
 s,r,at,c,count,i=f.block("target",["mutbuf","readbuf","u64","u64","u64","u64"])
 h=f.call("native_softmin_protocol_word",r,at,f.add(i,f.c(3)));n=f.call("public_f32",s,h);f.put(s,f.add(c,f.mul(i,f.c(8))),0,n)
 f.j("loop",s,r,at,c,count,f.add(i,f.c(1)))
 s,=f.block("done",["mutbuf"]);errno=f.get(s,f.c(0));f.ret(f.select(f.eq(errno,f.c(0)),f.c(1),f.c(0)));return f.finish()
def dispose():
 f=F("native_targeted_grad_dispose",["mutbuf","u64","u64"]);s,owner,status=f.args
 z=f.c(0);current=f.get(s,z);original=f.select(f.ne(current,z),current,status);f.put(s,z,0,z)
 released=f.call("hold_release",s,owner);cleanup=f.get(s,z);inconsistent=f.band(f.eq(released,z),f.eq(cleanup,z));cleanup=f.select(inconsistent,f.c(9),cleanup);err=f.select(f.ne(original,z),original,cleanup)
 f.put(s,z,0,err);f.ret(f.select(f.eq(err,z),f.c(1),z));return f.finish()
def targeted_command():
 f=F("native_targeted_grad_command",["readbuf","mutbuf","mutbuf","u64","u64"]);r,reply,s,at,outat=f.args
 out=f.call("native_targeted_grad_admit",s,r,at)
 f.br(f.eq(out,f.c(0)),"failure",[s,reply,outat],"allocate",[r,reply,s,at,outat,out])
 r,reply,s,at,outat,out=f.block("allocate",["readbuf","mutbuf","mutbuf","u64","u64","u64"])
 c=f.call("alloc",s,f.c(64))
 f.br(f.eq(c,f.c(0)),"failure",[s,reply,outat],"initialize",[r,reply,s,at,outat,out,c])
 r,reply,s,at,outat,out,c=f.block("initialize",["readbuf","mutbuf","mutbuf","u64","u64","u64","u64"])
 owner=f.get(s,f.c(80));f.call("memory_fill",s,c,f.c(64),f.c(0));ready=f.call("native_targeted_grad_context",s,r,at,c)
 f.br(f.eq(ready,f.c(0)),"dispose_error",[s,reply,outat,owner],"execute",[r,reply,s,at,outat,out,c,owner])
 r,reply,s,at,outat,out,c,owner=f.block("execute",["readbuf","mutbuf","mutbuf","u64","u64","u64","u64","u64"])
 seed=f.get(s,c,16);retain=f.call("native_softmin_protocol_word",r,at,f.c(6));status=f.call("native_targeted_grad_execute",s,s,c,out,seed,retain)
 count=f.call("native_softmin_protocol_word",r,at,f.c(5));a=f.get(s,c,32);b=f.get(s,c,40);errno=f.get(s,f.c(0));bad=f.bor(f.eq(a,f.c(0)),f.band(f.eq(count,f.c(2)),f.eq(b,f.c(0))))
 pristine=f.band(f.eq(status,f.c(0)),f.eq(errno,f.c(0)));incomplete=f.band(pristine,bad)
 f.br(incomplete,"missing",[s,reply,outat,owner],"dispose",[s,reply,outat,owner,status,count,a,b])
 s,reply,outat,owner=f.block("missing",["mutbuf","mutbuf","u64","u64"]);f.call("terror",s,f.c(9));f.j("dispose_error",s,reply,outat,owner)
 s,reply,outat,owner=f.block("dispose_error",["mutbuf","mutbuf","u64","u64"]);f.call("native_targeted_grad_dispose",s,owner,f.c(0));f.j("failure",s,reply,outat)
 s,reply,outat,owner,status,count,a,b=f.block("dispose",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64"])
 ok=f.call("native_targeted_grad_dispose",s,owner,status)
 f.br(f.eq(ok,f.c(0)),"failure",[s,reply,outat],"payload",[s,reply,outat,count,a,b])
 s,reply,outat,count,a,b=f.block("payload",["mutbuf","mutbuf","u64","u64","u64","u64"]);f.put(reply,outat,32,a)
 f.br(f.eq(count,f.c(2)),"second",[s,reply,outat,count,a,b],"reply",[s,reply,outat,count,a])
 s,reply,outat,count,a,b=f.block("second",["mutbuf","mutbuf","u64","u64","u64","u64"]);f.put(reply,outat,40,b);f.j("reply",s,reply,outat,count,a)
 s,reply,outat,count,a=f.block("reply",["mutbuf","mutbuf","u64","u64","u64"]);f.ret(f.call("native_softmin_protocol_reply",s,reply,outat,f.c(142),a,f.mul(count,f.c(8))))
 s,reply,outat=f.block("failure",["mutbuf","mutbuf","u64"]);z=f.c(0);f.ret(f.call("native_softmin_protocol_reply",s,reply,outat,f.c(142),z,z));return f.finish()
def dispatcher():
 f=F("command",["readbuf","mutbuf","mutbuf","u64","u64","u64"]);r,reply,s,at,outat,extra=f.args
 op=f.call("getr",r,at)
 f.br(f.eq(op,f.c(142)),"targeted",[r,reply,s,at,outat],"previous",[r,reply,s,at,outat,extra])
 r,reply,s,at,outat=f.block("targeted",["readbuf","mutbuf","mutbuf","u64","u64"]);f.ret(f.call("native_targeted_grad_command",r,reply,s,at,outat))
 r,reply,s,at,outat,extra=f.block("previous",["readbuf","mutbuf","mutbuf","u64","u64","u64"]);f.ret(f.call("targeted_grad_previous_command",r,reply,s,at,outat,extra));return f.finish()


def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source generation")
 raw=P.read_bytes();need(sha(raw)==PSHA,"entire fixed draft parent source")
 matches_all=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S))
 bodies={m[1].decode():m[0]for m in matches_all};need(len(bodies)==1233,"exact parent count")
 need(not any(n.startswith("native_targeted_grad_")or n.startswith("targeted_grad_previous_")for n in bodies),"fresh independent namespace")
 need(b'"value":142'not in bodies["command"],"new top-level opcode absent")
 O.mkdir(exist_ok=False);(O/"before").mkdir();(O/"after").mkdir();(O/"helpers").mkdir()
 (O/"parent-aggregate.hepta").write_bytes(raw)
 changed=dispatcher();(O/"before/command.hepta").write_bytes(bodies["command"]);(O/"after/command.hepta").write_bytes(changed)
 old_command=bodies["command"].replace(b"fn command(",b"fn targeted_grad_previous_command(",1)
 ensure=bodies["ensure_backward_work"];original_ensure=ensure
 edits_ensure=[
  (b"fn ensure_backward_work(",b"fn native_targeted_grad_ensure_work("),
  (b'  v110:u64 = call(v103,v106) {"function":"history_prepare_leaf"}\n',b'  v110:u64 = const() {"value":1}\n')]
 for a,b in edits_ensure:need(ensure.count(a)==1,"unique private workspace edit");ensure=ensure.replace(a,b,1)
 execute=bodies["partial_execute"];original_execute=execute
 edits_execute=[
  (b"fn partial_execute(",b"fn native_targeted_grad_execute("),
  (b'  v67:u64 = call(v55,v58,v62) {"function":"partial_mark"}\n',b'  v67:u64 = call(v55,v58,v62,v56,v57,v61) {"function":"native_targeted_grad_mark"}\n'),
  (b'  v159:u64 = call(v139,v145,v146) {"function":"ensure_backward_work"}\n',b'  v159:u64 = call(v139,v145,v146) {"function":"native_targeted_grad_ensure_work"}\n'),
  (b'  v896:u64 = call(v852,v872,v895) {"function":"gradient_apply"}\n',b'  v896:u64 = call(v852,v872,v895,v853,v854) {"function":"native_targeted_grad_apply"}\n')]
 for a,b in edits_execute:need(execute.count(a)==1,"unique private propagation edit");execute=execute.replace(a,b,1)
 helpers=[old_command,leaf_target(),cone(),mark(),matches(),materialize(),capture(),apply(),admit(),context(),dispose(),targeted_command(),ensure,execute]
 addition=b"\n"+b"\n".join(helpers)
 candidate=raw.replace(bodies["command"],changed,1)+addition
 inv=candidate[:-len(addition)].replace(changed,bodies["command"],1);need(inv==raw,"entire parent byte inverse")
 recovered_execute=execute
 for a,b in reversed(edits_execute):need(recovered_execute.count(b)==1,"private execute inverse anchor");recovered_execute=recovered_execute.replace(b,a,1)
 recovered_ensure=ensure
 for a,b in reversed(edits_ensure):need(recovered_ensure.count(b)==1,"private workspace inverse anchor");recovered_ensure=recovered_ensure.replace(b,a,1)
 need(recovered_execute==original_execute and recovered_ensure==original_ensure,"complete original executor and workspace functions inverse")
 actual={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",candidate,re.M|re.S)}
 need(len(actual)==len(bodies)+len(helpers),"actual function count")
 need(set(actual)-set(bodies)=={re.match(rb"fn (\w+)\(",h)[1].decode()for h in helpers},"all additions exact")
 need([n for n in bodies if actual[n]!=bodies[n]]==["command"],"only current public dispatcher replaced")
 pins={}
 for h in helpers:
  name=re.match(rb"fn (\w+)\(",h)[1].decode();(O/"helpers"/(name+".hepta")).write_bytes(h);pins[name]=dict(bytes=len(h),sha256=sha(h))
 (O/"aggregate.hepta").write_bytes(candidate);(O/"generator.py").write_bytes(Path(__file__).read_bytes())
 for label,original,derived,edits in(("workspace",original_ensure,ensure,edits_ensure),("propagation",original_execute,execute,edits_execute)):
  (O/(label+"-original.hepta")).write_bytes(original)
  save(O/(label+"-derivation.json"),dict(original_sha256=sha(original),derived_sha256=sha(derived),whole_function_byte_inverse=True,edits=[dict(before=a.decode(),after=b.decode())for a,b in edits]))
 save(O/"source-derivation.json",dict(parent_path=str(P),parent_sha256=PSHA,parent_functions=1233,source_sha256=sha(candidate),functions=len(actual),changed=["command"],added=pins,whole_parent_byte_inverse=True,unchanged_parent_functions=1232,public_opcode=142,request_words=["142","output","explicit_seed","target0","target1_or_zero","count_1_or_2","retain_graph_0_or_1","flags_zero"],payload="one owned public reference per target in request order; header value is non-owning repetition",bounded_scope=dict(F32=True,output_must_be_nonleaf=True,targets_must_cover_all_live_differentiable_leaves=True,duplicate_targets=True,existing_public_leaf_gradients_preserved=True,intermediate_targets=False,retained_nonleaf_hooks=False,distinct_private_leaf_histories_for_same_public_target=False,owned_view_incoming_kind3=False,borrowed_incoming_requires_exact_seed_geometry=True),pure_draft_only=True,parent_protocol_draft_extra_separator_limitation_preserved=True,native_executed=False,compiler_executed=False,cold_started=False))
 need(P.read_bytes()==raw,"all parent bytes unchanged")
 print(json.dumps(dict(status="GENERATED_PRIVATE_TARGET_GRAD_SOURCE_DRAFT_ONLY",source_sha256=sha(candidate),functions=len(actual),added=len(helpers),changed=1,full_parent_inverse=True,full_original_workspace_and_executor_inverse=True,output=str(O))),flush=True)
if __name__=="__main__":main()
