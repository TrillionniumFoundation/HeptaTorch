"""Exact real callers of history_rebind_captured_edges, with layout premises.

Every native source body is unchanged. This module connects actual source
cutpoints and fields to the already conditional resolved-layout theorem; it does
not assert global allocation ownership or initialization for arbitrary states.
"""
import copy
from ssa_paths import Trace,expr,need,pin,body_parse,ASSIGN,words
import descriptor_copy_ng as C
import history_effects_ng as H
import physical_layout_v2 as L
import wire_bound as WB
import dropout_layout as DROP
from join_layout import one,whole_segments,call_events,add,result_matches
W=('buffer',0);OLD=('parameter',1);DOLD=('descriptor',W,OLD)
EXPECTED_DIRECT={('history_capture','b10',0),('history_capture','b19',2)}
EXPECTED_OUTER={('native_softmin_saved_result_get','capture',0),
 ('to_view_refresh','b21',0),('history_detach_inplace','b5',0),
 ('view_previous_native_dropout','b11',0)}

def census(definitions,resolutions,exports):
    all_calls=WB.all_calls(definitions,resolutions);rows={}
    for target,expected in [('history_rebind_captured_edges',EXPECTED_DIRECT),('history_capture',EXPECTED_OUTER)]:
        matches=[r for r in all_calls if r['target']==exports[target]]
        actual={(r['caller'][1],r['block'],r['position'])for r in matches}
        need(actual==expected and len(matches)==len(expected),'complete real linked callsite population '+target)
        rows[target]=matches
    return dict(status='PASS_COMPLETE_ALL_31_UNIT_REAL_CALLSITE_CENSUS',
        all_linked_calls=len(all_calls),all_unit_local_definitions=len(definitions),callers=rows)

def snapshot(vm,exports):
    key=exports['history_snapshot'];tr=vm.run(key);constructor=C.check_constructor(tr)
    node=('read','getw',W,8,0);D=('descriptor',W,node)
    fill=one(call_events(tr,'memory_fill'),'one fresh snapshot full initialization')
    need(fill['arguments']==(W,D,672,0),'snapshot zeroes all 672 bytes including kind/pointer/hold')
    fields=[]
    for e in call_events(tr,'putw'):
        kind,base,off=C.address(e['arguments'][1])
        if kind=='descriptor':
            need(base==D and off not in(40,184,264),'all fresh post-zero stores preserve kind/pointer/hold zero')
            fields.append(off)
        elif e['arguments'][1]==8:
            need(e['arguments'][2]==add(node,1),'new next-node header is exact captured node plus one')
    successes=[r for r in tr['returns']if r['values']!=(0,)]
    need(successes and all(r['values']==(node,)for r in successes),'successful snapshot returns captured next-node identity')
    guard=expr('compare.ge',node,65536)
    for row in successes:
        need(dict(row['conditions']).get(guard)is False,'strict original next-node guard on every successful path')
        seq=[tr['events'][i]for i in row['events']]
        need(fill in seq,'whole initialization dominates successful snapshot return')
    return dict(status='PASS_CONDITIONAL_COMPLETE_SNAPSHOT_ZERO_LAYOUT',
       complete_trace=tr,constructor=constructor,coverage=whole_segments(key,vm.definitions,[tr]),
       complete_descriptor_bytes=672,zero_fields=[40,184,264],other_written_offsets=sorted(set(fields)),
       returned_id_upper_exclusive=65536,
       additional_caller_fact='history_capture rejects returned zero, yielding an admitted supplied id in 1..65535.',
       unresolved_imports=['The captured next-node slot is fresh and physically disjoint from every complete live descriptor/array.',
        'descriptor_page and any migration preserve the existing resolved layout and page/translation headers.',
        'The original descriptor and all copied shape/metadata words are valid initialized objects.'])

def direct_capture(vm,exports):
    key=exports['history_capture'];full=vm.run(key);base=C.check_capture(full)
    prefix=vm.run(key,cuts=('b10','b19'))
    rows=[r for r in prefix['returns']if r.get('target')in('b10','b19')]
    need(len(rows)==3,'all two fresh paths plus one cached path')
    cached=expr('bit.and',('read','getw',W,add(DOLD,608),0),65535)
    old_kind=('read','getw',W,add(DOLD,40),0)
    verified=[]
    for row in rows:
        seq=[prefix['events'][n]for n in row['events']]
        conditions=dict(row['conditions']);target=row['target']
        if target=='b10':
            need(row['values']==(W,OLD,DOLD,cached,('descriptor',W,cached)),
                 'cached rebind gets the original id and the exact masked stored id')
            need(conditions.get(expr('compare.eq',old_kind,0))is True
                 and conditions.get(expr('compare.ne',cached,0))is True,
                 'cached branch is old kind zero and cached id nonzero')
            need(all(e['target'][1]in('dptr','getw','history_accumulator_target')for e in seq),
                 'cached pre-rebind path is fully read-only apart from exact error header')
            expected=(W,OLD,cached)
            domain='1<=cached<=65535, by the exact mask and source nonzero branch'
        else:
            need(row['values'][:2]==(W,OLD),'fresh path keeps original identity')
            new=row['values'][2];call=one([e for e in seq if e['target'][1]=='history_snapshot'],'one actual source snapshot')
            need(call['arguments']==(W,OLD)and result_matches(new,call,key),
                 'fresh replacement is exact snapshot of the same original node')
            need(conditions.get(expr('compare.eq',new,0))is False,'fresh replacement passes original nonzero guard')
            need(all(e['target'][1]in('dptr','getw','history_snapshot')for e in seq),
                 'fresh pre-rebind source effects consist only of the separately proved snapshot')
            expected=(W,OLD,new);domain='1<=new<65536 by the complete snapshot guard and caller nonzero branch'
        actual=[e for e in call_events(full,'history_rebind_captured_edges')
                if e['block']==target and e['arguments']==expected]
        need(actual,'the exact same actual rebind call uses this source-bound tuple')
        verified.append(dict(cutpoint=target,actual_arguments=expected,id_domain=domain,
            full_prefix_event_sequence=seq,conditions=row['conditions']))
    transfer=vm.run(exports['history_transfer_role']);transfer_relation=C.check_transfer(transfer)
    paths=[]
    for i,row in enumerate(full['returns']):
        seq=[full['events'][n]for n in row['events']]
        reb=[e for e in seq if e['target'][1]=='history_rebind_captured_edges']
        if not reb:continue
        need(len(reb)==1,'exactly one rebinding call per actual capture return path')
        roles=[e for e in seq if e['target'][1]=='history_transfer_role']
        offsets=[e['arguments'][-1]for e in roles]
        need(all(seq.index(reb[0])<seq.index(e)for e in roles),
             'both real rebinding calls occur before every role transfer')
        if reb[0]['block']=='b19':
            need(not roles or tuple(offsets)==C.ROLE_OFFSETS,
                 'a completed fresh role move contains the entire exact nineteen-field sequence')
            if roles:
                need(offsets.index(40)<offsets.index(184)<offsets.index(264),
                     'source kind, array pointer and hold transfer order is explicitly retained')
                need(row['values']!=(0,),'no ordinary source refusal occurs in the middle of the completed role sequence')
        else:
            need(offsets in([], [160,256]),'cached branch moves only gradient storage, never dynamic array links')
        paths.append(dict(path=i,call=reb[0],role_offsets=offsets,return_values=row['values']))
    for e in call_events(full,'putw'):
        k,b,off=C.address(e['arguments'][1])
        if k=='descriptor':need(off not in(40,184,264),'all other direct capture writes exclude dynamic layout fields')
        else:need(e['arguments'][1]==120,'only original epoch header among direct fixed writes')
    return dict(status='PASS_EXACT_BOTH_REBIND_CALLS_AND_COMPLETE_ROLE_MOVE',
       complete_capture_trace=full,complete_prefix_trace=prefix,source_check=base,
       actual_call_bindings=verified,all_post_rebind_paths=paths,
       transfer=dict(complete_source_trace=transfer,exact_relation=transfer_relation),
       coverage=whole_segments(key,vm.definitions,[full]),
       staged_layout=dict(rebind_entry='Full L is required at each actual call.',
          role_transfer='The full L predicate is deliberately not asserted between kind40 and pointer184 transfer.',
          normal_completed_return='With valid disjoint full descriptors and exact helper frames, old dynamic array/hold is moved to the snapshot with its complete physical extent unchanged.',
          cached_path='Only gradient pointer160 and hold256 may change/release; array pointer184 and hold264 remain unchanged.',
          trap_and_pending_release='Full descriptor validity and ownership are premises; unproved trap/rollback/global pending-state induction is not promoted.'),
       remaining_imports=['Complete initial layout for every visited/supplied/queue-tail object.',
        'The conditional history_rebind_captured_edges v2 theorem with unchanged source.',
        'Fresh snapshot/page/capacity effects preserve and extend the admitted layout.',
        'hold_release of a gradient hold does not release the backing store of any still-live edge array.',
        'Role-transfer descriptors remain physically nonoverlapping and translation/page words stable.'])

def outer_callers(vm,definitions,resolutions,exports):
    specs=[('native_softmin_saved_result_get','capture',1),
           ('to_view_refresh','b21',1),('history_detach_inplace','b5',1),
           ('view_previous_native_dropout','b11',2)]
    allowed_readers={'dptr','getw','graph_saved_check','to_view_base_node','tversion','valid','valid_f32','rng_object'}
    rows=[];closure_roots=set()
    for name,cut,index in specs:
        key=exports[name];tr=vm.run(key,cuts=(cut,));admitted=[r for r in tr['returns']if r.get('target')==cut]
        need(admitted,'every actual outer capture call has a complete incoming source path')
        bp,lines=body_parse(definitions[key])[3][cut]
        first=ASSIGN.fullmatch(lines[0])
        need(first and first[2]=='call'and resolutions[(key,__import__('json').loads(first[4])['function'])]==exports['history_capture'],
             'actual cutpoint first invokes history_capture')
        checked=[]
        for row in admitted:
            env={v:a for (v,t),a in zip(bp,row['values'])}
            args=tuple(env[v]for v in words(first[3]))
            need(args==(W,('parameter',index)),'outer caller forwards exact owner and original node id')
            sequence=[tr['events'][n]for n in row['events']];writes=[]
            for event in sequence:
                need(event['operation']=='call','all outer prefix effects classified')
                callee=event['target'][1]
                if callee in allowed_readers:
                    if callee not in('dptr','getw'):closure_roots.add(callee)
                elif callee=='putw':
                    need(name=='to_view_refresh'and
                         event['arguments'][:2]==(W,add(('descriptor',W,('parameter',1)),32)),
                         'only outer direct write is the original descriptor requires-grad word')
                    writes.append(dict(address=event['arguments'][1],bytes=8,disjoint_from=[40,184,264]))
                else:
                    need(name=='view_previous_native_dropout'and callee in('typed_descriptor','dist_dense_layout'),
                         'only allocating outer prefix is the exact separately checked dropout path')
            checked.append(dict(actual_arguments=args,conditions=row['conditions'],
                                complete_event_sequence=sequence,direct_write_frames=writes))
        rows.append(dict(function=name,key=key,body=pin(definitions[key]),cutpoint=cut,
            complete_prefix_projection=tr,all_incoming_paths=checked,
            required_initial_condition='The full admitted resolved layout and valid original pointees hold before this caller prefix.',
            allocator_extension_required=name=='view_previous_native_dropout'))
    closures=[H.effect_closure(n,definitions,resolutions,exports)for n in sorted(closure_roots)]
    return dict(status='PASS_ALL_FOUR_REAL_OUTER_CAPTURE_PREFIX_FRAMES',
        rows=rows,complete_read_only_closures=closures,
        direct_write_footprint='Only [D(original)+32,D(original)+40), disjoint from all array extents by full-descriptor separation.',
        error_header_footprint=[0,8],layout_and_object_validity_remain_entry_premises=True)

def move_layout_records(owner_bytes,slots,descriptors,arrays,old,new):
    before=L.admit_layout(owner_bytes,slots,descriptors,arrays)
    by={r['node']:r for r in descriptors}
    need(old!=new and old in by and new in by,'fresh role move uses two admitted descriptor identities')
    need(by[new]['kind']==0,'fresh snapshot begins with zero kind')
    after_descriptors=copy.deepcopy(descriptors);after_arrays=copy.deepcopy(arrays)
    for row in after_descriptors:
        if row['node']==new:row['kind']=by[old]['kind']
        if row['node']==old:row['kind']=0
    for row in after_arrays:
        if row['node']==old:row['node']=new
    after=L.admit_layout(owner_bytes,slots,after_descriptors,after_arrays)
    need([(r['physical'],r['physical_end'],r['count'])for r in before['distinct_resolved_arrays']]==
         [(r['physical'],r['physical_end'],r['count'])for r in after['distinct_resolved_arrays']],
         'all complete physical array groups and counts remain identical after role relabeling')
    return dict(before=before,after=after,descriptors_after=after_descriptors,arrays_after=after_arrays)

def layout_transition_rule():
    return dict(status='PASS_CONDITIONAL_LAYOUT_RELABELING_DERIVATION',
       checked_implementation='move_layout_records',
       universal_argument=['All complete descriptor intervals are unchanged; only old/new kind labels change.',
         'The fresh descriptor has kind0 and therefore no initial dynamic-array record.',
         'If old kind is37/38, its same full array record changes node label from old to new; otherwise no array record changes.',
         'Resolved array bases/counts/extents and every equality/disjointness group are identical before and after.',
         'The complete source field move copies pointer184 and hold264 unchanged before clearing old words.',
         'Descriptor-to-array and metadata-to-array separation depend on the same unchanged physical intervals.',
         'The interval comparison is after object_address resolution; raw inequality is never used as a nonalias argument.'],
       staged_pending_relation_required=True,
       complete_global_array_origin_induction_proved=False,
       hold_storage_lifetime_global_composition_proved=False)

def prove(definitions,resolutions,exports,artifact_sink=None):
    vm=Trace(definitions,resolutions)
    result=dict(schema='heptatorch.ng3951.history-callers-layout.v1',
      status='PASS_CONDITIONAL_ALL_REAL_REBIND_CALLER_LAYOUT_BINDINGS',
      complete_callsite_census=census(definitions,resolutions,exports),
      snapshot=snapshot(vm,exports),direct_capture=direct_capture(vm,exports),
      outer_callers=outer_callers(vm,definitions,resolutions,exports),
      allocating_dropout_prefix=DROP.prove(definitions,resolutions,exports,sink=artifact_sink),
      complete_role_layout_transition=layout_transition_rule(),
      whole_ssa_type_maps=[dict(key=k,proof=v)for k,v in sorted(vm.type_proofs.items())],
      upstream_rebind_v2=dict(namespace='tools/current_runtime/successor_admission/history_release_conditions_ng3951_v2',
        unref_commit='65513be55f57603f1bd17c933b3f46346867713f',
        source_body=pin(definitions[exports['history_rebind_captured_edges']]),
        imported_theorem='Conditional resolved-layout rebind v2; no old physical execution qualification is copied.'),
      native_executed=False,Torch_executed=False,global_live_free_separation_proved=False,
      global_existing_array_origin_induction_proved=False,source33_admitted=False,
      whole_original35_qualified=False,full_pytorch_rewrite_complete=False)
    return result

