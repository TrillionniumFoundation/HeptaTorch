#!/usr/bin/env python3
"""Emit a pure four-active-axis collision predicate and exact physical-to-logical decoder."""
import hashlib,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=HERE/'basis-hia-emitter.py'
assert hashlib.sha256(BASIS.read_bytes()).hexdigest()=='0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd'
spec=importlib.util.spec_from_file_location('quadleaf_complete_original_hia_emitter',BASIS)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
fn,values=module.fn,module.values
PREFIX='quadleaf2895_'
CAP=262144
AVAILABLE=536870912
MARKER=67
SLOTS=['tag','a','m','u','b','n','v','c','k','w','d','l','t','g','mod','inverse','available','count','reserved0','reserved1']

def add(e,*xs):
    out=xs[0]
    for x in xs[1:]:out=e.op('int.add.wrap',(out,x))
    return out

def product(e,*xs):
    out=xs[0]
    for x in xs[1:]:out=e.op('int.mul.wrap',(out,x))
    return out

def small_two(e,p,weights=False):
    out=dict(p)
    axes=[('m','a','u'),('n','b','v'),('k','c','w'),('l','d','t')]
    for left,right in [(0,1),(2,3),(0,2),(1,3),(1,2)]:
        old=dict(out);choose=e.compare('gt',old[axes[left][0]],old[axes[right][0]])
        for a,b in zip(axes[left],axes[right]):
            if not weights and a in ('u','v','w','t'):continue
            out[a]=e.op('select',(choose,old[b],old[a]))
            out[b]=e.op('select',(choose,old[a],old[b]))
    old=dict(out)
    for target,origin in [(axes[2],axes[0]),(axes[3],axes[1]),(axes[0],axes[2]),(axes[1],axes[3])]:
        for a,b in zip(target,origin):
            if weights or a not in ('u','v','w','t'):out[a]=old[b]
    return out

def orient(e,p,weights=False):
    p=dict(p);period=e.op('int.div.checked',(p['b'],p['g']))
    choose=e.compare('le',p['m'],period);out=dict(p)
    for a,b in [('m','n'),('a','b')]+([('u','v')]if weights else[]):
        out[a]=e.op('select',(choose,p[a],p[b]));out[b]=e.op('select',(choose,p[b],p[a]))
    return out

def pair_collision():
    names=['T','a','m','b','n','g','mod','inverse']
    e=fn(PREFIX+'pair_collision',names);p=e.block('start',names)
    tests=[e.compare('lt',p['T'],e.const(AVAILABLE)),e.compare('gt',p['g'],e.const(0)),
           e.compare('ge',p['mod'],e.const(2)),e.compare('le',p['mod'],e.const(AVAILABLE)),
           e.compare('gt',p['inverse'],e.const(0)),e.compare('lt',p['inverse'],p['mod'])]
    for n in ['m','n']:tests += [e.compare('ge',p[n],e.const(2)),e.compare('le',p[n],e.const(CAP))]
    for n in ['a','b']:tests += [e.compare('gt',p[n],e.const(0)),e.compare('lt',p[n],e.const(AVAILABLE))]
    e.branch(e.both(*tests),'relations',values(p,names),'bad')
    p=e.block('relations',names)
    qa=e.op('int.div.checked',(p['a'],p['g']));qb=e.op('int.div.checked',(p['b'],p['g']))
    ra=e.op('int.rem.checked',(p['a'],p['g']));rb=e.op('int.rem.checked',(p['b'],p['g']))
    inverse_identity=e.op('int.rem.checked',(product(e,qa,p['inverse']),p['mod']))
    e.branch(e.both(e.compare('eq',ra,e.const(0)),e.compare('eq',rb,e.const(0)),e.compare('eq',qb,p['mod']),
                    e.compare('eq',inverse_identity,e.const(1))),
             'divisibility',values(p,names),'bad')
    p=e.block('divisibility',names)
    rem=e.op('int.rem.checked',(p['T'],p['g']))
    e.branch(e.compare('eq',rem,e.const(0)),'bounds',values(p,names),'no')
    p=e.block('bounds',names)
    twom=product(e,e.const(2),e.op('int.sub.wrap',(p['m'],e.const(1))))
    twonb=product(e,e.const(2),e.op('int.sub.wrap',(p['n'],e.const(1))),p['b'])
    keep=['T','a','g','mod','inverse','twom','twonb'];q=dict(p,twom=twom,twonb=twonb)
    e.branch(e.compare('le',p['T'],twonb),'lower_zero',values(q,keep),'lower_positive',values(q,keep))
    p=e.block('lower_zero',keep);e.jump('interval',*values(p,keep),e.const(0))
    p=e.block('lower_positive',keep)
    difference=e.op('int.sub.wrap',(p['T'],p['twonb']))
    numerator=add(e,difference,e.op('int.sub.wrap',(p['a'],e.const(1))))
    lower=e.op('int.div.checked',(numerator,p['a']))
    e.jump('interval',*values(p,keep),lower)
    p=e.block('interval',keep+['L']);q=e.op('int.div.checked',(p['T'],p['a']))
    upper=e.op('select',(e.compare('lt',p['twom'],q),p['twom'],q))
    e.branch(e.compare('le',p['L'],upper),'residue',values(p,keep+['L'])+[upper],'no')
    p=e.block('residue',keep+['L','U'])
    quotient=e.op('int.div.checked',(p['T'],p['g']))
    residue=e.op('int.rem.checked',(product(e,quotient,p['inverse']),p['mod']))
    lmod=e.op('int.rem.checked',(p['L'],p['mod']))
    delta=e.op('int.rem.checked',(e.op('int.sub.wrap',(add(e,residue,p['mod']),lmod)),p['mod']))
    first=add(e,p['L'],delta)
    e.branch(e.compare('le',first,p['U']),'yes',[],'no')
    e.constant_return('yes',1);e.constant_return('no',0)
    e.constant_return('bad',1)
    return e.finish()

def unique():
    names=['m','a','n','b','k','c','l','d']
    e=fn(PREFIX+'unique',names);p=e.block('start',names)
    tests=[]
    for n in ['m','n','k','l']:tests += [e.compare('ge',p[n],e.const(2)),e.compare('le',p[n],e.const(CAP))]
    for n in ['a','b','c','d']:tests += [e.compare('gt',p[n],e.const(0)),e.compare('lt',p[n],e.const(AVAILABLE))]
    e.branch(e.both(*tests),'count_n',values(p,names),'no')
    p=e.block('count_n',names)
    e.branch(e.compare('le',p['n'],e.op('int.div.checked',(e.const(CAP),p['m']))),'count_k',values(p,names),'no')
    p=e.block('count_k',names);mn=product(e,p['m'],p['n'])
    e.branch(e.compare('le',p['k'],e.op('int.div.checked',(e.const(CAP),mn))),'count_l',values(p,names),'no')
    p=e.block('count_l',names);mnk=product(e,p['m'],p['n'],p['k'])
    e.branch(e.compare('le',p['l'],e.op('int.div.checked',(e.const(CAP),mnk))),'span',values(p,names),'no')
    p=e.block('span',names)
    span=add(e,*[product(e,e.op('int.sub.wrap',(p[n],e.const(1))),p[s])for n,s in [('m','a'),('n','b'),('k','c'),('l','d')]])
    e.branch(e.compare('lt',span,e.const(AVAILABLE)),'minimum',values(p,names),'no')
    p=small_two(e,e.block('minimum',names));g=e.call('interleaf2876_gcd',p['a'],p['b'])
    good=e.both(e.compare('gt',g,e.const(0)),e.compare('le',product(e,p['k'],p['l']),e.const(512)))
    e.branch(good,'pair',values(p,names)+[g],'no')
    p=e.block('pair',names+['g'])
    pa=e.op('int.div.checked',(p['b'],p['g']));pb=e.op('int.div.checked',(p['a'],p['g']))
    e.branch(e.either(e.compare('le',p['m'],pa),e.compare('le',p['n'],pb)),'orient',values(p,names+['g']),'no')
    p=orient(e,e.block('orient',names+['g']))
    mod=e.op('int.div.checked',(p['b'],p['g']));qa=e.op('int.div.checked',(p['a'],p['g']))
    inverse=e.call('interleaf2876_inverse',qa,mod)
    good=e.both(e.compare('ge',mod,e.const(2)),e.compare('le',p['m'],mod),e.compare('gt',inverse,e.const(0)),e.compare('lt',inverse,mod))
    core=['m','a','n','b','k','c','l','d','g','mod','inverse']
    e.branch(good,'outer',values(dict(p,mod=mod,inverse=inverse),core)+[e.const(0)],'no')
    p=e.block('outer',core+['j'])
    e.branch(e.compare('lt',p['j'],p['l']),'inner_begin',values(p,core+['j']),'yes')
    p=e.block('inner_begin',core+['j'])
    z=e.op('select',(e.compare('eq',p['j'],e.const(0)),p['k'],e.const(0)))
    loop=core+['j','z'];e.jump('inner',*values(p,core+['j']),z)
    p=e.block('inner',loop);limit=product(e,e.const(2),e.op('int.sub.wrap',(p['k'],e.const(1))))
    e.branch(e.compare('le',p['z'],limit),'target',values(p,loop),'next_j',values(p,core+['j']))
    p=e.block('target',loop)
    positive=add(e,product(e,p['c'],p['z']),product(e,p['d'],p['j']))
    negative=product(e,p['c'],e.op('int.sub.wrap',(p['k'],e.const(1))))
    e.branch(e.compare('ge',positive,negative),'positive',values(p,loop)+[positive,negative],'negative',values(p,loop)+[positive,negative])
    p=e.block('positive',loop+['positive','negative'])
    e.jump('collision',*values(p,loop),e.op('int.sub.wrap',(p['positive'],p['negative'])))
    p=e.block('negative',loop+['positive','negative'])
    e.jump('collision',*values(p,loop),e.op('int.sub.wrap',(p['negative'],p['positive'])))
    p=e.block('collision',loop+['R'])
    base=add(e,product(e,e.op('int.sub.wrap',(p['m'],e.const(1))),p['a']),product(e,e.op('int.sub.wrap',(p['n'],e.const(1))),p['b']))
    T=add(e,base,p['R'])
    hit=e.call(PREFIX+'pair_collision',T,*values(p,['a','m','b','n','g','mod','inverse']))
    e.branch(e.compare('eq',hit,e.const(0)),'next_z',values(p,loop),'no')
    p=e.block('next_z',loop);e.jump('inner',*values(p,loop[:-1]),add(e,p['z'],e.const(1)))
    p=e.block('next_j',core+['j']);e.jump('outer',*values(p,core),add(e,p['j'],e.const(1)))
    e.constant_return('yes',1);e.constant_return('no',0);return e.finish()

def geometry():
    e=fn(PREFIX+'geometry',['s','node']);p=e.block('start',['s','node'])
    dtype=e.call('tensor_dtype',p['s'],p['node']);rank=e.field(p['s'],p['node']);count=e.field(p['s'],p['node'],8)
    typed=e.either(e.compare('eq',dtype,e.const(5)),e.compare('eq',dtype,e.const(6)))
    e.branch(e.both(typed,e.compare('le',rank,e.const(64)),e.compare('gt',count,e.const(0)),e.compare('le',count,e.const(CAP))),'available',values(p,['s','node']),'no')
    p=e.block('available',['s','node']);available=e.call('leaflayout2849_available',p['s'],p['node'])
    e.branch(e.both(e.compare('gt',available,e.const(0)),e.compare('le',available,e.const(AVAILABLE))),'prepare',values(p,['s','node']),'no')
    p=e.block('prepare',['s','node'])
    names=['s','node','axis','product','span','active','m','a','n','b','k','c','l','d'];z=e.const(0)
    e.jump('loop',p['s'],p['node'],z,e.const(1),z,z,z,z,z,z,z,z,z,z)
    p=e.block('loop',names)
    e.branch(e.compare('lt',p['axis'],e.field(p['s'],p['node'])),'axis',values(p,names),'finish',values(p,['s','node','product','active','m','a','n','b','k','c','l','d']))
    p=e.block('axis',names);delta=product(e,p['axis'],e.const(8))
    shape=e.call('rankn_shape_base',p['s'],p['node']);strides=e.call('rankn_stride_base',p['s'],p['node'])
    size=e.read(p['s'],add(e,shape,delta));stride=e.read(p['s'],add(e,strides,delta))
    limit=e.op('int.div.checked',(e.const(CAP),p['product']))
    good=e.both(e.compare('gt',size,e.const(0)),e.compare('le',size,limit),e.compare('le',stride,e.const(9223372036854775807)))
    e.branch(good,'product',values(p,names)+[size,stride],'no')
    p=e.block('product',names+['size','stride']);now=dict(p,product=product(e,p['product'],p['size']))
    e.branch(e.compare('gt',p['size'],e.const(1)),'active',values(now,names+['size','stride']),'next',values(now,names))
    p=e.block('active',names+['size','stride'])
    available=e.call('leaflayout2849_available',p['s'],p['node'])
    extent=e.op('int.sub.wrap',(p['size'],e.const(1)))
    room=e.op('int.sub.wrap',(e.op('int.sub.wrap',(available,e.const(1))),p['span']))
    limit=e.op('int.div.checked',(room,extent))
    good=e.both(e.compare('lt',p['active'],e.const(4)),e.compare('gt',p['stride'],e.const(0)),e.compare('le',p['stride'],limit))
    e.branch(good,'record',values(p,names+['size','stride']),'no')
    p=e.block('record',names+['size','stride']);now=dict(p)
    for i,n,s in [(0,'m','a'),(1,'n','b'),(2,'k','c'),(3,'l','d')]:
        select=e.compare('eq',p['active'],e.const(i))
        now[n]=e.op('select',(select,p['size'],p[n]));now[s]=e.op('select',(select,p['stride'],p[s]))
    now['span']=add(e,p['span'],product(e,e.op('int.sub.wrap',(p['size'],e.const(1))),p['stride']))
    now['active']=add(e,p['active'],e.const(1));e.jump('next',*values(now,names))
    p=e.block('next',names);now=dict(p,axis=add(e,p['axis'],e.const(1)));e.jump('loop',*values(now,names))
    final=['s','node','product','active','m','a','n','b','k','c','l','d'];p=e.block('finish',final)
    good=e.both(e.compare('eq',e.field(p['s'],p['node'],8),p['product']),e.compare('eq',p['active'],e.const(4)))
    args=['m','a','n','b','k','c','l','d'];e.branch(good,'unique',values(p,args),'no')
    p=e.block('unique',args);e.ret(e.call(PREFIX+'unique',*values(p,args)))
    e.constant_return('no',0);return e.finish()

def axis():
    e=fn(PREFIX+'axis',['s','node','which']);p=e.block('start',['s','node','which'])
    rank=e.field(p['s'],p['node']);shape=e.call('rankn_shape_base',p['s'],p['node'])
    e.branch(e.both(e.compare('le',rank,e.const(64)),e.compare('lt',p['which'],e.const(4))),'prepare',[p['s'],rank,shape,p['which']],'no')
    p=e.block('prepare',['s','rank','shape','which']);z=e.const(0);e.jump('loop',*values(p,['s','rank','shape','which']),z,z)
    names=['s','rank','shape','which','axis','active'];p=e.block('loop',names)
    e.branch(e.compare('lt',p['axis'],p['rank']),'inspect',values(p,names),'no')
    p=e.block('inspect',names);at=add(e,p['shape'],product(e,p['axis'],e.const(8)));size=e.read(p['s'],at)
    e.branch(e.compare('gt',size,e.const(1)),'active',values(p,names),'next',values(p,names))
    p=e.block('active',names);e.branch(e.compare('eq',p['active'],p['which']),'found',[p['axis']],'advance',values(p,names))
    p=e.block('advance',names);e.jump('next',*values(p,names[:-1]),add(e,p['active'],e.const(1)))
    p=e.block('next',names);e.jump('loop',*values(p,names[:4]),add(e,p['axis'],e.const(1)),p['active'])
    p=e.block('found',['axis']);e.ret(add(e,p['axis'],e.const(1)));e.constant_return('no',0);return e.finish()

def plan():
    e=fn(PREFIX+'plan',['s','base','output']);p=e.block('start',['s','base','output'])
    valid=e.call(PREFIX+'geometry',p['s'],p['base'])
    e.branch(e.compare('eq',valid,e.const(1)),'axes',values(p,['s','base','output']),'no')
    p=e.block('axes',['s','base','output']);axes=[e.call(PREFIX+'axis',p['s'],p['base'],e.const(i))for i in range(4)]
    tests=[e.compare('gt',a,e.const(0))for a in axes]+[e.compare('ne',axes[i],axes[j])for i in range(4)for j in range(i+1,4)]
    e.branch(e.both(*tests),'fields',values(p,['s','base','output'])+axes,'no')
    p=e.block('fields',['s','base','output','first','second','third','fourth'])
    shape=e.call('rankn_shape_base',p['s'],p['base']);strides=e.call('rankn_stride_base',p['s'],p['base']);target=e.call('rankn_stride_base',p['s'],p['output'])
    f=dict(s=p['s'])
    for axis,n,a,u in [('first','m','a','u'),('second','n','b','v'),('third','k','c','w'),('fourth','l','d','t')]:
        index=product(e,e.op('int.sub.wrap',(p[axis],e.const(1))),e.const(8))
        for key,base in [(n,shape),(a,strides),(u,target)]:f[key]=e.read(p['s'],add(e,base,index))
    count=e.field(p['s'],p['base'],8);outcount=e.field(p['s'],p['output'],8);available=e.call('leaflayout2849_available',p['s'],p['base'])
    f.update(count=count,available=available);tests=[e.compare('eq',count,outcount)]
    for n in ['u','v','w','t']:tests += [e.compare('gt',f[n],e.const(0)),e.compare('lt',f[n],count)]
    names=['s','m','a','u','n','b','v','k','c','w','l','d','t','available','count']
    e.branch(e.both(*tests),'minimum',values(f,names),'no')
    p=small_two(e,e.block('minimum',names),weights=True);g=e.call('interleaf2876_gcd',p['a'],p['b'])
    good=e.both(e.compare('gt',g,e.const(0)),e.compare('le',product(e,p['k'],p['l']),e.const(512)))
    e.branch(good,'orient',values(p,names)+[g],'no')
    p=orient(e,e.block('orient',names+['g']),weights=True)
    mod=e.op('int.div.checked',(p['b'],p['g']));qa=e.op('int.div.checked',(p['a'],p['g']))
    inverse=e.call('interleaf2876_inverse',qa,mod)
    good=e.both(e.compare('ge',mod,e.const(2)),e.compare('le',p['m'],mod),e.compare('gt',inverse,e.const(0)),e.compare('lt',inverse,mod))
    allocnames=['s','a','m','u','b','n','v','c','k','w','d','l','t','available','g','inverse']
    e.branch(good,'allocate',values(dict(p,inverse=inverse),allocnames),'no')
    p=e.block('allocate',allocnames);pointer=e.call('alloc',p['s'],e.const(160));z=e.const(0)
    storenames=['s','a','m','u','b','n','v','c','k','w','d','l','t','available','inverse','plan']
    e.branch(e.both(e.compare('ne',pointer,z),e.compare('eq',e.read(p['s'],z),z)),'store',values(dict(p,plan=pointer),storenames),'no')
    p=e.block('store',storenames)
    # The already-validated integer a/b SSA values are unchanged by alloc. Recompute
    # only their pure gcd here to keep every native block at at most16 parameters.
    g=e.call('interleaf2876_gcd',p['a'],p['b']);mod=e.op('int.div.checked',(p['b'],g))
    count=product(e,p['m'],p['n'],p['k'],p['l'])
    f=dict(p,tag=e.const(MARKER),g=g,mod=mod,count=count,reserved0=e.const(0),reserved1=e.const(0))
    for i,name in enumerate(SLOTS):e.write(p['s'],p['plan'],f[name],i*8)
    z=e.const(0);e.branch(e.compare('eq',e.read(p['s'],z),z),'done',[p['plan']],'no')
    p=e.block('done',['plan']);e.ret(p['plan']);e.constant_return('no',0);return e.finish()

def read_plan(e,p):
    return dict(p,**{name:e.read(p['s'],p['plan'],i*8)for i,name in enumerate(SLOTS)})

def decode():
    common=['s','plan','offset','elements'];e=fn(PREFIX+'decode',common)
    p=e.block('start',common);f=read_plan(e,p)
    tests=[e.compare('eq',f['tag'],e.const(MARKER)),e.compare('eq',f['reserved0'],e.const(0)),e.compare('eq',f['reserved1'],e.const(0)),
           e.compare('eq',f['count'],f['elements']),e.compare('gt',f['elements'],e.const(0)),e.compare('le',f['elements'],e.const(CAP)),
           e.compare('gt',f['available'],e.const(0)),e.compare('le',f['available'],e.const(AVAILABLE)),e.compare('lt',f['offset'],f['available']),
           e.compare('gt',f['g'],e.const(0)),e.compare('le',f['g'],f['a']),e.compare('le',f['g'],f['b']),
           e.compare('ge',f['mod'],e.const(2)),e.compare('le',f['mod'],e.const(AVAILABLE)),
           e.compare('gt',f['inverse'],e.const(0)),e.compare('lt',f['inverse'],f['mod']),e.compare('le',f['m'],f['mod']),
           e.compare('le',f['k'],f['l']),e.compare('le',f['l'],f['m']),e.compare('le',f['l'],f['n'])]
    for n in ['m','n','k','l']:tests += [e.compare('ge',f[n],e.const(2)),e.compare('le',f[n],e.const(CAP))]
    for n in ['a','b','c','d']:tests += [e.compare('gt',f[n],e.const(0)),e.compare('lt',f[n],f['available'])]
    for n in ['u','v','w','t']:tests += [e.compare('gt',f[n],e.const(0)),e.compare('lt',f[n],f['elements'])]
    e.branch(e.both(*tests),'count_pair',values(p,common),'no')
    p=e.block('count_pair',common);f=read_plan(e,p)
    e.branch(e.compare('le',f['n'],e.op('int.div.checked',(e.const(CAP),f['m']))),'count_third',values(p,common),'no')
    p=e.block('count_third',common);f=read_plan(e,p);mn=product(e,f['m'],f['n'])
    e.branch(e.compare('le',f['k'],e.op('int.div.checked',(e.const(CAP),mn))),'count_fourth',values(p,common)+[mn],'no')
    p=e.block('count_fourth',common+['mn']);f=read_plan(e,p);mnk=product(e,p['mn'],f['k'])
    e.branch(e.compare('le',f['l'],e.op('int.div.checked',(e.const(CAP),mnk))),'relations',values(p,common)+[mnk],'no')
    p=e.block('relations',common+['mnk']);f=read_plan(e,p)
    count=product(e,p['mnk'],f['l'])
    qa=e.op('int.div.checked',(f['a'],f['g']));qb=e.op('int.div.checked',(f['b'],f['g']))
    ra=e.op('int.rem.checked',(f['a'],f['g']));rb=e.op('int.rem.checked',(f['b'],f['g']))
    identity=e.op('int.rem.checked',(product(e,qa,f['inverse']),f['mod']))
    span=add(e,*[product(e,e.op('int.sub.wrap',(f[n],e.const(1))),f[s])for n,s in [('m','a'),('n','b'),('k','c'),('l','d')]])
    good=e.both(e.compare('eq',count,p['elements']),e.compare('eq',ra,e.const(0)),e.compare('eq',rb,e.const(0)),
                e.compare('eq',qb,f['mod']),e.compare('eq',identity,e.const(1)),e.compare('lt',span,f['available']),
                e.compare('le',product(e,f['k'],f['l']),e.const(512)))
    e.branch(good,'outer',values(p,common)+[e.const(0)],'no')
    outer=common+['j'];p=e.block('outer',outer)
    l=e.read(p['s'],p['plan'],SLOTS.index('l')*8)
    e.branch(e.compare('lt',p['j'],l),'inner',values(p,outer)+[e.const(0)],'no')
    loop=outer+['z'];p=e.block('inner',loop);k=e.read(p['s'],p['plan'],SLOTS.index('k')*8)
    e.branch(e.compare('lt',p['z'],k),'plane',values(p,loop),'next_j',values(p,outer))
    p=e.block('plane',loop)
    c=e.read(p['s'],p['plan'],SLOTS.index('c')*8);d=e.read(p['s'],p['plan'],SLOTS.index('d')*8)
    at=add(e,product(e,p['z'],c),product(e,p['j'],d))
    e.branch(e.compare('ge',p['offset'],at),'pair',values(p,loop)+[at],'next_z',values(p,loop))
    p=e.block('pair',loop+['at'])
    values_pair=[e.read(p['s'],p['plan'],SLOTS.index(n)*8)for n in ['a','m','u','b','n','v','g','mod','inverse']]
    pair=e.call('trileaf2885_pair_decode',e.op('int.sub.wrap',(p['offset'],p['at'])),*values_pair,p['elements'])
    e.branch(e.compare('gt',pair,e.const(0)),'destination',values(p,loop)+[pair],'next_z',values(p,loop))
    p=e.block('destination',loop+['pair'])
    w=e.read(p['s'],p['plan'],SLOTS.index('w')*8);t=e.read(p['s'],p['plan'],SLOTS.index('t')*8)
    destination=add(e,e.op('int.sub.wrap',(p['pair'],e.const(1))),product(e,p['z'],w),product(e,p['j'],t))
    e.branch(e.compare('lt',destination,p['elements']),'done',[destination],'no')
    p=e.block('next_z',loop);e.jump('inner',*values(p,outer),add(e,p['z'],e.const(1)))
    p=e.block('next_j',outer);e.jump('outer',*values(p,common),add(e,p['j'],e.const(1)))
    p=e.block('done',['destination']);e.ret(add(e,p['destination'],e.const(1)))
    e.constant_return('no',0);return e.finish()

def wrappers():
    out=[];names=['s','node'];e=fn('leaflayout2849_geometry',names);p=e.block('start',names)
    old=e.call(PREFIX+'previous_geometry',*values(p,names));e.branch(e.compare('eq',old,e.const(1)),'yes',[],'extra',values(p,names))
    p=e.block('extra',names);e.ret(e.call(PREFIX+'geometry',*values(p,names)));e.constant_return('yes',1);out.append(e.finish())
    names=['s','base','output'];e=fn('leaflayout2849_plan',names);p=e.block('start',names)
    old=e.call(PREFIX+'previous_geometry',p['s'],p['base'])
    e.branch(e.compare('eq',old,e.const(1)),'old',values(p,names),'extra',values(p,names))
    p=e.block('old',names);e.ret(e.call(PREFIX+'previous_plan',*values(p,names)))
    p=e.block('extra',names);e.ret(e.call(PREFIX+'plan',*values(p,names)));out.append(e.finish())
    names=['s','plan','offset','elements'];e=fn('leaflayout2849_decode',names);p=e.block('start',names)
    marker=e.read(p['s'],p['plan'])
    e.branch(e.compare('eq',marker,e.const(MARKER)),'extra',values(p,names),'old',values(p,names))
    p=e.block('extra',names);e.ret(e.call(PREFIX+'decode',*values(p,names)))
    p=e.block('old',names);e.ret(e.call(PREFIX+'previous_decode',*values(p,names)));out.append(e.finish())
    return out

def emit():
    return ''.join([pair_collision(),unique(),geometry(),axis(),plan(),decode(),*wrappers()]).encode('ascii')
def main():
    raw=emit();(HERE/'kernels.hepta').write_bytes(raw)
    print(len(raw),hashlib.sha256(raw).hexdigest())
if __name__=='__main__':main()
