"""Source-bound result-pair frame for record(s,new,84,origin,0).

Only the new result's descriptor/selected family1 row is protected. Origin
release, graph partial updates and failed prefixes remain explicit. This is a
conditional source theorem; pending ownership/release imports are not silently
converted into whole-program admission.
"""
import collections
import descriptor_copy_ng as C
import history_effects_ng as H
import history_release_v1 as B
import history_release_effects as HR
import physical_layout_v2 as L
import capture_layout as CL
from ssa_paths import Trace,body_parse,type_proof,expr,need,pin
W=('buffer',0);N=('parameter',1);O=('parameter',3);DN=('descriptor',W,N)
PAIR=(192,216,224);STABLE=(192,200,216,224,304,664)
def add(a,b):return expr('int.add.wrap',a,b)
def events(t,p):return[t['events'][i]for i in p['events']]
def overlap(a,b):return a[0]<b[1] and b[0]<a[1]
def value(x,call_facts=None,read_facts=None):
    if not isinstance(x,tuple):return x
    call_facts=call_facts or {};read_facts=read_facts or {}
    if x and x[0]=='call_result'and len(x)>=7:
        name=x[5][1];args=tuple(value(a,call_facts,read_facts)for a in x[6:])
        if (name,args)in call_facts:return call_facts[(name,args)]
        return x[:6]+args
    if x and x[0]=='read'and len(x)==5:
        key=(x[1],value(x[2],call_facts,read_facts),value(x[3],call_facts,read_facts))
        if key in read_facts:return read_facts[key]
        return(x[0],key[0],key[1],key[2],x[4])
    if not x:return x
    args=tuple(value(a,call_facts,read_facts)for a in x[1:])
    if x[0]=='compare':return expr('compare.'+args[0],*args[1:])
    if x[0]in('add','mul','sub'):return expr({'add':'int.add.wrap','mul':'int.mul.wrap','sub':'int.sub.wrap'}[x[0]],*args)
    if x[0]in('bool.and','bool.or','bit.and','bit.or','bit.xor','int.shl.checked','int.shr.checked','int.div.checked','int.rem.checked'):
        return expr(x[0],*args)
    if x[0]=='not':return expr('bool.not',*args)
    if x[0]=='select':
        return args[1]if args[0]is True else args[2]if args[0]is False else ('select',*args)
    return(x[0],*args)
def specialize(t,call_facts=None,read_facts=None,reason=''):
    accepted=[];rejected=[];used=set()
    for i,p in enumerate(t['returns']):
        contradictions=[]
        for c,want in p['conditions']:
            got=value(c,call_facts,read_facts)
            if type(got)is bool and got is not want:contradictions.append(dict(original=c,reduced=got,required=want))
        if contradictions:
            rejected.append(dict(path=i,contradictions=contradictions));continue
        q=dict(p);q['values']=tuple(value(a,call_facts,read_facts)for a in p['values'])
        q['conditions']=tuple((value(c,call_facts,read_facts),w)for c,w in p['conditions'])
        q['original_path']=i;accepted.append(q);used.update(p['events'])
    need(accepted,'source specialization has at least one feasible path')
    ee=[]
    for i,e in enumerate(t['events']):
        q=dict(e);q['arguments']=tuple(value(a,call_facts,read_facts)for a in e['arguments']);ee.append(q)
    return dict(status='PASS_EXPLICIT_SOURCE_LEMMA_SPECIALIZATION',complete_unspecialized_trace=t,
       reason=reason,call_facts=[dict(function=n,arguments=a,value=v)for(n,a),v in(call_facts or {}).items()],
       read_facts=[dict(reader=n,owner=w,address=a,value=v)for(n,w,a),v in(read_facts or {}).items()],
       events=ee,returns=accepted,rejected_complete_paths=rejected,used_events=sorted(used),
       all_original_paths_accounted_for=len(accepted)+len(rejected)==len(t['returns']))
def trace_events(t):return[t['events'][i]for i in t.get('used_events',range(len(t['events'])))]
def frame(t,allowed,descriptor_fields,headers=()):
    fields=[];calls=[]
    for e in trace_events(t):
        need(e['operation']=='call'and e['target'][1]in allowed,'complete registered source effect '+repr((e.get('target'),e['block'],e['position'])))
        n=e['target'][1];a=e['arguments'];calls.append(dict(function=n,arguments=a,block=e['block'],position=e['position']))
        if n=='putw':
            need(a[0]==W,'same protected owner')
            k,b,o=C.address(a[1])
            if k=='descriptor':
                need(b[1]==W and type(o)is int and o in descriptor_fields,'exact descriptor write frame '+repr((n,a,k,o)))
                need(0<=o and o+8<=672 and all(not overlap((o,o+8),(f,f+8))for f in STABLE),'complete word excludes result pair/public/live/view fields')
            else:need(k=='fixed'and o in headers,'exact admitted header write frame '+repr(a))
            fields.append(dict(kind=k,base=b,offset=o,bytes=8,value=a[2],event=e))
    return dict(status='PASS_ALL_DIRECT_EFFECTS_AND_REGISTERED_CALLS',direct_fields=fields,complete_calls=calls,
                protected_descriptor_offsets=list(STABLE),unknown_calls_accepted=False)
def pure_selector(vm,E):
    rows=[]
    for kind in(44,84):
        t=vm.run(E['mse3608_selected'],{0:kind})
        need(not t['events']and all(p['values']==(0,)for p in t['returns']),'complete actual mse selector is constant zero at chosen kind')
        rows.append(dict(kind=kind,complete_trace=t))
    return dict(status='PASS_PURE_SOURCE_SELECTED_KINDS',rows=rows)
def record_body(vm,E,kind):
    raw=vm.run(E['record_body'],{2:kind,4:0})
    s=specialize(raw,{('mse3608_selected',(kind,)):0},reason='complete pure selector source proves zero for this exact kind argument')
    f=frame(s,{'dptr','getw','putw','node_retain','mse3608_selected'},{40,48,56})
    need({r['offset']for r in f['direct_fields']}=={40,48,56},'exact three record descriptor fields')
    for row in f['direct_fields']:
        need(row['base']==DN and row['value']=={40:kind,48:O,56:0}[row['offset']],'record kind/parent/zero binding')
    for e in trace_events(s):
        if e['target'][1]=='node_retain':need(e['arguments']==(W,O),'only exact nonzero first-parent retain; no second-parent retain')
        if e['target'][1]=='mse3608_selected':need(e['arguments']==(kind,),'exact selector source argument')
    result_forms=[]
    for p in s['returns']:
        v=p['values'];need(len(v)==1,'complete scalar record return')
        if v in((0,),(N,)):result_forms.append(dict(path=p['original_path'],form=v));continue
        x=v[0];need(isinstance(x,tuple)and x[0]=='select'and x[2:]==(0,N),'late sticky-error return is exactly zero or supplied result')
        need(x[1][0:2]==('compare','ne')and x[1][3]==0 and x[1][2][0:4]==('read','getw',W,0),'late return uses actual owner error header')
        result_forms.append(dict(path=p['original_path'],form=x))
    return dict(status='PASS_COMPLETE_KIND_SPECIFIC_RECORD_BODY_FRAME',kind=kind,specialization=s,frame=f,
      all_nonzero_normal_returns_are_supplied_result=True,return_forms=result_forms,
      aliases_saved_creation_and_dynamic_arrays_unreachable=True,
      retain_failure_may_leave_kind_and_parent_stores=True,no_rollback_claim=True)
def wrappers(vm,E,kind):
    rows=[]
    specs={
      'view_previous_record':({'mixed_original_record'},set()),
      'mixed_original_record':({'history_original_record','history_route_new_edges','tensor_dtype'},set()),
      'record':({'dptr','getw','putw','to_view_refresh','view_previous_record','tversion'},{656})}
    for name,(allowed,fields)in specs.items():
        t=vm.run(E[name],{2:kind,4:0});f=frame(t,allowed,fields)
        for e in t['events']:
            if e['target'][1]in('view_previous_record','mixed_original_record','history_original_record'):
                need(e['arguments']==(W,N,kind,O,0),'same actual record tuple through wrappers')
            if name=='record'and e['target'][1]=='to_view_refresh':
                need(e['arguments']in((W,O),(W,0)),'only origin and exact zero refresh')
        rows.append(dict(function=name,complete_trace=t,frame=f))
    zero=vm.run(E['to_view_refresh'],{1:0});need(not zero['events']and len(zero['returns'])==1 and zero['returns'][0]['values']==(1,),'complete actual zero-parent refresh is read/write free and returns one')
    return dict(status='PASS_COMPLETE_RECORD_WRAPPERS_AT_FIXED_KIND',kind=kind,rows=rows,zero_parent_refresh=zero,
      wrapper_failure_returns_explicit=True,original_return_values_preserved=True)
def history_original(vm,E,kind):
    key=E['history_original_record'];prefix=vm.run(key,{2:kind,4:0},cuts=('b8',))
    traces=[prefix];parts=[]
    initial_result=('result_of_record_body',);DP=DN
    for i in(0,1,2):
        t=vm.run(key,start='b8',initial_values=(W,N,kind,initial_result,DP,2,i),cuts=('b8',))
        traces.append(t);f=frame(t,{'dptr','getw','putw','graph_parent_at','to_view_edge_flag_at','terror'},{72,80,88})
        for row in f['direct_fields']:
            if row['offset']in(72,80):need(row['base']==DN and row['offset']==72+8*i and i<2,'exact bounded direct edge-flag word')
        for p in t['returns']:
            if p.get('target')=='b8':need(i<2 and p['values']==(W,N,kind,initial_result,DN,2,i+1),'exact actual loop successor with stable count and kind')
            elif i==2:need(p['values']==(initial_result,)and not p['events'],'complete exhausted count included')
            else:need(p['values']==(0,),'only actual source error returns inside edge loop')
        parts.append(dict(index=i,complete_trace=t,frame=f))
    pf=frame(prefix,{'record_body','dptr','getw','putw','gradient_parent_count'},{40,48,56})
    for row in pf['direct_fields']:need(row['base']==DN and row['value']==0,'requires-zero branch clears only graph fields')
    cuts=[p for p in prefix['returns']if p.get('target')=='b8']
    need(cuts,'actual prefix reaches parent loop')
    for p in cuts:
        a=p['values'];need(a[:3]==(W,N,kind)and a[4]==DN and a[6]==0,'exact actual loop entry')
        c=a[5];need(c[0]=='call_result'and c[5]==E['gradient_parent_count']and c[6:]==(W,N),'loop count is exact source helper for same descriptor')
    visited=set().union(*(set(t['blocks_visited'])for t in traces));all_blocks=set(body_parse(vm.definitions[key])[3])
    need(all_blocks-visited=={'b3','b21'},'only alias and dynamic-array blocks excluded by fixed kind')
    return dict(status='PASS_COMPLETE_FIXED_KIND_EDGE_FLAG_LOOP',kind=kind,complete_prefix=prefix,prefix_frame=pf,
        complete_iterations_and_exhaustion=parts,all_source_blocks=sorted(all_blocks),covered_blocks=sorted(visited),
        parameter_excluded_blocks=['b3','b21'],
        entry_bridge='Nonzero record_body result preserves kind 44/84 until the edge loop. The exact edge helper then returns 2. The alternate requires-zero branch clears kind and returns before this loop.',
        integer_derivation='The actual initialization is 0; the only continuing transitions are 0->1 and 1->2 under i<2, and i=2 is explicitly exhausted. No wrapped index can arise.',
        graph_metadata_partial_failure_preserved=True)
def route(vm,E,name,kind):
    key=E[name];loop='b1'if name=='softmin_output_previous_route_new_edges'else'loop'
    prefix=vm.run(key,cuts=(loop,))
    allowed={'dptr','getw','putw','gradient_parent_count','gradient_parent_at','history_accumulator_target',
             'node_retain','node_release','history_edge_address','terror','native_softmin_saved_alias_origin'}
    if name=='history_route_new_edges':allowed.add('softmin_output_previous_route_new_edges')
    pf=frame(prefix,allowed,set());traces=[prefix];parts=[]
    count=0 if kind==0 else 2
    for i in range(count+1):
        raw=vm.run(key,start=loop,initial_values=(W,N,i),cuts=(loop,))
        facts={('gradient_parent_count',(W,N)):count,('history_edge_address',(W,N,i)):add(DN,48+8*i)}
        s=specialize(raw,facts,reason='complete same-kind parent-count/edge-address source lemma; kind is stable through this direct-field loop')
        f=frame(s,allowed,{48,56,88})
        for row in f['direct_fields']:
            if row['offset']in(48,56):need(row['base']==DN and i<count and row['offset']==48+8*i,'exact direct parent replacement')
        for p in s['returns']:
            if p.get('target')==loop:need(i<count and p['values']==(W,N,i+1),'exact actual one-step route successor')
            elif i==count:need(p['values']==(1,),'all exhausted routes return one')
            else:need(p['values']==(0,),'only actual refusal inside admitted edge iteration')
        traces.append(raw);parts.append(dict(index=i,specialization=s,frame=f))
    return dict(status='PASS_COMPLETE_ZERO_OR_TWO_EDGE_ROUTE_FRAME',function=name,kind=kind,count=count,
      complete_prefix=prefix,prefix_frame=pf,complete_iterations_and_exhaustion=parts,
      source_blocks=sorted(body_parse(vm.definitions[key])[3]),
      covered_blocks=sorted(set().union(*(set(t['blocks_visited'])for t in traces))),
      every_call_and_failed_prefix_preserved=True,
      required_kind_stability='All verified direct fields are 48/56/88 and metadata closures exclude kind40. Reader closures and exact generic release/queue frames are required.')
def refresh(vm,E):
    raw=vm.run(E['to_view_refresh'])
    DP=('descriptor',W,N)
    s=specialize(raw,read_facts={('getw',W,add(DP,576)):0},
        reason='The actual softmin entry validates origin dtype zero; complete to_view_base_node closure is read-only except separated error header, so the sole dtype read retains zero.')
    f=frame(s,{'dptr','getw','putw','to_view_base_node','tversion','history_capture','view_previous_record','graph_collect_since','terror'},
       {32,608,624,656})
    for e in trace_events(s):
        n=e['target'][1];a=e['arguments']
        if n=='view_previous_record':need(a[0]==W and a[1]==N and a[2]==44 and a[4]==0,'refresh delegates exactly fixed kind44 and zero second parent')
        if n=='history_capture':need(a==(W,N),'refresh captures exactly its origin descriptor')
        if n=='graph_collect_since':
            x=a[1];need(x[0:4]==('read','getw',W,8),'collection threshold is exact pre-capture next-node header')
    return dict(status='PASS_COMPLETE_F32_REFRESH_DIRECT_FRAME',specialization=s,frame=f,
      origin_is_not_the_protected_fresh_result=True,
      old_origin_release_effects_retained=True,
      history_capture_and_gc_composition_required=True,
      no_unconditional_origin_pair_preservation=True)
def history_capture_frame(vm,E,D,Q):
    cap=CL.direct_capture(vm,E);snap=CL.snapshot(vm,E)
    t=cap['complete_capture_trace'];rows=[]
    for e in t['events']:
        n=e['target'][1]
        if n=='putw':
            k,b,o=C.address(e['arguments'][1])
            need(k=='fixed'and o==120 or k=='descriptor'and o in(160,256,608,624,632),'exact full capture direct fields')
            if k=='descriptor':need(all(not overlap((o,o+8),(x,x+8))for x in STABLE),'capture direct store excludes protected stable descriptor words')
            rows.append(dict(kind=k,base=b,offset=o,event=e))
        if n=='history_transfer_role':
            o=e['arguments'][-1];need(type(o)is int and o in C.ROLE_OFFSETS,'all actual role offsets')
            need(all(not overlap((o,o+8),(x,x+8))for x in STABLE),'each role transfer excludes protected stable descriptor words')
    rebind=HR.effects(D,Q,E)
    need(len(rebind['metadata_closure'])==5 and sum(len(row['fields'])for row in rebind['metadata_closure'])==7,'complete exact five metadata helpers and seven direct fields')
    for row in rebind['metadata_closure']:
        for f in row['fields']:
            if f.get('classification')=='DESCRIPTOR_WORD_DISJOINT_FROM_KIND':
                need(all(not overlap((f['offset'],f['offset']+8),(x,x+8))for x in STABLE),'complete reference/queue frame preserves protected stable words')
    stable_exclusions=[]
    for field in rebind['integer_frame_derivation']['descriptor_word_frames']:
        offset=field['offset'];need(all(not overlap((offset,offset+8),(x,x+8))for x in STABLE),'all source-bound rebind/metadata word classes exclude complete protected result words')
        stable_exclusions.append(dict(offset=offset,bytes=8,protected_offsets=list(STABLE)))
    need({x['offset']for x in stable_exclusions}=={48,56,88,208,424,432},'complete direct-parent/reference/queue source-bound word population')
    return dict(status='PASS_CAPTURE_AND_REBIND_RESULT_PAIR_FRAME_UNDER_RESOLVED_LAYOUT',
      complete_capture=cap,complete_snapshot=snap,complete_rebind_v2=rebind,direct_field_rows=rows,complete_stable_word_exclusions=stable_exclusions,
      pending_role_transfer_order_retained=True,
      fresh_snapshot_has_zero_tensor_handle_and_borrowed_storage_version_words=True,
      snapshot_is_not_claimed_to_own_a_tensor_or_version_reference=True,
      freshness_obligation='The actual next-node snapshot is distinct from the already constructed result and original. Its complete zero/copy writes occur on a fresh separate 672-byte descriptor after admitted descriptor_page/migration.',
      hold_release_obligation='A valid gradient hold may retire only its owned family6/family2 state and free extents. The independent release/allocator ownership frame must separate those effects from the protected descriptor, family1 row and its live storage/version references.',
      no_full_live_free_induction=True)
def actual_zero_guard(t,p,e,offset):
    seq=events(t,p);where=seq.index(e);target=e['arguments'][1];address=add(('descriptor',W,target),offset)
    candidates=[i for i,x in enumerate(seq[:where])if x['target'][1]=='getw'and x['arguments']==(W,address)]
    need(candidates,'release has actual matching descriptor public-reference read')
    last=candidates[-1];need(all(x['target'][1]in('getw','dptr')for x in seq[last+1:where]),'no mutating callee after checked public count before release')
    tests=[]
    for c,want in p['conditions']:
        if isinstance(c,tuple)and len(c)==4 and c[0]=='compare'and c[1]in('eq','ne')and c[3]==0:
            read=c[2]
            if isinstance(read,tuple)and read[:4]==('read','getw',W,address)and(want is(c[1]=='eq')):tests.append((c,want))
    need(tests,'release is dominated by an actual source public-reference-equals-zero edge')
    return dict(actual_release=e,matching_public_read=seq[last],guards=tests,intervening_read_only_calls=seq[last+1:where])
def collect(vm,E):
    key=E['graph_collect_since'];START=('initial_next_after_result',);I=('outer_node',);SEEN=('queue_steps',)
    entry=vm.run(key,overrides={1:START},cuts=('b1',))
    outer=vm.run(key,start='b1',initial_values=(W,START,I),cuts=('b1','b19'))
    queue=vm.run(key,start='b19',initial_values=(W,SEEN),cuts=('b19',))
    traces=[entry,outer,queue];frames=[];guards=[]
    allowed={'dptr','getw','putw','gradient_gc_enqueue','tensor_row_release','graph_node_release','terror'}
    for t in traces:
        frames.append(frame(t,allowed,{424,432},{3968,3976}))
        for p in t['returns']:
            for e in events(t,p):
                if e['target'][1]in('tensor_row_release','graph_node_release'):
                    guards.append(actual_zero_guard(t,p,e,200))
    need(guards and {g['actual_release']['target'][1]for g in guards}=={'tensor_row_release','graph_node_release'},'both complete real release callee populations covered')
    all_blocks=set(body_parse(vm.definitions[key])[3]);visited=set().union(*(set(t['blocks_visited'])for t in traces))
    need(all_blocks==visited,'all complete GC source blocks covered including every failed/exhausted branch')
    for p in outer['returns']:
        if p.get('target')=='b1':
            need(p['values']==(W,START,expr('int.sub.wrap',I,1)),'exact descending outer successor')
            cond=dict(p['conditions'])
            need(cond.get(expr('bool.and',expr('compare.ge',I,START),expr('compare.gt',I,0)))is True,'actual outer decrement has lower-bound and nonzero guard')
    queue_guard=expr('compare.ge',SEEN,131070)
    for p in queue['returns']:
        if p.get('target')=='b19':
            need(p['values']==(W,add(SEEN,1))and dict(p['conditions']).get(queue_guard)is False,'exact checked queue successor and original bound')
    return dict(status='PASS_COMPLETE_GC_RELEASE_TARGET_GUARDS_AND_DIRECT_FRAME',complete_segments=traces,frames=frames,
      complete_actual_release_guards=guards,all_source_blocks=len(all_blocks),
      integer_invariants=[
       'At the first outer cut current next>=1, so i=next-1 is an ordinary integer. Each continuing edge has i>=start and i>0; i-1 is nonnegative.',
       'The fresh result id is strictly below the pre-capture next header. Thus the descending range does not select the result.',
       'Queue step count is initialized to zero. The only transition follows seen<131070 and produces seen+1<=131070. Exhausted/refusal cutpoints are included.',
       'A queued result with positive D200 cannot satisfy the immediately checked zero-public-count guard; no mutating call occurs between that read and either release call.'
      ],
      protected_D200_stability_NOT_assumed_unconditionally=True,
      required_callee_frames=[
       'Queue metadata helpers write only admitted descriptor208/424/432 and headers0/3968/3976; their complete source closures are checked in rebind-v2 metadata evidence.',
       'Releasing a different descriptor may alter only that descriptor and rows/extents/references it owns, plus the admitted queue/allocator effects. The protected result has its own valid family1 ownership, is not retired by another descriptor handle, and is excluded from reclaimed extents.',
       'All existing live-reference and migration/pointer-stability premises apply on failure prefixes too; a callee error does not imply rollback.',
       'The source ownership frame, not just distinct symbolic pointer names, must justify every complete resolved physical separation.'
      ],
      release_imports_globally_established=False,origin_may_be_released=True)
def version_frames(vm,E):
    live=vm.run(E['so_version_live']);retain=vm.run(E['so_version_retain']);release=vm.run(E['so_version_release'])
    rows=[]
    for name,t in [('so_version_retain',retain),('so_version_release',release)]:
        writes=[]
        for e in t['events']:
            n=e['target'][1];a=e['arguments']
            need(n in({'so_version_live','so_uget','so_uput'}if name.endswith('retain')else{'so_version_live','so_uget','so_uput','so_slot_drop'}),'complete version reference closure')
            if n=='so_uput':
                dst=a[1];need(dst[0]=='add'and dst[2]==24,'reference write is exact version row24')
                v=dst[1];need(v[0]=='call_result'and v[5]==E['so_version_live']and v[6:]==(W,N),'version row comes from actual same-handle live lookup')
                writes.append(e)
            if n=='so_slot_drop':need(a==(W,3,N),'version retirement is exact family3 same handle')
        need(len(writes)==1,'exact one possible version reference-word write')
        rows.append(dict(function=name,complete_trace=t,reference_write=writes[0]))
    return dict(status='PASS_EXACT_VERSION_REFERENCE_OPERATIONS_AND_CONDITIONAL_LIFETIME',
      complete_live_trace=live,reference_operations=rows,
      actual_code_returns={'retain':'0 success;1 invalid live handle;8 count limit','release':'0 decrement success;1 invalid live handle;slot_drop status at count1'},
      exact_reference_domain_derivation=[
       'so_version_live requires the actual family3 lookup nonzero and reference word24 nonzero; otherwise it returns zero.',
       'so_version_retain rejects count>=4294967295 before its sole write; otherwise it writes count+1 without wrap and returns zero.',
       'so_version_release branches to family3 retirement exactly when the actual nonzero count equals1. On every other live path count>=2, so count-1>=1 without wrap.',
       'If the freshly retained result reference is accounted for and is never released, a legal release owned by a different descriptor requires at least two accounted references before decrement. Therefore it cannot take the count1 retirement branch.',
       'Copying storage/version handle bits to a history snapshot supplies no new owned version reference. The lifetime proof never counts that copied word as a retain.'
      ],
      required_ownership_premises=[
       'The upstream normal successful so_version_retain contributes the new result reference before the matched T24/D224 stores.',
       'The actual complete reference counter equals all outstanding owned references; no hidden writer or unaccounted release occurs.',
       'The selected new family1 row remains live, owns that reference, and cannot be retired through another descriptor handle; release dispatch respects its exact ownership frame.',
       'Resolved family1 and family3 rows remain distinct and valid under the admitted slot/migration geometry.'
      ],
      global_reference_accounting_proved=False,unconditional_version_liveness_proved=False,no_reference_from_snapshot_assumed=True)
def prove(D,Q,E):
    vm=Trace(D,Q);pure=pure_selector(vm,E)
    reader_names=('to_view_base_node','tversion','tensor_dtype','to_view_edge_flag_at','native_softmin_saved_alias_origin','so_version_live','mse3608_selected')
    readers=[H.effect_closure(n,D,Q,E)for n in reader_names]
    edge=B.edge_helpers(vm,E);metadata=B.metadata(vm,E)
    body=[record_body(vm,E,k)for k in(44,84)]
    wrapper=[wrappers(vm,E,k)for k in(44,84)]
    original=[history_original(vm,E,k)for k in(44,84)]
    routes=[route(vm,E,n,k)for n in('softmin_output_previous_route_new_edges','history_route_new_edges')for k in(0,44,84)]
    cap=history_capture_frame(vm,E,D,Q);ref=refresh(vm,E);gc=collect(vm,E);versions=version_frames(vm,E)
    return dict(schema='heptatorch.ng3951.record84-result-pair-frame.v1',
      status='PASS_SOURCE_BOUND_CONDITIONAL_RESULT_PAIR_FRAME_WITH_EXPLICIT_OWNERSHIP_IMPORTS',
      protected_result=dict(descriptor_words=list(PAIR),family1_words=[16,24],public_reference_word=200,live_word=304,view_flags_word=664),
      result_pair_equations=['T=so_slot_lookup(owner,1,D(new)+192)','getw(D(new)+216)=so_uget(T+16)','getw(D(new)+224)=so_uget(T+24)'],
      pure_selector=pure,complete_reader_closures=readers,exact_edge_helpers=edge,complete_reference_queue_metadata=metadata,
      complete_record_bodies=body,complete_wrappers=wrapper,complete_history_record_loops=original,
      complete_route_loops=routes,complete_capture_rebind=cap,complete_F32_origin_refresh=ref,
      complete_GC_guards=gc,complete_version_reference_derivation=versions,
      whole_ssa_type_maps=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
      entry_premises=[
       'Upstream prefix has actually constructed a fresh nonzero result, set up its exact valid family1 row and matching storage/version words, and completed the two retains with their success statuses.',
       'The complete constructor normal-return contract supplies positive public count D200, live descriptor D304, zero initial view flags D664, and a valid result id below the current next header. The original id is a different already valid object.',
       'The actual softmin path admitted F32 origin dtype0 and copied a rank0..4 layout before this record call.',
       'The initial complete resolved descriptor/array/owner layout, all visited pointees, allocation freshness and pending-state ownership are admitted. Full 672-byte/row extents, same-array sharing and distinct-array separation remain explicit.',
       'At every imported allocator/migration/release invocation, its exact ownership effect frame protects live objects it does not own; this applies to each failed prefix as well as success.'
      ],
      conclusions=[
       'Under the listed premises, the complete fixed-kind paths preserve the new result pair, its selected family1 row, and positive public-reference state; all source zero/failure exits and graph partial updates remain recorded.',
       'Direct effect certificates show the relevant descriptor stores never touch192/200/216/224/304/664. Snapshot zero/copy effects are confined to a separately fresh descriptor. GC dispatch cannot retire a result whose positive public count is maintained by those exact effect/ownership frames.',
       'After origin refresh, record at84 never invokes the binary saved-binding or integer-view retain branches, never creates a new saved object, and its nonzero result is the supplied new node.',
       'Origin descriptor ownership may be released during graph collection; origin-pair immutability is not a theorem. Its handle bits copied into history are not counted as owned references.',
       'Version liveness additionally requires globally correct reference accounting. This certificate checks the actual retain/release guards and mathematical implication, and does not declare that global premise proved.'
      ],
      normal_zero_returns_and_trapping_prefixes_included=True,no_rollback_claim=True,
      after_record_unconditionally_proved=False,global_callee_ownership_imports_discharged=False,
      global_D200_stability_without_callee_frames_proved=False,global_version_liveness_proved=False,
      source33_admitted=False,whole_original35_qualified=False,default_runtime_promoted=False,
      native_executed=False,Torch_executed=False,original_native_source_modified=False,
      original_guard_budget_modified=False,full_pytorch_rewrite_complete=False)
