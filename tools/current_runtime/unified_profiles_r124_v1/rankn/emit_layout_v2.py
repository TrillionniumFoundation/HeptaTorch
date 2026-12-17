#!/usr/bin/env python3
"""Native fold-route, gradient layout contract, and ger signed-zero semantics.

The route follows the fixed PyTorch d0f2af8 matmul composite, mm backward
column-major specialization, and AccumulateGrad layout contract. No tensor
arithmetic is evaluated by this Python authoring module.
"""
import hashlib

PREFIX='ranknmmad3128_'
def pin(s):
    b=s.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def emit_layout(B, current):
    B.PREFIX=PREFIX
    F,args,result,error=B.Function,B.args,B.result,B.error
    new,replacements,inverses={},{},[]
    def add(f,replace=False):
        body=f.done()
        if replace:
            if f.name not in current or body==current[f.name]:raise ValueError('complete replacement source')
            replacements[f.name]=body
            inverses.append(dict(name=f.name,original=pin(current[f.name]),new=pin(body),
                complete_original=current[f.name],whole_body_inverse=True))
        else:
            if f.name in current or f.name in new:raise ValueError('unique layout helper')
            new[f.name]=body
    def both(f,a,b):return f.op('bool.and',a,b)
    def eq(f,x,n):return f.op('compare.eq',x,f.const(n))
    def elem(f,s,base,axis):
        return f.call('getw',s,f.op('int.add.wrap',base,f.op('int.mul.wrap',axis,f.const(8))))
    def mapped(f,rank,axis,transpose):
        return f.choose(both(f,eq(f,transpose,1),f.op('compare.eq',axis,f.op('int.sub.wrap',rank,f.const(2)))),
                        f.op('int.sub.wrap',rank,f.const(1)),axis)

    # Collapse every leading dimension of t1 (or t1.mT) into one dimension.
    # Return stride+1 when viewable, zero otherwise. A separate seen bit keeps
    # zero-stride chunks from being mistaken for an uninitialized expectation.
    f=F('fold_leading',args('s','node','transpose'));s,node,tr=f.start
    p=f.call('dptr',s,node);count=f.load(s,p,8)
    f.branch(eq(f,count,0),'one',[],'begin',[s,node,tr,p])
    s,node,tr,p=f.block('begin',args('s','node','transpose','p'))
    rank=f.load(s,p);shape=f.call('rankn_shape_base',s,node);steps=f.call('rankn_stride_base',s,node)
    f.jump('loop',[s,tr,rank,shape,steps,f.op('int.sub.wrap',rank,f.const(1)),f.const(0),f.const(0),f.const(0)])
    s,tr,rank,shape,steps,left,seen,expected,base=f.block('loop',args('s','transpose','rank','shape','steps','left','seen','expected','base'))
    f.branch(f.op('compare.gt',left,f.const(0)),'axis',[s,tr,rank,shape,steps,left,seen,expected,base],'done',[base])
    s,tr,rank,shape,steps,left,seen,expected,base=f.block('axis',args('s','transpose','rank','shape','steps','left','seen','expected','base'))
    i=f.op('int.sub.wrap',left,f.const(1));axis=mapped(f,rank,i,tr);size=elem(f,s,shape,axis)
    f.branch(f.op('compare.gt',size,f.const(1)),'stride',[s,tr,rank,shape,steps,i,seen,expected,base,size,axis],
             'loop',[s,tr,rank,shape,steps,i,seen,expected,base])
    s,tr,rank,shape,steps,i,seen,expected,base,size,axis=f.block('stride',args('s','transpose','rank','shape','steps','i','seen','expected','base','size','axis'))
    step=elem(f,s,steps,axis)
    okay=f.op('bool.or',eq(f,seen,0),f.op('compare.eq',step,expected))
    nextbase=f.choose(eq(f,seen,0),step,base)
    f.branch(okay,'loop',[s,tr,rank,shape,steps,i,f.const(1),f.op('int.mul.wrap',step,size),nextbase],'zero',[])
    base,=f.block('done',args('base'));f.ret(f.op('int.add.wrap',base,f.const(1)))
    result(f,'one',1);result(f,'zero',0);add(f)

    f=F('fold_route',args('s','a','b'));s,a,b=f.start
    ap,bp=f.call('dptr',s,a),f.call('dptr',s,b);ar,br=f.load(s,ap),f.load(s,bp)
    left=both(f,f.op('compare.ge',ar,f.const(3)),f.op('compare.le',br,f.const(2)))
    f.branch(left,'left',[s,a,bp],'right_gate',[s,b,ap,ar,br])
    s,a,bp=f.block('left',args('s','a','bp'))
    needed=eq(f,f.load(s,bp,32),1);view=f.own('fold_leading',s,a,f.const(0))
    f.ret(f.choose(f.op('bool.or',needed,f.op('compare.ne',view,f.const(0))),f.const(1),f.const(0)))
    s,b,ap,ar,br=f.block('right_gate',args('s','b','ap','ar','br'))
    right=both(f,f.op('compare.ge',br,f.const(3)),f.op('compare.le',ar,f.const(2)))
    f.branch(right,'right',[s,b,ap,ar],'zero',[])
    s,b,ap,ar=f.block('right',args('s','b','ap','ar'))
    needed=eq(f,f.load(s,ap,32),1);view=f.own('fold_leading',s,b,f.const(1))
    allowed=f.op('bool.or',needed,both(f,eq(f,ar,1),f.op('compare.ne',view,f.const(0))))
    f.ret(f.choose(allowed,f.const(2),f.const(0)))
    result(f,'zero',0);add(f)

    f=F('fold_column',args('s','node','transpose'));s,node,tr=f.start
    p=f.call('dptr',s,node);count=f.load(s,p,8);rank=f.load(s,p)
    f.branch(f.op('compare.gt',count,f.const(0)),'dimensions',[s,node,tr,rank,count],'zero',[])
    s,node,tr,rank,count=f.block('dimensions',args('s','node','transpose','rank','count'))
    last=f.choose(eq(f,tr,1),f.op('int.sub.wrap',rank,f.const(2)),f.op('int.sub.wrap',rank,f.const(1)))
    k=elem(f,s,f.call('rankn_shape_base',s,node),last)
    q=f.op('int.div.checked',count,k)
    step=elem(f,s,f.call('rankn_stride_base',s,node),last)
    leading=f.own('fold_leading',s,node,tr)
    okay=both(f,f.op('compare.gt',q,f.const(1)),both(f,eq(f,leading,2),f.op('compare.eq',step,q)))
    f.ret(f.choose(okay,f.const(1),f.const(0)))
    result(f,'zero',0);add(f)

    f=F('matrix_column',args('s','node','transpose'));s,node,tr=f.start
    shape=f.call('rankn_shape_base',s,node);steps=f.call('rankn_stride_base',s,node)
    first=f.choose(eq(f,tr,1),f.const(1),f.const(0));second=f.choose(eq(f,tr,1),f.const(0),f.const(1))
    rows=elem(f,s,shape,first);rs=elem(f,s,steps,first);cs=elem(f,s,steps,second)
    f.ret(f.choose(both(f,eq(f,rs,1),f.op('compare.eq',cs,rows)),f.const(1),f.const(0)));add(f)

    # 0: ordinary contiguous; 1: folded leading dimensions column-major;
    # 2: last-two axes transposed contiguous; 3: transposed folded column-major.
    f=F('incoming_mode',args('s','a','b','side'));s,a,b,side=f.start
    route=f.own('fold_route',s,a,b)
    f.branch(eq(f,route,1),'left_route',[s,a,b,side],'right_gate',[s,a,b,side,route])
    s,a,b,side=f.block('left_route',args('s','a','b','side'))
    br=f.load(s,f.call('dptr',s,b))
    f.branch(eq(f,br,2),'left_matrix',[s,a,b,side],'zero',[])
    s,a,b,side=f.block('left_matrix',args('s','a','b','side'))
    f.branch(eq(f,side,0),'left_large',[s,a],'left_small',[s,b])
    s,a=f.block('left_large',args('s','a'));f.ret(f.own('fold_column',s,a,f.const(0)))
    s,b=f.block('left_small',args('s','b'))
    col=f.own('matrix_column',s,b,f.const(0));f.ret(f.choose(eq(f,col,1),f.const(2),f.const(0)))
    s,a,b,side,route=f.block('right_gate',args('s','a','b','side','route'))
    f.branch(eq(f,route,2),'right_route',[s,a,b,side],'zero',[])
    s,a,b,side=f.block('right_route',args('s','a','b','side'))
    ar=f.load(s,f.call('dptr',s,a))
    f.branch(eq(f,side,1),'right_large',[s,b,ar],'right_small',[s,a,ar])
    s,b,ar=f.block('right_large',args('s','b','ar'))
    f.branch(eq(f,ar,2),'right_column',[s,b],'two',[])
    s,b=f.block('right_column',args('s','b'))
    col=f.own('fold_column',s,b,f.const(1));f.ret(f.choose(eq(f,col,1),f.const(3),f.const(2)))
    s,a,ar=f.block('right_small',args('s','a','ar'))
    f.branch(eq(f,ar,2),'small_column',[s,a],'zero',[])
    s,a=f.block('small_column',args('s','a'))
    col=f.own('matrix_column',s,a,f.const(1));f.ret(f.choose(eq(f,col,1),f.const(0),f.const(2)))
    result(f,'zero',0);result(f,'two',2);add(f)

    f=F('layout_axis',args('rank','mode','index'));rank,mode,i=f.start
    last=f.op('int.sub.wrap',rank,f.const(1));penultimate=f.op('int.sub.wrap',rank,f.const(2))
    reverse=f.op('int.sub.wrap',last,i);leadreverse=f.op('int.sub.wrap',penultimate,i)
    column=f.choose(f.op('compare.eq',i,last),last,leadreverse)
    transpose=f.choose(eq(f,i,0),penultimate,f.choose(eq(f,i,1),last,reverse))
    transcolumn=f.choose(eq(f,i,0),last,f.choose(f.op('compare.eq',i,last),penultimate,leadreverse))
    f.ret(f.choose(eq(f,mode,1),column,f.choose(eq(f,mode,2),transpose,f.choose(eq(f,mode,3),transcolumn,reverse))))
    add(f)

    f=F('write_layout',args('s','node','mode'));s,node,mode=f.start
    rank=f.load(s,f.call('dptr',s,node));shape=f.call('rankn_shape_base',s,node);steps=f.call('rankn_stride_base',s,node)
    f.jump('loop',[s,rank,shape,steps,mode,f.const(0),f.const(1)])
    s,rank,shape,steps,mode,i,step=f.block('loop',args('s','rank','shape','steps','mode','i','step'))
    f.branch(f.op('compare.lt',i,rank),'axis',[s,rank,shape,steps,mode,i,step],'one',[])
    s,rank,shape,steps,mode,i,step=f.block('axis',args('s','rank','shape','steps','mode','i','step'))
    axis=f.own('layout_axis',rank,mode,i);delta=f.op('int.mul.wrap',axis,f.const(8))
    f.call('putw',s,f.op('int.add.wrap',steps,delta),step)
    nxt=f.op('int.add.wrap',i,f.const(1))
    f.branch(f.op('compare.lt',nxt,rank),'size',[s,rank,shape,steps,mode,nxt,step,axis],'one',[])
    s,rank,shape,steps,mode,nxt,step,axis=f.block('size',args('s','rank','shape','steps','mode','next','step','axis'))
    size=elem(f,s,shape,axis);factor=f.choose(eq(f,size,0),f.const(1),size)
    bound=f.op('int.div.checked',f.const(0x7fffffffffffffff),factor)
    f.branch(f.op('compare.le',step,bound),'loop',[s,rank,shape,steps,mode,nxt,f.op('int.mul.wrap',step,factor)],'bad',[s])
    result(f,'one',1);error(f,'bad',2);add(f)

    f=F('layout_obeys',args('s','node','gradient'));s,node,g=f.start
    dense=f.call('rankn_i64_default_dense',s,node)
    f.branch(eq(f,dense,1),'begin',[s,node,g],'contiguous',[s,g])
    s,g=f.block('contiguous',args('s','gradient'));f.ret(f.call('rankn_i64_default_contiguous',s,g))
    s,node,g=f.block('begin',args('s','node','gradient'))
    rank=f.load(s,f.call('dptr',s,node));shape=f.call('rankn_shape_base',s,node)
    vs=f.call('rankn_stride_base',s,node);gs=f.call('rankn_stride_base',s,g)
    f.jump('loop',[s,rank,shape,vs,gs,f.const(0)])
    s,rank,shape,vs,gs,i=f.block('loop',args('s','rank','shape','vs','gs','i'))
    f.branch(f.op('compare.lt',i,rank),'axis',[s,rank,shape,vs,gs,i],'one',[])
    s,rank,shape,vs,gs,i=f.block('axis',args('s','rank','shape','vs','gs','i'))
    size=elem(f,s,shape,i);vstep=elem(f,s,vs,i);gstep=elem(f,s,gs,i)
    singleton=eq(f,size,1)
    okay=f.op('bool.or',both(f,singleton,f.op('compare.ne',gstep,f.const(0))),
              both(f,f.op('compare.ne',size,f.const(1)),f.op('compare.eq',gstep,vstep)))
    f.branch(okay,'loop',[s,rank,shape,vs,gs,f.op('int.add.wrap',i,f.const(1))],'zero',[])
    result(f,'one',1);result(f,'zero',0);add(f)

    # Set the new private tensor to the actual incoming derivative layout.
    # A dense-contract copy preserves the leaf's complete strides and has one
    # actual Version transition. A non-dense clone is contiguous, Version zero.
    f=F('prepare_layout',args('s','a','b','side','gradient'));s,a,b,side,g=f.start
    node=f.choose(eq(f,side,0),a,b);mode=f.own('incoming_mode',s,a,b,side)
    done=f.own('write_layout',s,g,mode)
    f.branch(eq(f,done,1),'contract',[s,node,g],'zero',[])
    s,node,g=f.block('contract',args('s','node','gradient'))
    obeys=f.own('layout_obeys',s,node,g)
    f.branch(eq(f,obeys,1),'validate',[s,g],'copy_gate',[s,node,g])
    s,node,g=f.block('copy_gate',args('s','node','gradient'))
    dense=f.call('rankn_i64_default_dense',s,node)
    f.branch(eq(f,dense,1),'copy_dense',[s,node,g],'copy_contiguous',[s,g])
    s,node,g=f.block('copy_dense',args('s','node','gradient'))
    rank=f.load(s,f.call('dptr',s,node));src=f.call('rankn_stride_base',s,node);dest=f.call('rankn_stride_base',s,g)
    done=f.call('rankn_copy_same_buffer_bytes',s,src,dest,f.op('int.mul.wrap',rank,f.const(8)))
    f.branch(eq(f,done,1),'version',[s,g],'zero',[])
    s,g=f.block('version',args('s','gradient'));done=f.call('bump_version',s,g)
    f.branch(eq(f,done,1),'validate',[s,g],'zero',[])
    s,g=f.block('copy_contiguous',args('s','gradient'));done=f.own('write_layout',s,g,f.const(0))
    f.branch(eq(f,done,1),'validate',[s,g],'zero',[])
    s,g=f.block('validate',args('s','gradient'));f.ret(f.own('gradient',s,g,f.const(0)))
    result(f,'zero',0);add(f)

    f=F('multiply',args('dtype','left','right'));dtype,left,right=f.start
    f.branch(eq(f,dtype,4),'wide',[left,right],'single',[left,right])
    left,right=f.block('wide',args('left','right'));f.ret(f.call('mul64',left,right))
    left,right=f.block('single',args('left','right'));f.ret(f.call('mulf',left,right));add(f)

    f=F('scatter',args('s','context','batch','row','column','inner','seed_word'))
    s,c,batch,row,column,inner,seed_word=f.start;side=f.load(s,c,40)
    f.branch(eq(f,side,0),'left',[s,c,batch,row,column,inner,seed_word],'right',[s,c,batch,row,column,inner,seed_word])
    for label,operand_offset,route,operand_rank in [('left',8,1,1),('right',0,2,1)]:
        s,c,batch,row,column,inner,seed_word=f.block(label,args('s','context','batch','row','column','inner','seed_word'))
        dtype=f.load(s,c,48);brank=f.load(s,c,64);shape=f.load(s,c,88);operand=f.load(s,c,operand_offset)
        if label=='left':
            value=f.call('ranknmm_restore_v1_value',s,operand,brank,shape,batch,inner,column,f.const(1),dtype)
            address=f.own('matrix_address',s,f.load(s,c,32),brank,shape,batch,row,inner,f.const(0),dtype)
        else:
            value=f.call('ranknmm_restore_v1_value',s,operand,brank,shape,batch,row,inner,f.const(0),dtype)
            address=f.own('matrix_address',s,f.load(s,c,32),brank,shape,batch,inner,column,f.const(1),dtype)
        direct=both(f,eq(f,f.load(s,c,104),route),eq(f,f.load(s,f.call('dptr',s,operand)),operand_rank))
        f.jump('write',[s,dtype,address,seed_word,value,f.choose(direct,f.const(1),f.const(0))])
    s,dtype,address,word,value,direct=f.block('write',args('s','dtype','address','word','value','direct'))
    state=f.call('getw',s,f.const(0))
    f.branch(eq(f,state,0),'mode',[s,dtype,address,word,value,direct],'zero',[])
    s,dtype,address,word,value,direct=f.block('mode',args('s','dtype','address','word','value','direct'))
    f.branch(eq(f,direct,1),'product',[s,dtype,address,word,value],'sum',[s,dtype,address,word,value])
    s,dtype,address,word,value=f.block('product',args('s','dtype','address','word','value'))
    total=f.own('multiply',dtype,word,value);f.jump('store',[s,dtype,address,total])
    s,dtype,address,word,value=f.block('sum',args('s','dtype','address','word','value'))
    previous=f.call('typed_load',s,address,f.call('dtype_width',dtype));total=f.own('muladd',dtype,previous,word,value)
    f.jump('store',[s,dtype,address,total])
    s,dtype,address,total=f.block('store',args('s','dtype','address','total'))
    f.call('typed_store',s,address,f.call('dtype_width',dtype),total);state=f.call('getw',s,f.const(0))
    f.ret(f.choose(eq(f,state,0),f.const(1),f.const(0)));result(f,'zero',0);add(f,True)

    f=F('contribution',args('s','a','b','output','seed','side'));s,a,b,y,seed,side=f.start
    source=f.choose(eq(f,side,0),a,b);g=f.own('allocate',s,source,source,f.const(1))
    f.branch(f.op('compare.ne',g,f.const(0)),'layout',[s,a,b,y,seed,side,g],'zero',[])
    s,a,b,y,seed,side,g=f.block('layout',args('s','a','b','output','seed','side','gradient'))
    done=f.own('prepare_layout',s,a,b,side,g)
    f.branch(eq(f,done,1),'context',[s,a,b,y,seed,side,g],'zero',[])
    s,a,b,y,seed,side,g=f.block('context',args('s','a','b','output','seed','side','gradient'))
    c=f.call('alloc',s,f.const(112));state=f.call('getw',s,f.const(0))
    f.branch(eq(f,state,0),'prepare',[s,a,b,y,seed,side,g,c],'zero',[])
    s,a,b,y,seed,side,g,c=f.block('prepare',args('s','a','b','output','seed','side','gradient','context'))
    hold=f.call('getw',s,f.const(80));ap,bp,yp=f.call('dptr',s,a),f.call('dptr',s,b),f.call('dptr',s,y)
    ar,br=f.load(s,ap),f.load(s,bp);ashape,bshape=f.call('rankn_shape_base',s,a),f.call('rankn_shape_base',s,b)
    k=elem(f,s,ashape,f.op('int.sub.wrap',ar,f.const(1)))
    am=f.op('compare.gt',ar,f.const(1));bm=f.op('compare.gt',br,f.const(1))
    ra=f.choose(am,f.op('int.sub.wrap',ar,f.const(2)),f.const(0))
    rows=f.choose(am,elem(f,s,ashape,ra),f.const(1))
    cols=f.choose(bm,elem(f,s,bshape,f.op('int.sub.wrap',br,f.const(1))),f.const(1))
    abr=f.choose(f.op('compare.gt',ar,f.const(2)),f.op('int.sub.wrap',ar,f.const(2)),f.const(0))
    bbr=f.choose(f.op('compare.gt',br,f.const(2)),f.op('int.sub.wrap',br,f.const(2)),f.const(0))
    brank=f.choose(f.op('compare.gt',abr,bbr),abr,bbr)
    fields=[a,b,y,seed,g,side,f.load(s,yp,576),k,brank,rows,cols,
            f.call('rankn_shape_base',s,y),f.load(s,yp,8),f.own('fold_route',s,a,b)]
    for i,v in enumerate(fields):f.put(s,c,8*i,v)
    done=f.own('contract',s,c);released=f.call('hold_release',s,hold)
    clean=both(f,eq(f,done,1),eq(f,released,1));f.ret(f.choose(clean,g,f.const(0)))
    result(f,'zero',0);add(f,True)
    return new,replacements,inverses
