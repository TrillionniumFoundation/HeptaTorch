"""Whole original audit blocks plus explicit old-domain extension exclusions."""
import itertools,json,re
from _heptatorch_original_command_v1_common import need,sha

def inverse_blocks(C,new,old,changed,added):
    _,nb=C.blocks(new);_,ob=C.blocks(old)
    need(set(nb)==set(ob)|set(added),'complete audit block inventory')
    rows=[];restored=new
    for name in changed:
        need(name in nb and name in ob,'declared complete changed audit block')
        restored=restored.replace(nb[name]['raw'],ob[name]['raw'],1)
        rows.append(dict(block=name,before=ob[name]['raw'].decode(),after=nb[name]['raw'].decode()))
    for name in added:
        need(name in nb and name not in ob,'declared complete added audit block')
        restored=restored.replace(nb[name]['raw'],b'',1)
        rows.append(dict(block=name,before='',after=nb[name]['raw'].decode()))
    need(restored==old,'entire original audit body restored with no omitted bytes')
    return dict(original_sha256=sha(old),actual_sha256=sha(new),edits=rows)

def excluded_scan(C,G,body,prior_name):
    _,b=C.blocks(body)
    need(b['start']['lines']==[
      '  prior:u64 = call(s) {"function":"'+prior_name+'"}\n',
      '  zero:u64 = const() {"value":0}\n','  failed:bool = compare.ne(prior,zero)\n',
      '  branch failed done(prior) begin(s)\n'],'complete original prior call and error guard')
    need(b['done']['lines']==['  ret(result)\n'],'prior error returned unchanged')
    need(b['begin']['lines']==['  one1:u64 = const() {"value":1}\n','  jump loop(s1,one1)\n'],'same first allocated row')
    need(b['loop']['lines']==[
      '  eight2:u64 = const() {"value":8}\n','  count2:u64 = call(s2,eight2) {"function":"getw"}\n',
      '  more2:bool = compare.lt(index2,count2)\n','  branch more2 inspect(s2,index2) success()\n'],
      'entire finite original count loop')
    need(b['next']['lines']==['  one7:u64 = const() {"value":1}\n',
      '  next7:u64 = int.add.wrap(index7,one7)\n','  jump loop(s7,next7)\n'],
      'read-only original row scan induction step')
    need(b['success']['lines']==['  zero3:u64 = const() {"value":0}\n','  ret(zero3)\n'],'original zero success')
    name=G.parse(body)[0];state=G.Symbol('state');index=G.Symbol('index',minimum=1,maximum=65535);pointer=G.Symbol('descriptor');rows=[]
    for dtype in range(4):
        def dptr(args):need(args==(state,index),'scan row origin');return pointer
        def getw(args):
            need(args[0]==state and isinstance(args[1],G.Symbol)and args[1].name==pointer.name,'same original scan descriptor')
            offset=args[1].offset;need(offset in(304,576),'only original live and dtype scan fields')
            return dtype if offset==576 else G.Symbol('arbitrary-live-word')
        vm=G.GuardVM({name:body},inline={name},readers={'dptr':dptr,'getw':getw})
        vm.terminal_blocks={(name,'next')};got=vm.run(name,(state,index),entry='inspect')
        need(got==('unchanged-source-block-boundary',name,'next',(state,index)),
             'all old dtype rows advance without entering any new validation block')
        rows.append(dict(dtype=dtype,evidence=vm.evidence()))
    return dict(actual_sha256=sha(body),prior=prior_name,whole_loop_induction=True,
      finite_original_count_upper_bound=65536,arbitrary_live_word=True,rows=rows)

def prove(a,h,G,C,half_template,old_predicate_proof):
    for n in('dtype_audit','so_storage_live','getw','dptr'):
        need(a[n]==h[n],'complete unchanged original audit primitive '+n)
    f64=inverse_blocks(C,a['f64_dtype_audit'],h['f64_dtype_audit'],
      ['no_ad','view_state'],['strict_leaf','genuine_leaf_view'])
    half=inverse_blocks(C,a['half_dtype_audit'],half_template,
      ['no_ad','geometry_count'],['strict_leaf','rankn_half_inline','rankn_half_geometry'])
    oldroot='scalar_previous_dtype_audit';newroot='halfclone2806_global_dtype_audit'
    need(a[newroot].count(('fn '+newroot+'(').encode())==1,'one explicit complete audit alias header')
    aliased=a[newroot].replace(('fn '+newroot+'(').encode(),('fn '+oldroot+'(').encode(),1)
    global_inverse=inverse_blocks(C,aliased,h[oldroot],['b17'],['f64ad_legacy','strict_leaf'])
    need(old_predicate_proof['cases']==12,'all original nonfloating dtype/requirement partitions')
    _,oldblocks=C.blocks(h[oldroot]);need(oldblocks['b15']['lines'][-1]==
      '  branch v94 b17(v78,v92,v80,v81) b18(v78,v92,v80,v81,v94)\n','only original nonzero dtype reaches changed block')
    rows=[];state=G.Symbol('state');result=G.Symbol('old-audit-result');index=G.Symbol('index',minimum=1,maximum=65535);pointer=G.Symbol('descriptor')
    for requires in(0,1):
        outcomes=[]
        for bodies,root in((a,newroot),(h,oldroot)):
            def getw(args):need(args==(state,G.add(pointer,32)),'same complete original requires-grad read');return requires
            def reject(args):need(args==(state,index),'proved original nonfloating audit exclusion');return 0
            delegates={n:reject for n in('ranknmmad3128_audit_dtype','u1542_rankn_adview_admit')}if root==newroot else{}
            vm=G.GuardVM(bodies,inline={root},readers={'getw':getw},delegates=delegates)
            vm.terminal_blocks={(root,x)for x in('b18','b19')}
            outcome=vm.run(root,(state,result,index,pointer),entry='b17')
            outcomes.append((outcome[2:],vm.evidence()))
        need(outcomes[0][0]==outcomes[1][0],'unchanged original audit continuation and all arguments')
        rows.append(dict(requires=requires,actual=outcomes[0][1],canonical=outcomes[1][1]))
    calls=[];opaque=G.Symbol('old-global-audit-result')
    def getw(args):need(args==(state,4088),'only full original UA family word');return 0
    def old(args):need(args==(state,),'complete original global audit state');calls.append(args);return opaque
    vm=G.GuardVM(a,inline={'scalar_previous_dtype_audit','ua_family'},readers={'getw':getw},delegates={newroot:old})
    need(vm.run(oldroot,(state,))==opaque and calls==[(state,)],'whole current audit wrapper selects exactly one old-domain audit')
    return dict(status='PASS_COMPLETE_OLD_DOMAIN_AUDIT_CALLER_SOURCE_PROOF',
      complete_inverse=dict(f64=f64,half=half,global_audit=global_inverse),
      scans=[excluded_scan(C,G,a['f64_dtype_audit'],'scalar_previous_dtype_audit'),
             excluded_scan(C,G,a['half_dtype_audit'],'f64_dtype_audit')],
      old_domain=[0,1,2,3],global_extension_exclusion=old_predicate_proof,
      original_nonfloating_continuations=rows,wrapper=vm.evidence(),
      whole_original_guard_inverse=G.complete_source_inverse,numerical_qualification=False)
