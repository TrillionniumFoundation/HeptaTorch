#!/usr/bin/env python3
"""Emit exact allocation-free typed-leaf admission; table decoding stays in the parent."""
import hashlib,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=HERE/'basis-hia-emitter.py'
assert hashlib.sha256(BASIS.read_bytes()).hexdigest()=='0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd'
spec=importlib.util.spec_from_file_location('leafpure_exact_original_emitter',BASIS)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
fn,values=mod.fn,mod.values
PREFIX='leafpure2925_'
CAP=262144
AVAILABLE=536870912
DIFFERENCES=43046721
PUBLIC=['leafmap2912_geometry']
HELPERS=[PREFIX+x for x in ['radices','difference','unique']]

def add(e,a,b):return e.op('int.add.wrap',(a,b))
def sub(e,a,b):return e.op('int.sub.wrap',(a,b))
def mul(e,a,b):return e.op('int.mul.wrap',(a,b))
def div(e,a,b):return e.op('int.div.checked',(a,b))
def rem(e,a,b):return e.op('int.rem.checked',(a,b))
def healthy(e,s):return e.compare('eq',e.read(s,e.const(0)),e.const(0))
def yesno(e,value):return e.op('select',(value,e.const(1),e.const(0)))
def excluded(e,axis,mask):
    # Axis identifiers are one-based and fit seven bits, including rank64.
    first=rem(e,mask,e.const(128));second=div(e,mask,e.const(128))
    item=add(e,axis,e.const(1))
    return e.either(e.compare('eq',item,first),e.compare('eq',item,second))

def radices():
    e=fn(PREFIX+'radices',['s','rank','shape','mask']);p=e.block('start',['s','rank','shape','mask'])
    first=rem(e,p['mask'],e.const(128));second=div(e,p['mask'],e.const(128))
    good=e.both(e.compare('gt',p['rank'],e.const(0)),e.compare('le',p['rank'],e.const(64)),
                e.compare('gt',first,e.const(0)),e.compare('le',first,p['rank']),
                e.compare('gt',second,e.const(0)),e.compare('le',second,p['rank']),
                e.compare('ne',first,second),healthy(e,p['s']))
    core=['s','rank','shape','mask'];names=core+['axis','product']
    e.branch(good,'loop',values(p,core)+[e.const(0),e.const(1)],'no')
    p=e.block('loop',names)
    e.branch(e.compare('lt',p['axis'],p['rank']),'choose',values(p,names),'finish',[p['s'],p['product']])
    p=e.block('choose',names)
    e.branch(excluded(e,p['axis'],p['mask']),'next',values(p,names),'read',values(p,names))
    p=e.block('read',names);size=e.read(p['s'],add(e,p['shape'],mul(e,p['axis'],e.const(8))))
    good=e.both(e.compare('gt',size,e.const(0)),e.compare('le',size,e.const(CAP)))
    e.branch(good,'size',values(p,names)+[size],'no')
    p=e.block('size',names+['size'])
    e.branch(e.compare('gt',p['size'],e.const(1)),'active',values(p,names)+[p['size']],'next',values(p,names))
    p=e.block('active',names+['size']);radix=sub(e,mul(e,p['size'],e.const(2)),e.const(1))
    limit=div(e,e.const(DIFFERENCES),p['product'])
    e.branch(e.compare('le',radix,limit),'extend',values(p,names)+[radix],'no')
    p=e.block('extend',names+['radix']);now=dict(p,product=mul(e,p['product'],p['radix']))
    e.jump('next',*values(now,names))
    p=e.block('next',names);now=dict(p,axis=add(e,p['axis'],e.const(1)));e.jump('loop',*values(now,names))
    p=e.block('finish',['s','product'])
    good=e.both(healthy(e,p['s']),e.compare('eq',rem(e,p['product'],e.const(2)),e.const(1)))
    e.ret(e.op('select',(good,p['product'],e.const(0))));e.constant_return('no',0)
    return e.finish()

def difference():
    # Decode a difference index with descriptor reads only. Return abs(sum)+1.
    # The biased positive sum is <2*fullspan, not <fullspan.
    args=['s','rank','shape','strides','mask','code'];e=fn(PREFIX+'difference',args);p=e.block('start',args)
    core=['s','rank','shape','strides','mask'];names=core+['axis','quotient','positive','span']
    e.jump('loop',*values(p,core),e.const(0),p['code'],e.const(0),e.const(0))
    p=e.block('loop',names)
    e.branch(e.compare('lt',p['axis'],p['rank']),'choose',values(p,names),'finish',[p['s'],p['quotient'],p['positive'],p['span']])
    p=e.block('choose',names)
    e.branch(excluded(e,p['axis'],p['mask']),'next',values(p,names),'read',values(p,names))
    p=e.block('read',names);delta=mul(e,p['axis'],e.const(8))
    size=e.read(p['s'],add(e,p['shape'],delta));stride=e.read(p['s'],add(e,p['strides'],delta))
    good=e.both(e.compare('gt',size,e.const(0)),e.compare('le',size,e.const(CAP)))
    e.branch(good,'size',values(p,names)+[size,stride],'no')
    p=e.block('size',names+['size','stride'])
    e.branch(e.compare('gt',p['size'],e.const(1)),'active',values(p,names)+[p['size'],p['stride']],'next',values(p,names))
    p=e.block('active',names+['size','stride'])
    extent=sub(e,p['size'],e.const(1));room=sub(e,e.const(AVAILABLE-1),p['span'])
    limit=div(e,room,extent)
    good=e.both(e.compare('gt',p['stride'],e.const(0)),e.compare('le',p['stride'],limit))
    e.branch(good,'digit',values(p,names)+[p['size'],p['stride']],'no')
    p=e.block('digit',names+['size','stride']);radix=sub(e,mul(e,p['size'],e.const(2)),e.const(1))
    digit=rem(e,p['quotient'],radix);quotient=div(e,p['quotient'],radix)
    positive=add(e,p['positive'],mul(e,digit,p['stride']))
    span=add(e,p['span'],mul(e,sub(e,p['size'],e.const(1)),p['stride']))
    now=dict(p,quotient=quotient,positive=positive,span=span);e.jump('next',*values(now,names))
    p=e.block('next',names);now=dict(p,axis=add(e,p['axis'],e.const(1)));e.jump('loop',*values(now,names))
    p=e.block('finish',['s','quotient','positive','span'])
    good=e.both(e.compare('eq',p['quotient'],e.const(0)),healthy(e,p['s']))
    e.branch(good,'sign',[p['positive'],p['span']],'no')
    p=e.block('sign',['positive','span'])
    e.branch(e.compare('ge',p['positive'],p['span']),'positive',values(p,['positive','span']),'negative',values(p,['positive','span']))
    p=e.block('positive',['positive','span']);e.ret(add(e,sub(e,p['positive'],p['span']),e.const(1)))
    p=e.block('negative',['positive','span']);e.ret(add(e,sub(e,p['span'],p['positive']),e.const(1)))
    e.constant_return('no',0);return e.finish()

def unique():
    # Pair itself is already injective and oriented m<=b/g. Each index above
    # the odd-radix centre represents exactly one nonzero difference pair.
    core=['s','rank','shape','strides','mask','m','a','n','b','g','mod','inverse','pairspan','D']
    e=fn(PREFIX+'unique',core);p=e.block('start',core)
    good=e.both(e.compare('gt',p['D'],e.const(0)),e.compare('le',p['D'],e.const(DIFFERENCES)),
                e.compare('eq',rem(e,p['D'],e.const(2)),e.const(1)),healthy(e,p['s']))
    first=add(e,div(e,sub(e,p['D'],e.const(1)),e.const(2)),e.const(1))
    names=core+['index'];e.branch(good,'loop',values(p,core)+[first],'no')
    p=e.block('loop',names)
    e.branch(e.compare('lt',p['index'],p['D']),'difference',values(p,names),'done',[p['s']])
    p=e.block('difference',names)
    encoded=e.call(PREFIX+'difference',*values(p,['s','rank','shape','strides','mask','index']))
    e.branch(e.compare('gt',encoded,e.const(0)),'collision',values(p,names)+[encoded],'no')
    p=e.block('collision',names+['encoded'])
    T=add(e,p['pairspan'],sub(e,p['encoded'],e.const(1)))
    collision=e.call('quadleaf2895_pair_collision',T,*values(p,['a','m','b','n','g','mod','inverse']))
    good=e.both(e.compare('eq',collision,e.const(0)),e.compare('lt',T,e.const(AVAILABLE)),healthy(e,p['s']))
    now=dict(p,index=add(e,p['index'],e.const(1)));e.branch(good,'loop',values(now,names),'no')
    p=e.block('done',['s']);e.ret(yesno(e,healthy(e,p['s'])));e.constant_return('no',0)
    return e.finish()

def geometry():
    e=fn(PUBLIC[0],['s','node']);p=e.block('start',['s','node'])
    encoded=e.call('leafmap2912_domain',p['s'],p['node'])
    e.branch(e.compare('gt',encoded,e.const(0)),'prepare',values(p,['s','node'])+[encoded],'no')
    p=e.block('prepare',['s','node','encoded'])
    rank=e.field(p['s'],p['node']);shape=e.call('rankn_shape_base',p['s'],p['node']);strides=e.call('rankn_stride_base',p['s'],p['node'])
    names=['s','rank','shape','strides','axis','m','a','ia','n','b','ib','span']
    e.jump('loop',p['s'],rank,shape,strides,e.const(0),e.const(1),e.const(0),e.const(64),e.const(1),e.const(0),e.const(64),sub(e,p['encoded'],e.const(1)))
    p=e.block('loop',names)
    finish=['s','rank','shape','strides','m','a','ia','n','b','ib','span']
    e.branch(e.compare('lt',p['axis'],p['rank']),'read',values(p,names),'pair',values(p,finish))
    p=e.block('read',names);delta=mul(e,p['axis'],e.const(8))
    size=e.read(p['s'],add(e,p['shape'],delta));stride=e.read(p['s'],add(e,p['strides'],delta))
    e.branch(e.compare('gt',size,e.const(1)),'largest',values(p,names)+[size,stride],'next',values(p,names))
    p=e.block('largest',names+['size','stride'])
    e.branch(e.compare('gt',p['size'],p['m']),'new_first',values(p,names)+[p['size'],p['stride']],'second',values(p,names)+[p['size'],p['stride']])
    p=e.block('new_first',names+['size','stride'])
    now=dict(p,m=p['size'],a=p['stride'],ia=p['axis'],n=p['m'],b=p['a'],ib=p['ia']);e.jump('next',*values(now,names))
    p=e.block('second',names+['size','stride'])
    now=dict(p,n=p['size'],b=p['stride'],ib=p['axis'])
    e.branch(e.compare('gt',p['size'],p['n']),'next',values(now,names),'next',values(p,names))
    p=e.block('next',names);now=dict(p,axis=add(e,p['axis'],e.const(1)));e.jump('loop',*values(now,names))
    p=e.block('pair',finish)
    e.branch(e.compare('gt',p['n'],e.const(1)),'gcd',values(p,finish),'done',[p['s']])
    p=e.block('gcd',finish);g=e.call('interleaf2876_gcd',p['a'],p['b'])
    e.branch(e.compare('gt',g,e.const(0)),'orient',values(p,finish)+[g],'no')
    p=e.block('orient',finish+['g'])
    A=div(e,p['a'],p['g']);B=div(e,p['b'],p['g'])
    mask=add(e,add(e,p['ia'],e.const(1)),mul(e,add(e,p['ib'],e.const(1)),e.const(128)))
    core=['s','rank','shape','strides','mask','m','a','n','b','g','mod','span']
    now=dict(p,mask=mask,mod=B)
    e.branch(e.compare('le',p['m'],B),'inverse',values(now,core),'swap',values(p,finish)+[p['g'],A,mask])
    swapnames=finish+['g','A','mask'];p=e.block('swap',swapnames)
    now=dict(p,m=p['n'],a=p['b'],n=p['m'],b=p['a'],mod=p['A'])
    e.branch(e.compare('le',p['n'],p['A']),'inverse',values(now,core),'no')
    p=e.block('inverse',core)
    inverse=e.call('interleaf2876_inverse',div(e,p['a'],p['g']),p['mod'])
    D=e.call(PREFIX+'radices',*values(p,['s','rank','shape','mask']))
    pairspan=add(e,mul(e,sub(e,p['m'],e.const(1)),p['a']),mul(e,sub(e,p['n'],e.const(1)),p['b']))
    good=e.both(e.compare('ge',p['mod'],e.const(2)),e.compare('gt',inverse,e.const(0)),
                e.compare('lt',inverse,p['mod']),e.compare('gt',D,e.const(0)),e.compare('le',pairspan,p['span']),healthy(e,p['s']))
    unique_args=['s','rank','shape','strides','mask','m','a','n','b','g','mod','inverse','pairspan','D']
    now=dict(p,inverse=inverse,pairspan=pairspan,D=D)
    e.branch(good,'check',values(now,unique_args),'no')
    p=e.block('check',unique_args);e.ret(e.call(PREFIX+'unique',*values(p,unique_args)))
    p=e.block('done',['s']);e.ret(yesno(e,healthy(e,p['s'])));e.constant_return('no',0)
    return e.finish()

def emit():
    return ''.join([radices(),difference(),unique(),geometry()]).encode('ascii')
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_bytes(emit())
