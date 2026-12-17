#!/usr/bin/env python3
"""Keep an exactly selected rank-N graph's plain low-rank parents alive."""
import hashlib
PREFIX='ranknmmad3128_'
def pin(s):
    b=s.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def emit_lifetime(B,current):
    B.PREFIX=PREFIX;F,args,result=B.Function,B.args,B.result
    new,replacements,inverses={},{},[]
    def add(f,replace=False):
        body=f.done()
        if replace:
            old=current[f.name];replacements[f.name]=body
            inverses.append(dict(name=f.name,original=pin(old),new=pin(body),complete_original=old,whole_body_inverse=True))
        else:
            if f.name in current or f.name in new:raise ValueError('unique lifetime helper')
            new[f.name]=body
    f=F('held_plain_input',args('s','node'));s,node=f.start
    valid=f.own('plain',s,node)
    f.branch(f.op('compare.eq',valid,f.const(1)),'incoming',[s,node],'zero',[])
    s,node=f.block('incoming',args('s','node'));p=f.call('dptr',s,node)
    held=f.op('compare.gt',f.load(s,p,208),f.const(0))
    f.branch(held,'loop',[s,node,f.op('int.add.wrap',node,f.const(1))],'zero',[])
    s,node,i=f.block('loop',args('s','node','i'));end=f.call('getw',s,f.const(8))
    f.branch(f.op('compare.lt',i,end),'candidate',[s,node,i],'zero',[])
    s,node,i=f.block('candidate',args('s','node','i'));selected=f.own('selected',s,i)
    f.branch(f.op('compare.eq',selected,f.const(1)),'parents',[s,node,i],'next',[s,node,i])
    s,node,i=f.block('parents',args('s','node','i'));p=f.call('dptr',s,i)
    left=f.load(s,p,48);right=f.load(s,p,56)
    owns=f.op('bool.or',f.op('compare.eq',left,node),f.op('compare.eq',right,node))
    f.branch(owns,'one',[],'next',[s,node,i])
    s,node,i=f.block('next',args('s','node','i'));f.jump('loop',[s,node,f.op('int.add.wrap',i,f.const(1))])
    result(f,'one',1);result(f,'zero',0);add(f)

    f=F('gc_selected',args('s','node'));s,node=f.start
    selected=f.own('selected',s,node)
    f.branch(f.op('compare.eq',selected,f.const(1)),'one',[],'rank',[s,node])
    s,node=f.block('rank',args('s','node'));rank=f.load(s,f.call('dptr',s,node))
    f.branch(f.op('compare.gt',rank,f.const(4)),'geometry',[s,node],'held',[s,node])
    s,node=f.block('geometry',args('s','node'));f.ret(f.own('any',s,node))
    s,node=f.block('held',args('s','node'));f.ret(f.own('held_plain_input',s,node))
    result(f,'one',1);add(f,True)

    # The full original eight-table, extent and reference audit executes
    # before this existing extended-descriptor validation callsite.
    f=F('audit_descriptor',args('s','node'));s,node=f.start
    valid=f.own('any',s,node)
    f.branch(f.op('compare.eq',valid,f.const(1)),'one',[],'previous',[s,node])
    s,node=f.block('previous',args('s','node'));f.ret(f.call('u1542_rankn_adview_or_original_descriptor_valid',s,node))
    result(f,'one',1);add(f)
    name='so_audit';old=current[name]
    before='"function":"u1542_rankn_adview_or_original_descriptor_valid"'
    after='"function":"'+PREFIX+'audit_descriptor"'
    if old.count(before)!=1 or after in old:raise ValueError('one complete extended audit callsite')
    body=old.replace(before,after)
    if body.replace(after,before)!=old:raise ValueError('complete original Owner audit inverse')
    replacements[name]=body
    inverses.append(dict(name=name,original=pin(old),new=pin(body),complete_original=old,
                         before=before,after=after,whole_body_inverse=True))
    return new,replacements,inverses
