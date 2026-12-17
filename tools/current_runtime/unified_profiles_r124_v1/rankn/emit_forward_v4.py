#!/usr/bin/env python3
"""Preserve the fixed MKL folded-MM K=1 product's signed zero in HIA."""
import hashlib
PREFIX='ranknmmad3128_'
def pin(s):
    b=s.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def emit_forward(B,current):
    B.PREFIX=PREFIX;F,args,result=B.Function,B.args,B.result
    new,replacements,inverses={},{},[]
    names=('s','a','b','shape','batch','row','column','dtype','inner','batchrank')
    f=F('forward_point',args(*names));s,a,b,shape,batch,row,col,dtype,inner,brank=f.start
    f.branch(f.op('compare.eq',inner,f.const(1)),'route',list(f.start),'previous',list(f.start))
    values=f.block('route',args(*names));s,a,b,shape,batch,row,col,dtype,inner,brank=values
    route=f.own('fold_route',s,a,b)
    ar=f.load(s,f.call('dptr',s,a));br=f.load(s,f.call('dptr',s,b))
    left=f.op('bool.and',f.op('compare.eq',route,f.const(1)),f.op('compare.eq',br,f.const(2)))
    right=f.op('bool.and',f.op('compare.eq',route,f.const(2)),f.op('compare.eq',ar,f.const(2)))
    f.branch(f.op('bool.or',left,right),'product',values,'previous',values)
    values=f.block('product',args(*names));s,a,b,shape,batch,row,col,dtype,inner,brank=values
    av=f.call('ranknmm_restore_v1_value',s,a,brank,shape,batch,row,f.const(0),f.const(0),dtype)
    bv=f.call('ranknmm_restore_v1_value',s,b,brank,shape,batch,f.const(0),col,f.const(1),dtype)
    good=f.op('compare.eq',f.call('getw',s,f.const(0)),f.const(0))
    f.branch(good,'multiply',[dtype,av,bv],'zero',[])
    dtype,av,bv=f.block('multiply',args('dtype','a','b'));f.ret(f.own('multiply',dtype,av,bv))
    values=f.block('previous',args(*names));f.ret(f.call('ranknmm_restore_v1_point',*values))
    result(f,'zero',0);new[f.name]=f.done()

    original_name='ranknmm_restore_v1_fill';new_name=PREFIX+'forward_fill'
    original=current[original_name]
    before='"function":"ranknmm_restore_v1_point"';after='"function":"'+PREFIX+'forward_point"'
    if original.count(before)!=1:raise ValueError('one complete original fill point callsite')
    body=original.replace('fn '+original_name+'(', 'fn '+new_name+'(',1).replace(before,after)
    inverse=body.replace('fn '+new_name+'(', 'fn '+original_name+'(',1).replace(after,before)
    if inverse!=original:raise ValueError('whole original forward fill inverse')
    new[new_name]=body
    inverses.append(dict(name=new_name,original_name=original_name,original=pin(original),new=pin(body),
                         complete_original=original,before=before,after=after,whole_body_inverse=True))
    name=PREFIX+'tensor';original=current[name]
    before='"function":"ranknmm_restore_v1_fill"';after='"function":"'+new_name+'"'
    if original.count(before)!=1:raise ValueError('one exact graph forward fill callsite')
    body=original.replace(before,after)
    if body.replace(after,before)!=original:raise ValueError('whole graph tensor inverse')
    replacements[name]=body
    inverses.append(dict(name=name,original=pin(original),new=pin(body),complete_original=original,
                         before=before,after=after,whole_body_inverse=True))
    return new,replacements,inverses
