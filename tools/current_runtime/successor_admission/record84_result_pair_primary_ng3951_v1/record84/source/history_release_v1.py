"""Conditional history/release effects from complete, typed HIA source.

Loops are checked at explicit SSA cutpoints, never sampled or silently
truncated. Physical object validity and separation remain hypotheses.
"""
import collections
import descriptor_copy_ng as C
import history_effects_ng as H
from ssa_paths import Trace,body_parse,expr,linked,need,pin,unit_parse

W=('buffer',0)
OLD=('parameter',1)
NEW=('parameter',2)
DP=('descriptor',W,OLD)
NP=('descriptor',W,NEW)
READ_ONLY_ROOTS=('gradient_parent_count','graph_parent_at','graph_edge_enabled',
                 'history_edge_address','retained_row','retained_temporary_root')
METADATA_ROOTS=('node_retain','node_release','gradient_gc_enqueue',
                'dtype_original_gradient_gc_enqueue','retained_gc_enqueue_original')
SELECTED=READ_ONLY_ROOTS+METADATA_ROOTS+('hold_release','history_rebind_captured_edges')

def add(a,b):return expr('int.add.wrap',a,b)
def mul(a,b):return expr('int.mul.wrap',a,b)
def eq(a,b):return expr('compare.eq',a,b)
def lt(a,b):return expr('compare.lt',a,b)
def read(a,epoch=0):return ('read','getw',W,a,epoch)

def whole_coverage(trace,body):
    need(set(trace['blocks_visited'])==set(body_parse(body)[3]),
         'every whole-source block covered by complete finite paths')

def calls_only(trace,allowed):
    for e in trace['events']:
        need(e['operation']=='call' and e['target'][1] in allowed,
             'no unclassified memory operation or callee in '+trace['function'])
        need(e['arguments'] and e['arguments'][0]==W,
             'all selected effects use the original owner buffer')

def match_returns(trace,expected,label):
    actual=[(r['values'],frozenset(r['conditions']))for r in trace['returns']]
    wanted=[((v,),frozenset(c))for v,c in expected]
    need(collections.Counter(actual)==collections.Counter(wanted),label)

def edge_helpers(vm,exports):
    traces={n:vm.run(exports[n])for n in
            ('gradient_parent_count','history_edge_address','graph_parent_at','graph_edge_enabled')}
    kind=read(add(DP,40));array=read(add(DP,184));index=NEW
    dynamic=expr('bool.or',eq(kind,37),eq(kind,38));zero=eq(kind,0)
    array_parent=add(add(array,8),mul(index,16))
    direct_parent=add(add(DP,48),mul(index,8))
    array_enabled=add(add(array,16),mul(index,16))
    direct_enabled=add(add(DP,72),mul(index,8))
    match_returns(traces['gradient_parent_count'],[
        (0,((zero,True),)),
        (read(array),((zero,False),(dynamic,True))),
        (2,((zero,False),(dynamic,False)))],
        'exact kind-dependent parent-count return and guards')
    match_returns(traces['history_edge_address'],[
        (array_parent,((dynamic,True),)),(direct_parent,((dynamic,False),))],
        'exact kind-dependent edge address and guards')
    match_returns(traces['graph_parent_at'],[
        (read(array_parent),((dynamic,True),)),(read(direct_parent),((dynamic,False),))],
        'parent lookup reads precisely the matching edge destination')
    match_returns(traces['graph_edge_enabled'],[
        (0,((zero,True),)),
        (read(array_enabled),((zero,False),(dynamic,True))),
        (read(direct_enabled),((zero,False),(dynamic,False)))],
        'exact kind-dependent enabled lookup and guards')
    for n,t in traces.items():
        calls_only(t,{'dptr','getw'});whole_coverage(t,vm.definitions[exports[n]])
    return dict(status='PASS_SAME_KIND_PARENT_COUNT_AND_EDGE_WORD_RELATION',complete_traces=traces,
        cases=[dict(kind=0,parent_count=0,entered_inner_edges=0),
          dict(kind='all u64 except 0,37,38',parent_count=2,admitted_index=[0,1],
               descriptor_parent_offsets=[48,56],descriptor_enabled_offsets=[72,80],kind_interval=[40,48]),
          dict(kind=[37,38],parent_count='u64 stored at array+0',parent_word='array+8+16*i',
               enabled_word='array+16+16*i',array_bytes='8+16*parent_count',
               admitted_index='0 <= i < parent_count',
               exact_upper_slack_for_parent_word='16*(parent_count-i)-8 >= 8',
               exact_upper_slack_for_enabled_word='16*(parent_count-i-1) >= 0')],
        stability_dependency='Kinds and array pointer/count remain unchanged by checked metadata effects and parent-word-only updates.',
        physical_dependency='Every dynamic edge array has the stated valid nonwrapping extent separated from all descriptor kind words and owner headers.')

def metadata(vm,exports):
    allowed={
      'node_retain':{'dptr','getw','putw','terror'},
      'node_release':{'dptr','getw','putw','terror','gradient_gc_enqueue'},
      'gradient_gc_enqueue':{'dptr','getw','dtype_original_gradient_gc_enqueue'},
      'dtype_original_gradient_gc_enqueue':{'retained_temporary_root','retained_gc_enqueue_original'},
      'retained_gc_enqueue_original':{'dptr','getw','putw'}}
    expected={
      'node_retain':collections.Counter({208:1}),
      'node_release':collections.Counter({208:1}),
      'gradient_gc_enqueue':collections.Counter(),
      'dtype_original_gradient_gc_enqueue':collections.Counter(),
      'retained_gc_enqueue_original':collections.Counter({424:2,432:1,3968:1,3976:1})}
    results=[]
    for n in METADATA_ROOTS:
        t=vm.run(exports[n]);calls_only(t,allowed[n]);whole_coverage(t,vm.definitions[exports[n]])
        fields=[C.check_field_write(e)for e in t['events']if e['target'][1]=='putw']
        need(collections.Counter(f['offset']for f in fields)==expected[n],
             'exact whole metadata write footprint '+n)
        results.append(dict(function=n,complete_trace=t,fields=fields,
            status='PASS_CONDITIONAL_METADATA_KIND_PRESERVATION'))
    return results

def hold_effect(vm,exports):
    t=vm.run(exports['hold_release'])
    calls_only(t,{'so_slot_lookup','so_uget','so_storage_release','so_slot_drop','terror'})
    whole_coverage(t,vm.definitions[exports['hold_release']])
    for e in t['events']:
        n=e['target'][1];av=e['arguments']
        if n in ('so_slot_lookup','so_slot_drop'):
            need(av==(W,6,OLD),'hold operations use family 6 and original handle')
        elif n=='so_uget':
            need(av==(W,add(('slot',W,6,OLD),16)),'hold reads storage handle from its exact row+16')
        elif n=='so_storage_release':
            need(av==(W,('read','so_uget',W,add(('slot',W,6,OLD),16),0)),
                 'release exactly the storage handle read from the hold row')
        elif n=='terror':need(av==(W,9),'hold failure writes the exact error status')
    for r in t['returns']:
        need(r['values'] in ((0,),(1,)),'complete hold return status is boolean u64')
        names=[t['events'][i]['target'][1]for i in r['events']]
        if 'so_slot_drop' in names:
            need('so_storage_release' in names and names.index('so_storage_release')<names.index('so_slot_drop'),
                 'storage release precedes hold-row drop')
    return dict(status='PASS_CONDITIONAL_HOLD_RELEASE_EFFECT_COMPOSITION',complete_trace=t,
        direct_descriptor_writes=0,
        imported_effect_requirements=[
          dict(function='so_slot_lookup',requirement='read-only valid owner slot row'),
          dict(function='so_storage_release',requirement='only slot/free-extent metadata is written; no live descriptor payload is modified'),
          dict(function='so_slot_drop',requirement='only the selected family-6 slot row is changed'),
          dict(function='terror',requirement='only exact fixed error-header word is written')],
        all_imported_requirements_composed=False,
        note='The independent release-caller packet must discharge storage/slot effects before removal of this contract from the total proof.')

def rebind(vm,exports):
    key=exports['history_rebind_captured_edges']
    seen=('edge_budget_used',);node=('visited_node',);count=('stable_parent_count',W,node);i=('parent_index',)
    outer=(W,OLD,NEW,DP,NP,seen,node);inner=(W,OLD,NEW,DP,NP,seen,node,count,i)
    entry=vm.run(key,cuts=('b1',))
    need(len(entry['returns'])==1 and entry['returns'][0].get('target')=='b1' and
         entry['returns'][0]['values']==(W,OLD,NEW,DP,NP,0,1),
         'rebind exact entry initialization and descriptor identities')
    a=vm.run(key,start='b1',initial_values=outer,cuts=('b1','b12'))
    b=vm.run(key,start='b12',initial_values=inner,cuts=('b1','b12'))
    traces=[entry,a,b]
    allowed={'dptr','getw','putw','terror','gradient_parent_count','graph_parent_at',
             'graph_edge_enabled','node_retain','history_edge_address','node_release'}
    fields=[];edge_writes=[]
    for t in traces:
        calls_only(t,allowed)
        for e in t['events']:
            n=e['target'][1];av=e['arguments']
            if n=='node_retain':need(av==(W,NEW),'rebind retains exact replacement descriptor')
            elif n=='node_release':need(av==(W,OLD),'rebind releases exact captured descriptor')
            elif n in ('graph_parent_at','graph_edge_enabled','history_edge_address'):
                need(t is b and av==(W,node,i),'every edge helper uses the current node/index')
            elif n=='gradient_parent_count':need(t is a and av==(W,node),'outer loop reads current node parent count')
            elif n=='putw':
                addr=av[1]
                if isinstance(addr,tuple) and addr[0]=='call_result':
                    need(t is b and tuple(addr[5])==exports['history_edge_address'] and addr[6:]==(W,node,i),
                         'only the source-derived edge address is used as a non-field destination')
                    need(av[2]==NEW,'edge stores exactly the replacement node identity')
                    edge_writes.append(e)
                else:
                    f=C.check_field_write(e)
                    need(f['classification']=='DESCRIPTOR_WORD_DISJOINT_FROM_KIND' and f['offset']==88,
                         'rebind direct descriptor writes are exactly offset 88')
                    need(C.address(addr)[1] in (DP,NP),'rebind metadata belongs to the two supplied descriptors')
                    fields.append(f)
    need(len(fields)==2 and len(edge_writes)==2,'complete metadata and both edge-write epoch alternatives')
    for r in a['returns']:
        if r.get('target')=='b1':
            need(r['values']==(W,OLD,NEW,DP,NP,seen,add(node,1)),
                 'outer skip advances exactly one node and preserves all identities')
        elif r.get('target')=='b12':
            av=r['values'];n=av[7]
            need(isinstance(n,tuple) and n[0]=='call_result' and tuple(n[5])==exports['gradient_parent_count'] and n[6:]==(W,node),
                 'inner count is the exact current-node parent-count result')
            need(av==(W,OLD,NEW,DP,NP,add(seen,n),node,n,0),
                 'inner entry initializes index zero and adds the actual count once')
        else:need(r['values'] in ((0,),(1,)),'outer terminates with exact success/error status')
    for r in b['returns']:
        if r.get('target')=='b12':
            need(r['values']==(W,OLD,NEW,DP,NP,seen,node,count,add(i,1)),
                 'inner iteration advances exactly one edge and preserves parent count')
        elif r.get('target')=='b1':
            need(r['values']==(W,OLD,NEW,DP,NP,seen,add(node,1)),
                 'completed inner loop advances exactly one outer node')
        else:need(r['values']==(0,),'inner early exits use exact zero failure status')
        for j in r['events']:
            if b['events'][j] in edge_writes:
                need(dict(r['conditions']).get(lt(i,count)) is True,
                     'every edge write is guarded by the strict current-parent-count bound')
                target=b['events'][j]['arguments'][1]
                earlier=[b['events'][q]for q in r['events'][:r['events'].index(j)]]
                need(any(e['target']==list(exports['history_edge_address']) and e['arguments']==target[6:] for e in earlier),
                     'every edge destination was obtained earlier on the same complete path')
    blocks=set(body_parse(vm.definitions[key])[3]);visited=set().union(*(set(t['blocks_visited'])for t in traces))
    need(visited==blocks,'all whole rebind blocks covered by the three induction segments')
    return dict(status='PASS_CONDITIONAL_REBIND_KIND_PRESERVATION_BY_SEGMENT_INDUCTION',
        complete_segments=traces,whole_blocks=len(blocks),direct_fields=fields,
        edge_write_epoch_alternatives=edge_writes,
        induction=[
          'At b1: supplied descriptor identities and kind words are valid and unchanged; node is the current outer index.',
          'At b12: count equals gradient_parent_count(owner,node) for the stable kind/array header, and 0 <= index <= count.',
          'The true index<count branch writes descriptor+48/+56 or one bounded dynamic-array parent word, separated from every descriptor kind word.',
          'Checked reference and queue effects preserve kind, array pointer/count and next-node header. Descriptor+88 writes preserve those relations too.',
          'Every complete segment preserves the invariant; cuts include exhausted counters. Induction covers every finite normal or trapping execution prefix.',
          'This conditional effect theorem does not establish geometry admission, allocation freshness, command rollback or global NONSCAN.'
        ],
        integer_domain_requirements=[
          'Visited IDs and dptr results belong to valid initialized descriptor pages, including intermediate unpublished slots.',
          'The next-node header bounds outer increments below u64 wrap; the per-frame budget bounds successful inner counts by 16777216.',
          'Every descriptor and dynamic edge-array interval is valid and nonwrapping.'
        ])

def effects(definitions,resolutions,exports,include_closures=True):
    vm=Trace(definitions,resolutions)
    edge=edge_helpers(vm,exports);meta=metadata(vm,exports)
    held=hold_effect(vm,exports);rebound=rebind(vm,exports)
    primitives={n:vm.run(exports[n],{3:0}if n in('memory_fill','so_fill_range')else None)for n in sorted(C.PRIMITIVES)}
    primitive_results=C.check_primitives(primitives)
    closures=[H.effect_closure(n,definitions,resolutions,exports)for n in READ_ONLY_ROOTS]if include_closures else []
    return dict(schema='heptatorch.ng3951.history-release-effects.v1',
        status='PASS_CONDITIONAL_HISTORY_RELEASE_EFFECT_SUBLEMMAS',
        edge_relation=edge,metadata_closure=meta,hold_release=held,rebind=rebound,
        read_only_closures=closures,exact_primitives=dict(results=primitive_results,traces=primitives),
        whole_ssa_type_maps=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
        discharged_local_effect_contracts=['history_rebind_captured_edges'],
        prepared_but_not_yet_composed_effect_contracts=['hold_release'],
        remaining_modular_contracts=[dict(function=n,contract=v)for n,v in sorted(C.CALLEE_CONTRACTS.items())
                                    if n not in H.DISCHARGED and n!='history_rebind_captured_edges'],
        global_premises=C.GLOBAL_PREMISES+[
          'Dynamic kind-37/38 edge arrays have valid extent 8+16*count separated from every descriptor kind word and owner metadata.',
          'Every visited descriptor and queue tail is valid, including unpublished descriptors; checked effects preserve the used pointer/array/header relations.',
          'Independent release-caller proofs must discharge hold-release storage and slot effects before total composition.'
        ],
        native_executed=False,Torch_executed=False,global_kind_invariant_proved=False,
        general_address_isolation_proved=False,source33_admitted=False,
        whole_original35_qualified=False,default_runtime_promoted=False,
        original_guard_modified=False,original_guard_4096_steps_and_128_depth_unchanged=True)

def prove(unit_raw,projected,aggregate,manifest):
    need(pin(projected)['sha256']==C.ACTUAL and pin(aggregate)['sha256']==C.FULL,'exact full NG source basis')
    definitions,resolutions,exports,units,calls=linked(unit_raw,manifest)
    projected_definitions=unit_parse(projected)[0]
    need(len(projected_definitions)==3747,'whole projected source population')
    for n,b in projected_definitions.items():
        need(n in exports and definitions[exports[n]]==b,'whole projected function equals actual compiled unit')
    result=effects(definitions,resolutions,exports)
    result.update(projected=pin(projected),aggregate=pin(aggregate),manifest=pin(manifest),
        compiled_units=units,unit_local_definitions=len(definitions),distinct_names=len({n for u,n in definitions}),
        selected_whole_bodies=[dict(function=n,key=list(exports[n]),**pin(definitions[exports[n]]))for n in SELECTED],
        all_projected_bodies_match_compiled_units=True)
    return result
