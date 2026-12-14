import json
added={}
class Fn:
 def __init__(self,name,types):
  self.name=name;self.counter=0;self.labels=0;self.types={};self.bad_types=None
  self.args=[self.var(t)for t in types]
  signature=','.join(v+':'+self.types[v]for v in self.args)
  self.lines=[f'fn {name}({signature}) -> (u64) effects(read,write,trap) entry(start)',f'block start({signature})']
 def var(self,t):
  v='av'+str(self.counter);self.counter+=1;self.types[v]=t;return v
 def val(self,t,expr):
  v=self.var(t);self.lines.append(f'  {v}:{t} = {expr}');return v
 def c(self,n):return self.val('u64','const() '+json.dumps({'value':n},separators=(',',':')))
 def call(self,name,*args):return self.val('u64','call('+','.join(args)+') '+json.dumps({'function':name},separators=(',',':')))
 def op(self,name,a,b,t='u64'):return self.val(t,name+'('+a+','+b+')')
 def cmp(self,name,a,b):return self.op('compare.'+name,a,b,'bool')
 def all(self,values):
  assert values
  v=values[0]
  for x in values[1:]:v=self.op('bool.and',v,x,'bool')
  return v
 def any(self,a,b):return self.op('bool.or',a,b,'bool')
 def word(self,s,p,off):return self.call('getw',s,self.op('int.add.wrap',p,self.c(off)))
 def write(self,s,p,off,v):return self.call('putw',s,self.op('int.add.wrap',p,self.c(off)),v)
 def branch(self,v,left,lv,right,rv):self.lines.append('  branch '+v+' '+left+'('+','.join(lv)+') '+right+'('+','.join(rv)+')')
 def block(self,label,values):
  result=[self.var(self.types[v])for v in values]
  self.lines.append('block '+label+'('+','.join(v+':'+self.types[v]for v in result)+')')
  return result
 def jump(self,label,values):self.lines.append('  jump '+label+'('+','.join(values)+')')
 def guard(self,condition,carry,badargs=()):
  types=[self.types[v]for v in badargs]
  if self.bad_types is None:self.bad_types=types
  assert self.bad_types==types
  label='ok'+str(self.labels);self.labels+=1
  self.branch(condition,label,carry,'bad',badargs)
  return self.block(label,carry)
 def ret(self,v):self.lines.append('  ret('+v+')')
 def zero_fields(self,s,n,p,offsets):
  z=self.c(0);acc=z
  for off in offsets:acc=self.op('bit.or',acc,self.word(s,p,off))
  return self.guard(self.cmp('eq',acc,z),[s,n,p])
 def end(self,error=None):
  if self.bad_types is not None:
   values=[self.var(t)for t in self.bad_types]
   self.lines.append('block bad('+','.join(v+':'+self.types[v]for v in values)+')')
   if error is None:self.ret(self.c(0))
   else:
    assert len(values)==1 and self.types[values[0]]=='mutbuf'
    self.ret(self.call('terror',values[0],self.c(error)))
  self.lines.append('end')
  result='\n'.join(self.lines)+'\n';assert self.name not in added
  added[self.name]=result;return result
