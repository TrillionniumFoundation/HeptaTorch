#!/usr/bin/env python3
"""Emit exact two-active-axis injectivity and storage-to-logical HIA mapping."""
import argparse,hashlib,importlib.util
from pathlib import Path

ROOT=Path(__file__).resolve().parent
BASIS=ROOT.parent/'typed_leaf_layout2849_v1/generate_kernels.py'
assert hashlib.sha256(BASIS.read_bytes()).hexdigest()=='0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd'
spec=importlib.util.spec_from_file_location('original_leaf_hia_emitter',BASIS)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
fn,values=module.fn,module.values
PREFIX='interleaf2876_'

def gcd():
    e=fn(PREFIX+'gcd',['a','b']);p=e.block('start',['a','b'])
    e.jump('loop',p['a'],p['b'])
    p=e.block('loop',['a','b']);e.branch(e.compare('gt',p['b'],e.const(0)),'step',values(p,['a','b']),'done',[p['a']])
    p=e.block('step',['a','b']);r=e.op('int.rem.checked',(p['a'],p['b']));e.jump('loop',p['b'],r)
    p=e.block('done',['a']);e.ret(p['a']);return e.finish()

def inverse():
    e=fn(PREFIX+'inverse',['a','mod']);p=e.block('start',['a','mod'])
    good=e.both(e.compare('gt',p['a'],e.const(0)),e.compare('le',p['a'],e.const(536870912)),
                e.compare('gt',p['mod'],e.const(1)),e.compare('le',p['mod'],e.const(536870912)))
    e.branch(good,'prepare',values(p,['a','mod']),'no')
    p=e.block('prepare',['a','mod']);r=e.op('int.rem.checked',(p['a'],p['mod']))
    e.jump('loop',p['mod'],p['mod'],r,e.const(0),e.const(1))
    names=['mod','r0','r1','t0','t1'];p=e.block('loop',names)
    e.branch(e.compare('gt',p['r1'],e.const(0)),'step',values(p,names),'finish',[p['mod'],p['r0'],p['t0']])
    p=e.block('step',names)
    q=e.op('int.div.checked',(p['r0'],p['r1']));r2=e.op('int.rem.checked',(p['r0'],p['r1']))
    product=e.op('int.mul.wrap',(q,p['t1']));mul=e.op('int.rem.checked',(product,p['mod']))
    difference=e.op('int.sub.wrap',(p['t0'],mul))
    adjustment=e.op('int.sub.wrap',(p['mod'],e.op('int.sub.wrap',(mul,p['t0']))))
    t2=e.op('select',(e.compare('ge',p['t0'],mul),difference,adjustment))
    e.jump('loop',p['mod'],p['r1'],r2,p['t1'],t2)
    p=e.block('finish',['mod','gcd','inverse'])
    good=e.both(e.compare('eq',p['gcd'],e.const(1)),e.compare('gt',p['inverse'],e.const(0)),e.compare('lt',p['inverse'],p['mod']))
    e.branch(good,'done',[p['inverse']],'no')
    p=e.block('done',['inverse']);e.ret(p['inverse']);e.constant_return('no',0);return e.finish()

def geometry():
    e=fn(PREFIX+'geometry',['s','node']);p=e.block('start',['s','node'])
    dtype=e.call('tensor_dtype',p['s'],p['node']);rank=e.field(p['s'],p['node']);count=e.field(p['s'],p['node'],8)
    typed=e.either(e.compare('eq',dtype,e.const(5)),e.compare('eq',dtype,e.const(6)))
    good=e.both(typed,e.compare('le',rank,e.const(64)),e.compare('gt',count,e.const(0)),e.compare('le',count,e.const(262144)))
    e.branch(good,'available',[p['s'],p['node'],rank,count],'no')
    p=e.block('available',['s','node','rank','count']);available=e.call('leaflayout2849_available',p['s'],p['node'])
    good=e.both(e.compare('gt',available,e.const(0)),e.compare('le',available,e.const(536870912)))
    e.branch(good,'prepare',[*values(p,['s','node','rank','count']),available],'no')
    p=e.block('prepare',['s','node','rank','count','available'])
    shape=e.call('rankn_shape_base',p['s'],p['node']);strides=e.call('rankn_stride_base',p['s'],p['node'])
    names=['s','rank','shape','strides','count','available','axis','product','span','active','m','a','n','b']
    zero=e.const(0);one=e.const(1)
    e.jump('loop',p['s'],p['rank'],shape,strides,p['count'],p['available'],zero,one,zero,zero,zero,zero,zero,zero)
    p=e.block('loop',names)
    e.branch(e.compare('lt',p['axis'],p['rank']),'axis',values(p,names),'finish',[p['count'],p['product'],p['active'],p['m'],p['a'],p['n'],p['b']])
    p=e.block('axis',names);delta=e.op('int.mul.wrap',(p['axis'],e.const(8)))
    size=e.read(p['s'],e.op('int.add.wrap',(p['shape'],delta)))
    stride=e.read(p['s'],e.op('int.add.wrap',(p['strides'],delta)))
    limit=e.op('int.div.checked',(e.const(262144),p['product']))
    good=e.both(e.compare('gt',size,e.const(0)),e.compare('le',size,limit))
    e.branch(good,'product',values(p,names)+[size,stride],'no')
    p=e.block('product',names+['size','stride']);product=e.op('int.mul.wrap',(p['product'],p['size']))
    updated=[product if name=='product'else p[name]for name in names]
    e.branch(e.compare('gt',p['size'],e.const(1)),'active',updated+[p['size'],p['stride']],'next',updated)
    p=e.block('active',names+['size','stride'])
    extent=e.op('int.sub.wrap',(p['size'],e.const(1)))
    room=e.op('int.sub.wrap',(e.op('int.sub.wrap',(p['available'],e.const(1))),p['span']))
    limit=e.op('int.div.checked',(room,extent))
    good=e.both(e.compare('lt',p['active'],e.const(2)),e.compare('gt',p['stride'],e.const(0)),e.compare('le',p['stride'],limit))
    e.branch(good,'record',values(p,names)+[p['size'],p['stride']],'no')
    p=e.block('record',names+['size','stride'])
    extent=e.op('int.sub.wrap',(p['size'],e.const(1)))
    span=e.op('int.add.wrap',(p['span'],e.op('int.mul.wrap',(extent,p['stride']))))
    first=e.compare('eq',p['active'],e.const(0))
    m=e.op('select',(first,p['size'],p['m']));a=e.op('select',(first,p['stride'],p['a']))
    n=e.op('select',(first,p['n'],p['size']));b=e.op('select',(first,p['b'],p['stride']))
    active=e.op('int.add.wrap',(p['active'],e.const(1)))
    new=dict(p,span=span,active=active,m=m,a=a,n=n,b=b)
    e.jump('next',*values(new,names))
    p=e.block('next',names);axis=e.op('int.add.wrap',(p['axis'],e.const(1)))
    new=dict(p,axis=axis);e.jump('loop',*values(new,names))
    p=e.block('finish',['count','product','active','m','a','n','b'])
    good=e.both(e.compare('eq',p['product'],p['count']),e.compare('eq',p['active'],e.const(2)))
    e.branch(good,'periods',[p['m'],p['a'],p['n'],p['b']],'no')
    p=e.block('periods',['m','a','n','b']);g=e.call(PREFIX+'gcd',p['a'],p['b'])
    e.branch(e.compare('gt',g,e.const(0)),'unique',values(p,['m','a','n','b'])+[g],'no')
    p=e.block('unique',['m','a','n','b','g'])
    xp=e.op('int.div.checked',(p['b'],p['g']));yp=e.op('int.div.checked',(p['a'],p['g']))
    good=e.either(e.compare('le',p['m'],xp),e.compare('le',p['n'],yp))
    e.ret(e.op('select',(good,e.const(1),e.const(0))));e.constant_return('no',0);return e.finish()

def axis():
    e=fn(PREFIX+'axis',['s','node','which']);p=e.block('start',['s','node','which'])
    rank=e.field(p['s'],p['node']);shape=e.call('rankn_shape_base',p['s'],p['node'])
    good=e.both(e.compare('le',rank,e.const(64)),e.compare('lt',p['which'],e.const(2)))
    e.branch(good,'prepare',[p['s'],rank,shape,p['which']],'no')
    p=e.block('prepare',['s','rank','shape','which']);zero=e.const(0)
    e.jump('loop',*values(p,['s','rank','shape','which']),zero,zero)
    names=['s','rank','shape','which','axis','active'];p=e.block('loop',names)
    e.branch(e.compare('lt',p['axis'],p['rank']),'inspect',values(p,names),'no')
    p=e.block('inspect',names);at=e.op('int.add.wrap',(p['shape'],e.op('int.mul.wrap',(p['axis'],e.const(8)))))
    size=e.read(p['s'],at)
    e.branch(e.compare('gt',size,e.const(1)),'active',values(p,names),'next',values(p,names))
    p=e.block('active',names)
    e.branch(e.compare('eq',p['active'],p['which']),'found',[p['axis']],'advance',values(p,names))
    p=e.block('advance',names);active=e.op('int.add.wrap',(p['active'],e.const(1)))
    e.jump('next',*values(p,names[:-1]),active)
    p=e.block('next',names);axis=e.op('int.add.wrap',(p['axis'],e.const(1)))
    e.jump('loop',*values(p,names[:4]),axis,p['active'])
    p=e.block('found',['axis']);e.ret(e.op('int.add.wrap',(p['axis'],e.const(1))))
    e.constant_return('no',0);return e.finish()

def plan():
    e=fn(PREFIX+'plan',['s','base','output']);p=e.block('start',['s','base','output'])
    valid=e.call(PREFIX+'geometry',p['s'],p['base'])
    e.branch(e.compare('eq',valid,e.const(1)),'axes',values(p,['s','base','output']),'no')
    p=e.block('axes',['s','base','output'])
    first=e.call(PREFIX+'axis',p['s'],p['base'],e.const(0));second=e.call(PREFIX+'axis',p['s'],p['base'],e.const(1))
    good=e.both(e.compare('gt',first,e.const(0)),e.compare('gt',second,e.const(0)),e.compare('ne',first,second))
    e.branch(good,'fields',values(p,['s','base','output'])+[first,second],'no')
    p=e.block('fields',['s','base','output','first','second'])
    shape=e.call('rankn_shape_base',p['s'],p['base']);strides=e.call('rankn_stride_base',p['s'],p['base']);target=e.call('rankn_stride_base',p['s'],p['output'])
    ix=e.op('int.mul.wrap',(e.op('int.sub.wrap',(p['first'],e.const(1))),e.const(8)))
    iy=e.op('int.mul.wrap',(e.op('int.sub.wrap',(p['second'],e.const(1))),e.const(8)))
    def item(base,index):return e.read(p['s'],e.op('int.add.wrap',(base,index)))
    m,a,u,n,b,v=item(shape,ix),item(strides,ix),item(target,ix),item(shape,iy),item(strides,iy),item(target,iy)
    g=e.call(PREFIX+'gcd',a,b);count=e.field(p['s'],p['base'],8);outcount=e.field(p['s'],p['output'],8)
    available=e.call('leaflayout2849_available',p['s'],p['base'])
    good=e.both(e.compare('gt',g,e.const(0)),e.compare('eq',count,outcount),e.compare('gt',u,e.const(0)),e.compare('lt',u,count),e.compare('gt',v,e.const(0)),e.compare('lt',v,count))
    names=['s','m','a','u','n','b','v','g','available','count']
    e.branch(good,'orient',[p['s'],m,a,u,n,b,v,g,available,count],'no')
    p=e.block('orient',names);period=e.op('int.div.checked',(p['b'],p['g']));first=e.compare('le',p['m'],period)
    oriented={}
    for left,right in [('m','n'),('a','b'),('u','v')]:
        oriented[left]=e.op('select',(first,p[left],p[right]));oriented[right]=e.op('select',(first,p[right],p[left]))
    mod=e.op('int.div.checked',(oriented['b'],p['g']));normalized=e.op('int.div.checked',(oriented['a'],p['g']))
    inverse=e.call(PREFIX+'inverse',normalized,mod)
    good=e.both(e.compare('le',oriented['m'],mod),e.compare('gt',inverse,e.const(0)),e.compare('lt',inverse,mod))
    names2=['s','m','a','u','n','b','v','g','mod','inverse','available','count']
    now=dict(p,**oriented,mod=mod,inverse=inverse)
    e.branch(good,'allocate',values(now,names2),'no')
    p=e.block('allocate',names2);pointer=e.call('alloc',p['s'],e.const(96));zero=e.const(0)
    good=e.both(e.compare('ne',pointer,zero),e.compare('eq',e.read(p['s'],zero),zero))
    e.branch(good,'store',values(p,names2)+[pointer],'no')
    p=e.block('store',names2+['plan'])
    slots=[e.const(65),p['a'],p['m'],p['u'],p['b'],p['n'],p['v'],p['g'],p['mod'],p['inverse'],p['available'],p['count']]
    for index,value in enumerate(slots):e.write(p['s'],p['plan'],value,index*8)
    zero=e.const(0);e.branch(e.compare('eq',e.read(p['s'],zero),zero),'done',[p['plan']],'no')
    p=e.block('done',['plan']);e.ret(p['plan']);e.constant_return('no',0);return e.finish()

def decode():
    e=fn(PREFIX+'decode',['s','plan','offset','elements']);p=e.block('start',['s','plan','offset','elements'])
    slots=['tag','a','m','u','b','n','v','g','mod','inverse','available','count']
    fields={name:e.read(p['s'],p['plan'],i*8)for i,name in enumerate(slots)}
    f=dict(p,**fields)
    tests=[e.compare('eq',f['tag'],e.const(65)),e.compare('eq',f['count'],f['elements']),
        e.compare('gt',f['elements'],e.const(0)),e.compare('le',f['elements'],e.const(262144)),
        e.compare('gt',f['available'],e.const(0)),e.compare('le',f['available'],e.const(536870912)),
        e.compare('lt',f['offset'],f['available']),e.compare('gt',f['g'],e.const(0)),
        e.compare('gt',f['mod'],e.const(1)),e.compare('le',f['mod'],e.const(536870912)),
        e.compare('gt',f['inverse'],e.const(0)),e.compare('lt',f['inverse'],f['mod']),e.compare('le',f['m'],f['mod'])]
    for name in ['a','b']:
        tests.extend([e.compare('gt',f[name],e.const(0)),e.compare('lt',f[name],f['available']),e.compare('le',f['g'],f[name])])
    for name in ['m','n']:
        tests.extend([e.compare('gt',f[name],e.const(1)),e.compare('le',f[name],e.const(262144))])
    for name in ['u','v']:
        tests.extend([e.compare('gt',f[name],e.const(0)),e.compare('lt',f[name],f['elements'])])
    names=['offset','elements','a','m','u','b','n','v','g','mod','inverse']
    e.branch(e.both(*tests),'divisibility',values(f,names),'no')
    p=e.block('divisibility',names)
    quotient_a=e.op('int.div.checked',(p['a'],p['g']));quotient_b=e.op('int.div.checked',(p['b'],p['g']))
    remainder_a=e.op('int.rem.checked',(p['a'],p['g']));remainder_b=e.op('int.rem.checked',(p['b'],p['g']))
    remainder_p=e.op('int.rem.checked',(p['offset'],p['g']))
    identity=e.op('int.rem.checked',(e.op('int.mul.wrap',(quotient_a,p['inverse'])),p['mod']))
    product=e.op('int.mul.wrap',(p['m'],p['n']))
    good=e.both(e.compare('eq',remainder_a,e.const(0)),e.compare('eq',remainder_b,e.const(0)),
                e.compare('eq',remainder_p,e.const(0)),e.compare('eq',quotient_b,p['mod']),
                e.compare('eq',identity,e.const(1)),e.compare('eq',product,p['elements']))
    e.branch(good,'coordinate',values(p,names),'no')
    p=e.block('coordinate',names)
    quotient=e.op('int.div.checked',(p['offset'],p['g']));x=e.op('int.rem.checked',(e.op('int.mul.wrap',(quotient,p['inverse'])),p['mod']))
    at=e.op('int.mul.wrap',(x,p['a']))
    good=e.both(e.compare('lt',x,p['m']),e.compare('le',at,p['offset']))
    e.branch(good,'remainder',values(p,names)+[x,at],'no')
    p=e.block('remainder',names+['x','at']);remaining=e.op('int.sub.wrap',(p['offset'],p['at']))
    rem=e.op('int.rem.checked',(remaining,p['b']));y=e.op('int.div.checked',(remaining,p['b']))
    good=e.both(e.compare('eq',rem,e.const(0)),e.compare('lt',y,p['n']))
    e.branch(good,'destination',[p['elements'],p['x'],p['u'],y,p['v']],'no')
    p=e.block('destination',['elements','x','u','y','v'])
    destination=e.op('int.add.wrap',(e.op('int.mul.wrap',(p['x'],p['u'])),e.op('int.mul.wrap',(p['y'],p['v']))))
    e.branch(e.compare('lt',destination,p['elements']),'done',[destination],'no')
    p=e.block('done',['destination']);e.ret(e.op('int.add.wrap',(p['destination'],e.const(1))))
    e.constant_return('no',0);return e.finish()

def wrappers():
    result=[]
    e=fn('leaflayout2849_geometry',['s','node']);p=e.block('start',['s','node'])
    old=e.call(PREFIX+'previous_geometry',p['s'],p['node'])
    e.branch(e.compare('eq',old,e.const(1)),'yes',[],'extra',values(p,['s','node']))
    p=e.block('extra',['s','node']);e.ret(e.call(PREFIX+'geometry',p['s'],p['node']))
    e.constant_return('yes',1);result.append(e.finish())
    e=fn('leaflayout2849_plan',['s','base','output']);p=e.block('start',['s','base','output'])
    old=e.call(PREFIX+'previous_geometry',p['s'],p['base'])
    e.branch(e.compare('eq',old,e.const(1)),'original',values(p,['s','base','output']),'extra',values(p,['s','base','output']))
    p=e.block('original',['s','base','output']);e.ret(e.call(PREFIX+'previous_plan',*values(p,['s','base','output'])))
    p=e.block('extra',['s','base','output']);e.ret(e.call(PREFIX+'plan',*values(p,['s','base','output'])));result.append(e.finish())
    e=fn('leaflayout2849_decode',['s','plan','offset','elements']);p=e.block('start',['s','plan','offset','elements'])
    marker=e.read(p['s'],p['plan']);names=['s','plan','offset','elements']
    e.branch(e.compare('eq',marker,e.const(65)),'extra',values(p,names),'original',values(p,names))
    p=e.block('extra',names);e.ret(e.call(PREFIX+'decode',*values(p,names)))
    p=e.block('original',names);e.ret(e.call(PREFIX+'previous_decode',*values(p,names)));result.append(e.finish())
    return result

def main():
    bodies=[gcd(),inverse(),geometry(),axis(),plan(),decode(),*wrappers()]
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',type=Path,required=True)
    output=parser.parse_args().output;output.mkdir(parents=True,exist_ok=False)
    raw=''.join(bodies).encode('ascii');(output/'kernels.hepta').write_bytes(raw)
    print(len(bodies),len(raw),hashlib.sha256(raw).hexdigest())
if __name__=='__main__':main()
