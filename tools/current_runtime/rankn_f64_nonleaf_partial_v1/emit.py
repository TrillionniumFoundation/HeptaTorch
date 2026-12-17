#!/usr/bin/env python3
"""Native partial backward for the frozen F64 rank-N nonleaf graph family."""
import hashlib

PREFIX = 'ranknf64partial_'

def pin(value):
    raw = value.encode() if isinstance(value, str) else value
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def emit(B, old):
    B.PREFIX = PREFIX
    F, args, result, error = B.Function, B.args, B.result, B.error
    new, replaced, inverses = {}, {}, []
    def add(f):
        if f.name in old or f.name in new:
            raise ValueError('unique new function ' + f.name)
        new[f.name] = f.done()
    def allof(f, *values):
        value = values[0]
        for other in values[1:]:
            value = f.op('bool.and', value, other)
        return value
    def yes(f, value):
        return f.choose(value, f.const(1), f.const(0))
    def clean(f, s, p, fields):
        value = f.const(0)
        for field in fields:
            value = f.op('bit.or', value, f.load(s, p, field))
        return f.op('compare.eq', value, f.const(0))
    def clone(name, suffix, changes=(), calls=None):
        target = PREFIX + suffix
        body = old[name]
        edits = [('fn ' + name + '(', 'fn ' + target + '(')]
        edits += [('"function":"' + a + '"', '"function":"' + b + '"')
                  for a, b in (calls or {}).items()]
        edits += list(changes)
        log = []
        for before, after in edits:
            count = body.count(before)
            if not count or after in body:
                raise ValueError(('whole specialization', name, before, count))
            body = body.replace(before, after)
            log.append(dict(before=before, after=after, occurrences=count))
        restored = body
        for item in reversed(log):
            if restored.count(item['after']) != item['occurrences']:
                raise ValueError('whole inverse count ' + name)
            restored = restored.replace(item['after'], item['before'])
        if restored != old[name] or target in old or target in new:
            raise ValueError('complete specialization inverse ' + name)
        new[target] = body
        inverses.append(dict(kind='whole_specialization', name=name, new_name=target,
            original=pin(old[name]), derived=pin(body), complete_original=old[name],
            edits=log, whole_inverse=True))
        return target
    def wrap(name, f):
        previous = clone(name, 'previous_' + name)
        body = f.done().replace('fn ' + f.name + '(', 'fn ' + name + '(', 1)
        if previous not in body or name in replaced:
            raise ValueError('complete original fallback ' + name)
        replaced[name] = body
        inverses.append(dict(kind='whole_dispatch', name=name, previous_name=previous,
            original=pin(old[name]), derived=pin(body), complete_original=old[name],
            whole_inverse=True))
    def change(name, edits):
        body = old[name]
        log = []
        for before, after in edits:
            if body.count(before) != 1 or after in body:
                raise ValueError('one complete callsite ' + name)
            body = body.replace(before, after)
            log.append(dict(before=before, after=after))
        inverse = body
        for item in reversed(log):
            inverse = inverse.replace(item['after'], item['before'])
        if inverse != old[name] or name in replaced:
            raise ValueError('whole original edited function inverse ' + name)
        replaced[name] = body
        inverses.append(dict(kind='whole_callsite', name=name, original=pin(old[name]),
            derived=pin(body), complete_original=old[name], edits=log, whole_inverse=True))

    # Whole-function aliases preserve the exact frozen dispatcher and primitives.
    clone('ranknf64suffix_step', 'copy_seed', changes=[
        ('v19:u64 = call(value_operation,value_gradient,v18) {"function":"f64ad_vjp_word"}',
         'v19:u64 = bit.or(value_gradient,value_gradient)')])
    clone('f64partial2850_count', 'count')

    # Retained nonleaf .grad is a separate domain; reject before any VJP. The
    # existing graph owner row is still checked in full by retained_row.
    f=F('retained_gate',args('s','node'));s,node=f.start
    row=f.call('retained_row',s,node)
    f.branch(f.op('compare.ne',row,f.const(0)),'flag',[s,row],'bad',[s])
    s,row=f.block('flag',args('s','row'))
    flag=f.call('so_uget',s,f.op('int.add.wrap',row,f.const(56)))
    f.branch(f.op('compare.eq',f.op('bit.and',flag,f.const(1)),f.const(0)),'one',[],'unsupported',[s])
    result(f,'one',1);error(f,'bad',9);error(f,'unsupported',7);add(f)

    # Table layout: old partial heap/pending prefix 24+16*(root+1), followed
    # by private gradient ids and reachability/processed marks (8 bytes each).
    # Existing partial_parent/push/pop retain exact ready-leaf priority and
    # history_order. Every edge is counted, including two edges to one parent.
    f=F('edge',args('s','work','marks','child','parent','mode'))
    s,work,marks,child,parent,mode=f.start
    valid=allof(f,f.op('compare.gt',parent,f.const(0)),f.op('compare.lt',parent,child))
    f.branch(valid,'order',[s,work,marks,child,parent,mode],'bad',[s])
    s,work,marks,child,parent,mode=f.block('order',args('s','work','marks','child','parent','mode'))
    po=f.call('history_order',s,parent);co=f.call('history_order',s,child)
    f.branch(f.op('compare.lt',po,co),'mode',[s,work,marks,parent,mode],'bad',[s])
    s,work,marks,parent,mode=f.block('mode',args('s','work','marks','parent','mode'))
    f.branch(f.op('compare.eq',mode,f.const(0)),'mark',[s,work,marks,parent],'release',[s,work,parent,mode])
    s,work,marks,parent=f.block('mark',args('s','work','marks','parent'))
    f.call('putw',s,f.op('int.add.wrap',marks,f.op('int.mul.wrap',parent,f.const(8))),f.const(1))
    f.ret(f.call('partial_parent',s,work,parent,f.const(0)))
    s,work,parent,mode=f.block('release',args('s','work','parent','mode'))
    f.ret(f.call('partial_parent',s,work,parent,mode))
    error(f,'bad',9);add(f)

    f=F('edges',args('s','work','marks','node','mode'))
    s,work,marks,node,mode=f.start
    p=f.call('dptr',s,node);kind=f.load(s,p,40)
    f.branch(f.op('compare.eq',kind,f.const(0)),'one',[],'kind',[s,work,marks,node,mode,p,kind])
    s,work,marks,node,mode,p,kind=f.block('kind',args('s','work','marks','node','mode','p','kind'))
    f.branch(f.op('compare.eq',kind,f.const(25)),'left',[s,work,marks,node,mode,p],'unary',[s,work,marks,node,mode,p,kind])
    s,work,marks,node,mode,p,kind=f.block('unary',args('s','work','marks','node','mode','p','kind'))
    uk=f.op('bool.or',f.op('compare.eq',kind,f.const(14)),f.op('compare.eq',kind,f.const(15)))
    f.branch(uk,'unary_edge',[s,work,marks,node,mode,p],'bad',[s])
    s,work,marks,node,mode,p=f.block('unary_edge',args('s','work','marks','node','mode','p'))
    f.ret(f.own('edge',s,work,marks,node,f.load(s,p,48),mode))
    s,work,marks,node,mode,p=f.block('left',args('s','work','marks','node','mode','p'))
    f.branch(f.op('compare.eq',f.load(s,p,72),f.const(1)),'left_edge',[s,work,marks,node,mode,p],'right',[s,work,marks,node,mode,p])
    s,work,marks,node,mode,p=f.block('left_edge',args('s','work','marks','node','mode','p'))
    done=f.own('edge',s,work,marks,node,f.load(s,p,48),mode)
    f.branch(f.op('compare.eq',done,f.const(1)),'right',[s,work,marks,node,mode,p],'zero',[])
    s,work,marks,node,mode,p=f.block('right',args('s','work','marks','node','mode','p'))
    f.branch(f.op('compare.eq',f.load(s,p,80),f.const(1)),'right_edge',[s,work,marks,node,mode,p],'one',[])
    s,work,marks,node,mode,p=f.block('right_edge',args('s','work','marks','node','mode','p'))
    f.ret(f.own('edge',s,work,marks,node,f.load(s,p,56),mode))
    result(f,'one',1);result(f,'zero',0);error(f,'bad',9);add(f)

    # Descriptor order is used only for complete dependency marking. VJP
    # execution uses the original ready heap, never descriptor descending.
    f=F('mark',args('s','work','marks','root'));s,work,marks,root=f.start
    f.call('putw',s,f.op('int.add.wrap',marks,f.op('int.mul.wrap',root,f.const(8))),f.const(1))
    f.jump('loop',[s,work,marks,root,f.const(0)])
    s,work,marks,node,count=f.block('loop',args('s','work','marks','node','count'))
    f.branch(f.op('compare.eq',node,f.const(0)),'done',[count],'marked',[s,work,marks,node,count])
    s,work,marks,node,count=f.block('marked',args('s','work','marks','node','count'))
    mark=f.call('getw',s,f.op('int.add.wrap',marks,f.op('int.mul.wrap',node,f.const(8))))
    f.branch(f.op('compare.eq',mark,f.const(1)),'retained',[s,work,marks,node,count],'next',[s,work,marks,node,count])
    s,work,marks,node,count=f.block('retained',args('s','work','marks','node','count'))
    gate=f.own('retained_gate',s,node)
    f.branch(f.op('compare.eq',gate,f.const(1)),'edges',[s,work,marks,node,count],'zero',[])
    s,work,marks,node,count=f.block('edges',args('s','work','marks','node','count'))
    done=f.own('edges',s,work,marks,node,f.const(0))
    f.branch(f.op('compare.eq',done,f.const(1)),'next',[s,work,marks,node,f.op('int.add.wrap',count,f.const(1))],'zero',[])
    s,work,marks,node,count=f.block('next',args('s','work','marks','node','count'))
    f.jump('loop',[s,work,marks,f.op('int.sub.wrap',node,f.const(1)),count])
    count,=f.block('done',args('count'));f.ret(count)
    result(f,'zero',0);add(f)

    # Saved checks are local to the node actually popped. A later failure
    # therefore preserves earlier gradients and Saved releases.
    f=F('check',args('s','node'));s,node=f.start
    p=f.call('dptr',s,node);kind=f.load(s,p,40)
    f.branch(f.op('compare.eq',kind,f.const(0)),'one',[],'released',[s,p,kind])
    s,p,kind=f.block('released',args('s','p','kind'))
    f.branch(f.op('compare.eq',f.load(s,p,328),f.const(0)),'kind',[s,p,kind],'freed',[s])
    s,p,kind=f.block('kind',args('s','p','kind'))
    f.branch(f.op('compare.eq',kind,f.const(25)),'matmul',[s,p],'unary',[s,p,kind])
    s,p,kind=f.block('unary',args('s','p','kind'))
    uk=f.op('bool.or',f.op('compare.eq',kind,f.const(14)),f.op('compare.eq',kind,f.const(15)))
    f.branch(uk,'unary_saved',[s,p],'bad',[s])
    s,p=f.block('unary_saved',args('s','p'));f.ret(f.call('graph_saved_check',s,f.load(s,p,296)))
    s,p=f.block('matmul',args('s','p'));done=f.call('graph_saved_check',s,f.load(s,p,280))
    f.branch(f.op('compare.eq',done,f.const(1)),'right',[s,p],'zero',[])
    s,p=f.block('right',args('s','p'));f.ret(f.call('graph_saved_check',s,f.load(s,p,288)))
    result(f,'one',1);result(f,'zero',0);error(f,'freed',10);error(f,'bad',9);add(f)

    f=F('deposit',args('s','gradients','root','node','gradient'))
    s,gradients,root,node,gradient=f.start
    f.branch(f.op('compare.eq',gradient,f.const(0)),'one',[],'bounds',[s,gradients,root,node,gradient])
    s,gradients,root,node,gradient=f.block('bounds',args('s','gradients','root','node','gradient'))
    valid=allof(f,f.op('compare.gt',node,f.const(0)),f.op('compare.le',node,root))
    f.branch(valid,'gradient',[s,gradients,node,gradient],'bad',[s])
    s,gradients,node,gradient=f.block('gradient',args('s','gradients','node','gradient'))
    gp=f.call('dptr',s,gradient)
    valid=allof(f,f.op('compare.eq',f.call('ranknmmad3128_gradient',s,gradient,f.const(0)),f.const(1)),
        f.op('compare.eq',f.call('ranknmmad3128_shape_equal',s,node,gradient),f.const(1)),
        f.op('compare.eq',f.load(s,gp,400),f.const(0)),
        f.op('compare.le',f.load(s,gp,200),f.const(1)))
    f.branch(valid,'slot',[s,gradients,node,gradient,gp],'bad',[s])
    s,gradients,node,gradient,gp=f.block('slot',args('s','gradients','node','gradient','gp'))
    at=f.op('int.add.wrap',gradients,f.op('int.mul.wrap',node,f.const(8)));prior=f.call('getw',s,at)
    f.branch(f.op('compare.eq',prior,f.const(0)),'first',[s,at,gradient,gp],'distinct',[s,prior,gradient,gp])
    s,at,gradient,gp=f.block('first',args('s','at','gradient','gp'))
    f.put(s,gp,200,f.const(1));f.call('putw',s,at,gradient);f.jump('one',[])
    s,prior,gradient,gp=f.block('distinct',args('s','prior','gradient','gp'))
    f.branch(f.op('compare.ne',prior,gradient),'merge',[s,prior,gradient,gp],'bad',[s])
    s,prior,gradient,gp=f.block('merge',args('s','prior','gradient','gp'))
    done=f.call('ranknmmad3128_accumulate_fill',s,prior,gradient,prior,f.const(1))
    f.branch(f.op('compare.eq',done,f.const(1)),'clear',[s,gp],'zero',[])
    s,gp=f.block('clear',args('s','gp'));f.put(s,gp,200,f.const(0));f.jump('one',[])
    result(f,'one',1);result(f,'zero',0);error(f,'bad',9);add(f)

    f=F('unary',args('s','gradients','root','node','gradient'))
    s,gradients,root,node,gradient=f.start
    following=f.call('ranknf64suffix_step',s,node,gradient)
    f.branch(f.op('compare.ne',following,f.const(0)),'parent',[s,gradients,root,node,following],'zero',[])
    s,gradients,root,node,following=f.block('parent',args('s','gradients','root','node','following'))
    parent=f.load(s,f.call('dptr',s,node),48)
    f.ret(f.own('deposit',s,gradients,root,parent,following))
    result(f,'zero',0);add(f)

    f=F('matmul',args('s','gradients','root','node','gradient'))
    s,gradients,root,node,gradient=f.start
    p=f.call('dptr',s,node);a=f.load(s,p,48);b=f.load(s,p,56)
    f.branch(f.op('compare.eq',f.load(s,p,72),f.const(1)),'left',[s,gradients,root,node,gradient,a,b],
        'right_gate',[s,gradients,root,node,gradient,a,b,f.const(0)])
    s,gradients,root,node,gradient,a,b=f.block('left',args('s','gradients','root','node','gradient','a','b'))
    lg=f.call('ranknmmad3128_contribution',s,a,b,node,gradient,f.const(0))
    f.branch(f.op('compare.ne',lg,f.const(0)),'right_gate',[s,gradients,root,node,gradient,a,b,lg],'zero',[])
    s,gradients,root,node,gradient,a,b,lg=f.block('right_gate',args('s','gradients','root','node','gradient','a','b','lg'))
    flag=f.load(s,f.call('dptr',s,node),80)
    f.branch(f.op('compare.eq',flag,f.const(1)),'right',[s,gradients,root,node,gradient,a,b,lg],
        'deposit_left',[s,gradients,root,a,b,lg,f.const(0)])
    s,gradients,root,node,gradient,a,b,lg=f.block('right',args('s','gradients','root','node','gradient','a','b','lg'))
    rg=f.call('ranknmmad3128_contribution',s,a,b,node,gradient,f.const(1))
    f.branch(f.op('compare.ne',rg,f.const(0)),'deposit_left',[s,gradients,root,a,b,lg,rg],'zero',[])
    s,gradients,root,a,b,lg,rg=f.block('deposit_left',args('s','gradients','root','a','b','lg','rg'))
    done=f.own('deposit',s,gradients,root,a,lg)
    f.branch(f.op('compare.eq',done,f.const(1)),'deposit_right',[s,gradients,root,b,rg],'zero',[])
    s,gradients,root,b,rg=f.block('deposit_right',args('s','gradients','root','b','rg'))
    f.ret(f.own('deposit',s,gradients,root,b,rg));result(f,'zero',0);add(f)

    f=F('apply',args('s','gradients','root','node','gradient'))
    s,gradients,root,node,gradient=f.start
    checked=f.own('check',s,node)
    f.branch(f.op('compare.eq',checked,f.const(1)),'kind',[s,gradients,root,node,gradient],'zero',[])
    s,gradients,root,node,gradient=f.block('kind',args('s','gradients','root','node','gradient'))
    kind=f.load(s,f.call('dptr',s,node),40)
    f.branch(f.op('compare.eq',kind,f.const(0)),'leaf',[s,node,gradient],'operation',[s,gradients,root,node,gradient,kind])
    s,node,gradient=f.block('leaf',args('s','node','gradient'));f.ret(f.call('ranknmmad3128_accumulate',s,node,gradient))
    s,gradients,root,node,gradient,kind=f.block('operation',args('s','gradients','root','node','gradient','kind'))
    f.branch(f.op('compare.eq',kind,f.const(25)),'matmul',[s,gradients,root,node,gradient],'unary',[s,gradients,root,node,gradient])
    v=f.block('matmul',args('s','gradients','root','node','gradient'));f.ret(f.own('matmul',*v))
    v=f.block('unary',args('s','gradients','root','node','gradient'));f.ret(f.own('unary',*v))
    result(f,'zero',0);add(f)

    f=F('clear',args('s','gradients','root'));s,gradients,root=f.start
    f.jump('loop',[s,gradients,root])
    s,gradients,node=f.block('loop',args('s','gradients','node'))
    f.branch(f.op('compare.eq',node,f.const(0)),'one',[],'slot',[s,gradients,node])
    s,gradients,node=f.block('slot',args('s','gradients','node'))
    at=f.op('int.add.wrap',gradients,f.op('int.mul.wrap',node,f.const(8)));g=f.call('getw',s,at)
    f.branch(f.op('compare.ne',g,f.const(0)),'clear',[s,gradients,node,at,g],'next',[s,gradients,node])
    s,gradients,node,at,g=f.block('clear',args('s','gradients','node','at','g'))
    p=f.call('dptr',s,g)
    valid=allof(f,f.op('compare.eq',f.load(s,p,400),f.const(0)),f.op('compare.le',f.load(s,p,200),f.const(1)))
    f.branch(valid,'drop',[s,gradients,node,at,p],'bad',[s])
    s,gradients,node,at,p=f.block('drop',args('s','gradients','node','at','p'))
    f.put(s,p,200,f.const(0));f.call('putw',s,at,f.const(0));f.jump('next',[s,gradients,node])
    s,gradients,node=f.block('next',args('s','gradients','node'));f.jump('loop',[s,gradients,f.op('int.sub.wrap',node,f.const(1))])
    result(f,'one',1);error(f,'bad',9);add(f)

    f=F('run',args('s','o','at','work','gradients','marks','root','retain','expected'))
    f.jump('loop',list(f.start))
    s,o,at,work,gradients,marks,root,retain,expected=f.block('loop',args('s','o','at','work','gradients','marks','root','retain','expected'))
    pending=f.call('getw',s,work)
    f.branch(f.op('compare.ne',pending,f.const(0)),'pop',[s,o,at,work,gradients,marks,root,retain,expected],
        'complete',[s,o,at,expected])
    s,o,at,work,gradients,marks,root,retain,expected=f.block('pop',args('s','o','at','work','gradients','marks','root','retain','expected'))
    node=f.call('partial_pop',s,work)
    f.branch(f.op('compare.ne',node,f.const(0)),'ready',[s,o,at,work,gradients,marks,root,retain,expected,node],'zero',[])
    s,o,at,work,gradients,marks,root,retain,expected,node=f.block('ready',args('s','o','at','work','gradients','marks','root','retain','expected','node'))
    stride=f.op('int.mul.wrap',node,f.const(8));slot=f.op('int.add.wrap',gradients,stride)
    gradient=f.call('getw',s,slot);mark=f.call('getw',s,f.op('int.add.wrap',marks,stride))
    waiting=f.call('getw',s,f.op('int.add.wrap',f.op('int.add.wrap',work,f.const(24)),stride))
    valid=allof(f,f.op('compare.le',node,root),f.op('compare.eq',mark,f.const(1)),
        f.op('compare.eq',waiting,f.const(0)),f.op('compare.ne',gradient,f.const(0)))
    f.branch(valid,'apply',[s,o,at,work,gradients,marks,root,retain,expected,node,gradient],'bad',[s])
    s,o,at,work,gradients,marks,root,retain,expected,node,gradient=f.block('apply',args('s','o','at','work','gradients','marks','root','retain','expected','node','gradient'))
    kind=f.load(s,f.call('dptr',s,node),40);f.put(o,at,24,kind)
    done=f.own('apply',s,gradients,root,node,gradient)
    f.branch(f.op('compare.eq',done,f.const(1)),'policy',[s,o,at,work,gradients,marks,root,retain,expected,node,gradient,kind],'zero',[])
    s,o,at,work,gradients,marks,root,retain,expected,node,gradient,kind=f.block('policy',args('s','o','at','work','gradients','marks','root','retain','expected','node','gradient','kind'))
    release=allof(f,f.op('compare.eq',retain,f.const(0)),f.op('compare.ne',kind,f.const(0)))
    rest=[s,o,at,work,gradients,marks,root,retain,expected,node,gradient,kind]
    f.branch(release,'release',rest,'consume',rest)
    s,o,at,work,gradients,marks,root,retain,expected,node,gradient,kind=f.block('release',args('s','o','at','work','gradients','marks','root','retain','expected','node','gradient','kind'))
    done=f.call('release_backward_saved_body',s,node)
    f.branch(f.op('compare.eq',done,f.const(1)),'consume',[s,o,at,work,gradients,marks,root,retain,expected,node,gradient,kind],'zero',[])
    s,o,at,work,gradients,marks,root,retain,expected,node,gradient,kind=f.block('consume',args('s','o','at','work','gradients','marks','root','retain','expected','node','gradient','kind'))
    f.put(s,f.call('dptr',s,gradient),200,f.const(0))
    stride=f.op('int.mul.wrap',node,f.const(8))
    f.call('putw',s,f.op('int.add.wrap',gradients,stride),f.const(0))
    f.call('putw',s,f.op('int.add.wrap',marks,stride),f.const(2))
    f.own('count',o,at,yes(f,f.op('compare.eq',kind,f.const(0))))
    done=f.own('edges',s,work,marks,node,f.const(1))
    f.branch(f.op('compare.eq',done,f.const(1)),'loop',[s,o,at,work,gradients,marks,root,retain,expected],'zero',[])
    s,o,at,expected=f.block('complete',args('s','o','at','expected'))
    visited=f.load(o,at,8)
    f.branch(f.op('compare.eq',visited,expected),'one',[],'bad',[s])
    result(f,'one',1);result(f,'zero',0);error(f,'bad',9);add(f)

    f=F('execute',args('s','o','at','node','seed','retain'))
    s,o,at,node,seed,retain=f.start
    floor=f.call('getw',s,f.const(8))
    for offset in (0,8,16):f.put(o,at,offset,f.const(0))
    f.put(o,at,24,f.load(s,f.call('dptr',s,node),40))
    checked=f.own('check',s,node)
    f.branch(f.op('compare.eq',checked,f.const(1)),'capacity',[s,o,at,node,seed,retain,floor],
        'early_failure',[s,o,at,floor])
    s,o,at,node,seed,retain,floor=f.block('capacity',args('s','o','at','node','seed','retain','floor'))
    f.branch(f.op('compare.lt',node,f.const(576460752303423487)),'allocate',[s,o,at,node,seed,retain,floor],'capacity_error',[s])
    s,o,at,node,seed,retain,floor=f.block('allocate',args('s','o','at','node','seed','retain','floor'))
    slots=f.op('int.add.wrap',node,f.const(1))
    size=f.op('int.add.wrap',f.const(24),f.op('int.mul.wrap',slots,f.const(32)))
    work=f.call('alloc',s,size);hold=f.call('getw',s,f.const(80))
    f.branch(f.op('compare.eq',f.call('getw',s,f.const(0)),f.const(0)),
        'mark',[s,o,at,node,seed,retain,floor,work,hold,slots],'zero',[])
    s,o,at,node,seed,retain,floor,work,hold,slots=f.block('mark',args('s','o','at','node','seed','retain','floor','work','hold','slots'))
    f.put(s,work,8,node)
    gradients=f.op('int.add.wrap',work,f.op('int.add.wrap',f.const(24),f.op('int.mul.wrap',slots,f.const(16))))
    marks=f.op('int.add.wrap',gradients,f.op('int.mul.wrap',slots,f.const(8)))
    expected=f.own('mark',s,work,marks,node)
    f.branch(f.op('compare.ne',expected,f.const(0)),
        'seed',[s,o,at,node,seed,retain,floor,work,hold,gradients,marks,expected],'zero',[])
    s,o,at,node,seed,retain,floor,work,hold,gradients,marks,expected=f.block('seed',args('s','o','at','node','seed','retain','floor','work','hold','gradients','marks','expected'))
    private=f.own('copy_seed',s,node,seed)
    f.branch(f.op('compare.ne',private,f.const(0)),
        'deposit',[s,o,at,node,retain,floor,work,hold,gradients,marks,expected,private],'zero',[])
    s,o,at,node,retain,floor,work,hold,gradients,marks,expected,private=f.block('deposit',args('s','o','at','node','retain','floor','work','hold','gradients','marks','expected','private'))
    done=f.own('deposit',s,gradients,node,node,private)
    f.branch(f.op('compare.eq',done,f.const(1)),
        'push',[s,o,at,node,retain,floor,work,hold,gradients,marks,expected],'zero',[])
    s,o,at,node,retain,floor,work,hold,gradients,marks,expected=f.block('push',args('s','o','at','node','retain','floor','work','hold','gradients','marks','expected'))
    done=f.call('partial_push',s,work,node)
    f.branch(f.op('compare.eq',done,f.const(1)),
        'run',[s,o,at,node,retain,floor,work,hold,gradients,marks,expected],'zero',[])
    s,o,at,node,retain,floor,work,hold,gradients,marks,expected=f.block('run',args('s','o','at','node','retain','floor','work','hold','gradients','marks','expected'))
    done=f.own('run',s,o,at,work,gradients,marks,node,retain,expected)
    status=f.call('getw',s,f.const(0))
    f.branch(f.op('compare.eq',done,f.const(1)),'success',[s,o,at,node,floor,hold,gradients],
        'failure',[s,o,at,node,floor,hold,gradients,status])
    s,o,at,node,floor,hold,gradients=f.block('success',args('s','o','at','node','floor','hold','gradients'))
    f.put(o,at,24,f.const(0));f.jump('cleanup',[s,o,at,node,floor,hold,gradients,f.const(0)])
    s,o,at,node,floor,hold,gradients,status=f.block('failure',args('s','o','at','node','floor','hold','gradients','status'))
    runtime=f.op('bool.or',f.op('compare.eq',status,f.const(6)),f.op('compare.eq',status,f.const(10)))
    f.branch(runtime,'runtime',[s,o,at,node,floor,hold,gradients,status],'zero',[])
    s,o,at,node,floor,hold,gradients,status=f.block('runtime',args('s','o','at','node','floor','hold','gradients','status'))
    f.call('putw',s,f.const(0),f.const(0))
    f.jump('cleanup',[s,o,at,node,floor,hold,gradients,status])
    s,o,at,node,floor,hold,gradients,status=f.block('cleanup',args('s','o','at','node','floor','hold','gradients','status'))
    done=f.own('clear',s,gradients,node)
    f.branch(f.op('compare.eq',done,f.const(1)),'hold',[s,o,at,floor,hold,status],'zero',[])
    s,o,at,floor,hold,status=f.block('hold',args('s','o','at','floor','hold','status'))
    done=f.call('hold_release',s,hold)
    f.branch(f.op('compare.eq',done,f.const(1)),'finish',[s,o,at,floor,status],'zero',[])
    s,o,at,floor=f.block('early_failure',args('s','o','at','floor'))
    status=f.call('getw',s,f.const(0))
    runtime=f.op('bool.or',f.op('compare.eq',status,f.const(6)),f.op('compare.eq',status,f.const(10)))
    f.branch(runtime,'early_runtime',[s,o,at,floor,status],'zero',[])
    s,o,at,floor,status=f.block('early_runtime',args('s','o','at','floor','status'))
    f.call('putw',s,f.const(0),f.const(0));f.jump('finish',[s,o,at,floor,status])
    s,o,at,floor,status=f.block('finish',args('s','o','at','floor','status'))
    done=f.call('finish_command',s,floor)
    f.branch(f.op('compare.eq',done,f.const(1)),'payload',[o,at,status],'zero',[])
    o,at,status=f.block('payload',args('o','at','status'));f.put(o,at,0,status);f.ret(status)
    result(f,'zero',0);error(f,'capacity_error',3);add(f)

    f=F('dispatch',args('s','o','at','handle','seed_handle','retain'))
    s,o,at,handle,seed_handle,retain=f.start
    f.branch(f.op('compare.le',retain,f.const(1)),'capacity',list(f.start),'argument',[s])
    s,o,at,handle,seed_handle,retain=f.block('capacity',args('s','o','at','handle','seed_handle','retain'))
    size=f.emit('u64','int.cast',f.emit('usize','buffer.len',o),attrs={'mode':'wrap'})
    f.branch(f.op('compare.le',at,size),'room',[s,o,at,handle,seed_handle,retain,size],'capacity_error',[s])
    s,o,at,handle,seed_handle,retain,size=f.block('room',args('s','o','at','handle','seed_handle','retain','size'))
    f.branch(f.op('compare.ge',f.op('int.sub.wrap',size,at),f.const(32)),'lookup',[s,o,at,handle,seed_handle,retain],'capacity_error',[s])
    s,o,at,handle,seed_handle,retain=f.block('lookup',args('s','o','at','handle','seed_handle','retain'))
    node=f.call('rankn_previous_public_node',s,handle)
    f.branch(f.op('compare.ne',node,f.const(0)),'select',[s,o,at,handle,seed_handle,retain,node],'zero',[])
    s,o,at,handle,seed_handle,retain,node=f.block('select',args('s','o','at','handle','seed_handle','retain','node'))
    p=f.call('dptr',s,node);kind=f.load(s,p,40)
    nonleaf=f.op('bool.or',f.op('compare.eq',kind,f.const(25)),
        f.op('bool.or',f.op('compare.eq',kind,f.const(14)),f.op('compare.eq',kind,f.const(15))))
    selected=allof(f,nonleaf,f.op('compare.gt',f.load(s,p),f.const(4)),
        f.op('compare.eq',f.load(s,p,576),f.const(4)))
    f.branch(selected,'structure',[s,o,at,node,seed_handle,retain],'previous',[s,o,at,handle,seed_handle,retain])
    s,o,at,node,seed_handle,retain=f.block('structure',args('s','o','at','node','seed_handle','retain'))
    valid=f.call('ranknf64suffix_graph',s,node)
    f.branch(f.op('compare.eq',valid,f.const(1)),'seed_gate',[s,o,at,node,seed_handle,retain],'argument',[s])
    s,o,at,node,seed_handle,retain=f.block('seed_gate',args('s','o','at','node','seed_handle','retain'))
    f.branch(f.op('compare.eq',seed_handle,f.const(0)),'implicit',[s,o,at,node,retain],'seed_lookup',[s,o,at,node,seed_handle,retain])
    s,o,at,node,retain=f.block('implicit',args('s','o','at','node','retain'))
    count=f.load(s,f.call('dptr',s,node),8)
    f.branch(f.op('compare.eq',count,f.const(1)),'execute',[s,o,at,node,f.const(0),retain],'gradient',[s])
    s,o,at,node,seed_handle,retain=f.block('seed_lookup',args('s','o','at','node','seed_handle','retain'))
    seed=f.call('rankn_previous_public_node',s,seed_handle)
    f.branch(f.op('compare.ne',seed,f.const(0)),'seed_valid',[s,o,at,node,seed,retain],'zero',[])
    s,o,at,node,seed,retain=f.block('seed_valid',args('s','o','at','node','seed','retain'))
    valid=f.call('ranknmmad3128_seed',s,node,seed)
    f.branch(f.op('compare.eq',valid,f.const(1)),'execute',[s,o,at,node,seed,retain],'zero',[])
    s,o,at,node,seed,retain=f.block('execute',args('s','o','at','node','seed','retain'))
    f.ret(f.own('execute',s,o,at,node,seed,retain))
    values=f.block('previous',args('s','o','at','handle','seed_handle','retain'))
    f.ret(f.own('previous_partial_command',*values))
    result(f,'zero',0);error(f,'argument',7);error(f,'capacity_error',3);error(f,'gradient',5)
    wrap('partial_command',f)
    return new,replaced,inverses
