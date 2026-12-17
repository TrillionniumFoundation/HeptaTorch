#!/usr/bin/env python3
"""Emit a bounded exact general-rank typed-leaf map; no native execution."""
import hashlib,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=HERE/'basis-hia-emitter.py'
assert hashlib.sha256(BASIS.read_bytes()).hexdigest()=='0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd'
spec=importlib.util.spec_from_file_location('leafmap_exact_original_emitter',BASIS)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
fn,values=mod.fn,mod.values
PREFIX='leafmap2912_'
CAP=262144
AVAILABLE=536870912
MARKER=69
HEADER=64
RECORD=16
PUBLIC=['leaflayout2849_geometry','leaflayout2849_plan','leaflayout2849_decode']
HELPERS=[PREFIX+x for x in ['domain','swap','sift','sort','fill','unique','discard','build','geometry','decode']]

def add(e,a,b):return e.op('int.add.wrap',(a,b))
def sub(e,a,b):return e.op('int.sub.wrap',(a,b))
def mul(e,a,b):return e.op('int.mul.wrap',(a,b))
def div(e,a,b):return e.op('int.div.checked',(a,b))
def addr(e,plan,index):return add(e,add(e,plan,e.const(HEADER)),mul(e,index,e.const(RECORD)))
def healthy(e,s):return e.compare('eq',e.read(s,e.const(0)),e.const(0))
def yesno(e,value):return e.op('select',(value,e.const(1),e.const(0)))

def domain():
    # Return span+1, or zero. No allocation or Owner writes.
    e=fn(PREFIX+'domain',['s','node']);p=e.block('start',['s','node'])
    e.branch(healthy(e,p['s']),'header',values(p,['s','node']),'no')
    p=e.block('header',['s','node'])
    dtype=e.call('tensor_dtype',p['s'],p['node']);rank=e.field(p['s'],p['node']);count=e.field(p['s'],p['node'],8)
    good=e.both(e.either(e.compare('eq',dtype,e.const(5)),e.compare('eq',dtype,e.const(6))),
                e.compare('gt',rank,e.const(0)),e.compare('le',rank,e.const(64)),
                e.compare('gt',count,e.const(0)),e.compare('le',count,e.const(CAP)))
    e.branch(good,'available',[p['s'],p['node'],rank,count],'no')
    p=e.block('available',['s','node','rank','count'])
    available=e.call('leaflayout2849_available',p['s'],p['node'])
    good=e.both(e.compare('gt',available,e.const(0)),e.compare('le',available,e.const(AVAILABLE)))
    e.branch(good,'prepare',values(p,['s','node','rank','count'])+[available],'no')
    p=e.block('prepare',['s','node','rank','count','available'])
    shape=e.call('rankn_shape_base',p['s'],p['node']);strides=e.call('rankn_stride_base',p['s'],p['node'])
    names=['s','rank','count','available','shape','strides','axis','product','span']
    e.jump('loop',p['s'],p['rank'],p['count'],p['available'],shape,strides,e.const(0),e.const(1),e.const(0))
    p=e.block('loop',names)
    e.branch(e.compare('lt',p['axis'],p['rank']),'axis',values(p,names),'finish',[p['s'],p['count'],p['product'],p['span']])
    p=e.block('axis',names);delta=mul(e,p['axis'],e.const(8))
    size=e.read(p['s'],add(e,p['shape'],delta));stride=e.read(p['s'],add(e,p['strides'],delta))
    limit=div(e,e.const(CAP),p['product'])
    good=e.both(e.compare('gt',size,e.const(0)),e.compare('le',size,limit),
                e.compare('le',stride,e.const(9223372036854775807)))
    e.branch(good,'product',values(p,names)+[size,stride],'no')
    p=e.block('product',names+['size','stride'])
    now=dict(p,product=mul(e,p['product'],p['size']))
    e.branch(e.compare('gt',p['size'],e.const(1)),'active',values(now,names)+[p['size'],p['stride']],'next',values(now,names))
    p=e.block('active',names+['size','stride'])
    extent=sub(e,p['size'],e.const(1));room=sub(e,sub(e,p['available'],e.const(1)),p['span'])
    limit=div(e,room,extent)
    good=e.both(e.compare('gt',p['stride'],e.const(0)),e.compare('le',p['stride'],limit))
    e.branch(good,'extend',values(p,names)+[extent,p['stride']],'no')
    p=e.block('extend',names+['extent','stride'])
    now=dict(p,span=add(e,p['span'],mul(e,p['extent'],p['stride'])))
    e.jump('next',*values(now,names))
    p=e.block('next',names);p=dict(p,axis=add(e,p['axis'],e.const(1)));e.jump('loop',*values(p,names))
    p=e.block('finish',['s','count','product','span'])
    e.branch(e.both(e.compare('eq',p['count'],p['product']),healthy(e,p['s'])),'done',[p['span']],'no')
    p=e.block('done',['span']);e.ret(add(e,p['span'],e.const(1)))
    e.constant_return('no',0);return e.finish()

def swap():
    e=fn(PREFIX+'swap',['s','plan','left','right']);p=e.block('start',['s','plan','left','right'])
    a=addr(e,p['plan'],p['left']);b=addr(e,p['plan'],p['right'])
    ak=e.read(p['s'],a);av=e.read(p['s'],a,8);bk=e.read(p['s'],b);bv=e.read(p['s'],b,8)
    e.write(p['s'],a,bk);e.write(p['s'],a,bv,8);e.write(p['s'],b,ak);e.write(p['s'],b,av,8)
    e.ret(yesno(e,healthy(e,p['s'])));return e.finish()

def sift():
    names=['s','plan','root','end'];e=fn(PREFIX+'sift',names);p=e.block('start',names);e.jump('loop',*values(p,names))
    p=e.block('loop',names);child=add(e,mul(e,p['root'],e.const(2)),e.const(1))
    e.branch(e.compare('lt',child,p['end']),'right',values(p,names)+[child],'done',[p['s']])
    p=e.block('right',names+['child']);right=add(e,p['child'],e.const(1))
    e.branch(e.compare('lt',right,p['end']),'choose',values(p,names)+[p['child'],right],'compare',values(p,names)+[p['child']])
    p=e.block('choose',names+['child','right'])
    leftkey=e.read(p['s'],addr(e,p['plan'],p['child']));rightkey=e.read(p['s'],addr(e,p['plan'],p['right']))
    child=e.op('select',(e.compare('gt',rightkey,leftkey),p['right'],p['child']))
    e.jump('compare',*values(p,names),child)
    p=e.block('compare',names+['child'])
    rootkey=e.read(p['s'],addr(e,p['plan'],p['root']));childkey=e.read(p['s'],addr(e,p['plan'],p['child']))
    e.branch(e.compare('lt',rootkey,childkey),'swap',values(p,names)+[p['child']],'done',[p['s']])
    p=e.block('swap',names+['child'])
    done=e.call(PREFIX+'swap',p['s'],p['plan'],p['root'],p['child'])
    e.branch(e.compare('eq',done,e.const(1)),'loop',[p['s'],p['plan'],p['child'],p['end']],'no')
    p=e.block('done',['s']);e.ret(yesno(e,healthy(e,p['s'])))
    e.constant_return('no',0);return e.finish()

def sort():
    e=fn(PREFIX+'sort',['s','plan']);p=e.block('start',['s','plan']);n=e.read(p['s'],p['plan'],8)
    e.branch(e.both(e.compare('gt',n,e.const(0)),e.compare('le',n,e.const(CAP))),'prepare',[p['s'],p['plan'],n],'no')
    p=e.block('prepare',['s','plan','count'])
    names=['s','plan','count','i'];e.jump('heap',*values(p,['s','plan','count']),div(e,p['count'],e.const(2)))
    p=e.block('heap',names)
    e.branch(e.compare('gt',p['i'],e.const(0)),'heap_step',values(p,names),'extract',[p['s'],p['plan'],p['count']])
    p=e.block('heap_step',names);i=sub(e,p['i'],e.const(1))
    done=e.call(PREFIX+'sift',p['s'],p['plan'],i,p['count'])
    e.branch(e.compare('eq',done,e.const(1)),'heap',[p['s'],p['plan'],p['count'],i],'no')
    p=e.block('extract',['s','plan','end'])
    e.branch(e.compare('gt',p['end'],e.const(1)),'exchange',values(p,['s','plan','end']),'done',[p['s']])
    p=e.block('exchange',['s','plan','end']);end=sub(e,p['end'],e.const(1))
    done=e.call(PREFIX+'swap',p['s'],p['plan'],e.const(0),end)
    e.branch(e.compare('eq',done,e.const(1)),'restore',[p['s'],p['plan'],end],'no')
    p=e.block('restore',['s','plan','end']);done=e.call(PREFIX+'sift',p['s'],p['plan'],e.const(0),p['end'])
    e.branch(e.compare('eq',done,e.const(1)),'extract',values(p,['s','plan','end']),'no')
    p=e.block('done',['s']);e.ret(yesno(e,healthy(e,p['s'])))
    e.constant_return('no',0);return e.finish()

def fill():
    e=fn(PREFIX+'fill',['s','plan','base','output']);p=e.block('start',['s','plan','base','output'])
    shape=e.call('rankn_shape_base',p['s'],p['base']);source=e.call('rankn_stride_base',p['s'],p['base'])
    rank=e.read(p['s'],p['plan'],32);available=e.read(p['s'],p['plan'],16);count=e.read(p['s'],p['plan'],8)
    core=['s','plan','rank','shape','source','available','count']
    p=dict(p,rank=rank,shape=shape,source=source,available=available,count=count)
    e.branch(e.compare('eq',p['output'],e.const(0)),'loop',values(p,core)+[e.const(0),e.const(0)],'target',values(p,core)+[p['output']])
    p=e.block('target',core+['output']);target=e.call('rankn_stride_base',p['s'],p['output'])
    e.jump('loop',*values(p,core),target,e.const(0))
    names=core+['target','index'];p=e.block('loop',names)
    e.branch(e.compare('lt',p['index'],p['count']),'address',values(p,names),'done',[p['s']])
    p=e.block('address',names)
    key=e.call('rankn_checked_linear_offset',p['s'],p['rank'],p['shape'],p['source'],p['index'],p['available'])
    e.branch(e.compare('gt',key,e.const(0)),'destination',values(p,names)+[key],'no')
    p=e.block('destination',names+['key'])
    e.branch(e.compare('eq',p['target'],e.const(0)),'record',values(p,names)+[p['key'],add(e,p['index'],e.const(1))],'map_output',values(p,names)+[p['key']])
    p=e.block('map_output',names+['key'])
    value=e.call('rankn_checked_linear_offset',p['s'],p['rank'],p['shape'],p['target'],p['index'],p['count'])
    good=e.both(e.compare('gt',value,e.const(0)),e.compare('le',value,p['count']))
    e.branch(good,'record',values(p,names)+[p['key'],value],'no')
    p=e.block('record',names+['key','value'])
    at=addr(e,p['plan'],p['index']);e.write(p['s'],at,sub(e,p['key'],e.const(1)));e.write(p['s'],at,p['value'],8)
    e.jump('loop',*values(p,core+['target']),add(e,p['index'],e.const(1)))
    p=e.block('done',['s']);e.ret(yesno(e,healthy(e,p['s'])))
    e.constant_return('no',0);return e.finish()

def unique():
    e=fn(PREFIX+'unique',['s','plan']);p=e.block('start',['s','plan'])
    count=e.read(p['s'],p['plan'],8);available=e.read(p['s'],p['plan'],16);span=e.read(p['s'],p['plan'],24)
    good=e.both(e.compare('gt',count,e.const(0)),e.compare('le',count,e.const(CAP)),
                e.compare('gt',available,e.const(0)),e.compare('le',available,e.const(AVAILABLE)),e.compare('lt',span,available))
    core=['s','plan','count','available','span']
    e.branch(good,'loop',[p['s'],p['plan'],count,available,span,e.const(0),e.const(0)],'no')
    names=core+['index','previous'];p=e.block('loop',names)
    e.branch(e.compare('lt',p['index'],p['count']),'record',values(p,names),'done',[p['s']])
    p=e.block('record',names);at=addr(e,p['plan'],p['index']);key=e.read(p['s'],at);value=e.read(p['s'],at,8)
    first=e.compare('eq',p['index'],e.const(0))
    ordered=e.op('select',(first,e.compare('eq',key,e.const(0)),e.compare('gt',key,p['previous'])),'bool')
    good=e.both(ordered,e.compare('lt',key,p['available']),e.compare('le',key,p['span']),
                e.compare('gt',value,e.const(0)),e.compare('le',value,p['count']))
    e.branch(good,'loop',values(p,core)+[add(e,p['index'],e.const(1)),key],'no')
    p=e.block('done',['s']);e.ret(yesno(e,healthy(e,p['s'])))
    e.constant_return('no',0);return e.finish()

def discard():
    # Restore only the caller's last-Hold field. Whole Owner rollback is a host transaction obligation.
    e=fn(PREFIX+'discard',['s','hold','previous','result']);p=e.block('start',['s','hold','previous','result'])
    released=e.call('hold_release',p['s'],p['hold'])
    e.write(p['s'],e.const(80),p['previous'])
    good=e.both(e.compare('eq',released,e.const(1)),healthy(e,p['s']))
    e.ret(e.op('select',(good,p['result'],e.const(0))));return e.finish()

def build():
    # output==0 makes a temporary injectivity table; output!=0 maps to its actual gradient layout.
    e=fn(PREFIX+'build',['s','base','output']);p=e.block('start',['s','base','output'])
    span_encoded=e.call(PREFIX+'domain',p['s'],p['base'])
    e.branch(e.compare('gt',span_encoded,e.const(0)),'output',values(p,['s','base','output'])+[span_encoded],'no')
    names=['s','base','output','span_encoded'];p=e.block('output',names)
    e.branch(e.compare('eq',p['output'],e.const(0)),'allocate',values(p,names),'output_guard',values(p,names))
    p=e.block('output_guard',names)
    same=e.call('u1555_rankn_typed_view_vjp_same_shape',p['s'],p['base'],p['output'])
    outspan=e.call(PREFIX+'domain',p['s'],p['output'])
    count=e.field(p['s'],p['base'],8);outcount=e.field(p['s'],p['output'],8)
    outgeometry=e.call(PREFIX+'previous_geometry',p['s'],p['output'])
    dtype=e.call('tensor_dtype',p['s'],p['base']);outdtype=e.call('tensor_dtype',p['s'],p['output'])
    good=e.both(e.compare('eq',same,e.const(1)),e.compare('eq',count,outcount),
                e.compare('eq',dtype,outdtype),e.compare('eq',outgeometry,e.const(1)),
                e.compare('gt',outspan,e.const(0)),e.compare('eq',outspan,count),healthy(e,p['s']))
    e.branch(good,'allocate',values(p,names),'no')
    p=e.block('allocate',names)
    previous=e.read(p['s'],e.const(80));count=e.field(p['s'],p['base'],8)
    size=add(e,e.const(HEADER),mul(e,count,e.const(RECORD)))
    plan=e.call('alloc',p['s'],size);hold=e.read(p['s'],e.const(80))
    kept=names+['plan','hold','previous']
    e.branch(e.compare('ne',plan,e.const(0)),'allocated',values(p,names)+[plan,hold,previous],'restore',[p['s'],previous])
    p=e.block('allocated',kept)
    e.branch(healthy(e,p['s']),'header',values(p,kept),'discard',[p['s'],p['hold'],p['previous']])
    p=e.block('header',kept)
    count=e.field(p['s'],p['base'],8);rank=e.field(p['s'],p['base']);available=e.call('leaflayout2849_available',p['s'],p['base'])
    words=[e.const(MARKER),count,available,sub(e,p['span_encoded'],e.const(1)),rank,e.const(RECORD),e.const(0),e.const(0)]
    for offset,value in enumerate(words):e.write(p['s'],p['plan'],value,offset*8)
    filled=e.call(PREFIX+'fill',p['s'],p['plan'],p['base'],p['output'])
    ready=e.both(e.compare('eq',filled,e.const(1)),healthy(e,p['s']))
    e.branch(ready,'sort',[p['s'],p['plan'],p['hold'],p['previous']],'discard',[p['s'],p['hold'],p['previous']])
    sortnames=['s','plan','hold','previous'];p=e.block('sort',sortnames)
    sorted_=e.call(PREFIX+'sort',p['s'],p['plan'])
    e.branch(e.compare('eq',sorted_,e.const(1)),'unique',values(p,sortnames),'discard',[p['s'],p['hold'],p['previous']])
    p=e.block('unique',sortnames);unique_=e.call(PREFIX+'unique',p['s'],p['plan'])
    e.branch(e.compare('eq',unique_,e.const(1)),'complete',values(p,sortnames),'discard',[p['s'],p['hold'],p['previous']])
    p=e.block('complete',sortnames);e.write(p['s'],p['plan'],e.const(1),48)
    e.branch(healthy(e,p['s']),'done',[p['plan']],'discard',[p['s'],p['hold'],p['previous']])
    p=e.block('done',['plan']);e.ret(p['plan'])
    p=e.block('discard',['s','hold','previous']);e.ret(e.call(PREFIX+'discard',*values(p,['s','hold','previous']),e.const(0)))
    p=e.block('restore',['s','previous']);e.write(p['s'],e.const(80),p['previous']);e.ret(e.const(0))
    e.constant_return('no',0);return e.finish()

def geometry():
    e=fn(PREFIX+'geometry',['s','node']);p=e.block('start',['s','node'])
    previous=e.read(p['s'],e.const(80));plan=e.call(PREFIX+'build',p['s'],p['node'],e.const(0));hold=e.read(p['s'],e.const(80))
    e.branch(e.compare('ne',plan,e.const(0)),'discard',[p['s'],hold,previous],'no')
    p=e.block('discard',['s','hold','previous']);e.ret(e.call(PREFIX+'discard',*values(p,['s','hold','previous']),e.const(1)))
    e.constant_return('no',0);return e.finish()

def decode():
    e=fn(PREFIX+'decode',['s','plan','offset','elements']);p=e.block('start',['s','plan','offset','elements'])
    fields=[e.read(p['s'],p['plan'],8*i) for i in range(8)]
    marker,count,available,span,rank,width,complete,reserved=fields
    good=e.both(e.compare('eq',marker,e.const(MARKER)),e.compare('eq',count,p['elements']),
                e.compare('gt',count,e.const(0)),e.compare('le',count,e.const(CAP)),
                e.compare('gt',available,e.const(0)),e.compare('le',available,e.const(AVAILABLE)),
                e.compare('lt',span,available),e.compare('gt',rank,e.const(0)),e.compare('le',rank,e.const(64)),
                e.compare('eq',width,e.const(RECORD)),e.compare('eq',complete,e.const(1)),
                e.compare('eq',reserved,e.const(0)),e.compare('le',p['offset'],span),healthy(e,p['s']))
    core=['s','plan','offset','elements'];names=core+['low','high']
    e.branch(good,'loop',values(p,core)+[e.const(0),count],'no')
    p=e.block('loop',names)
    e.branch(e.compare('lt',p['low'],p['high']),'record',values(p,names),'no')
    p=e.block('record',names);mid=add(e,p['low'],div(e,sub(e,p['high'],p['low']),e.const(2)))
    key=e.read(p['s'],addr(e,p['plan'],mid))
    e.branch(e.compare('eq',key,p['offset']),'found',[p['s'],p['plan'],p['elements'],mid],'direction',values(p,names)+[mid,key])
    p=e.block('direction',names+['mid','key'])
    e.branch(e.compare('lt',p['offset'],p['key']),'loop',values(p,core)+[p['low'],p['mid']],
             'loop',values(p,core)+[add(e,p['mid'],e.const(1)),p['high']])
    p=e.block('found',['s','plan','elements','mid']);value=e.read(p['s'],addr(e,p['plan'],p['mid']),8)
    good=e.both(e.compare('gt',value,e.const(0)),e.compare('le',value,p['elements']),healthy(e,p['s']))
    e.ret(e.op('select',(good,value,e.const(0))));e.constant_return('no',0);return e.finish()

def wrappers():
    outputs=[]
    e=fn(PUBLIC[0],['s','node']);p=e.block('start',['s','node'])
    old=e.call(PREFIX+'previous_geometry',p['s'],p['node'])
    e.branch(e.compare('eq',old,e.const(1)),'yes',[],'extra',values(p,['s','node']))
    p=e.block('extra',['s','node']);e.ret(e.call(PREFIX+'geometry',*values(p,['s','node'])))
    e.constant_return('yes',1);outputs.append(e.finish())
    e=fn(PUBLIC[1],['s','base','output']);p=e.block('start',['s','base','output'])
    old=e.call(PREFIX+'previous_geometry',p['s'],p['base'])
    e.branch(e.compare('eq',old,e.const(1)),'old',values(p,['s','base','output']),'extra',values(p,['s','base','output']))
    p=e.block('old',['s','base','output']);e.ret(e.call(PREFIX+'previous_plan',*values(p,['s','base','output'])))
    p=e.block('extra',['s','base','output']);e.ret(e.call(PREFIX+'build',*values(p,['s','base','output'])));outputs.append(e.finish())
    e=fn(PUBLIC[2],['s','plan','offset','elements']);p=e.block('start',['s','plan','offset','elements'])
    marker=e.read(p['s'],p['plan']);names=['s','plan','offset','elements']
    e.branch(e.compare('eq',marker,e.const(MARKER)),'extra',values(p,names),'old',values(p,names))
    p=e.block('extra',names);e.ret(e.call(PREFIX+'decode',*values(p,names)))
    p=e.block('old',names);e.ret(e.call(PREFIX+'previous_decode',*values(p,names)));outputs.append(e.finish())
    return outputs

def emit():
    return ''.join([domain(),swap(),sift(),sort(),fill(),unique(),discard(),build(),geometry(),decode(),*wrappers()]).encode('ascii')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_bytes(emit())
