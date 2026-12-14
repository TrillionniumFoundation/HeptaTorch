#!/usr/bin/env python3
"""Finite local interpreter for the original HIA instructions and Owner wrapper.

This is an independently reconstructed review model after a transient local
workspace loss. It is not the native compiler and grants no native qualification.
No HIA helper is replaced by a Python implementation or helper-name fast path.
The optional after-call hook is explicitly model-only fault injection.
"""
from dataclasses import dataclass
from collections import Counter
from pathlib import Path
import hashlib,json,re

U64=(1<<64)-1
WIDTH={'u8':8,'u32':32,'u64':64,'usize':64}
REF_TYPES={'readbuf','mutbuf','buffer'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())

@dataclass(eq=False)
class Owner:
 data:bytearray
 serial:int
 alive:bool=True
 loans:int=0

@dataclass(eq=False)
class Loan:
 data:object
 mutable:bool
 owner:object=None
 parent:object=None
 active:bool=True
 children:int=0

@dataclass
class Block:
 names:list
 types:list
 code:list
 terminal:tuple
 arguments:int

@dataclass
class Function:
 name:str
 text:str
 entry:str
 args:list
 returns:list
 blocks:dict

class Program:
 def __init__(self,sources,max_steps=300_000_000):
  self.functions={};self.max_steps=max_steps;self.steps=0;self.calls=Counter();self.ops=Counter()
  self.owners=[];self.loans=[];self.owner_events=[];self.after_call=None;self.stack=[]
  self.sources=[]
  for label,raw in sources:
   self.sources.append(dict(label=label,**pin(raw)))
   text=raw.decode()
   for m in re.finditer(r'^fn ([A-Za-z0-9_]+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([^\n]*)\)\n(.*?)^end\n',text,re.M|re.S):
    name=m[1];need(name not in self.functions,'duplicate complete function '+name)
    signature=self.typed(m[2]);returns=[]if not m[3]else m[3].split(',')
    blocks={}
    for bm in re.finditer(r'^block (\w+)\(([^\n]*)\)\n(.*?)(?=^block |\Z)',m[6],re.M|re.S):
     bname=bm[1];args=self.typed(bm[2]);names=[x[0]for x in args];types=[x[1]for x in args];slots={n:i for i,n in enumerate(names)}
     code=[];terminal=None
     def indices(s):return tuple(slots[n]for n in s.split(','))if s else()
     for line in bm[3].splitlines():
      t=line.strip()
      if not t:continue
      if t.startswith('ret('):
       need(terminal is None,'terminal repeated');terminal=('ret',indices(t[4:-1]));continue
      if t.startswith('jump '):
       q=re.fullmatch(r'jump (\w+)\((.*)\)',t);need(q is not None,'jump syntax');terminal=('jump',q[1],indices(q[2]));continue
      if t.startswith('branch '):
       q=re.fullmatch(r'branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)',t);need(q is not None,'branch syntax')
       terminal=('branch',slots[q[1]],q[2],indices(q[3]),q[4],indices(q[5]));continue
      need(terminal is None,'instruction after terminal')
      q=re.fullmatch(r'(.*?) = ([\w.]+)\((.*?)\)(?: (.*))?',t);need(q is not None,'instruction syntax '+t)
      lhs=[]if q[1]=='_'else self.typed(q[1]);a=indices(q[3]);attrs=json.loads(q[4])if q[4]else{}
      dest=[]
      for n,ty in lhs:
       need(n not in slots,'SSA repeated in block');slots[n]=len(names);dest.append(slots[n]);names.append(n);types.append(ty)
      code.append((tuple(dest),tuple(ty for n,ty in lhs),q[2],a,attrs))
     need(terminal is not None,'missing terminal');blocks[bname]=Block(names,types,code,terminal,len(args))
    need(m[5]in blocks,'missing entry')
    self.functions[name]=Function(name,m[0],m[5],signature,returns,blocks)
  need(len(self.functions)>=1542,'complete candidate not supplied')

 @staticmethod
 def typed(s):
  return []if not s else [tuple(x.split(':'))for x in s.split(',')]

 def owned(self,data):
  v=Owner(bytearray(data),len(self.owners)+1);self.owners.append(v)
  self.owner_events.append(dict(event='owner-created',owner=v.serial,bytes=len(v.data)));return v

 def borrow(self,value,mutable):
  if isinstance(value,Owner):
   need(value.alive,'borrow dropped owner');need(not value.loans,'borrow overlaps existing owner loan')
   value.loans+=1;loan=Loan(value.data,mutable,owner=value)
  elif isinstance(value,Loan):
   self.memory(value,mutable);need(not value.children,'overlapping subloan')
   value.children+=1;loan=Loan(value.data,mutable,owner=value.owner,parent=value)
   if value.owner:value.owner.loans+=1
  else:
   need(isinstance(value,(bytes,bytearray,memoryview)),'borrow type')
   need(not mutable or isinstance(value,bytearray)or(isinstance(value,memoryview)and not value.readonly),'mutable immutable')
   loan=Loan(value,mutable)
  self.loans.append(loan);return loan

 def end(self,v):
  need(isinstance(v,Loan)and v.active and not v.children,'invalid loan.end')
  v.active=False
  if v.owner:
   need(v.owner.alive and v.owner.loans>0,'loan owner');v.owner.loans-=1
  if v.parent:
   need(v.parent.active and v.parent.children>0,'loan parent');v.parent.children-=1

 def drop(self,v):
  need(isinstance(v,Owner)and v.alive and v.loans==0,'invalid owner.drop')
  v.alive=False;self.owner_events.append(dict(event='owner-dropped',owner=v.serial,bytes=len(v.data),sha256=hashlib.sha256(v.data).hexdigest()))

 @staticmethod
 def memory(v,write=False):
  if isinstance(v,Owner):
   need(v.alive,'dropped Owner used');need(not v.loans,'direct memory use with loan');b=v.data
  elif isinstance(v,Loan):
   need(v.active,'ended loan used');need(not v.children,'parent used while child loan live')
   need(not v.owner or v.owner.alive,'loan owner dropped');need(not write or v.mutable,'write through read loan');b=v.data
  else:b=v
  need(isinstance(b,(bytes,bytearray,memoryview)),'buffer type')
  need(not write or isinstance(b,bytearray)or(isinstance(b,memoryview)and not b.readonly),'write immutable')
  return b

 @staticmethod
 def convert(v,ty):
  if ty in WIDTH:return int(v)&((1<<WIDTH[ty])-1)
  if ty=='bool':return bool(v)
  need(ty in REF_TYPES,'unsupported type '+ty);return v

 def call(self,name,*args):
  f=self.functions[name];need(len(args)==len(f.args),'call arity '+name)
  self.calls[name]+=1;self.stack.append(name)
  try:
   label=f.entry;incoming=args
   while True:
    b=f.blocks[label];argc=len(incoming);need(argc==b.arguments,'block arguments')
    regs=[None]*len(b.names)
    for i,v in enumerate(incoming):regs[i]=v
    for dest,tys,op,ai,attrs in b.code:
     self.steps+=1
     if self.steps>self.max_steps:raise RuntimeError('finite local instruction budget')
     self.ops[op]+=1;a=tuple(regs[i]for i in ai)
     if op=='call':
      value=self.call(attrs['function'],*a)
      if self.after_call is not None:value=self.after_call(self,name,attrs['function'],a,value)
     else:value=self.primitive(op,a,attrs,tys)
     if not dest:continue
     values=value if len(dest)>1 else(value,)
     need(len(values)==len(dest),'result arity '+op)
     for i,ty,v in zip(dest,tys,values):regs[i]=self.convert(v,ty)
    t=b.terminal
    if t[0]=='ret':
     v=tuple(regs[i]for i in t[1]);need(len(v)==len(f.returns),'return arity')
     return v[0]if len(v)==1 else v
    if t[0]=='jump':label=t[1];incoming=tuple(regs[i]for i in t[2])
    else:
     if regs[t[1]]:label=t[2];incoming=tuple(regs[i]for i in t[3])
     else:label=t[4];incoming=tuple(regs[i]for i in t[5])
  except Exception as e:
   if not getattr(e,'hia_stack',None):e.hia_stack=list(self.stack);e.add_note('HIA call stack: '+' -> '.join(self.stack))
   raise
  finally:self.stack.pop()

 def primitive(self,op,a,attrs,types):
  if op=='const':return attrs['value']
  if op=='select':return a[1]if a[0]else a[2]
  if op=='int.cast':
   need(attrs=={'mode':'wrap'},'cast mode');return a[0]
  if op.startswith('compare.'):
   k=op[8:];x,y=a
   if k=='eq':return x==y
   if k=='ne':return x!=y
   if k=='lt':return x<y
   if k=='le':return x<=y
   if k=='gt':return x>y
   if k=='ge':return x>=y
  if op=='bool.and':return a[0]and a[1]
  if op=='bool.or':return a[0]or a[1]
  if op=='bool.not':return not a[0]
  if op=='bit.and':return a[0]&a[1]
  if op=='bit.or':return a[0]|a[1]
  if op=='bit.xor':return a[0]^a[1]
  if op=='int.add.wrap':return a[0]+a[1]
  if op=='int.sub.wrap':return a[0]-a[1]
  if op=='int.mul.wrap':return a[0]*a[1]
  if op in('int.div.checked','int.rem.checked'):
   need(a[1]!=0,'division by zero')
   return a[0]//a[1]if op=='int.div.checked'else a[0]%a[1]
  if op in('int.shl.checked','int.shr.checked'):
   need(0<=a[1]<WIDTH[types[0]],'invalid checked shift')
   return a[0]<<a[1]if op=='int.shl.checked'else a[0]>>a[1]
  if op=='buffer.try_new':
   need(0<=a[0]<=32*(1<<20),'finite local allocation cap')
   try:return self.owned(bytearray(a[0])),True
   except MemoryError:return self.owned(bytearray()),False
  if op=='owner.drop':self.drop(a[0]);return()
  if op=='borrow.read':return self.borrow(a[0],False)
  if op=='borrow.mut':return self.borrow(a[0],True)
  if op=='loan.end':self.end(a[0]);return()
  if op=='buffer.len':return len(self.memory(a[0]))
  if op=='buffer.load':
   b=self.memory(a[0]);need(0<=a[1]<len(b),'load range');return b[a[1]]
  if op=='buffer.store':
   b=self.memory(a[0],True);need(0<=a[1]<len(b)and 0<=a[2]<256,'store range');b[a[1]]=a[2];return()
  if op=='buffer.fill_range':
   b=self.memory(a[0],True);start,length,value=a[1:];need(0<=start<=len(b)and 0<=length<=len(b)-start and 0<=value<256,'fill range')
   b[start:start+length]=bytes([value])*length;return()
  if op=='buffer.copy_range':
   dst=self.memory(a[0],True);source=self.memory(a[1]);di,si,n=a[2],a[3],a[4]
   need(0<=di<=len(dst)and 0<=n<=len(dst)-di and 0<=si<=len(source)and n<=len(source)-si,'copy range')
   dst[di:di+n]=bytes(source[si:si+n]);return()
  if op=='buffer.move_within':
   b=self.memory(a[0],True);di,si,n=a[1:]
   need(0<=di<=len(b)and 0<=n<=len(b)-di and 0<=si<=len(b)and n<=len(b)-si,'move range')
   b[di:di+n]=bytes(b[si:si+n]);return()
  raise NotImplementedError(op)

 def audit_model_ownership(self,expected_alive):
  need({x.serial for x in self.owners if x.alive}==set(expected_alive),'model live Owner set')
  need(not any(x.active for x in self.loans),'model live loans')
  need(all(x.loans==0 for x in self.owners),'owner loan counters')

 def summary(self):
  return dict(instructions=self.steps,helper_calls=dict(sorted(self.calls.items())),primitives=dict(sorted(self.ops.items())),owner_events=self.owner_events,sources=self.sources)

def current_program(root=None,max_steps=300_000_000):
 root=Path(root)if root else Path(__file__).resolve().parent
 candidate=(root/'candidate1542.hepta').read_bytes();owners=(root/'owners.hepta').read_bytes()
 need(pin(candidate)['sha256']=='329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1','candidate')
 need(pin(owners)['sha256']=='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e','owners')
 return Program([('whole1542',candidate),('originalOwners',owners)],max_steps)

