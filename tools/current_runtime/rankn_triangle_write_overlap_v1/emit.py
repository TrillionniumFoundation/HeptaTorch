#!/usr/bin/env python3
"""Emit real HIA overlap operations; this generator never evaluates tensor data."""
from pathlib import Path
import argparse
import hashlib
import json
import re

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repository',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
options=parser.parse_args()
REPO=options.repository.resolve(strict=True)
HERE=options.output.absolute()
EMITTER_RAW=Path(__file__).read_bytes()
PREFIX='rankn_triwrite60013_overlap_'
ORIGINAL=REPO/'tools/current_runtime/rankn_triangle_write_v1/kernels.hepta'
SOURCE_SHA='e50bcec389da244ae480ffdf4228f2d50c835743c9aa2bdf6d32b905cf7b4db0'

class Function:
    def __init__(self,suffix,args,effects='read,write,trap'):
        self.name=PREFIX+suffix
        self.args=args
        self.effects=effects
        self.lines=[]
        self.count=0
        self.labels={}
        self.edges=[]
        self.start=self.block('start',args)
    def block(self,label,args):
        assert label not in self.labels
        values=[label+'_'+name for name,_ in args]
        assert len(values)<=16 and len(values)==len(set(values))
        self.labels[label]=len(values)
        self.lines.append('block '+label+'('+','.join(v+':'+t for v,(_,t) in zip(values,args))+')')
        return values
    def emit(self,kind,op,*args,attrs=None):
        self.count+=1
        name='v'+str(self.count)
        line='  '+name+':'+kind+' = '+op+'('+','.join(args)+')'
        if attrs is not None:
            line+=' '+json.dumps(attrs,separators=(',',':'))
        self.lines.append(line)
        return name
    def const(self,value):
        return self.emit('u64','const',attrs={'value':value})
    def call(self,name,*args):
        return self.emit('u64','call',*args,attrs={'function':name})
    def own(self,suffix,*args):
        return self.call(PREFIX+suffix,*args)
    def op(self,op,*args):
        return self.emit('bool' if op.startswith(('compare.','bool.')) else 'u64',op,*args)
    def jump(self,label,values=()):
        self.edges.append((label,len(values)))
        self.lines.append('  jump '+label+'('+','.join(values)+')')
    def branch(self,condition,left,lv,right,rv):
        self.edges.extend(((left,len(lv)),(right,len(rv))))
        self.lines.append('  branch '+condition+' '+left+'('+','.join(lv)+') '+right+'('+','.join(rv)+')')
    def ret(self,value):
        self.lines.append('  ret('+value+')')
    def load(self,state,base,offset=0):
        at=base if offset==0 else self.op('int.add.wrap',base,self.const(offset))
        return self.call('getw',state,at)
    def done(self):
        for label,count in self.edges:
            assert self.labels.get(label)==count,(self.name,label,count,self.labels.get(label))
        signature=','.join(name+':'+kind for name,(_,kind) in zip(self.start,self.args))
        return 'fn '+self.name+'('+signature+') -> (u64) effects('+self.effects+') entry(start)\n'+'\n'.join(self.lines)+'\nend\n'

def args(*names):
    return [(name,'mutbuf' if name=='s' else 'u64') for name in names]

def error(f,label='corrupt',status=9):
    s,=f.block(label,args('s'))
    f.ret(f.call('terror',s,f.const(status)))

def result(f,label,number):
    f.block(label,[])
    f.ret(f.const(number))

def layout_prune(source):
    """Remove only proven-unreachable clone blocks, retaining a full inverse."""
    def require(value, message):
        if not value:
            raise ValueError(message)
    def identify(value):
        raw=value.encode()
        return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    def blocks(value):
        matches=list(re.finditer(r'^block ([A-Za-z_][A-Za-z0-9_]*)\(',value,re.M))
        require(matches and value.endswith('end\n'),'complete layout block source')
        header=value[:matches[0].start()]
        rows={m[1]:value[m.start():matches[i+1].start() if i+1<len(matches) else len(value)-4]
              for i,m in enumerate(matches)}
        require(len(rows)==len(matches) and header+''.join(rows.values())+'end\n'==value,
                'unique complete layout blocks without hidden source')
        return header,rows
    header,original=blocks(source)
    edges={}
    for name,body in original.items():
        terminal=body.splitlines()[-1].strip()
        branch=re.fullmatch(r'branch [A-Za-z_][A-Za-z0-9_]* ([A-Za-z_][A-Za-z0-9_]*)\([^)]*\) ([A-Za-z_][A-Za-z0-9_]*)\([^)]*\)',terminal)
        jump=re.fullmatch(r'jump ([A-Za-z_][A-Za-z0-9_]*)\([^)]*\)',terminal)
        if branch:
            targets=list(branch.groups())
        elif jump:
            targets=[jump[1]]
        else:
            require(terminal.startswith('ret('),'complete layout terminal')
            targets=[]
        require(all(target in original for target in targets),'every layout edge resolves')
        edges[name]=targets
    reachable=set()
    pending=['start']
    while pending:
        name=pending.pop()
        if name not in reachable:
            require(name in original,'declared layout entry exists')
            reachable.add(name)
            pending.extend(edges[name])
    removed=[name for name in original if name not in reachable]
    require(removed==['storage','offsets','stride_bases','strides','varying',
                     'compare_stride','next_stride','unsupported'],
            'only the eight proven-unreachable legacy alias blocks are removed')
    pruned=header+''.join(body for name,body in original.items() if name in reachable)+'end\n'
    new_header,retained=blocks(pruned)
    require(new_header==header and list(retained)==[name for name in original if name in reachable],
            'all original live layout blocks and their order retained')
    inverse=new_header+''.join(retained[name] if name in retained else original[name]
                              for name in original)+'end\n'
    require(inverse==source,'complete expanded layout source recovered byte for byte')
    proof=dict(status='PASS_COMPLETE_EXPANDED_LAYOUT_SOURCE_INVERSE',
        original_expanded_layout=identify(source),emitted_layout=identify(pruned),
        reachable_blocks=list(retained),removed_unreachable_blocks={name:identify(original[name]) for name in removed},
        complete_original_expanded_layout_inverse=True,live_blocks_unchanged=True,
        only_unreachable_blocks_removed=True)
    return pruned,proof

functions=[]
original_raw=ORIGINAL.read_bytes()
assert hashlib.sha256(original_raw).hexdigest()==SOURCE_SHA
original={m[1]:m[0] for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',original_raw.decode(),re.M)}
layout=original['rankn_triwrite60013_layout'].replace('fn rankn_triwrite60013_layout(','fn '+PREFIX+'layout(',1)
old='storage(sh_s,sh_source,sh_target,sh_rank,sh_source_pointer,sh_target_pointer,sh_source_shape)'
assert layout.count(old)==1
layout=layout.replace(old,'good()',1)
layout,layout_pruning=layout_prune(layout)
functions.append(layout)

# Geometry0=metadata-only canonicalization;1=direct;2=contiguous source copy.
f=Function('geometry',args('s','source','target'))
s,source,target=f.start
one=f.const(1);zero=f.const(0)
allow=f.emit('u64','select',f.op('compare.eq',source,target),one,zero)
p=f.call('dptr',s,source);rank=f.load(s,p)
shape=f.call('rankn_shape_base',s,source);strides=f.call('rankn_stride_base',s,source)
f.jump('scan',[s,rank,shape,strides,rank,one,one,one,allow])
s,rank,shape,strides,index,expected,contiguous,exact,allow=f.block('scan',args('s','rank','shape','strides','index','expected','contiguous','exact','allow'))
f.branch(f.op('compare.gt',index,f.const(0)),'axis',[s,rank,shape,strides,index,expected,contiguous,exact,allow],'classified',[s,rank,shape,strides,contiguous,exact,allow])
s,rank,shape,strides,index,expected,contiguous,exact,allow=f.block('axis',args('s','rank','shape','strides','index','expected','contiguous','exact','allow'))
one=f.const(1);zero=f.const(0);axis=f.op('int.sub.wrap',index,one);delta=f.op('int.mul.wrap',axis,f.const(8))
size=f.call('getw',s,f.op('int.add.wrap',shape,delta));stride=f.call('getw',s,f.op('int.add.wrap',strides,delta))
match=f.op('compare.eq',stride,expected);trivial=f.op('compare.eq',size,one)
cont=f.op('bool.and',f.op('compare.eq',contiguous,one),f.op('bool.or',match,trivial))
ex=f.op('bool.and',f.op('compare.eq',exact,one),match)
nextcont=f.emit('u64','select',cont,one,zero);nextex=f.emit('u64','select',ex,one,zero)
extent=f.emit('u64','select',f.op('compare.gt',size,zero),size,one)
f.jump('scan',[s,rank,shape,strides,axis,f.op('int.mul.wrap',expected,extent),nextcont,nextex,allow])
s,rank,shape,strides,contiguous,exact,allow=f.block('classified',args('s','rank','shape','strides','contiguous','exact','allow'))
f.branch(f.op('compare.eq',contiguous,f.const(1)),'exact',[exact],'noncontiguous',[s,rank,shape,strides,allow])
exact,=f.block('exact',args('exact'));f.ret(exact)
s,rank,shape,strides,allow=f.block('noncontiguous',args('s','rank','shape','strides','allow'))
small=f.op('bool.and',f.op('compare.eq',allow,f.const(1)),f.op('compare.le',rank,f.const(3)))
f.branch(small,'direct',[],'batch_setup',[s,rank,shape,strides,allow])
s,rank,shape,strides,allow=f.block('batch_setup',args('s','rank','shape','strides','allow'))
batchaxes=f.op('int.sub.wrap',rank,f.const(2));rowat=f.op('int.add.wrap',shape,f.op('int.mul.wrap',batchaxes,f.const(8)))
rows=f.load(s,rowat);columns=f.load(s,rowat,8)
f.jump('batches',[s,shape,strides,batchaxes,f.op('int.mul.wrap',rows,columns),allow])
s,shape,strides,index,expected,allow=f.block('batches',args('s','shape','strides','index','expected','allow'))
f.branch(f.op('compare.gt',index,f.const(0)),'batch_axis',[s,shape,strides,index,expected,allow],'direct',[])
s,shape,strides,index,expected,allow=f.block('batch_axis',args('s','shape','strides','index','expected','allow'))
one=f.const(1);zero=f.const(0);axis=f.op('int.sub.wrap',index,one);delta=f.op('int.mul.wrap',axis,f.const(8))
size=f.call('getw',s,f.op('int.add.wrap',shape,delta));stride=f.call('getw',s,f.op('int.add.wrap',strides,delta))
trivial=f.op('bool.or',f.op('compare.eq',stride,zero),f.op('compare.eq',size,one))
skip=f.op('bool.and',f.op('compare.eq',allow,one),f.op('bool.and',f.op('compare.eq',axis,zero),trivial))
f.branch(skip,'batches',[s,shape,strides,axis,expected,allow],'batch_compare',[s,shape,strides,axis,expected,allow,size,stride])
s,shape,strides,index,expected,allow,size,stride=f.block('batch_compare',args('s','shape','strides','index','expected','allow','size','stride'))
f.branch(f.op('compare.eq',stride,expected),'batches',[s,shape,strides,index,f.op('int.mul.wrap',expected,size),allow],'copy',[])
result(f,'direct',1);result(f,'copy',2);functions.append(f.done())

# Fallback copy_ rejects varying zero strides before any temporary or write.
f=Function('copyback_safe',args('s','target'))
s,target=f.start
p=f.call('dptr',s,target);rank=f.load(s,p)
shape=f.call('rankn_shape_base',s,target);strides=f.call('rankn_stride_base',s,target)
f.jump('axes',[s,rank,shape,strides,f.const(0)])
s,rank,shape,strides,index=f.block('axes',args('s','rank','shape','strides','index'))
f.branch(f.op('compare.lt',index,rank),'axis',[s,rank,shape,strides,index],'good',[])
s,rank,shape,strides,index=f.block('axis',args('s','rank','shape','strides','index'))
delta=f.op('int.mul.wrap',index,f.const(8));size=f.call('getw',s,f.op('int.add.wrap',shape,delta));stride=f.call('getw',s,f.op('int.add.wrap',strides,delta))
bad=f.op('bool.and',f.op('compare.gt',size,f.const(1)),f.op('compare.eq',stride,f.const(0)))
f.branch(bad,'unsupported',[s],'axes',[s,rank,shape,strides,f.op('int.add.wrap',index,f.const(1))])
result(f,'good',1);error(f,'unsupported',7);functions.append(f.done())

# The CPU kernel counts only batch axes with nonzero destination strides.
f=Function('batchcount',args('s','target'))
s,target=f.start
p=f.call('dptr',s,target);rank=f.load(s,p);count=f.load(s,p,8)
shape=f.call('rankn_shape_base',s,target);strides=f.call('rankn_stride_base',s,target)
f.jump('axes',[s,f.op('int.sub.wrap',rank,f.const(2)),shape,strides,f.const(0),f.const(1),count])
s,rank,shape,strides,index,product,limit=f.block('axes',args('s','rank','shape','strides','index','product','limit'))
f.branch(f.op('compare.lt',index,rank),'axis',[s,rank,shape,strides,index,product,limit],'done',[product])
s,rank,shape,strides,index,product,limit=f.block('axis',args('s','rank','shape','strides','index','product','limit'))
delta=f.op('int.mul.wrap',index,f.const(8));stride=f.call('getw',s,f.op('int.add.wrap',strides,delta));size=f.call('getw',s,f.op('int.add.wrap',shape,delta))
nextindex=f.op('int.add.wrap',index,f.const(1))
f.branch(f.op('compare.eq',stride,f.const(0)),'axes',[s,rank,shape,strides,nextindex,product,limit],'multiply',[s,rank,shape,strides,nextindex,product,limit,size])
s,rank,shape,strides,index,product,limit,size=f.block('multiply',args('s','rank','shape','strides','index','product','limit','size'))
nonzero=f.op('compare.ne',product,f.const(0));f.branch(nonzero,'bounded',[s,rank,shape,strides,index,product,limit,size],'corrupt',[s])
s,rank,shape,strides,index,product,limit,size=f.block('bounded',args('s','rank','shape','strides','index','product','limit','size'))
bound=f.op('int.div.checked',limit,product);safe=f.op('compare.le',size,bound)
f.branch(safe,'axes',[s,rank,shape,strides,index,f.op('int.mul.wrap',product,size),limit],'corrupt',[s])
product,=f.block('done',args('product'));f.ret(product);error(f);functions.append(f.done())

# kind0=batch, kind1=row, kind2=column; canonical handles metadata-only as_strided.
f=Function('stride',args('s','layout','canonical','kind'))
s,layout,canonical,kind=f.start
p=f.call('dptr',s,layout);rank=f.load(s,p)
shape=f.call('rankn_shape_base',s,layout);strides=f.call('rankn_stride_base',s,layout)
rowaxis=f.op('int.sub.wrap',rank,f.const(2));rowdelta=f.op('int.mul.wrap',rowaxis,f.const(8))
rows=f.call('getw',s,f.op('int.add.wrap',shape,rowdelta));columns=f.load(s,f.op('int.add.wrap',shape,rowdelta),8)
f.branch(f.op('compare.eq',kind,f.const(0)),'batch',[s,rank,strides,rows,columns,canonical],'matrix',[s,strides,rowdelta,columns,canonical,kind])
s,rank,strides,rows,columns,canonical=f.block('batch',args('s','rank','strides','rows','columns','canonical'))
f.branch(f.op('compare.gt',rank,f.const(2)),'batch_axis',[s,rank,strides,rows,columns,canonical],'one',[])
s,rank,strides,rows,columns,canonical=f.block('batch_axis',args('s','rank','strides','rows','columns','canonical'))
axis=f.op('int.sub.wrap',rank,f.const(3));at=f.op('int.add.wrap',strides,f.op('int.mul.wrap',axis,f.const(8)))
raw=f.load(s,at);one=f.const(1);positive=f.emit('u64','select',f.op('compare.gt',raw,f.const(0)),raw,one)
contiguous=f.op('int.mul.wrap',rows,columns)
value=f.emit('u64','select',f.op('compare.eq',canonical,one),contiguous,positive);f.ret(value)
s,strides,rowdelta,columns,canonical,kind=f.block('matrix',args('s','strides','rowdelta','columns','canonical','kind'))
isrow=f.op('compare.eq',kind,f.const(1));extra=f.emit('u64','select',isrow,f.const(0),f.const(8))
at=f.op('int.add.wrap',strides,f.op('int.add.wrap',rowdelta,extra));raw=f.load(s,at)
contiguous=f.emit('u64','select',isrow,columns,f.const(1))
value=f.emit('u64','select',f.op('compare.eq',canonical,f.const(1)),contiguous,raw);f.ret(value)
result(f,'one',1);functions.append(f.done())

# Return checked relative offset+1; zero denotes a span error, never wrapping.
f=Function('advance',args('offset','index','stride','available'),effects='trap')
offset,index,stride,available=f.start
safe=f.op('bool.and',f.op('compare.ne',available,f.const(0)),f.op('compare.lt',offset,available))
f.branch(safe,'index',[offset,index,stride,available],'bad',[])
offset,index,stride,available=f.block('index',args('offset','index','stride','available'))
f.branch(f.op('compare.eq',index,f.const(0)),'done',[offset],'bound',[offset,index,stride,available])
offset,index,stride,available=f.block('bound',args('offset','index','stride','available'))
remaining=f.op('int.sub.wrap',f.op('int.sub.wrap',available,f.const(1)),offset)
bound=f.op('int.div.checked',remaining,index)
f.branch(f.op('compare.le',stride,bound),'accumulate',[offset,index,stride],'bad',[])
offset,index,stride=f.block('accumulate',args('offset','index','stride'))
value=f.op('int.add.wrap',offset,f.op('int.mul.wrap',index,stride));f.jump('done',[value])
offset,=f.block('done',args('offset'));f.ret(f.op('int.add.wrap',offset,f.const(1)))
result(f,'bad',0);functions.append(f.done())

# All coordinates are bounded against the target Storage's remaining elements.
f=Function('address',args('s','layout','storage','canonical','batch','row','column'))
s,layout,storage,canonical,batch,row,column=f.start
available=f.call('rankn_clone_common_available',s,storage)
f.branch(f.op('compare.ne',available,f.const(0)),'batch',[s,layout,storage,canonical,batch,row,column,available,f.const(1)],'corrupt',[s])
for label,kind,coordinate,nextlabel in [('batch',0,'batch','row'),('row',1,'row','column'),('column',2,'column','done')]:
    s,layout,storage,canonical,batch,row,column,available,encoded=f.block(label,args('s','layout','storage','canonical','batch','row','column','available','encoded'))
    stride=f.own('stride',s,layout,canonical,f.const(kind))
    coord={'batch':batch,'row':row,'column':column}[coordinate]
    result_offset=f.own('advance',f.op('int.sub.wrap',encoded,f.const(1)),coord,stride,available)
    good=f.op('compare.ne',result_offset,f.const(0))
    passed=[s,layout,storage,canonical,batch,row,column,available,result_offset] if nextlabel!='done' else [s,storage,result_offset]
    f.branch(good,nextlabel,passed,'corrupt',[s])
s,storage,encoded=f.block('done',args('s','storage','encoded'))
p=f.call('dptr',s,storage);data=f.load(s,p,16);dtype=f.call('tensor_dtype',s,storage);width=f.call('dtype_width',dtype)
delta=f.op('int.mul.wrap',f.op('int.sub.wrap',encoded,f.const(1)),width)
f.ret(f.op('int.add.wrap',data,delta));error(f);functions.append(f.done())

# kind0 stores zero, kind1 copies and canonicalizes Bool as CPU c10::load does.
f=Function('element',args('s','source','target','canonical','batch','row','column','kind','write'))
s,source,target,canonical,batch,row,column,kind,write=f.start
sp=f.call('dptr',s,source);tp=f.call('dptr',s,target)
sd=f.load(s,sp,16);td=f.load(s,tp,16);same=f.op('compare.eq',sd,td)
targetlayout=f.emit('u64','select',same,source,target)
targetcanonical=f.emit('u64','select',same,canonical,f.const(0))
sa=f.own('address',s,source,source,canonical,batch,row,column)
ta=f.own('address',s,targetlayout,target,targetcanonical,batch,row,column)
safe=f.op('bool.and',f.op('compare.ne',sa,f.const(0)),f.op('compare.ne',ta,f.const(0)))
f.branch(safe,'write_gate',[s,source,sa,ta,kind,write],'failed',[])
s,source,sa,ta,kind,write=f.block('write_gate',args('s','source','sa','ta','kind','write'))
f.branch(f.op('compare.ne',write,f.const(0)),'value',[s,source,sa,ta,kind],'good',[])
s,source,sa,ta,kind=f.block('value',args('s','source','sa','ta','kind'))
dtype=f.call('tensor_dtype',s,source);width=f.call('dtype_width',dtype)
f.branch(f.op('compare.eq',kind,f.const(0)),'store',[s,ta,width,f.const(0)],'copy',[s,sa,ta,width,dtype])
s,sa,ta,width,dtype=f.block('copy',args('s','sa','ta','width','dtype'))
raw=f.call('typed_load',s,sa,width);zero=f.const(0);one=f.const(1)
boolean=f.emit('u64','select',f.op('compare.ne',raw,zero),one,zero)
word=f.emit('u64','select',f.op('compare.eq',dtype,one),boolean,raw)
f.jump('store',[s,ta,width,word])
s,ta,width,value=f.block('store',args('s','ta','width','value'))
stored=f.call('typed_store',s,ta,width,value)
f.branch(f.op('compare.ne',stored,f.const(0)),'good',[],'corrupt',[s])
result(f,'good',1);result(f,'failed',0);error(f);functions.append(f.done())

# Each row clears its masked columns first, then copies its selected columns.
f=Function('row',args('s','source','target','canonical','direct','batch','row','action','diagonal','write'))
s,source,target,canonical,direct,batch,row,action,diagonal,write=f.start
p=f.call('dptr',s,source);rank=f.load(s,p);shape=f.call('rankn_shape_base',s,source)
at=f.op('int.add.wrap',shape,f.op('int.mul.wrap',f.op('int.sub.wrap',rank,f.const(2)),f.const(8)))
rows=f.load(s,at);columns=f.load(s,at,8)
f.jump('columns',[s,source,target,canonical,direct,batch,row,action,diagonal,write,rows,columns,f.const(0),f.const(0)])
s,source,target,canonical,direct,batch,row,action,diagonal,write,rows,columns,phase,column=f.block('columns',args('s','source','target','canonical','direct','batch','row','action','diagonal','write','rows','columns','phase','column'))
vals=[s,source,target,canonical,direct,batch,row,action,diagonal,write,rows,columns,phase,column]
f.branch(f.op('compare.lt',column,columns),'mask',vals,'phase_done',vals)
s,source,target,canonical,direct,batch,row,action,diagonal,write,rows,columns,phase,column=f.block('mask',args('s','source','target','canonical','direct','batch','row','action','diagonal','write','rows','columns','phase','column'))
index=f.op('int.add.wrap',f.op('int.mul.wrap',row,columns),column)
mask=f.call('rankn_triangle60010_mask',index,rows,columns,diagonal,action)
vals=[s,source,target,canonical,direct,batch,row,action,diagonal,write,rows,columns,phase,column]
nextvals=vals[:-1]+[f.op('int.add.wrap',column,f.const(1))]
f.branch(f.op('compare.eq',mask,phase),'element',vals,'columns',nextvals)
s,source,target,canonical,direct,batch,row,action,diagonal,write,rows,columns,phase,column=f.block('element',args('s','source','target','canonical','direct','batch','row','action','diagonal','write','rows','columns','phase','column'))
out=f.own('element',s,source,target,canonical,batch,row,column,phase,write)
nextvals=[s,source,target,canonical,direct,batch,row,action,diagonal,write,rows,columns,phase,f.op('int.add.wrap',column,f.const(1))]
f.branch(f.op('compare.eq',out,f.const(1)),'columns',nextvals,'failed',[])
s,source,target,canonical,direct,batch,row,action,diagonal,write,rows,columns,phase,column=f.block('phase_done',args('s','source','target','canonical','direct','batch','row','action','diagonal','write','rows','columns','phase','column'))
copy_phase=f.op('bool.and',f.op('compare.eq',phase,f.const(0)),f.op('compare.eq',direct,f.const(0)))
f.branch(copy_phase,'columns',[s,source,target,canonical,direct,batch,row,action,diagonal,write,rows,columns,f.const(1),f.const(0)],'good',[])
result(f,'good',1);result(f,'failed',0);functions.append(f.done())

f=Function('visit',args('s','source','target','canonical','direct','action','diagonal','write'))
s,source,target,canonical,direct,action,diagonal,write=f.start
p=f.call('dptr',s,source);rank=f.load(s,p);shape=f.call('rankn_shape_base',s,source)
at=f.op('int.add.wrap',shape,f.op('int.mul.wrap',f.op('int.sub.wrap',rank,f.const(2)),f.const(8)))
rows=f.load(s,at);batches=f.own('batchcount',s,target)
f.branch(f.op('compare.ne',batches,f.const(0)),'batches',[s,source,target,canonical,direct,action,diagonal,write,rows,batches,f.const(0)],'corrupt',[s])
s,source,target,canonical,direct,action,diagonal,write,rows,batches,batch=f.block('batches',args('s','source','target','canonical','direct','action','diagonal','write','rows','batches','batch'))
f.branch(f.op('compare.lt',batch,batches),'rows',[s,source,target,canonical,direct,action,diagonal,write,rows,batches,batch,f.const(0)],'good',[])
s,source,target,canonical,direct,action,diagonal,write,rows,batches,batch,row=f.block('rows',args('s','source','target','canonical','direct','action','diagonal','write','rows','batches','batch','row'))
f.branch(f.op('compare.lt',row,rows),'row',[s,source,target,canonical,direct,action,diagonal,write,rows,batches,batch,row],'batches',[s,source,target,canonical,direct,action,diagonal,write,rows,batches,f.op('int.add.wrap',batch,f.const(1))])
s,source,target,canonical,direct,action,diagonal,write,rows,batches,batch,row=f.block('row',args('s','source','target','canonical','direct','action','diagonal','write','rows','batches','batch','row'))
out=f.own('row',s,source,target,canonical,direct,batch,row,action,diagonal,write)
f.branch(f.op('compare.eq',out,f.const(1)),'rows',[s,source,target,canonical,direct,action,diagonal,write,rows,batches,batch,f.op('int.add.wrap',row,f.const(1))],'failed',[])
result(f,'good',1);result(f,'failed',0);error(f);functions.append(f.done())

f=Function('execute',args('s','source','target','canonical','direct','action','diagonal'))
s,source,target,canonical,direct,action,diagonal=f.start
pre=f.own('visit',s,source,target,canonical,direct,action,diagonal,f.const(0))
f.branch(f.op('compare.eq',pre,f.const(1)),'write',[s,source,target,canonical,direct,action,diagonal],'failed',[])
s,source,target,canonical,direct,action,diagonal=f.block('write',args('s','source','target','canonical','direct','action','diagonal'))
f.ret(f.own('visit',s,source,target,canonical,direct,action,diagonal,f.const(1)))
result(f,'failed',0);functions.append(f.done())

# For contiguous temporary -> target copy_, TensorIterator inserts original axes
# from inner to outer. On varying positive-stride axes its order is the tuple
# (target stride, extent, -original axis). Singleton axes contribute no offset.
# The source is an owned contiguous tensor, so every copied value remains native.
def copyback_key_less(f,s,target,left,right):
    shape=f.call('rankn_shape_base',s,target)
    strides=f.call('rankn_stride_base',s,target)
    ld=f.op('int.mul.wrap',left,f.const(8));rd=f.op('int.mul.wrap',right,f.const(8))
    ls=f.call('getw',s,f.op('int.add.wrap',strides,ld));rs=f.call('getw',s,f.op('int.add.wrap',strides,rd))
    ln=f.call('getw',s,f.op('int.add.wrap',shape,ld));rn=f.call('getw',s,f.op('int.add.wrap',shape,rd))
    dimension=f.op('bool.or',f.op('compare.lt',ln,rn),
        f.op('bool.and',f.op('compare.eq',ln,rn),f.op('compare.gt',left,right)))
    return f.op('bool.or',f.op('compare.lt',ls,rs),
        f.op('bool.and',f.op('compare.eq',ls,rs),dimension))

f=Function('copyback',args('s','source','target'))
s,source,target=f.start
f.jump('pass',[s,source,target,f.const(0)])
s,source,target,write=f.block('pass',args('s','source','target','write'))
f.jump('items',[s,source,target,write,f.const(0)])
s,source,target,write,index=f.block('items',args('s','source','target','write','index'))
p=f.call('dptr',s,source);count=f.load(s,p,8)
f.branch(f.op('compare.lt',index,count),'begin',[s,source,target,write,index],'pass_done',[s,source,target,write])
s,source,target,write,index=f.block('begin',args('s','source','target','write','index'))
p=f.call('dptr',s,target);rank=f.load(s,p)
f.jump('axes',[s,source,target,write,index,index,f.const(0),rank])
s,source,target,write,index,remaining,logical,previous=f.block('axes',args('s','source','target','write','index','remaining','logical','previous'))
p=f.call('dptr',s,target);rank=f.load(s,p)
f.jump('scan',[s,source,target,write,index,remaining,logical,previous,f.const(0),rank])
s,source,target,write,index,remaining,logical,previous,axis,best=f.block('scan',args('s','source','target','write','index','remaining','logical','previous','axis','best'))
p=f.call('dptr',s,target);rank=f.load(s,p)
values=[s,source,target,write,index,remaining,logical,previous,axis,best]
f.branch(f.op('compare.lt',axis,rank),'candidate',values,'selected',[s,source,target,write,index,remaining,logical,best])
s,source,target,write,index,remaining,logical,previous,axis,best=f.block('candidate',args('s','source','target','write','index','remaining','logical','previous','axis','best'))
shape=f.call('rankn_shape_base',s,target)
size=f.call('getw',s,f.op('int.add.wrap',shape,f.op('int.mul.wrap',axis,f.const(8))))
values=[s,source,target,write,index,remaining,logical,previous,axis,best]
nextvalues=values[:-2]+[f.op('int.add.wrap',axis,f.const(1)),best]
f.branch(f.op('compare.gt',size,f.const(1)),'eligible',values,'scan',nextvalues)
s,source,target,write,index,remaining,logical,previous,axis,best=f.block('eligible',args('s','source','target','write','index','remaining','logical','previous','axis','best'))
p=f.call('dptr',s,target);rank=f.load(s,p)
values=[s,source,target,write,index,remaining,logical,previous,axis,best]
f.branch(f.op('compare.eq',previous,rank),'choose',values,'after_previous',values)
s,source,target,write,index,remaining,logical,previous,axis,best=f.block('after_previous',args('s','source','target','write','index','remaining','logical','previous','axis','best'))
allowed=copyback_key_less(f,s,target,previous,axis)
values=[s,source,target,write,index,remaining,logical,previous,axis,best]
nextvalues=values[:-2]+[f.op('int.add.wrap',axis,f.const(1)),best]
f.branch(allowed,'choose',values,'scan',nextvalues)
s,source,target,write,index,remaining,logical,previous,axis,best=f.block('choose',args('s','source','target','write','index','remaining','logical','previous','axis','best'))
p=f.call('dptr',s,target);rank=f.load(s,p)
values=[s,source,target,write,index,remaining,logical,previous,axis,best]
nextvalues=values[:-2]+[f.op('int.add.wrap',axis,f.const(1)),axis]
f.branch(f.op('compare.eq',best,rank),'scan',nextvalues,'compare_best',values)
s,source,target,write,index,remaining,logical,previous,axis,best=f.block('compare_best',args('s','source','target','write','index','remaining','logical','previous','axis','best'))
earlier=copyback_key_less(f,s,target,axis,best)
selected=f.emit('u64','select',earlier,axis,best)
f.jump('scan',[s,source,target,write,index,remaining,logical,previous,f.op('int.add.wrap',axis,f.const(1)),selected])
s,source,target,write,index,remaining,logical,best=f.block('selected',args('s','source','target','write','index','remaining','logical','best'))
p=f.call('dptr',s,target);rank=f.load(s,p)
f.branch(f.op('compare.eq',best,rank),'complete_index',[s,source,target,write,index,remaining,logical],'coordinate',[s,source,target,write,index,remaining,logical,best])
s,source,target,write,index,remaining,logical,axis=f.block('coordinate',args('s','source','target','write','index','remaining','logical','axis'))
shape=f.call('rankn_shape_base',s,target);strides=f.call('rankn_stride_base',s,source)
delta=f.op('int.mul.wrap',axis,f.const(8))
size=f.call('getw',s,f.op('int.add.wrap',shape,delta))
stride=f.call('getw',s,f.op('int.add.wrap',strides,delta))
quotient=f.op('int.div.checked',remaining,size)
coordinate=f.op('int.sub.wrap',remaining,f.op('int.mul.wrap',quotient,size))
p=f.call('dptr',s,source);count=f.load(s,p,8)
position=f.own('advance',logical,coordinate,stride,count)
f.branch(f.op('compare.ne',position,f.const(0)),'axes',
    [s,source,target,write,index,quotient,f.op('int.sub.wrap',position,f.const(1)),axis],'corrupt',[s])
s,source,target,write,index,remaining,logical=f.block('complete_index',args('s','source','target','write','index','remaining','logical'))
p=f.call('dptr',s,source);count=f.load(s,p,8)
safe=f.op('bool.and',f.op('compare.eq',remaining,f.const(0)),f.op('compare.lt',logical,count))
f.branch(safe,'element',[s,source,target,write,index,logical],'corrupt',[s])
s,source,target,write,index,logical=f.block('element',args('s','source','target','write','index','logical'))
out=f.call('rankn_triwrite60013_element',s,source,target,logical,f.const(1),f.const(9223372036854775807),write)
f.branch(f.op('compare.eq',out,f.const(1)),'items',[s,source,target,write,f.op('int.add.wrap',index,f.const(1))],'failed',[])
s,source,target,write=f.block('pass_done',args('s','source','target','write'))
f.branch(f.op('compare.eq',write,f.const(0)),'pass',[s,source,target,f.const(1)],'good',[])
result(f,'good',1);result(f,'failed',0);error(f);functions.append(f.done())

# Temporary is a published native tensor and is released before Version commit.
f=Function('temporary',args('s','source','target','action','diagonal','copyback'))
s,source,target,action,diagonal,copyback=f.start
same=f.op('compare.eq',copyback,f.const(1))
maskaction=f.emit('u64','select',same,action,f.const(1))
maskdiagonal=f.emit('u64','select',same,diagonal,f.const(9223372036854775807))
startnode=f.call('getw',s,f.const(8))
node=f.call('rankn_triangle60010_tensor',s,source,maskaction,maskdiagonal)
f.branch(f.op('compare.ne',node,f.const(0)),'publish',[s,target,action,diagonal,copyback,startnode,node],'failed',[])
s,target,action,diagonal,copyback,startnode,node=f.block('publish',args('s','target','action','diagonal','copyback','startnode','node'))
handle=f.call('rankn_created_result',s,node,startnode)
f.branch(f.op('compare.ne',handle,f.const(0)),'kind',[s,target,action,diagonal,copyback,node,handle],'failed',[])
s,target,action,diagonal,copyback,node,handle=f.block('kind',args('s','target','action','diagonal','copyback','node','handle'))
f.branch(f.op('compare.eq',copyback,f.const(1)),'copyback',[s,target,node,handle],'source_copy',[s,target,action,diagonal,node,handle])
s,target,node,handle=f.block('copyback',args('s','target','node','handle'))
out=f.own('copyback',s,node,target)
f.branch(f.op('compare.eq',out,f.const(1)),'drop',[s,handle],'failed',[])
s,target,action,diagonal,node,handle=f.block('source_copy',args('s','target','action','diagonal','node','handle'))
out=f.own('execute',s,node,target,f.const(0),f.const(0),action,diagonal)
f.branch(f.op('compare.eq',out,f.const(1)),'drop',[s,handle],'failed',[])
s,handle=f.block('drop',args('s','handle'))
out=f.call('rankn_drop_tensor',s,handle)
f.ret(out);result(f,'failed',0);functions.append(f.done())

f=Function('tensor',args('s','source','target','action','diagonal'))
s,source,target,action,diagonal=f.start
layout=f.own('layout',s,source,target)
f.branch(f.op('compare.eq',layout,f.const(1)),'version',[s,source,target,action,diagonal],'failed',[])
s,source,target,action,diagonal=f.block('version',args('s','source','target','action','diagonal'))
can=f.call('version_can_bump',s,target,f.const(1))
f.branch(f.op('compare.eq',can,f.const(1)),'empty',[s,source,target,action,diagonal],'failed',[])
s,source,target,action,diagonal=f.block('empty',args('s','source','target','action','diagonal'))
p=f.call('dptr',s,source);count=f.load(s,p,8)
f.branch(f.op('compare.eq',count,f.const(0)),'commit',[s,target],'classify',[s,source,target,action,diagonal])
s,source,target,action,diagonal=f.block('classify',args('s','source','target','action','diagonal'))
one=f.const(1);two=f.const(2)
maskaction=f.emit('u64','select',f.op('compare.eq',f.op('bit.and',action,one),one),one,two)
geometry=f.own('geometry',s,source,target)
f.branch(f.op('compare.eq',source,target),'inplace',[s,source,target,maskaction,diagonal,geometry],'out',[s,source,target,maskaction,diagonal,geometry])
s,source,target,action,diagonal,geometry=f.block('inplace',args('s','source','target','action','diagonal','geometry'))
f.branch(f.op('compare.eq',geometry,f.const(1)),'direct',[s,source,target,action,diagonal],'copyback_safe',[s,source,target,action,diagonal])
s,source,target,action,diagonal=f.block('direct',args('s','source','target','action','diagonal'))
out=f.own('execute',s,source,target,f.const(0),f.const(1),action,diagonal)
f.branch(f.op('compare.eq',out,f.const(1)),'commit',[s,target],'failed',[])
s,source,target,action,diagonal=f.block('copyback_safe',args('s','source','target','action','diagonal'))
safe=f.own('copyback_safe',s,target)
f.branch(f.op('compare.eq',safe,f.const(1)),'copyback',[s,source,target,action,diagonal],'failed',[])
s,source,target,action,diagonal=f.block('copyback',args('s','source','target','action','diagonal'))
out=f.own('temporary',s,source,target,action,diagonal,f.const(1))
f.branch(f.op('compare.eq',out,f.const(1)),'commit',[s,target],'failed',[])
s,source,target,action,diagonal,geometry=f.block('out',args('s','source','target','action','diagonal','geometry'))
f.branch(f.op('compare.eq',geometry,f.const(2)),'source_copy',[s,source,target,action,diagonal],'direct_out',[s,source,target,action,diagonal,geometry])
s,source,target,action,diagonal=f.block('source_copy',args('s','source','target','action','diagonal'))
out=f.own('temporary',s,source,target,action,diagonal,f.const(0))
f.branch(f.op('compare.eq',out,f.const(1)),'commit',[s,target],'failed',[])
s,source,target,action,diagonal,geometry=f.block('direct_out',args('s','source','target','action','diagonal','geometry'))
canonical=f.emit('u64','select',f.op('compare.eq',geometry,f.const(0)),f.const(1),f.const(0))
out=f.own('execute',s,source,target,canonical,f.const(0),action,diagonal)
f.branch(f.op('compare.eq',out,f.const(1)),'commit',[s,target],'failed',[])
s,target=f.block('commit',args('s','target'));f.ret(f.call('bump_version',s,target))
result(f,'failed',0);functions.append(f.done())

# Preserve header validation, noAD/stale priority, canonical handles and response.
command=original['rankn_triwrite60013_command']
assert command.count('fn rankn_triwrite60013_command(')==1
assert command.count('{"function":"rankn_triwrite60013_tensor"}')==1
command=command.replace('fn rankn_triwrite60013_command(','fn '+PREFIX+'command(',1)
command=command.replace('{"function":"rankn_triwrite60013_tensor"}','{"function":"'+PREFIX+'tensor"}',1)
functions.append(command)
kernel=''.join(functions).encode()
matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',kernel,re.M))
assert b''.join(m[0] for m in matches)==kernel
names={m[1].decode() for m in matches}
assert len(matches)==len(names)==len(functions)==15
assert all(name.startswith(PREFIX) for name in names)
calls=set(re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"',kernel))
assert all(name.decode() in names for name in calls if name.decode().startswith(PREFIX))
assert ORIGINAL.read_bytes()==original_raw and Path(__file__).read_bytes()==EMITTER_RAW
HERE.mkdir(parents=True,exist_ok=False)
(HERE/'kernels.hepta').write_bytes(kernel)
(HERE/'emitter.py').write_bytes(EMITTER_RAW)
proof=dict(schema='heptatorch.triangle-write-overlap.hia-emission.v1',
    status='PASS_COMPLETE_HIA_EMISSION_ONLY',
    original=dict(path=ORIGINAL.relative_to(REPO).as_posix(),bytes=len(original_raw),sha256=SOURCE_SHA),
    emitter=dict(bytes=len(EMITTER_RAW),sha256=hashlib.sha256(EMITTER_RAW).hexdigest()),
    kernels=dict(bytes=len(kernel),sha256=hashlib.sha256(kernel).hexdigest()),
    functions={m[1].decode():dict(bytes=len(m[0]),sha256=hashlib.sha256(m[0]).hexdigest()) for m in matches},
    dependencies=sorted(name.decode() for name in calls if name.decode() not in names),
    parent_sha256='b7115fe28db4ded7c49e9af18fd78dfde6f8aed69c6598d6fa968528bcbe21dc',
    parent_functions=2330,expected_composed_functions=2346,
    layout_pruning=layout_pruning,
    original_kernel_unchanged=True,host_tensor_arithmetic=False,
    original_population_modified=False,native_compiler_executed=False,native_runtime_executed=False,
    actual_torch_comparison=False,all_1008_diagnostic_gaps_closed=False,
    full_pytorch_rewrite_complete=False)
(HERE/'emission.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps(proof,sort_keys=True))
