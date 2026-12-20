"""Whole-byte audit transition and actual bounded guard paths.

The two counter-producing phases are not silently inverse-substituted.
Their reordering has an independent, explicitly conditional composition lemma.
"""
from _heptatorch_original_command_v1_common import need,sha

def prove(a,o,h,G,C,M,contents,current_predicates):
    old_predicates=M['predicates'].prove(o,h,G)
    old_audit=M['audit'].prove(o,h,G,C,
        C.functions(contents['basis/half-geometry-v2.hepta'])['half_dtype_audit'],old_predicates)
    inverse={}
    declarations={
        'f64_dtype_audit':(['genuine_leaf_view'],['tracked_leaf_view','legacy_leaf_view']),
        'to_view_audit':(['f64_leaf_view_flags'],['f64_leaf_view_checked','f64_leaf_view_legacy']),
        'halfclone2806_global_dtype_audit':(['b7','b14'],['final_view_audit','final_count_cleanup']),
    }
    for name,(changed,added)in declarations.items():
        inverse[name]=M['audit'].inverse_blocks(C,a[name],o[name],changed,added)
        restored=a[name]
        for row in inverse[name]['edits']:
            before=row['before'].encode();after=row['after'].encode()
            need(restored.count(after)==1,'unique complete inverse block')
            restored=restored.replace(after,before,1)
        need(restored==o[name],'whole audit inverse, including declaration and final newline')
        _,nb=C.blocks(a[name]);_,ob=C.blocks(o[name])
        head=a[name].splitlines(keepends=True)[0]
        need(head==o[name].splitlines(keepends=True)[0],'same complete declaration')
        forward=head+b''.join(nb[k]['raw']if k in set(changed)|set(added)else ob[k]['raw']for k in nb)+b'end\n'
        need(forward==a[name],'entire actual forward reconstruction from old blocks and explicit edits')
        inverse[name]['whole_inverse_verified']=True
        inverse[name]['whole_forward_verified']=True
    unchanged=('dtype_audit','half_dtype_audit','scalar_previous_dtype_audit',
        'history_audit','binary_saved_audit','binary_saved_base','to_view_base_node',
        'tversion','private_tensor','dtype_original_object_command')
    need(all(a[n]==o[n]for n in unchanged),'whole unchanged audit helpers and actual caller')
    scans=[M['audit'].excluded_scan(C,G,a['f64_dtype_audit'],'scalar_previous_dtype_audit'),
           M['audit'].excluded_scan(C,G,a['half_dtype_audit'],'f64_dtype_audit')]
    need(current_predicates['cases']==24,'all complete current predicate partitions')
    groups={}
    for row in current_predicates['rows']:
        groups.setdefault((row['root'],row['dtype'],row['requires']),[]).append(row['kind_domain'])
    need(len(groups)==12 and all(sorted(x)==[[0,63319],[63322,G.U64_MAX]]for x in groups.values()),
         'each of the original12 partitions has both complete NONSCAN intervals')
    continuations=[];root='halfclone2806_global_dtype_audit'
    for req in(0,1):
        outcomes=[]
        for bodies,name in((a,root),(h,'scalar_previous_dtype_audit')):
            state=G.Symbol('same-state');result=G.Symbol('same-old-result')
            index=G.Symbol('same-index',minimum=1,maximum=65535);pointer=G.Symbol('same-descriptor')
            def getw(args):need(args==(state,G.add(pointer,32)),'only original requires read');return req
            def reject(args):need(args==(state,index),'current nonfloating exclusion inputs');return 0
            delegates={n:reject for n in('ranknmmad3128_audit_dtype','u1542_rankn_adview_admit')}if name==root else{}
            vm=G.GuardVM(bodies,inline={name},readers={'getw':getw},delegates=delegates)
            vm.terminal_blocks={(name,x)for x in('b18','b19')}
            out=vm.run(name,(state,result,index,pointer),entry='b17')
            outcomes.append((out[2:],vm.evidence()))
        need(outcomes[0][0]==outcomes[1][0],'exact original continuation and all arguments')
        continuations.append(dict(requires=req,current=outcomes[0][1],canonical=outcomes[1][1]))
    state=G.Symbol('same-state');node=G.Symbol('same-node',minimum=1,maximum=65535)
    pointer=G.Symbol('same-view-pointer');flags=G.Symbol('same-flags');base=G.Symbol('same-base-pointer')
    outcomes=[]
    for bodies,label in((a,'current'),(o,'previous')):
        def excluded(args):need(args==(state,node),'exact nonfloating view validator inputs');return 0
        delegates={'f64leafview_valid_v1':excluded}
        if label=='current':delegates['scanad3845_view_state']=excluded
        vm=G.GuardVM(bodies,inline={'to_view_audit'},delegates=delegates)
        vm.terminal_blocks={('to_view_audit','b31')}
        out=vm.run('to_view_audit',(state,node,pointer,flags,base),entry='f64_leaf_view_flags')
        outcomes.append((out,vm.evidence()))
    need(outcomes[0][0]==outcomes[1][0],'new view flags rejection retains all predecessor arguments')
    _,nb=C.blocks(a['to_view_audit']);_,ob=C.blocks(o['to_view_audit'])
    need(nb['b29']['raw']==ob['b29']['raw']and nb['b30']['raw']==ob['b30']['raw'],
         'entire nonzero dtype and flags guards remain unchanged')
    return dict(status='PASS_CONDITIONAL_WHOLE_AUDIT_TRANSITION',
        predecessor_complete_original_proof=old_audit,
        complete_inverses=inverse,unchanged_complete_bodies={n:sha(a[n])for n in unchanged},
        actual_excluded_dtype_scans=scans,actual_original_continuations=continuations,
        actual_view_flags_continuation=dict(current=outcomes[0][1],previous=outcomes[1][1]),
        current_predicate_partitions=current_predicates,
        view_nonfloating_validator_zero_requires_current_phase_proof=True,
        phase_reorder_requires_separate_lemma=True,
        owner_and_population_prerequisites_pending=True,
        source33_qualified=False,native_executed=False)
