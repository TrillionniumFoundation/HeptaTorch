#!/usr/bin/env python3
"""Generate integer HIA RReLU math and address-relative MT19937 kernels."""
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
RNG_SHA='7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865'
PINS={
 'pytorch-d0f2af8-Activation-dispatch.cpp':'31420664a58682c659a4fac25a716f9a18f25b122980063c75fe6973fe0e7886',
 'pytorch-31a77fc-Activation-dispatch.cpp':'31420664a58682c659a4fac25a716f9a18f25b122980063c75fe6973fe0e7886',
 'DistributionsHelper.h':'06e36d144c6ce80629500cc23d864bb26e2a4c697cfe92854c9cf411fee46587',
 'target-DistributionsHelper.h':'06e36d144c6ce80629500cc23d864bb26e2a4c697cfe92854c9cf411fee46587',
 'TransformationHelper.h':'adbb8d572ae7bea53e491622733e617cf8a08a4476b00604ec54f5525c8f6cd2',
 'target-TransformationHelper.h':'adbb8d572ae7bea53e491622733e617cf8a08a4476b00604ec54f5525c8f6cd2'}


def sha(raw):return hashlib.sha256(raw).hexdigest()


class Body:
 def __init__(self,name,params):
  self.n=0;p=','.join(x if ':' in x else x+':u64' for x in params)
  self.lines=[f'fn {name}({p}) -> (u64) effects(read,write,trap) entry(start)',f'block start({p})']
 def fresh(self):self.n+=1;return 'rr'+str(self.n)
 def op(self,op,*args,kind='u64',attr=None):
  v=self.fresh();tail=' '+json.dumps(attr,separators=(',',':')) if attr is not None else ''
  self.lines.append(f'  {v}:{kind} = {op}({",".join(args)}){tail}');return v
 def c(self,v):return self.op('const',attr={'value':v})
 def call(self,name,*args):return self.op('call',*args,attr={'function':name})
 def cmp(self,op,a,b):return self.op('compare.'+op,a,b,kind='bool')
 def choose(self,c,a,b,kind='u64'):return self.op('select',c,a,b,kind=kind)
 def logical(self,op,a,b):return self.op('bool.'+op,a,b,kind='bool')
 def block(self,name,types):
  p=[self.fresh()for _ in types];self.lines.append('block '+name+'('+','.join(n+':'+t for n,t in zip(p,types))+')');return p
 def branch(self,c,yes,ya,no,na):self.lines.append(f'  branch {c} {yes}({",".join(ya)}) {no}({",".join(na)})')
 def ret(self,v):self.lines.append(f'  ret({v})')
 def text(self):return '\n'.join(self.lines+['end',''])


def relative_rng(original):
 selected={'rng_refresh','rng_next','rng_next64'};memory={'getw','get4','putw','put4'}
 name=re.match(r'fn (\w+)',original)[1]
 if name=='rng_twist':return original.replace('fn rng_twist(','fn native_rrelu_rng_twist(',1)
 assert name in selected
 blocks={m[1]:m[2]for m in re.finditer(r'^block (\w+)\(([^)]*)\)',original,re.M)}
 assert all(v.split(',')[0].endswith(':mutbuf')for v in blocks.values())
 def add(args,base):
  v=args.split(',');v.insert(1,base);return ','.join(v)
 current='b0';out=[]
 for line in original.splitlines():
  if line.startswith('fn '):
   m=re.fullmatch(r'fn (\w+)\(([^)]*)\)(.*)',line)
   line='fn native_rrelu_'+m[1]+'('+add(m[2],'rrelu_base_b0:u64')+')'+m[3]
  elif line.startswith('block '):
   m=re.fullmatch(r'block (\w+)\(([^)]*)\)',line);current=m[1]
   line='block '+current+'('+add(m[2],'rrelu_base_'+current+':u64')+')'
  else:
   base='rrelu_base_'+current
   m=re.fullmatch(r'(  \w+:u64 = call)\(([^)]*)\) \{"function":"(\w+)"\}',line)
   if m and m[3] in memory|selected:
    line=m[1]+'('+add(m[2],base)+') '+json.dumps({'function':'native_rrelu_'+m[3]},separators=(',',':'))
   elif m and m[3]=='rng_twist':line=line.replace('"rng_twist"','"native_rrelu_rng_twist"')
   elif line.startswith('  jump '):
    m=re.fullmatch(r'  jump (\w+)\(([^)]*)\)',line);assert m[1] in blocks
    line='  jump '+m[1]+'('+add(m[2],base)+')'
   elif line.startswith('  branch '):
    m=re.fullmatch(r'  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line)
    assert m[2] in blocks and m[4] in blocks
    line='  branch '+m[1]+' '+m[2]+'('+add(m[3],base)+') '+m[4]+'('+add(m[5],base)+')'
  out.append(line)
 return '\n'.join(out)+'\n'


def memory_helper(name):
 write=name.startswith('put');b=Body('native_rrelu_'+name,['s:mutbuf','base','offset']+(['value']if write else []))
 address=b.op('int.add.wrap','base','offset');b.ret(b.call(name,'s',address,*(['value']if write else [])));return b.text()


def bounds_valid():
 b=Body('native_rrelu_bounds_valid',['lower','upper']);mask=b.c(0x7fffffffffffffff)
 lm=b.op('bit.and','lower',mask);um=b.op('bit.and','upper',mask);inf=b.c(0x7ff0000000000000)
 finite=b.logical('and',b.cmp('lt',lm,inf),b.cmp('lt',um,inf));sign=b.c(0x8000000000000000)
 ls=b.op('bit.and','lower',sign);us=b.op('bit.and','upper',sign);z=b.c(0);one=b.c(1)
 same=b.cmp('eq',ls,us);negative=b.cmp('ne',ls,z)
 ordered_same=b.choose(negative,b.cmp('ge',lm,um),b.cmp('le',lm,um),kind='bool')
 both_zero=b.logical('and',b.cmp('eq',lm,z),b.cmp('eq',um,z));ordered_cross=b.logical('or',negative,both_zero)
 ordered=b.choose(same,ordered_same,ordered_cross,kind='bool')
 b.ret(b.choose(b.logical('and',finite,ordered),one,z));return b.text()


def parameters():
 b=Body('native_rrelu_parameters',['s:mutbuf','lower','upper','training'])
 valid=b.call('native_rrelu_bounds_valid','lower','upper');bad=b.logical('or',b.cmp('eq',valid,b.c(0)),b.cmp('gt','training',b.c(1)))
 b.branch(bad,'reject',['s'],'choose',['s','lower','upper','training'])
 s,=b.block('reject',['mutbuf']);b.ret(b.call('terror',s,b.c(1)))
 s,l,u,t=b.block('choose',['mutbuf','u64','u64','u64']);b.branch(b.cmp('ne',t,b.c(0)),'train',[s,l,u],'evaluate',[s,l,u])
 s,l,u=b.block('train',['mutbuf','u64','u64']);lo=b.call('native_hardtanh_bound_convert',s,l);hi=b.call('native_hardtanh_bound_convert',s,u)
 b.ret(b.op('bit.or',lo,b.op('int.shl.checked',hi,b.c(32))))
 s,l,u=b.block('evaluate',['mutbuf','u64','u64']);total=b.call('add64',l,u);mid=b.call('mul64',total,b.c(0x3fe0000000000000))
 b.ret(b.call('native_hardtanh_bound_convert',s,mid));return b.text()


def draw_required():
 b=Body('native_rrelu_draw_required',['word']);zero=b.c(0);negative=b.call('ltf','word',zero);mag=b.op('bit.and','word',b.c(0x7fffffff))
 c=b.logical('or',b.cmp('ne',negative,zero),b.cmp('eq',mag,zero));b.ret(b.choose(c,b.c(1),zero));return b.text()


def slope():
 b=Body('native_rrelu_draw_slope',['s:mutbuf','base','parameters'])
 lo=b.op('bit.and','parameters',b.c(0xffffffff));hi=b.op('int.shr.checked','parameters',b.c(32))
 lower=b.call('widen32',lo);upper=b.call('widen32',hi);word=b.call('native_rrelu_rng_next64','s','base');unit=b.call('rng_unit64',word)
 delta=b.call('sub64',upper,lower);product=b.call('mul64',unit,delta);value=b.call('add64',product,lower)
 b.ret(b.call('narrow64',value));return b.text()


def forward_pair():
 b=Body('native_rrelu_forward_pair',['s:mutbuf','base','word','parameters','training','phase'])
 b.branch(b.cmp('eq','training',b.c(0)),'evaluate',['word','parameters','phase'],'training',['s','base','word','parameters'])
 word,params,phase=b.block('evaluate',['u64','u64','u64']);value=b.call('native_parameterized_leaky_word',word,word,params,phase)
 b.ret(b.op('bit.or',b.c(0x3f80000000000000),value))
 s,base,word,params=b.block('training',['mutbuf','u64','u64','u64']);needed=b.call('native_rrelu_draw_required',word)
 b.branch(b.cmp('ne',needed,b.c(0)),'draw',[s,base,word,params],'unchanged',[word])
 word,=b.block('unchanged',['u64']);b.ret(b.op('bit.or',b.c(0x3f80000000000000),word))
 s,base,word,params=b.block('draw',['mutbuf','u64','u64','u64']);noise=b.call('native_rrelu_draw_slope',s,base,params)
 value=b.call('native_parameterized_leaky_word',word,word,noise,b.c(0))
 b.ret(b.op('bit.or',b.op('int.shl.checked',noise,b.c(32)),value));return b.text()


def backward_word():
 b=Body('native_rrelu_backward_word',['word','noise','gradient','parameters','training','phase'])
 b.branch(b.cmp('eq','training',b.c(0)),'evaluate',['word','gradient','parameters','phase'],'train',['noise','gradient'])
 word,gradient,params,phase=b.block('evaluate',['u64','u64','u64','u64']);b.ret(b.call('native_parameterized_leaky_word',word,gradient,params,phase))
 noise,gradient=b.block('train',['u64','u64']);z=b.c(0);b.ret(b.call('native_parameterized_leaky_word',z,gradient,noise,z));return b.text()


def main():
 for name,digest in PINS.items():assert sha((HERE/name).read_bytes())==digest,name
 raw=(HERE/'rng03.hepta').read_bytes();assert sha(raw)==RNG_SHA
 old={m[1]:m[0]for m in re.finditer(r'^fn (\w+)\(.*?^end\n',raw.decode(),re.M|re.S)}
 out=HERE/'math-source-v1';out.mkdir(exist_ok=False);rng=''.join(memory_helper(n)for n in ['getw','get4','putw','put4']);mapping={}
 for name in ['rng_twist','rng_refresh','rng_next','rng_next64']:
  body=relative_rng(old[name]);rng+=body;mapping[name]={'original_body':old[name],'original_sha256':sha(old[name].encode()),'new_body':body,'new_sha256':sha(body.encode())}
 arithmetic=''.join(fn()for fn in [bounds_valid,parameters,draw_required,slope,forward_pair,backward_word])
 (out/'rng.hepta').write_text(rng);(out/'element.hepta').write_text(arithmetic)
 report=dict(schema='heptatorch.rrelu.integer-math-and-rng-source.v1',upstream_complete_sources=PINS,rng_module_sha256=RNG_SHA,
  arithmetic_sha256=sha(arithmetic.encode()),rng_sha256=sha(rng.encode()),functions=14,rng_address_derivation=mapping,
  uses_host_float_or_libm=False,native_execution_performed=False,
  random_transform='low53(random64) * 2^-53; binary64 subtract/multiply/add; round once to F32')
 (out/'derivation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='rng_address_derivation'},sort_keys=True))


if __name__=='__main__':main()
