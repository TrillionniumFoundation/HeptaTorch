import json
class F:
 def __init__(self,name,args):
  self.name=name;self.n=0;self.lines=['fn '+name+'('+self.decl(args)+') -> (u64) effects(read,write,trap) entry(start)'];self.block('start',args)
 def decl(self,args):return ','.join(x+':'+('mutbuf'if x=='s'or x.endswith('_s')else'u64')for x in args)
 def block(self,label,args):
  d={x:x if label=='start'else label+'_'+x for x in args};self.lines.append('block '+label+'('+self.decl(d.values())+')');return d
 def op(self,op,*args,t='u64',a=None):
  self.n+=1;v='v'+str(self.n);self.lines.append('  '+v+':'+t+' = '+op+'('+','.join(args)+')'+(' '+json.dumps(a,separators=(',',':'))if a is not None else''));return v
 def c(self,n):return self.op('const',a={'value':n})
 def call(self,name,*args):return self.op('call',*args,a={'function':name})
 def add(self,a,b):return self.op('int.add.wrap',a,b)
 def sub(self,a,b):return self.op('int.sub.wrap',a,b)
 def mul(self,a,b):return self.op('int.mul.wrap',a,b)
 def cmp(self,op,a,b):return self.op('compare.'+op,a,b,t='bool')
 def both(self,*args):
  v=args[0]
  for a in args[1:]:v=self.op('bool.and',v,a,t='bool')
  return v
 def get(self,s,p,k=0):return self.call('getw',s,self.add(p,self.c(k))if k else p)
 def jump(self,label,*args):self.lines.append('  jump '+label+'('+','.join(args)+')')
 def branch(self,c,y,ya,n,na=()):self.lines.append('  branch '+c+' '+y+'('+','.join(ya)+') '+n+'('+','.join(na)+')')
 def ret(self,v):self.lines.append('  ret('+v+')')
 def no(self):self.block('no',[]);self.ret(self.c(0))
 def yes(self):self.block('yes',[]);self.ret(self.c(1))
 def finish(self):return '\n'.join(self.lines+['end',''])
