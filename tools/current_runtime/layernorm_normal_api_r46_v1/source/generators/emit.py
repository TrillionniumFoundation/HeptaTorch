import json,struct
MASK=(1<<64)-1
def bits(v):return struct.unpack("<Q",struct.pack("<d",float(v)))[0]
class Fn:
 def __init__(self,name,params,entry="start",results="u64"):
  self.name=name;self.params=params;self.entry=entry;self.results=results;self.prefix="r";self.lines=["fn "+name+"("+params+") -> ("+results+") effects(read,write,trap) entry("+entry+")"];self.i=0
 def block(self,label,params=""):
  ps=[x.split(":") for x in params.split(",")]if params else []
  names={n:(n if label==self.entry else label+"_"+n)for n,t in ps}
  self.lines.append("block "+label+"("+",".join(names[n]+":"+t for n,t in ps)+")")
  return names
 def ins(self,kind,op,args=(),extra=None):
  self.i+=1;n=self.prefix+str(self.i);line="  "+n+":"+kind+" = "+op+"("+",".join(args)+")"
  if extra is not None:line+=" "+json.dumps(extra,separators=(",",":"))
  self.lines.append(line);return n
 def c(self,v):return self.ins("u64","const",extra={"value":int(v)&MASK})
 def d(self,v):return self.c(bits(v))
 def call(self,name,*args,kind="u64"):return self.ins(kind,"call",args,{"function":name})
 def op(self,name,*args,kind="u64"):return self.ins(kind,name,args)
 def eq(self,a,b):return self.op("compare.eq",a,b,kind="bool")
 def cmp(self,op,a,b):return self.op("compare."+op,a,b,kind="bool")
 def both(self,*xs):
  r=xs[0]
  for x in xs[1:]:r=self.op("bool.and",r,x,kind="bool")
  return r
 def either(self,*xs):
  r=xs[0]
  for x in xs[1:]:r=self.op("bool.or",r,x,kind="bool")
  return r
 def add(self,a,b):return self.call("add64",a,b)
 def sub(self,a,b):return self.call("sub64",a,b)
 def mul(self,a,b):return self.call("mul64",a,b)
 def div(self,a,b):return self.call("div64",a,b)
 def fma(self,a,b,c):return self.call("native_elu_fma64",a,b,c)
 def iadd(self,a,b):return self.op("int.add.wrap",a,b)
 def isub(self,a,b):return self.op("int.sub.wrap",a,b)
 def imul(self,a,b):return self.op("int.mul.wrap",a,b)
 def band(self,a,b):return self.op("bit.and",a,b)
 def bor(self,a,b):return self.op("bit.or",a,b)
 def xor(self,a,b):return self.op("bit.xor",a,b)
 def select(self,p,a,b,kind="u64"):return self.op("select",p,a,b,kind=kind)
 def get(self,s,p,off=0):return self.call("getw",s,self.iadd(p,self.c(off))if off else p)
 def field(self,s,x,off=0):return self.get(s,self.call("dptr",s,x),off)
 def put(self,s,p,off,v):return self.call("putw",s,self.iadd(p,self.c(off))if off else p,v)
 def edge(self,label,*args):return label+"("+",".join(args)+")"
 def jump(self,label,*args):self.lines.append("  jump "+self.edge(label,*args))
 def branch(self,p,left,la,right,ra):self.lines.append("  branch "+p+" "+self.edge(left,*la)+" "+self.edge(right,*ra))
 def ret(self,*args):self.lines.append("  ret("+",".join(args)+")")
 def finish(self):return ("\n".join(self.lines)+"\nend\n").encode()
def poly(f,x,pows,coeff):
 # Estrin grouping follows the pinned SLEEF POLYn macros, highest coefficient first.
 if len(coeff)==1:return f.d(coeff[0])
 if len(coeff)==2:return f.fma(x,f.d(coeff[0]),f.d(coeff[1]))
 k=1
 while k*2<len(coeff):k*=2
 hi=coeff[:-k];lo=coeff[-k:]
 return f.fma(pows[k],poly(f,x,pows,hi),poly(f,x,pows,lo))
def ddadd2(f,a,b):
 h=f.add(a,b);v=f.sub(h,a);l=f.add(f.sub(a,f.sub(h,v)),f.sub(b,v));return h,l
