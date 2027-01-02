#!/usr/bin/env python3
"""Construct an additive rank-N F32 inference sum provider from the frozen ccbe source.

All floating reduction bodies are full clones of the existing, independently
tested ccbe bodies.  Only their private function names and element-address
provider change.  The original low-rank path is retained byte for byte.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

PARENT = "ccbe2dd13899c0881c685f809d6d52bdae078450aa909f34a99c65648832ae6c"
PREFIX = "sum32_rankn_"

def pin(b):
    if isinstance(b, str): b = b.encode()
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}

class H:
    def __init__(self, name, signature):
        self.name=name; self.signature=signature; self.lines=[]; self.index=0
        args=','.join('entry_'+n+':'+t for n,t in signature)
        self.lines.append(f'fn {name}({args}) -> (u64) effects(read,write,trap) entry(entry)')
    def block(self, name, signature=None):
        if signature is None: signature=self.signature
        names=[name+'_'+n for n,t in signature]
        self.lines.append('block '+name+'('+','.join(v+':'+t for v,(n,t) in zip(names,signature))+')')
        return names
    def op(self, opcode, *args, ty='u64', **attrs):
        n='rn'+str(self.index); self.index+=1
        suffix=(' '+json.dumps(attrs,separators=(',',':'))) if attrs else ''
        self.lines.append(f'  {n}:{ty} = {opcode}('+','.join(map(str,args))+')'+suffix)
        return n
    def c(self,v): return self.op('const',value=v)
    def call(self,name,*args): return self.op('call',*args,function=name)
    def add(self,a,b): return self.op('int.add.wrap',a,b)
    def sub(self,a,b): return self.op('int.sub.wrap',a,b)
    def mul(self,a,b): return self.op('int.mul.wrap',a,b)
    def cmp(self,op,a,b): return self.op('compare.'+op,a,b,ty='bool')
    def both(self,a,b): return self.op('bool.and',a,b,ty='bool')
    def either(self,a,b): return self.op('bool.or',a,b,ty='bool')
    def sel(self,q,a,b,ty='u64'): return self.op('select',q,a,b,ty=ty)
    def read(self,s,p,off=0): return self.call('getw',s,self.add(p,self.c(off)) if off else p)
    def write(self,s,p,off,v): return self.call('putw',s,self.add(p,self.c(off)) if off else p,v)
    def jump(self,label,*args): self.lines.append('  jump '+label+'('+','.join(args)+')')
    def branch(self,q,a,aa,b,bb): self.lines.append('  branch '+q+' '+a+'('+','.join(aa)+') '+b+'('+','.join(bb)+')')
    def ret(self,x): self.lines.append('  ret('+x+')')
    def text(self): return '\n'.join(self.lines+['end',''])

def initialize():
    h=H(PREFIX+'initialize_v1',[('s','mutbuf'),('node','u64'),('plan','u64')])
    s,n,p=h.block('entry'); d=h.call('dptr',s,n); r=h.read(s,d); count=h.read(s,d,8)
    data=h.read(s,d,16); available=h.call('rankn_clone_common_available',s,n)
    shape=h.call('rankn_shape_base',s,n); strides=h.call('rankn_stride_base',s,n)
    h.write(s,p,0,r); h.write(s,p,8,count); h.write(s,p,16,data); h.write(s,p,24,available)
    z=h.c(0); h.jump('loop',s,p,r,shape,strides,z)
    sig=[('s','mutbuf'),('plan','u64'),('rank','u64'),('shape','u64'),('strides','u64'),('i','u64')]
    s,p,r,sh,st,i=h.block('loop',sig); q=h.cmp('lt',i,r);h.branch(q,'axis',[s,p,r,sh,st,i],'done',[])
    s,p,r,sh,st,i=h.block('axis',sig); one=h.c(1); orig=h.sub(h.sub(r,one),i); rel=h.mul(orig,h.c(8))
    size=h.read(s,h.add(sh,rel)); stride=h.read(s,h.add(st,rel)); out=h.add(h.add(p,h.c(64)),h.mul(i,h.c(16)))
    h.write(s,out,0,size);h.write(s,out,8,stride);h.jump('loop',s,p,r,sh,st,h.add(i,one))
    h.block('done',[]);h.ret(h.c(1));return h.text()

def sort():
    h=H(PREFIX+'sort_v1',[('s','mutbuf'),('plan','u64'),('rank','u64')])
    s,p,r=h.block('entry');one=h.c(1);h.jump('outer',s,p,r,one)
    osig=[('s','mutbuf'),('plan','u64'),('rank','u64'),('i','u64')]
    s,p,r,i=h.block('outer',osig);q=h.cmp('lt',i,r);h.branch(q,'start',[s,p,r,i],'done',[])
    s,p,r,i=h.block('start',osig);h.jump('inner',s,p,r,i,i,h.sub(i,h.c(1)))
    isig=osig+[('dim1','u64'),('dim0','u64')]
    s,p,r,i,d1,d0=h.block('inner',isig); base=h.add(p,h.c(64));a=h.add(base,h.mul(d0,h.c(16)));b=h.add(base,h.mul(d1,h.c(16)))
    na=h.read(s,a);sa=h.read(s,a,8);nb=h.read(s,b);sb=h.read(s,b,8);z=h.c(0)
    comparable=h.both(h.cmp('ne',sa,z),h.cmp('ne',sb,z))
    swap=h.both(comparable,h.either(h.cmp('gt',sa,sb),h.both(h.cmp('eq',sa,sb),h.cmp('gt',na,nb))))
    stop=h.both(comparable,h.cmp('lt',sa,sb))
    h.branch(stop,'advance',[s,p,r,i],'choice',[s,p,r,i,d1,d0,a,b,na,sa,nb,sb,swap])
    csig=isig+[('a','u64'),('b','u64'),('na','u64'),('sa','u64'),('nb','u64'),('sb','u64'),('swap','bool')]
    s,p,r,i,d1,d0,a,b,na,sa,nb,sb,q=h.block('choice',csig)
    h.branch(q,'swap',[s,p,r,i,d0,a,b,na,sa,nb,sb],'next',[s,p,r,i,d1,d0])
    ssig=osig+[('dim0','u64'),('a','u64'),('b','u64'),('na','u64'),('sa','u64'),('nb','u64'),('sb','u64')]
    s,p,r,i,d0,a,b,na,sa,nb,sb=h.block('swap',ssig)
    h.write(s,a,0,nb);h.write(s,a,8,sb);h.write(s,b,0,na);h.write(s,b,8,sa);h.jump('next',s,p,r,i,d0,d0)
    s,p,r,i,d1,d0=h.block('next',isig);q=h.cmp('eq',d0,h.c(0));prev=h.sub(d0,h.c(1));h.branch(q,'advance',[s,p,r,i],'inner',[s,p,r,i,d1,prev])
    s,p,r,i=h.block('advance',osig);h.jump('outer',s,p,r,h.add(i,h.c(1)))
    h.block('done',[]);h.ret(h.c(1));return h.text()

def coalesce():
    h=H(PREFIX+'coalesce_v1',[('s','mutbuf'),('plan','u64'),('rank','u64')])
    s,p,r=h.block('entry');h.jump('loop',s,p,r,h.c(1),h.c(0))
    sig=[('s','mutbuf'),('plan','u64'),('rank','u64'),('i','u64'),('last','u64')]
    s,p,r,i,last=h.block('loop',sig);q=h.cmp('lt',i,r);h.branch(q,'axis',[s,p,r,i,last],'finish',[s,p,last])
    s,p,r,i,last=h.block('axis',sig);base=h.add(p,h.c(64));a=h.add(base,h.mul(last,h.c(16)));b=h.add(base,h.mul(i,h.c(16)))
    na=h.read(s,a);sa=h.read(s,a,8);nb=h.read(s,b);sb=h.read(s,b,8);z=h.c(0);one=h.c(1)
    az=h.cmp('eq',sa,z);den=h.sel(az,one,sa);quo=h.op('int.div.checked',sb,den);rem=h.op('int.rem.checked',sb,den)
    contiguous=h.sel(az,h.cmp('eq',sb,z),h.both(h.cmp('eq',quo,na),h.cmp('eq',rem,z)),ty='bool')
    merge=h.either(h.either(h.cmp('eq',na,one),h.cmp('eq',nb,one)),contiguous)
    h.branch(merge,'merge',[s,p,r,i,last,a,na,sa,nb,sb],'split',[s,p,r,i,last,nb,sb])
    msig=sig+[('a','u64'),('na','u64'),('sa','u64'),('nb','u64'),('sb','u64')]
    s,p,r,i,last,a,na,sa,nb,sb=h.block('merge',msig);one=h.c(1);stride=h.sel(h.cmp('eq',na,one),sb,sa)
    h.write(s,a,0,h.mul(na,nb));h.write(s,a,8,stride);h.jump('loop',s,p,r,h.add(i,one),last)
    s,p,r,i,last,nb,sb=h.block('split',sig+[('nb','u64'),('sb','u64')]);one=h.c(1);nl=h.add(last,one);out=h.add(h.add(p,h.c(64)),h.mul(nl,h.c(16)))
    h.write(s,out,0,nb);h.write(s,out,8,sb);h.jump('loop',s,p,r,h.add(i,one),nl)
    s,p,last=h.block('finish',[('s','mutbuf'),('plan','u64'),('last','u64')]);groups=h.add(last,h.c(1));h.write(s,p,0,groups)
    n0=h.read(s,p,64);s0=h.read(s,p,72);q=h.cmp('gt',groups,h.c(1));h.branch(q,'second',[s,p,n0,s0],'classify',[s,p,n0,s0,h.c(1),h.c(0)])
    s,p,n0,s0=h.block('second',[('s','mutbuf'),('plan','u64'),('n0','u64'),('s0','u64')]);n1=h.read(s,p,80);s1=h.read(s,p,88);h.jump('classify',s,p,n0,s0,n1,s1)
    s,p,n0,s0,n1,s1=h.block('classify',[('s','mutbuf'),('plan','u64'),('n0','u64'),('s0','u64'),('n1','u64'),('s1','u64')])
    one=h.c(1);eight=h.c(8);inner=h.both(h.cmp('eq',s0,one),h.cmp('ge',n0,eight));outer=h.both(h.cmp('eq',s1,one),h.cmp('ge',n1,eight))
    scalar=h.sel(h.cmp('lt',s0,s1),h.c(2),h.c(3));kind=h.sel(inner,h.c(0),h.sel(outer,one,scalar))
    h.write(s,p,32,n0);h.write(s,p,40,n1);h.write(s,p,48,kind);h.ret(one);return h.text()

def element():
    h=H(PREFIX+'element_v1',[('s','mutbuf'),('node','u64'),('index','u64'),('plan','u64')])
    s,node,index,p=h.block('entry');count=h.read(s,p,8);q=h.cmp('lt',index,count);h.branch(q,'begin',[s,p,index],'bad',[s])
    s,p,index=h.block('begin',[('s','mutbuf'),('plan','u64'),('index','u64')]);groups=h.read(s,p);available=h.read(s,p,24);mx=h.sub(available,h.c(1));base=h.add(p,h.c(64));z=h.c(0)
    h.jump('loop',s,p,base,groups,index,mx,z,z)
    sig=[('s','mutbuf'),('plan','u64'),('base','u64'),('groups','u64'),('remaining','u64'),('max','u64'),('axis','u64'),('offset','u64')]
    s,p,base,g,rem,mx,axis,off=h.block('loop',sig);q=h.cmp('lt',axis,g);h.branch(q,'axis',[s,p,base,g,rem,mx,axis,off],'finish',[s,p,rem,off])
    s,p,base,g,rem,mx,axis,off=h.block('axis',sig);row=h.add(base,h.mul(axis,h.c(16)));size=h.read(s,row);stride=h.read(s,row,8);z=h.c(0)
    ok=h.cmp('gt',size,z);h.branch(ok,'coordinate',[s,p,base,g,rem,mx,axis,off,size,stride],'bad',[s])
    s,p,base,g,rem,mx,axis,off,size,stride=h.block('coordinate',sig+[('size','u64'),('stride','u64')]);coord=h.op('int.rem.checked',rem,size);nrem=h.op('int.div.checked',rem,size);naxis=h.add(axis,h.c(1));zero=h.c(0);skip=h.cmp('eq',coord,zero)
    h.branch(skip,'loop',[s,p,base,g,nrem,mx,naxis,off],'bound',[s,p,base,g,nrem,mx,naxis,off,coord,stride])
    s,p,base,g,rem,mx,axis,off,coord,stride=h.block('bound',sig+[('coord','u64'),('stride','u64')]);remaining=h.sub(mx,off);limit=h.op('int.div.checked',remaining,coord);ok=h.cmp('le',stride,limit);nextoff=h.add(off,h.mul(coord,stride))
    h.branch(ok,'loop',[s,p,base,g,rem,mx,axis,nextoff],'bad',[s])
    s,p,rem,off=h.block('finish',[('s','mutbuf'),('plan','u64'),('remaining','u64'),('offset','u64')]);q=h.cmp('eq',rem,h.c(0));h.branch(q,'load',[s,p,off],'bad',[s])
    s,p,off=h.block('load',[('s','mutbuf'),('plan','u64'),('offset','u64')]);data=h.read(s,p,16);address=h.add(data,h.mul(off,h.c(4)));h.ret(h.call('get4',s,address))
    s,=h.block('bad',[('s','mutbuf')]);h.ret(h.call('terror',s,h.c(9)));return h.text()

def tensor():
    h=H(PREFIX+'tensor_v1',[('s','mutbuf'),('node','u64')])
    s,n=h.block('entry');d=h.call('dptr',s,n);r=h.read(s,d);count=h.read(s,d,8);z=h.c(0);h.branch(h.cmp('eq',count,z),'scalar',[s,z],'allocate',[s,n,r,count])
    s,n,r,count=h.block('allocate',[('s','mutbuf'),('node','u64'),('rank','u64'),('count','u64')]);size=h.add(h.c(64),h.mul(r,h.c(16)));p=h.call('alloc',s,size);status=h.read(s,h.c(0));ok=h.both(h.cmp('eq',status,h.c(0)),h.cmp('ne',p,h.c(0)));h.branch(ok,'plan',[s,n,r,count,p],'zero',[])
    s,n,r,count,p=h.block('plan',[('s','mutbuf'),('node','u64'),('rank','u64'),('count','u64'),('plan','u64')]);hold=h.read(s,h.c(80));h.call(PREFIX+'initialize_v1',s,n,p);h.call(PREFIX+'sort_v1',s,p,r);h.call(PREFIX+'coalesce_v1',s,p,r);status=h.read(s,h.c(0));q=h.cmp('eq',status,h.c(0));h.branch(q,'sum',[s,n,count,p,hold],'release_bad',[s,hold])
    s,n,count,p,hold=h.block('sum',[('s','mutbuf'),('node','u64'),('count','u64'),('plan','u64'),('hold','u64')]);bits=h.call(PREFIX+'sum_v1',s,n,count,p);h.call('hold_release',s,hold);status=h.read(s,h.c(0));q=h.cmp('eq',status,h.c(0));h.branch(q,'scalar',[s,bits],'zero',[])
    s,hold=h.block('release_bad',[('s','mutbuf'),('hold','u64')]);h.call('hold_release',s,hold);h.jump('zero')
    s,bits=h.block('scalar',[('s','mutbuf'),('bits','u64')]);z=h.c(0);y=h.call('tnew',s,z,z,z);h.branch(h.cmp('ne',y,z),'store',[s,y,bits],'zero',[])
    s,y,bits=h.block('store',[('s','mutbuf'),('y','u64'),('bits','u64')]);p=h.call('dptr',s,y);data=h.read(s,p,16);h.call('put4',s,data,bits);h.ret(y)
    h.block('zero',[]);h.ret(h.c(0));return h.text()

def command():
    sig=[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('at','u64'),('floor','u64')]
    h=H(PREFIX+'command_v1',sig);r,o,s,rec,at,floor=h.block('entry');op=h.call('getr',r,rec);q=h.cmp('eq',op,h.c(63328));h.branch(q,'format',[r,o,s,rec,at],'previous',[r,o,s,rec,at,floor])
    r,o,s,rec,at,floor=h.block('previous',sig);h.ret(h.call('layernorm_command_r46_v1',r,o,s,rec,at,floor))
    nsig=sig[:-1];r,o,s,rec,at=h.block('format',nsig);version=h.call('getr',r,h.add(rec,h.c(8)));reserved=h.c(0)
    for off in [24,32,40,48,56]:reserved=h.op('bit.or',reserved,h.call('getr',r,h.add(rec,h.c(off))))
    q=h.both(h.cmp('eq',version,h.c(1)),h.cmp('eq',reserved,h.c(0)));h.branch(q,'lookup',[r,o,s,rec,at],'bad',[o,s,at])
    r,o,s,rec,at=h.block('lookup',nsig);handle=h.call('getr',r,h.add(rec,h.c(16)));node=h.call('rankn_lookup',s,handle);q=h.cmp('ne',node,h.c(0));h.branch(q,'admit',[o,s,at,node],'reply',[o,s,at,h.c(0)])
    asig=[('o','mutbuf'),('s','mutbuf'),('at','u64'),('node','u64')];o,s,at,node=h.block('admit',asig);p=h.call('dptr',s,node);rank=h.read(s,p);dtype=h.read(s,p,576);requires=h.read(s,p,32)
    q=h.both(h.both(h.cmp('ge',rank,h.c(5)),h.cmp('le',rank,h.c(64))),h.both(h.cmp('eq',dtype,h.c(0)),h.cmp('eq',requires,h.c(0))))
    h.branch(q,'forward',[o,s,at,node],'bad',[o,s,at])
    o,s,at,node=h.block('forward',asig);floor=h.read(s,h.c(8));y=h.call(PREFIX+'tensor_v1',s,node);q=h.cmp('ne',y,h.c(0));h.branch(q,'publish',[o,s,at,floor,y],'reply',[o,s,at,h.c(0)])
    o,s,at,floor,y=h.block('publish',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('floor','u64'),('y','u64')]);value=h.call('publish_tensor',s,y);done=h.call('finish_command',s,floor);z=h.c(0);value=h.sel(h.cmp('ne',done,z),value,z);h.jump('reply',o,s,at,value)
    o,s,at=h.block('bad',[('o','mutbuf'),('s','mutbuf'),('at','u64')]);h.call('terror',s,h.c(7));h.jump('reply',o,s,at,h.c(0))
    o,s,at,value=h.block('reply',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('value','u64')]);h.ret(h.call('native_softmin_protocol_reply',s,o,at,h.c(63328),value,h.c(0)));return h.text()

def main():
    a=argparse.ArgumentParser();a.add_argument('--runtime',required=True);a.add_argument('--output',required=True);a=a.parse_args()
    raw=Path(a.runtime).read_bytes();assert hashlib.sha256(raw).hexdigest()==PARENT
    s=raw.decode();ms=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\(',s,re.M));fs={m[1]:s[m.start():ms[i+1].start() if i+1<len(ms) else len(s)].strip()+'\n' for i,m in enumerate(ms)}
    assert len(fs)==4682 and '"value":63328' not in s
    names=['logical_cascade','logical_lane','logical_sum','row']
    mapping={'sum32_repeat_'+n+'_v1':PREFIX+n+'_v1' for n in names+['element']}
    new=[initialize(),sort(),coalesce(),element()];relations=[]
    for n in names:
        old=fs['sum32_repeat_'+n+'_v1'];after=old
        for x,y in mapping.items():after=after.replace(x,y)
        inverse=after
        for x,y in mapping.items():inverse=inverse.replace(y,x)
        assert inverse==old
        new.append(after);relations.append({'source':'sum32_repeat_'+n+'_v1','before':old,'after':after,'renames':mapping})
    old=fs['sum32_repeat_sum_v1'];after=old.replace('fn sum32_repeat_sum_v1(entry_s:mutbuf,entry_node:u64,entry_count:u64)', 'fn '+PREFIX+'sum_v1(entry_s:mutbuf,entry_node:u64,entry_count:u64,entry_plan:u64)').replace('block entry(entry_s:mutbuf,entry_node:u64,entry_count:u64)', 'block entry(entry_s:mutbuf,entry_node:u64,entry_count:u64,entry_plan:u64)')
    start=after.index('  rpt0:');end=after.index('  rpt7:')
    prior=after[start:end]
    fresh='''  rpt0:u64 = int.cast(entry_plan) {"mode":"wrap"}
  rankn_n0_off:u64 = const() {"value":32}
  rankn_n0_at:u64 = int.add.wrap(entry_plan,rankn_n0_off)
  rpt2:u64 = call(entry_s,rankn_n0_at) {"function":"getw"}
  rankn_n1_off:u64 = const() {"value":40}
  rankn_n1_at:u64 = int.add.wrap(entry_plan,rankn_n1_off)
  rpt4:u64 = call(entry_s,rankn_n1_at) {"function":"getw"}
  rankn_kind_off:u64 = const() {"value":48}
  rankn_kind_at:u64 = int.add.wrap(entry_plan,rankn_kind_off)
  rpt6:u64 = call(entry_s,rankn_kind_at) {"function":"getw"}
'''
    after=after[:start]+fresh+after[end:];after=after.replace('"function":"sum32_repeat_row_v1"','"function":"'+PREFIX+'row_v1"')
    inverse=after.replace(fresh,prior).replace('"function":"'+PREFIX+'row_v1"','"function":"sum32_repeat_row_v1"').replace('fn '+PREFIX+'sum_v1(entry_s:mutbuf,entry_node:u64,entry_count:u64,entry_plan:u64)','fn sum32_repeat_sum_v1(entry_s:mutbuf,entry_node:u64,entry_count:u64)').replace('block entry(entry_s:mutbuf,entry_node:u64,entry_count:u64,entry_plan:u64)','block entry(entry_s:mutbuf,entry_node:u64,entry_count:u64)')
    assert inverse==old;new.append(after);relations.append({'source':'sum32_repeat_sum_v1','before':old,'after':after,'old_geometry_prefix':prior,'new_geometry_prefix':fresh})
    new += [tensor(),command()]
    assert len(new)==11
    old=fs['command'];needle='"function":"layernorm_command_r46_v1"';assert old.count(needle)==1
    after=old.replace(needle,'"function":"'+PREFIX+'command_v1"');assert after.replace('"function":"'+PREFIX+'command_v1"',needle)==old
    patch={'schema':'heptatorch.f32-rankn-inference-sum.complete-source-patch.v1','parent_runtime':pin(raw),'scope':{'dtype':0,'rank':[5,64],'operation':'default all-elements sum','requires_grad':False,'dim':None,'keepdim':False,'protocol':[63328,1,'public_tensor_handle',0,0,0,0,0],'backward_supported':False,'not_runtime_qualified':True},'changed':[{'name':'command','before':old,'after':after}],'new_functions':[{'name':re.match(r'fn (\w+)',t)[1],'body':t,'pin':pin(t)} for t in new],'floating_body_derivations':relations,'frozen_original_bodies':{n:fs[n] for n in ['reduce','valid','valid_f32','tget','back_reduce','incoming_describe','expm1_previous_incoming_describe','layernorm_command_r46_v1','sum32_repeat_level_step_v1','rankn_lookup','rankn_descriptor_valid','rankn_checked_linear_offset','rankn_clone_common_available']},'partition':{'new_functions_unit':'layernorm_interface_r46_v1','command_unit':'scan3920v1_28','command_external_replacement':['layernorm_command_r46_v1',PREFIX+'command_v1']},'claims':{'all_prior_success_domains_source_unchanged_except_pure_new_opcode_dispatch':True,'source_gate':False,'native':False,'numerics':False,'owner_lifetime':False}}
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    b=(json.dumps(patch,indent=2,sort_keys=True)+'\n').encode();(out/'COMPLETE_PATCH.json').write_bytes(b)
    (out/'NEW_HELPERS.hepta').write_text('\n'.join(new))
    print(json.dumps({'patch':pin(b),'new_functions':len(new),'helper_bytes':sum(len(x.encode()) for x in new),'changed':['command'],'status':'GENERATED_SOURCE_ONLY'}))

if __name__=='__main__': main()
