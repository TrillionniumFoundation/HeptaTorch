#!/usr/bin/env python3
"""Emit exact bounded three-active-axis injectivity and physical-address decode."""
import hashlib,importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASIS=HERE/'basis-hia-emitter.py'
assert hashlib.sha256(BASIS.read_bytes()).hexdigest()=='0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd'
spec=importlib.util.spec_from_file_location('complete_original_leaf_hia_emitter',BASIS)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
fn,values=module.fn,module.values
PREFIX='trileaf2885_'
CAP=262144
AVAILABLE=536870912

def minimum_third(e,p,weights=False):
    p=dict(p)
    pairs=[('m','k'),('a','c')]+([('u','w')]if weights else[])
    choose=e.compare('lt',p['m'],p['k']);old=dict(p)
    for left,right in pairs:
        p[left]=e.op('select',(choose,old[right],old[left]));p[right]=e.op('select',(choose,old[left],old[right]))
    pairs=[('n','k'),('b','c')]+([('v','w')]if weights else[])
    choose=e.compare('lt',p['n'],p['k']);old=dict(p)
    for left,right in pairs:
        p[left]=e.op('select',(choose,old[right],old[left]));p[right]=e.op('select',(choose,old[left],old[right]))
    return p

def pair_orient(e,p,weights=False):
    period=e.op('int.div.checked',(p['b'],p['g']));choose=e.compare('le',p['m'],period)
    out=dict(p)
    for left,right in [('m','n'),('a','b')]+([('u','v')]if weights else[]):
        out[left]=e.op('select',(choose,p[left],p[right]));out[right]=e.op('select',(choose,p[right],p[left]))
    return out

def unique():
    original=['m','a','n','b','k','c']
    e=fn(PREFIX+'unique',original);p=e.block('start',original)
    tests=[]
    for name in ['m','n','k']:tests += [e.compare('ge',p[name],e.const(2)),e.compare('le',p[name],e.const(CAP))]
    for name in ['a','b','c']:tests += [e.compare('gt',p[name],e.const(0)),e.compare('lt',p[name],e.const(AVAILABLE))]
    e.branch(e.both(*tests),'bounds',values(p,original),'no')
    p=e.block('bounds',original)
    count=e.op('int.mul.wrap',(e.op('int.mul.wrap',(p['m'],p['n'])),p['k']))
    parts=[e.op('int.mul.wrap',(e.op('int.sub.wrap',(p[n],e.const(1))),p[s]))for n,s in [('m','a'),('n','b'),('k','c')]]
    span=e.op('int.add.wrap',(e.op('int.add.wrap',(parts[0],parts[1])),parts[2]))
    e.branch(e.both(e.compare('le',count,e.const(CAP)),e.compare('lt',span,e.const(AVAILABLE))),'minimum',values(p,original),'no')
    p=minimum_third(e,e.block('minimum',original))
    g=e.call('interleaf2876_gcd',p['a'],p['b'])
    names=original+['g']
    e.branch(e.both(e.compare('gt',g,e.const(0)),e.compare('le',p['k'],e.const(64))),'pair',values(p,original)+[g],'no')
    p=e.block('pair',names)
    pa=e.op('int.div.checked',(p['b'],p['g']));pb=e.op('int.div.checked',(p['a'],p['g']))
    good=e.either(e.compare('le',p['m'],pa),e.compare('le',p['n'],pb))
    e.branch(good,'orient',values(p,names),'no')
    p=pair_orient(e,e.block('orient',names))
    mod=e.op('int.div.checked',(p['b'],p['g']));normalized=e.op('int.div.checked',(p['a'],p['g']))
    inverse=e.call('interleaf2876_inverse',normalized,mod)
    good=e.both(e.compare('ge',mod,e.const(2)),e.compare('le',p['m'],mod),e.compare('gt',inverse,e.const(0)),e.compare('lt',inverse,mod))
    prepare=['m','a','n','b','k','c','g','mod','inverse']
    e.branch(good,'prepare',values(dict(p,mod=mod,inverse=inverse),prepare),'no')
    p=e.block('prepare',prepare)
    M=e.op('int.sub.wrap',(p['m'],e.const(1)));N=e.op('int.sub.wrap',(p['n'],e.const(1)))
    abase=e.op('int.mul.wrap',(M,p['a']));bbase=e.op('int.mul.wrap',(N,p['b']))
    base=e.op('int.add.wrap',(abase,bbase));twom=e.op('int.mul.wrap',(e.const(2),M));twonb=e.op('int.mul.wrap',(e.const(2),bbase))
    loop=['a','c','k','g','mod','inverse','base','twom','twonb','d']
    e.jump('loop',p['a'],p['c'],p['k'],p['g'],p['mod'],p['inverse'],base,twom,twonb,e.const(1))
    p=e.block('loop',loop);e.branch(e.compare('lt',p['d'],p['k']),'target',values(p,loop),'yes')
    p=e.block('target',loop)
    T=e.op('int.add.wrap',(p['base'],e.op('int.mul.wrap',(p['c'],p['d']))))
    remainder=e.op('int.rem.checked',(T,p['g']))
    e.branch(e.compare('eq',remainder,e.const(0)),'lower',values(p,loop)+[T],'next',values(p,loop))
    p=e.block('lower',loop+['T'])
    e.branch(e.compare('le',p['T'],p['twonb']),'lower_zero',values(p,loop+['T']),'lower_positive',values(p,loop+['T']))
    p=e.block('lower_zero',loop+['T']);e.jump('interval',*values(p,loop+['T']),e.const(0))
    p=e.block('lower_positive',loop+['T'])
    difference=e.op('int.sub.wrap',(p['T'],p['twonb']))
    numerator=e.op('int.add.wrap',(difference,e.op('int.sub.wrap',(p['a'],e.const(1)))))
    lower=e.op('int.div.checked',(numerator,p['a']))
    e.jump('interval',*values(p,loop+['T']),lower)
    p=e.block('interval',loop+['T','L'])
    quotient=e.op('int.div.checked',(p['T'],p['a']))
    U=e.op('select',(e.compare('lt',p['twom'],quotient),p['twom'],quotient))
    e.branch(e.compare('le',p['L'],U),'residue',values(p,loop+['T','L'])+[U],'next',values(p,loop))
    p=e.block('residue',loop+['T','L','U'])
    target=e.op('int.div.checked',(p['T'],p['g']))
    residue=e.op('int.rem.checked',(e.op('int.mul.wrap',(target,p['inverse'])),p['mod']))
    lmod=e.op('int.rem.checked',(p['L'],p['mod']))
    shift=e.op('int.rem.checked',(e.op('int.sub.wrap',(e.op('int.add.wrap',(residue,p['mod'])),lmod)),p['mod']))
    first=e.op('int.add.wrap',(p['L'],shift))
    e.branch(e.compare('le',first,p['U']),'no',[],'next',values(p,loop))
    p=e.block('next',loop);e.jump('loop',*values(p,loop[:-1]),e.op('int.add.wrap',(p['d'],e.const(1))))
    e.constant_return('yes',1);e.constant_return('no',0);return e.finish()

def geometry():
    e=fn(PREFIX+'geometry',['s','node']);p=e.block('start',['s','node'])
    dtype=e.call('tensor_dtype',p['s'],p['node']);rank=e.field(p['s'],p['node']);count=e.field(p['s'],p['node'],8)
    typed=e.either(e.compare('eq',dtype,e.const(5)),e.compare('eq',dtype,e.const(6)))
    good=e.both(typed,e.compare('le',rank,e.const(64)),e.compare('gt',count,e.const(0)),e.compare('le',count,e.const(CAP)))
    e.branch(good,'available',[p['s'],p['node'],rank,count],'no')
    p=e.block('available',['s','node','rank','count']);available=e.call('leaflayout2849_available',p['s'],p['node'])
    e.branch(e.both(e.compare('gt',available,e.const(0)),e.compare('le',available,e.const(AVAILABLE))),'prepare',values(p,['s','node','rank','count'])+[available],'no')
    p=e.block('prepare',['s','node','rank','count','available'])
    shape=e.call('rankn_shape_base',p['s'],p['node']);strides=e.call('rankn_stride_base',p['s'],p['node'])
    names=['s','rank','shape','strides','count','available','axis','product','span','active','m','a','n','b','k','c']
    z=e.const(0)
    e.jump('loop',p['s'],p['rank'],shape,strides,p['count'],p['available'],z,e.const(1),z,z,z,z,z,z,z,z)
    p=e.block('loop',names)
    e.branch(e.compare('lt',p['axis'],p['rank']),'axis',values(p,names),'finish',values(p,['count','product','active','m','a','n','b','k','c']))
    p=e.block('axis',names);delta=e.op('int.mul.wrap',(p['axis'],e.const(8)))
    size=e.read(p['s'],e.op('int.add.wrap',(p['shape'],delta)));stride=e.read(p['s'],e.op('int.add.wrap',(p['strides'],delta)))
    limit=e.op('int.div.checked',(e.const(CAP),p['product']))
    e.branch(e.both(e.compare('gt',size,e.const(0)),e.compare('le',size,limit)),'product',values(p,names)+[size,stride],'no')
    p=e.block('product',names+['size','stride']);product=e.op('int.mul.wrap',(p['product'],p['size']))
    now=dict(p,product=product)
    e.branch(e.compare('gt',p['size'],e.const(1)),'active',values(now,names+['size','stride']),'next',values(now,names))
    p=e.block('active',names+['size','stride'])
    extent=e.op('int.sub.wrap',(p['size'],e.const(1)));room=e.op('int.sub.wrap',(e.op('int.sub.wrap',(p['available'],e.const(1))),p['span']))
    limit=e.op('int.div.checked',(room,extent))
    e.branch(e.both(e.compare('lt',p['active'],e.const(3)),e.compare('gt',p['stride'],e.const(0)),e.compare('le',p['stride'],limit)),'record',values(p,names+['size','stride']),'no')
    p=e.block('record',names+['size','stride']);now=dict(p)
    for number,n,s in [(0,'m','a'),(1,'n','b'),(2,'k','c')]:
        choose=e.compare('eq',p['active'],e.const(number))
        now[n]=e.op('select',(choose,p['size'],p[n]));now[s]=e.op('select',(choose,p['stride'],p[s]))
    extent=e.op('int.sub.wrap',(p['size'],e.const(1)))
    now['span']=e.op('int.add.wrap',(p['span'],e.op('int.mul.wrap',(extent,p['stride']))))
    now['active']=e.op('int.add.wrap',(p['active'],e.const(1)));e.jump('next',*values(now,names))
    p=e.block('next',names);now=dict(p,axis=e.op('int.add.wrap',(p['axis'],e.const(1))));e.jump('loop',*values(now,names))
    p=e.block('finish',['count','product','active','m','a','n','b','k','c'])
    e.branch(e.both(e.compare('eq',p['count'],p['product']),e.compare('eq',p['active'],e.const(3))),'unique',values(p,['m','a','n','b','k','c']),'no')
    p=e.block('unique',['m','a','n','b','k','c']);e.ret(e.call(PREFIX+'unique',*values(p,['m','a','n','b','k','c'])))
    e.constant_return('no',0);return e.finish()

def axis():
    e=fn(PREFIX+'axis',['s','node','which']);p=e.block('start',['s','node','which'])
    rank=e.field(p['s'],p['node']);shape=e.call('rankn_shape_base',p['s'],p['node'])
    e.branch(e.both(e.compare('le',rank,e.const(64)),e.compare('lt',p['which'],e.const(3))),'prepare',[p['s'],rank,shape,p['which']],'no')
    p=e.block('prepare',['s','rank','shape','which']);z=e.const(0);e.jump('loop',*values(p,['s','rank','shape','which']),z,z)
    names=['s','rank','shape','which','axis','active'];p=e.block('loop',names)
    e.branch(e.compare('lt',p['axis'],p['rank']),'inspect',values(p,names),'no')
    p=e.block('inspect',names);at=e.op('int.add.wrap',(p['shape'],e.op('int.mul.wrap',(p['axis'],e.const(8)))))
    size=e.read(p['s'],at);e.branch(e.compare('gt',size,e.const(1)),'active',values(p,names),'next',values(p,names))
    p=e.block('active',names);e.branch(e.compare('eq',p['active'],p['which']),'found',[p['axis']],'advance',values(p,names))
    p=e.block('advance',names);e.jump('next',*values(p,names[:-1]),e.op('int.add.wrap',(p['active'],e.const(1))))
    p=e.block('next',names);e.jump('loop',*values(p,names[:4]),e.op('int.add.wrap',(p['axis'],e.const(1))),p['active'])
    p=e.block('found',['axis']);e.ret(e.op('int.add.wrap',(p['axis'],e.const(1))));e.constant_return('no',0);return e.finish()

def plan():
    e=fn(PREFIX+'plan',['s','base','output']);p=e.block('start',['s','base','output'])
    valid=e.call(PREFIX+'geometry',p['s'],p['base']);e.branch(e.compare('eq',valid,e.const(1)),'axes',values(p,['s','base','output']),'no')
    p=e.block('axes',['s','base','output'])
    axes=[e.call(PREFIX+'axis',p['s'],p['base'],e.const(i))for i in range(3)]
    tests=[e.compare('gt',axis,e.const(0))for axis in axes]+[e.compare('ne',axes[a],axes[b])for a,b in [(0,1),(0,2),(1,2)]]
    e.branch(e.both(*tests),'fields',values(p,['s','base','output'])+axes,'no')
    p=e.block('fields',['s','base','output','first','second','third'])
    shape=e.call('rankn_shape_base',p['s'],p['base']);strides=e.call('rankn_stride_base',p['s'],p['base']);target=e.call('rankn_stride_base',p['s'],p['output'])
    f=dict(s=p['s'])
    for axis,n,a,u in [('first','m','a','u'),('second','n','b','v'),('third','k','c','w')]:
        index=e.op('int.mul.wrap',(e.op('int.sub.wrap',(p[axis],e.const(1))),e.const(8)))
        for key,base in [(n,shape),(a,strides),(u,target)]:f[key]=e.read(p['s'],e.op('int.add.wrap',(base,index)))
    count=e.field(p['s'],p['base'],8);outcount=e.field(p['s'],p['output'],8);available=e.call('leaflayout2849_available',p['s'],p['base'])
    f.update(count=count,available=available)
    tests=[e.compare('eq',count,outcount)]
    for name in ['u','v','w']:tests += [e.compare('gt',f[name],e.const(0)),e.compare('lt',f[name],count)]
    names=['s','m','a','u','n','b','v','k','c','w','available','count']
    e.branch(e.both(*tests),'minimum',values(f,names),'no')
    p=minimum_third(e,e.block('minimum',names),weights=True);g=e.call('interleaf2876_gcd',p['a'],p['b'])
    e.branch(e.both(e.compare('gt',g,e.const(0)),e.compare('le',p['k'],e.const(64))),'orient',values(p,names)+[g],'no')
    p=pair_orient(e,e.block('orient',names+['g']),weights=True)
    mod=e.op('int.div.checked',(p['b'],p['g']));normalized=e.op('int.div.checked',(p['a'],p['g']));inverse=e.call('interleaf2876_inverse',normalized,mod)
    good=e.both(e.compare('ge',mod,e.const(2)),e.compare('le',p['m'],mod),e.compare('gt',inverse,e.const(0)),e.compare('lt',inverse,mod))
    names2=['s','a','m','u','b','n','v','c','k','w','g','mod','inverse','available','count']
    e.branch(good,'allocate',values(dict(p,mod=mod,inverse=inverse),names2),'no')
    p=e.block('allocate',names2);pointer=e.call('alloc',p['s'],e.const(128));z=e.const(0)
    e.branch(e.both(e.compare('ne',pointer,z),e.compare('eq',e.read(p['s'],z),z)),'store',values(p,names2)+[pointer],'no')
    p=e.block('store',names2+['plan'])
    slots=[e.const(66),*values(p,names2[1:]),e.const(0)]
    assert len(slots)==16
    for i,value in enumerate(slots):e.write(p['s'],p['plan'],value,i*8)
    z=e.const(0);e.branch(e.compare('eq',e.read(p['s'],z),z),'done',[p['plan']],'no')
    p=e.block('done',['plan']);e.ret(p['plan']);e.constant_return('no',0);return e.finish()

def pair_decode():
    names=['offset','a','m','u','b','n','v','g','mod','inverse','elements']
    e=fn(PREFIX+'pair_decode',names);p=e.block('start',names)
    tests=[e.compare('lt',p['offset'],e.const(AVAILABLE)),e.compare('gt',p['g'],e.const(0)),e.compare('ge',p['mod'],e.const(2)),e.compare('le',p['mod'],e.const(AVAILABLE)),e.compare('gt',p['inverse'],e.const(0)),e.compare('lt',p['inverse'],p['mod']),e.compare('gt',p['elements'],e.const(0)),e.compare('le',p['elements'],e.const(CAP)),e.compare('le',p['m'],p['mod'])]
    for name in ['a','b']:tests += [e.compare('gt',p[name],e.const(0)),e.compare('lt',p[name],e.const(AVAILABLE))]
    for name in ['m','n']:tests += [e.compare('ge',p[name],e.const(2)),e.compare('le',p[name],e.const(CAP))]
    for name in ['u','v']:tests += [e.compare('gt',p[name],e.const(0)),e.compare('lt',p[name],p['elements'])]
    e.branch(e.both(*tests),'divisibility',values(p,names),'no')
    p=e.block('divisibility',names);rem=e.op('int.rem.checked',(p['offset'],p['g']))
    e.branch(e.compare('eq',rem,e.const(0)),'coordinate',values(p,names),'no')
    p=e.block('coordinate',names);quotient=e.op('int.div.checked',(p['offset'],p['g']))
    x=e.op('int.rem.checked',(e.op('int.mul.wrap',(quotient,p['inverse'])),p['mod']));at=e.op('int.mul.wrap',(x,p['a']))
    e.branch(e.both(e.compare('lt',x,p['m']),e.compare('le',at,p['offset'])),'remainder',values(p,names)+[x,at],'no')
    p=e.block('remainder',names+['x','at']);remaining=e.op('int.sub.wrap',(p['offset'],p['at']))
    rem=e.op('int.rem.checked',(remaining,p['b']));y=e.op('int.div.checked',(remaining,p['b']))
    e.branch(e.both(e.compare('eq',rem,e.const(0)),e.compare('lt',y,p['n'])),'destination',[p['elements'],p['x'],p['u'],y,p['v']],'no')
    p=e.block('destination',['elements','x','u','y','v']);dest=e.op('int.add.wrap',(e.op('int.mul.wrap',(p['x'],p['u'])),e.op('int.mul.wrap',(p['y'],p['v']))))
    e.branch(e.compare('lt',dest,p['elements']),'done',[dest],'no')
    p=e.block('done',['destination']);e.ret(e.op('int.add.wrap',(p['destination'],e.const(1))));e.constant_return('no',0);return e.finish()

def decode():
    e=fn(PREFIX+'decode',['s','plan','offset','elements']);p=e.block('start',['s','plan','offset','elements'])
    slots=['tag','a','m','u','b','n','v','c','k','w','g','mod','inverse','available','count','reserved']
    f=dict(p,**{name:e.read(p['s'],p['plan'],i*8)for i,name in enumerate(slots)})
    tests=[e.compare('eq',f['tag'],e.const(66)),e.compare('eq',f['reserved'],e.const(0)),e.compare('eq',f['count'],f['elements']),e.compare('gt',f['elements'],e.const(0)),e.compare('le',f['elements'],e.const(CAP)),e.compare('gt',f['available'],e.const(0)),e.compare('le',f['available'],e.const(AVAILABLE)),e.compare('lt',f['offset'],f['available']),e.compare('gt',f['g'],e.const(0)),e.compare('le',f['g'],f['a']),e.compare('le',f['g'],f['b']),e.compare('ge',f['mod'],e.const(2)),e.compare('le',f['mod'],e.const(AVAILABLE)),e.compare('gt',f['inverse'],e.const(0)),e.compare('lt',f['inverse'],f['mod']),e.compare('le',f['m'],f['mod']),e.compare('le',f['k'],e.const(64)),e.compare('le',f['k'],f['m']),e.compare('le',f['k'],f['n'])]
    for name in ['a','b','c']:tests += [e.compare('gt',f[name],e.const(0)),e.compare('lt',f[name],f['available'])]
    for name in ['m','n','k']:tests += [e.compare('ge',f[name],e.const(2)),e.compare('le',f[name],e.const(CAP))]
    for name in ['u','v','w']:tests += [e.compare('gt',f[name],e.const(0)),e.compare('lt',f[name],f['elements'])]
    names=['offset','elements','a','m','u','b','n','v','c','k','w','g','mod','inverse','available']
    e.branch(e.both(*tests),'relations',values(f,names),'no')
    p=e.block('relations',names)
    qa=e.op('int.div.checked',(p['a'],p['g']));qb=e.op('int.div.checked',(p['b'],p['g']))
    ra=e.op('int.rem.checked',(p['a'],p['g']));rb=e.op('int.rem.checked',(p['b'],p['g']))
    identity=e.op('int.rem.checked',(e.op('int.mul.wrap',(qa,p['inverse'])),p['mod']))
    product=e.op('int.mul.wrap',(e.op('int.mul.wrap',(p['m'],p['n'])),p['k']))
    spanparts=[e.op('int.mul.wrap',(e.op('int.sub.wrap',(p[n],e.const(1))),p[s]))for n,s in [('m','a'),('n','b'),('k','c')]]
    span=e.op('int.add.wrap',(e.op('int.add.wrap',(spanparts[0],spanparts[1])),spanparts[2]))
    good=e.both(e.compare('eq',ra,e.const(0)),e.compare('eq',rb,e.const(0)),e.compare('eq',qb,p['mod']),e.compare('eq',identity,e.const(1)),e.compare('eq',product,p['elements']),e.compare('lt',span,p['available']))
    loop=names[:-1]+['z'];e.branch(good,'loop',values(p,names[:-1])+[e.const(0)],'no')
    p=e.block('loop',loop);e.branch(e.compare('lt',p['z'],p['k']),'plane',values(p,loop),'no')
    p=e.block('plane',loop);at=e.op('int.mul.wrap',(p['z'],p['c']))
    e.branch(e.compare('ge',p['offset'],at),'pair',values(p,loop)+[at],'next',values(p,loop))
    p=e.block('pair',loop+['at']);remaining=e.op('int.sub.wrap',(p['offset'],p['at']))
    pair=e.call(PREFIX+'pair_decode',remaining,*values(p,['a','m','u','b','n','v','g','mod','inverse','elements']))
    e.branch(e.compare('gt',pair,e.const(0)),'destination',[p['elements'],p['z'],p['w'],pair],'next',values(p,loop))
    p=e.block('destination',['elements','z','w','pair']);base=e.op('int.sub.wrap',(p['pair'],e.const(1)))
    dest=e.op('int.add.wrap',(base,e.op('int.mul.wrap',(p['z'],p['w']))))
    e.branch(e.compare('lt',dest,p['elements']),'done',[dest],'no')
    p=e.block('next',loop);e.jump('loop',*values(p,loop[:-1]),e.op('int.add.wrap',(p['z'],e.const(1))))
    p=e.block('done',['destination']);e.ret(e.op('int.add.wrap',(p['destination'],e.const(1))));e.constant_return('no',0);return e.finish()

def wrappers():
    out=[]
    e=fn('leaflayout2849_geometry',['s','node']);p=e.block('start',['s','node'])
    old=e.call(PREFIX+'previous_geometry',p['s'],p['node'])
    e.branch(e.compare('eq',old,e.const(1)),'yes',[],'extra',values(p,['s','node']))
    p=e.block('extra',['s','node']);e.ret(e.call(PREFIX+'geometry',p['s'],p['node']));e.constant_return('yes',1);out.append(e.finish())
    e=fn('leaflayout2849_plan',['s','base','output']);p=e.block('start',['s','base','output'])
    old=e.call(PREFIX+'previous_geometry',p['s'],p['base'])
    names=['s','base','output'];e.branch(e.compare('eq',old,e.const(1)),'original',values(p,names),'extra',values(p,names))
    p=e.block('original',names);e.ret(e.call(PREFIX+'previous_plan',*values(p,names)))
    p=e.block('extra',names);e.ret(e.call(PREFIX+'plan',*values(p,names)));out.append(e.finish())
    names=['s','plan','offset','elements'];e=fn('leaflayout2849_decode',names);p=e.block('start',names)
    marker=e.read(p['s'],p['plan']);e.branch(e.compare('eq',marker,e.const(66)),'extra',values(p,names),'original',values(p,names))
    p=e.block('extra',names);e.ret(e.call(PREFIX+'decode',*values(p,names)))
    p=e.block('original',names);e.ret(e.call(PREFIX+'previous_decode',*values(p,names)));out.append(e.finish())
    return out

def main():
    bodies=[unique(),geometry(),axis(),plan(),pair_decode(),decode(),*wrappers()]
    raw=''.join(bodies).encode('ascii');(HERE/'kernels.hepta').write_bytes(raw)
    print(len(bodies),len(raw),hashlib.sha256(raw).hexdigest())
if __name__=='__main__':main()
