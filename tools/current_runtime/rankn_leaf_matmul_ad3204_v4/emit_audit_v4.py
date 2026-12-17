#!/usr/bin/env python3
"""Extend exact original audit admission points; preserve the full census."""
import hashlib
PREFIX='ranknmmad3128_'
def pin(s):
    b=s.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def emit_audit(B,current):
    B.PREFIX=PREFIX;F,args,result=B.Function,B.args,B.result
    new,replacements,inverses={},{},[]
    def add(f):
        if f.name in current or f.name in new:raise ValueError('fresh exact audit helper')
        new[f.name]=f.done()
    def change(name,edits):
        original=current[name];body=original;spans=[]
        for oldcallee,newcallee in edits:
            before='"function":"'+oldcallee+'"';after='"function":"'+newcallee+'"'
            if body.count(before)!=1 or after in body:raise ValueError('one exact audit callsite '+name)
            body=body.replace(before,after);spans.append(dict(before=before,after=after))
        inverse=body
        for e in reversed(spans):inverse=inverse.replace(e['after'],e['before'])
        if inverse!=original:raise ValueError('whole original audit body inverse '+name)
        replacements[name]=body
        inverses.append(dict(name=name,original=pin(original),new=pin(body),complete_original=original,
                             edits=spans,whole_body_inverse=True))
    for name,previous in (('audit_dtype','halfclone2806_audit_node'),('audit_f64','f64ad_audit_node')):
        f=F(name,args('s','node'));s,node=f.start
        valid=f.own('any',s,node)
        f.branch(f.op('compare.eq',valid,f.const(1)),'one',[],'previous',[s,node])
        s,node=f.block('previous',args('s','node'));f.ret(f.call(previous,s,node))
        result(f,'one',1);add(f)
    f=F('audit_private',args('s','node','generation'));s,node,generation=f.start
    p=f.own('private_gradient',s,node,generation)
    f.branch(f.op('compare.ne',p,f.const(0)),'rank',[s,node,generation,p],'previous',[s,node,generation])
    s,node,generation,p=f.block('rank',args('s','node','generation','p'))
    f.branch(f.op('compare.gt',f.load(s,p),f.const(4)),'accepted',[p],'previous',[s,node,generation])
    p,=f.block('accepted',args('p'));f.ret(p)
    s,node,generation=f.block('previous',args('s','node','generation'));f.ret(f.call('private_tensor',s,node,generation));add(f)
    f=F('audit_shape',args('s','node','gradient'));s,node,g=f.start
    rank=f.load(s,f.call('dptr',s,node))
    f.branch(f.op('compare.gt',rank,f.const(4)),'leaf',[s,node,g],'previous',[s,node,g])
    s,node,g=f.block('leaf',args('s','node','gradient'));leaf=f.own('leaf',s,node)
    f.branch(f.op('compare.eq',leaf,f.const(1)),'gradient',[s,node,g],'previous',[s,node,g])
    s,node,g=f.block('gradient',args('s','node','gradient'));valid=f.own('gradient',s,g,f.const(0))
    f.branch(f.op('compare.eq',valid,f.const(1)),'shape',[s,node,g],'previous',[s,node,g])
    s,node,g=f.block('shape',args('s','node','gradient'));f.ret(f.own('shape_equal',s,node,g))
    s,node,g=f.block('previous',args('s','node','gradient'));f.ret(f.call('gradient_shape_matches',s,node,g));add(f)
    change('rankn_geometry_hold_valid',[('u1542_rankn_adview_or_original_descriptor_valid',PREFIX+'audit_descriptor')])
    change('halfclone2806_global_dtype_audit',[('halfclone2806_audit_node',PREFIX+'audit_dtype')])
    change('f64_dtype_audit',[('f64ad_audit_node',PREFIX+'audit_f64')])
    change('ua2019_dtype_original_gradient_audit',[('private_tensor',PREFIX+'audit_private'),('gradient_shape_matches',PREFIX+'audit_shape')])
    return new,replacements,inverses
