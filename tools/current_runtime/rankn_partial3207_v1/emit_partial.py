"""Native partial-backward protocol for the exact direct-leaf rank-N matmul family."""
import hashlib
PREFIX='ranknmmad3128_'
def pin(s):
    b=s.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def emit_partial(B,current):
    B.PREFIX=PREFIX;F,args,result,error=B.Function,B.args,B.result,B.error
    new,replacements,inverses={},{},[]
    def clone(name,suffix,edits=()):
        old=current[name];target=PREFIX+suffix;body=old
        log=[]
        for before,after in [('fn '+name+'(','fn '+target+'('),*edits]:
            if body.count(before)!=1 or after in body:raise ValueError(('whole-body specialization',name,before))
            body=body.replace(before,after,1);log.append(dict(before=before,after=after))
        inverse=body
        for e in reversed(log):
            if inverse.count(e['after'])!=1:raise ValueError('unique complete inverse')
            inverse=inverse.replace(e['after'],e['before'],1)
        if inverse!=old or target in current or target in new:raise ValueError('whole original body inverse')
        new[target]=body;inverses.append(dict(original_name=name,new_name=target,original=pin(old),new=pin(body),complete_original=old,edits=log,whole_inverse=True))
        return target
    previous=clone('partial_command','previous_partial_command')
    clone(PREFIX+'backward','partial_backward',[
        ('unsupported(released_s)','freed(released_s)'),
        ('end\n','block freed(freed_s:mutbuf)\n  v72:u64 = const() {"value":10}\n  v73:u64 = call(freed_s,v72) {"function":"terror"}\n  ret(v73)\nend\n')])

    f=F('partial_execute',args('s','o','at','node','seed','retain'))
    s,o,at,node,seed,retain=f.start
    floor=f.call('getw',s,f.const(8))
    for offset in (0,8,16):f.put(o,at,offset,f.const(0))
    f.put(o,at,24,f.const(25))
    done=f.own('partial_backward',s,node,seed,retain)
    status=f.call('getw',s,f.const(0))
    f.branch(f.op('compare.eq',done,f.const(1)),'success',[s,o,at,node],'failure',[s,o,at,floor,status])
    s,o,at,node=f.block('success',args('s','o','at','node'))
    p=f.call('dptr',s,node);a=f.load(s,p,48);b=f.load(s,p,56)
    ar=f.load(s,p,72);br=f.load(s,p,80)
    right=f.choose(f.op('compare.eq',a,b),f.const(0),br)
    leaves=f.op('int.add.wrap',ar,right)
    f.put(o,at,0,f.const(0));f.put(o,at,8,f.op('int.add.wrap',f.const(1),leaves));f.put(o,at,16,leaves);f.put(o,at,24,f.const(0))
    f.ret(f.const(0))
    s,o,at,floor,status=f.block('failure',args('s','o','at','floor','status'))
    runtime=f.op('bool.or',f.op('compare.eq',status,f.const(6)),f.op('compare.eq',status,f.const(10)))
    f.branch(runtime,'runtime',[s,o,at,floor,status],'zero',[])
    s,o,at,floor,status=f.block('runtime',args('s','o','at','floor','status'))
    f.call('putw',s,f.const(0),f.const(0))
    finished=f.call('finish_command',s,floor)
    f.branch(f.op('compare.eq',finished,f.const(1)),'payload',[o,at,status],'zero',[])
    o,at,status=f.block('payload',args('o','at','status'));f.put(o,at,0,status);f.ret(status)
    result(f,'zero',0);new[f.name]=f.done()

    f=F('partial_dispatch',args('s','o','at','handle','seed_handle','retain'))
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
    f.branch(f.op('compare.eq',f.own('selected',s,node),f.const(1)),'structure',[s,o,at,node,seed_handle,retain],'previous',[s,o,at,handle,seed_handle,retain])
    s,o,at,node,seed_handle,retain=f.block('structure',args('s','o','at','node','seed_handle','retain'))
    f.branch(f.op('compare.eq',f.own('node',s,node),f.const(1)),'seed_gate',[s,o,at,node,seed_handle,retain],'argument',[s])
    s,o,at,node,seed_handle,retain=f.block('seed_gate',args('s','o','at','node','seed_handle','retain'))
    f.branch(f.op('compare.eq',seed_handle,f.const(0)),'implicit',[s,o,at,node,retain],'seed_lookup',[s,o,at,node,seed_handle,retain])
    s,o,at,node,retain=f.block('implicit',args('s','o','at','node','retain'))
    count=f.load(s,f.call('dptr',s,node),8)
    f.branch(f.op('compare.eq',count,f.const(1)),'execute',[s,o,at,node,f.const(0),retain],'gradient',[s])
    s,o,at,node,seed_handle,retain=f.block('seed_lookup',args('s','o','at','node','seed_handle','retain'))
    seed=f.call('rankn_previous_public_node',s,seed_handle)
    f.branch(f.op('compare.ne',seed,f.const(0)),'seed_valid',[s,o,at,node,seed,retain],'zero',[])
    s,o,at,node,seed,retain=f.block('seed_valid',args('s','o','at','node','seed','retain'))
    f.branch(f.op('compare.eq',f.own('seed',s,node,seed),f.const(1)),'execute',[s,o,at,node,seed,retain],'zero',[])
    s,o,at,node,seed,retain=f.block('execute',args('s','o','at','node','seed','retain'))
    f.ret(f.own('partial_execute',s,o,at,node,seed,retain))
    values=f.block('previous',args('s','o','at','handle','seed_handle','retain'));f.ret(f.call(previous,*values))
    result(f,'zero',0);error(f,'argument',7);error(f,'capacity_error',3);error(f,'gradient',5)
    wrapper=f.done().replace('fn '+f.name+'(','fn partial_command(',1)
    replacements['partial_command']=wrapper
    inverses.append(dict(original_name='partial_command',previous_name=previous,original=pin(current['partial_command']),new=pin(wrapper),complete_original=current['partial_command'],whole_original_retained=True))
    return new,replacements,inverses
