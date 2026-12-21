#!/usr/bin/env python3
"""Bounded no-AD complex Tensor pairs; original scalar route remains a separate domain."""
import json
class Fn:
 def __init__(self,name,args):
  self.name=name;self.args=args;self.n=0;self.lines=["fn "+name+"("+",".join(n+":"+t for n,t in args)+") -> (u64) effects(read,write,trap) entry(start)"]
 def block(self,label,args):
  names=[n if label=="start"else label+"_"+n for n,t in args]
  self.lines.append("block "+label+"("+",".join(n+":"+t for n,(_,t)in zip(names,args))+")")
  return names
 def emit(self,op,args=(),typ="u64",meta=None):
  self.n+=1;n="v"+str(self.n);s="  "+n+":"+typ+" = "+op+"("+",".join(args)+")"
  if meta is not None:s+=" "+json.dumps(meta,separators=(",",":"))
  self.lines.append(s);return n
 def c(self,n):return self.emit("const",meta={"value":n})
 def call(self,name,*args):return self.emit("call",args,meta={"function":name})
 def cmp(self,op,a,b):return self.emit("compare."+op,(a,b),"bool")
 def both(self,a,b):return self.emit("bool.and",(a,b),"bool")
 def either(self,a,b):return self.emit("bool.or",(a,b),"bool")
 def choose(self,b,a,c,typ="u64"):return self.emit("select",(b,a,c),typ)
 def op(self,op,a,b):return self.emit(op,(a,b))
 def field(self,s,p,offset):return self.call("getw",s,self.op("int.add.wrap",p,self.c(offset)))if offset else self.call("getw",s,p)
 def branch(self,c,yes,ya,no,na):self.lines.append("  branch "+c+" "+yes+"("+",".join(ya)+") "+no+"("+",".join(na)+")")
 def jump(self,name,args):self.lines.append("  jump "+name+"("+",".join(args)+")")
 def ret(self,x):self.lines.append("  ret("+x+")")
 def finish(self):return("\n".join(self.lines)+"\nend\n").encode()
def sig(*names):return[(n,"mutbuf"if n=="s"else"u64")for n in names]
def dtype_body():
 a=sig("ld","rd","lr","rr");f=Fn("complex_tensor_pair_dtype_v1",a);ld,rd,lr,rr=f.block("start",a)
 z=f.c(0);four=f.c(4);seven=f.c(7);eight=f.c(8)
 l64=f.either(f.cmp("eq",ld,four),f.cmp("eq",ld,eight));r64=f.either(f.cmp("eq",rd,four),f.cmp("eq",rd,eight))
 lp=f.cmp("gt",lr,z);rp=f.cmp("gt",rr,z);different=f.cmp("ne",lp,rp);dim64=f.choose(lp,l64,r64,"bool");promoted=f.either(l64,r64)
 selected=f.choose(different,dim64,promoted,"bool");f.ret(f.choose(selected,eight,seven));return f.finish()
def value_body():
 a=sig("s","node","index","width","part");f=Fn("complex_tensor_pair_value_v1",a);s,n,i,w,p=f.block("start",a)
 d=f.call("tensor_dtype",s,n);c=f.either(f.cmp("eq",d,f.c(7)),f.cmp("eq",d,f.c(8)))
 f.branch(c,"complex",[s,n,i,w,p,d],"real",[s,n,i,w,p,d])
 s,n,i,w,p,d=f.block("complex",a+sig("dtype"));addr=f.call("complex_element_address_v1",s,n,i);ok=f.cmp("ne",addr,f.c(0))
 f.branch(ok,"load_complex",[s,n,i,w,p,d,addr],"zero",[])
 s,n,i,w,p,d,addr=f.block("load_complex",a+sig("dtype","address"));cw=f.choose(f.cmp("eq",d,f.c(7)),f.c(4),f.c(8));off=f.op("int.mul.wrap",p,cw);at=f.op("int.add.wrap",addr,off);raw=f.call("typed_load",s,at,cw);f.jump("convert",[raw,cw,w])
 s,n,i,w,p,d=f.block("real",a+sig("dtype"));imag=f.cmp("ne",p,f.c(0));f.branch(imag,"zero",[],"load_real",[s,n,i,w,d])
 s,n,i,w,d=f.block("load_real",sig("s","node","index","width","dtype"));cw=f.choose(f.cmp("eq",d,f.c(0)),f.c(4),f.c(8));raw=f.call("tget",s,n,i);f.jump("convert",[raw,cw,w])
 raw,cw,w=f.block("convert",sig("raw","source_width","width"));same=f.cmp("eq",cw,w);f.branch(same,"same",[raw],"different",[raw,w])
 raw,=f.block("same",sig("raw"));f.ret(raw)
 raw,w=f.block("different",sig("raw","width"));wide=f.cmp("eq",w,f.c(8));f.branch(wide,"widen",[raw],"narrow",[raw])
 raw,=f.block("widen",sig("raw"));f.ret(f.call("widen32",raw))
 raw,=f.block("narrow",sig("raw"));f.ret(f.call("wrapped_f64_to_f32",raw))
 f.block("zero",[]);f.ret(f.c(0));return f.finish()
def operation_body():
 a=sig("op","width","ar","ai","br","bi","part");f=Fn("complex_tensor_pair_operation_v1",a);o,w,ar,ai,br,bi,p=f.block("start",a)
 alpha=f.cmp("le",o,f.c(2));f.branch(alpha,"alpha",[o,w,ar,ai,br,bi,p],"plain",[o,w,ar,ai,br,bi,p])
 o,w,ar,ai,br,bi,p=f.block("plain",a);is_div=f.cmp("eq",o,f.c(4));f.branch(is_div,"division",[o,w,ar,ai,br,bi,p],"legacy",[o,w,ar,ai,br,bi,p])
 o,w,ar,ai,br,bi,p=f.block("legacy",a);f.ret(f.call("complex_scalar_lane_v1",o,w,ar,ai,br,bi,p))
 o,w,ar,ai,br,bi,p=f.block("division",a)
 is32=f.cmp("eq",w,f.c(4));mask=f.choose(is32,f.c(2147483647),f.c(9223372036854775807));inf=f.choose(is32,f.c(2139095040),f.c(9218868437227405312))
 absolute=[f.op("bit.and",v,mask)for v in(ar,ai,br,bi)]
 finite=[f.cmp("lt",v,inf)for v in absolute];ok=finite[0]
 for q in finite[1:]:ok=f.both(ok,q)
 nonzero=f.either(f.cmp("ne",absolute[2],f.c(0)),f.cmp("ne",absolute[3],f.c(0)));ok=f.both(ok,nonzero)
 f.branch(ok,"fused_width",[o,w,ar,ai,br,bi,p],"legacy",[o,w,ar,ai,br,bi,p])
 o,w,ar,ai,br,bi,p=f.block("fused_width",a);f.branch(f.cmp("eq",w,f.c(4)),"f_ratio",[o,w,ar,ai,br,bi,p],"d_ratio",[o,w,ar,ai,br,bi,p])
 for prefix,mask,sign,one,divide,multiply,fused in[("f",2147483647,2147483648,1065353216,"divf","mulf","fmaf"),("d",9223372036854775807,9223372036854775808,4607182418800017408,"div64","mul64","native_elu_fma64")]:
  o,w,ar,ai,br,bi,p=f.block(prefix+"_ratio",a);m=f.c(mask);ac=f.op("bit.and",br,m);ad=f.op("bit.and",bi,m)
  f.branch(f.cmp("ge",ac,ad),prefix+"_real",[o,w,ar,ai,br,bi,p],prefix+"_imag",[o,w,ar,ai,br,bi,p])
  for major in("real","imag"):
   o,w,ar,ai,br,bi,p=f.block(prefix+"_"+major,a);neg_ar=f.op("bit.xor",ar,f.c(sign))
   if major=="real":
    rat=f.call(divide,bi,br);den=f.call(fused,bi,rat,br)
    nr=f.call(fused,ai,rat,ar);ni=f.call(fused,neg_ar,rat,ai)
   else:
    rat=f.call(divide,br,bi);den=f.call(fused,br,rat,bi)
    nr=f.call(fused,ar,rat,ai);ni=f.call(fused,ai,rat,neg_ar)
   scale=f.call(divide,f.c(one),den);rr=f.call(multiply,nr,scale);ri=f.call(multiply,ni,scale)
   f.ret(f.choose(f.cmp("eq",p,f.c(0)),rr,ri))
 o,w,ar,ai,br,bi,p=f.block("alpha",a);is32=f.cmp("eq",w,f.c(4));sub=f.cmp("eq",o,f.c(2))
 pos=f.choose(is32,f.c(1065353216),f.c(4607182418800017408));neg=f.choose(is32,f.c(3212836864),f.c(13830554455654793216));av=f.choose(sub,neg,pos)
 zero=f.c(0);one=f.c(1);mul=f.c(3)
 tr=f.call("complex_scalar_lane_v1",mul,w,av,zero,br,bi,zero);ti=f.call("complex_scalar_lane_v1",mul,w,av,zero,br,bi,one)
 f.ret(f.call("complex_scalar_lane_v1",one,w,ar,ai,tr,ti,p));return f.finish()
def forward_body():
 a=sig("s","op","left","right","ld","rd");f=Fn("complex_tensor_pair_forward_v1",a);s,o,l,r,ld,rd=f.block("start",a)
 lp=f.call("dptr",s,l);rp=f.call("dptr",s,r);lr=f.field(s,lp,0);rr=f.field(s,rp,0);lg=f.field(s,lp,32);rg=f.field(s,rp,32)
 zero=f.c(0);four=f.c(4);seven=f.c(7);eight=f.c(8);one=f.c(1)
 lc=f.either(f.cmp("eq",ld,seven),f.cmp("eq",ld,eight));rc=f.either(f.cmp("eq",rd,seven),f.cmp("eq",rd,eight))
 la=f.either(lc,f.either(f.cmp("eq",ld,zero),f.cmp("eq",ld,four)));ra=f.either(rc,f.either(f.cmp("eq",rd,zero),f.cmp("eq",rd,four)))
 checks=[la,ra,f.either(lc,rc),f.cmp("eq",lg,zero),f.cmp("eq",rg,zero),f.cmp("le",lr,four),f.cmp("le",rr,four),f.cmp("ge",o,one),f.cmp("le",o,four)]
 ok=checks[0]
 for q in checks[1:]:ok=f.both(ok,q)
 f.branch(ok,"shape",[s,o,l,r,ld,rd,lr,rr],"bad",[s])
 s,o,l,r,ld,rd,lr,rr=f.block("shape",a+sig("lr","rr"));z=f.c(0);shape=f.call("f64binary_broadcast_shape_v1",s,l,r,z);ok=f.cmp("eq",shape,f.c(1))
 f.branch(ok,"allocate",[s,o,l,r,ld,rd,lr,rr],"bad",[s])
 s,o,l,r,ld,rd,lr,rr=f.block("allocate",a+sig("lr","rr"));dtype=f.call("complex_tensor_pair_dtype_v1",ld,rd,lr,rr);rank=f.call("bshape",s,l,r);zero=f.c(0);err=f.call("getw",s,zero);ok=f.cmp("eq",err,zero)
 f.branch(ok,"descriptor",[s,o,l,r,dtype,rank],"zero",[])
 s,o,l,r,dtype,rank=f.block("descriptor",sig("s","op","left","right","dtype","rank"));shapeat=f.c(128);zero=f.c(0);one=f.c(1);y=f.call("typed_descriptor",s,rank,shapeat,zero,one,dtype);ok=f.cmp("ne",y,zero)
 f.branch(ok,"layout",[s,o,l,r,dtype,y],"zero",[])
 s,o,l,r,dtype,y=f.block("layout",sig("s","op","left","right","dtype","out"));layout=f.call("integer_pointwise_layout",s,y,l,r);ok=f.cmp("eq",layout,f.c(1))
 f.branch(ok,"ready",[s,o,l,r,dtype,y],"zero",[])
 s,o,l,r,dtype,y=f.block("ready",sig("s","op","left","right","dtype","out"));yp=f.call("dptr",s,y);count=f.field(s,yp,8);width=f.choose(f.cmp("eq",dtype,f.c(7)),f.c(4),f.c(8));index=f.c(0)
 loopargs=sig("s","op","left","right","out","width","count","index")
 f.jump("loop",[s,o,l,r,y,width,count,index])
 s,o,l,r,y,w,count,i=f.block("loop",loopargs);more=f.cmp("lt",i,count);f.branch(more,"element",[s,o,l,r,y,w,count,i],"done",[s,y])
 s,o,l,r,y,w,count,i=f.block("element",loopargs)
 li=f.call("bindex",s,y,l,i);ri=f.call("bindex",s,y,r,i);z=f.c(0);one=f.c(1)
 ar=f.call("complex_tensor_pair_value_v1",s,l,li,w,z);ai=f.call("complex_tensor_pair_value_v1",s,l,li,w,one);br=f.call("complex_tensor_pair_value_v1",s,r,ri,w,z);bi=f.call("complex_tensor_pair_value_v1",s,r,ri,w,one)
 outreal=f.call("complex_tensor_pair_operation_v1",o,w,ar,ai,br,bi,z);outimag=f.call("complex_tensor_pair_operation_v1",o,w,ar,ai,br,bi,one)
 address=f.call("taddr",s,y,i);f.call("typed_store",s,address,w,outreal);imagaddr=f.op("int.add.wrap",address,w);f.call("typed_store",s,imagaddr,w,outimag);nxt=f.op("int.add.wrap",i,one)
 f.jump("loop",[s,o,l,r,y,w,count,nxt])
 s,y=f.block("done",sig("s","out"));z=f.c(0);err=f.call("getw",s,z);f.ret(f.choose(f.cmp("eq",err,z),y,z))
 s,=f.block("bad",sig("s"));f.call("terror",s,f.c(5));f.ret(f.c(0))
 f.block("zero",[]);f.ret(f.c(0));return f.finish()
def rank_guard(new):
 old_header=new.split(b"\n",1)[0]+b"\n"
 header=b"fn complex_scalar_binary_forward_v1(pair_entry_s:mutbuf,pair_entry_op:u64,pair_entry_left:u64,pair_entry_right:u64) -> (u64) effects(read,write,trap) entry(pair_entry)\n"
 args=sig("s","op","left","right");f=Fn("unused",args)
 s,o,l,r=f.block("pair_entry",args)
 selected=f.both(f.cmp("ge",o,f.c(257)),f.cmp("le",o,f.c(260)))
 f.branch(selected,"pair_validate_left",[s,o,l,r],"start",[s,o,l,r])
 s,o,l,r=f.block("pair_validate_left",args);ok=f.call("rankn_previous_valid",s,l)
 f.branch(f.cmp("eq",ok,f.c(1)),"pair_validate_right",[s,o,l,r],"zero",[])
 s,o,l,r=f.block("pair_validate_right",args);ok=f.call("rankn_previous_valid",s,r)
 f.branch(f.cmp("eq",ok,f.c(1)),"pair_rank_limit",[s,o,l,r],"zero",[])
 s,o,l,r=f.block("pair_rank_limit",args);lp=f.call("dptr",s,l);rp=f.call("dptr",s,r)
 lr=f.call("getw",s,lp);rr=f.call("getw",s,rp);four=f.c(4)
 bad=f.either(f.cmp("gt",lr,four),f.cmp("gt",rr,four))
 f.branch(bad,"pair_rank_refuse",[s],"start",[s,o,l,r])
 s,=f.block("pair_rank_refuse",sig("s"));f.ret(f.call("terror",s,f.c(5)))
 prefix=("\n".join(f.lines[1:])+"\n").encode()
 # Original forward already uses v1..; all new SSA values have an independent prefix.
 import re
 prefix=re.sub(rb"\bv([0-9]+)\b",rb"pairrank_v\1",prefix)
 out=header+prefix+new[len(old_header):]
 assert out.count(prefix)==1 and out.replace(header+prefix,old_header,1)==new
 return out,dict(old_header=old_header.decode(),new_header=header.decode(),new_blocks=prefix.decode(),whole_entry_inverse=True,selected_kinds=[257,258,259,260],live_checks="rankn_previous_valid for both, then original valid for both when ranks fit",rank_refusal_status=5)

def whole_forward_delta(old):
 before=b"  branch v19 admit(dtype_s,dtype_op,dtype_left,dtype_right,v7,v8,v22) previous(dtype_s,dtype_op,dtype_left,dtype_right)\n"
 after=b"""  pair_min:u64 = const() {"value":257}
  pair_max:u64 = const() {"value":260}
  pair_ge:bool = compare.ge(dtype_op,pair_min)
  pair_le:bool = compare.le(dtype_op,pair_max)
  pair_selected:bool = bool.and(pair_ge,pair_le)
  branch pair_selected tensor_pair_route(dtype_s,dtype_op,dtype_left,dtype_right,v7,v8,v19) scalar_route(dtype_s,dtype_op,dtype_left,dtype_right,v7,v8,v22,v19)
block scalar_route(sr_s:mutbuf,sr_op:u64,sr_left:u64,sr_right:u64,sr_ld:u64,sr_rd:u64,sr_reverse:u64,sr_complex:bool)
  branch sr_complex admit(sr_s,sr_op,sr_left,sr_right,sr_ld,sr_rd,sr_reverse) previous(sr_s,sr_op,sr_left,sr_right)
block tensor_pair_route(pr_s:mutbuf,pr_op:u64,pr_left:u64,pr_right:u64,pr_ld:u64,pr_rd:u64,pr_complex:bool)
  pr_bias:u64 = const() {"value":256}
  pr_base:u64 = int.sub.wrap(pr_op,pr_bias)
  branch pr_complex tensor_pair_apply(pr_s,pr_base,pr_left,pr_right,pr_ld,pr_rd) previous(pr_s,pr_base,pr_left,pr_right)
block tensor_pair_apply(pa_s:mutbuf,pa_op:u64,pa_left:u64,pa_right:u64,pa_ld:u64,pa_rd:u64)
  pa_result:u64 = call(pa_s,pa_op,pa_left,pa_right,pa_ld,pa_rd) {"function":"complex_tensor_pair_forward_v1"}
  ret(pa_result)
"""
 assert old.count(before)==1 and b"tensor_pair_route"not in old
 new=old.replace(before,after);assert new.count(after)==1 and new.replace(after,before)==old
 guarded,entry_inverse=rank_guard(new)
 return guarded,dict(before=before.decode(),after=after.decode(),entry_inverse=entry_inverse,whole_function_inverse=True,original_kind1_to4_blocks_unchanged=True,finite_ratio_fma_domain="all four lanes finite and denominator nonzero; old scalar lane unchanged")
def generated(old):
 bodies=[dtype_body(),value_body(),operation_body(),forward_body()]
 return whole_forward_delta(old),{b.split(b"(",1)[0][3:].decode():b for b in bodies}
