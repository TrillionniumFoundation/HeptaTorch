"""Corrected history/release effects with explicit resolved layout and guards."""
import history_release_v1 as B
import physical_layout_v2 as L
from ssa_paths import Trace,expr,linked,need,pin,unit_parse

C=B.C
H=B.H
W=B.W
OLD=B.OLD
NEW=B.NEW
SELECTED=B.SELECTED+('dptr','object_address')

def resolution_source(vm,exports):
    need((L.MOD,L.TAG,L.MASK,L.RUNTIME_PREFIX,L.DESCRIPTOR_BYTES,L.WORD_BYTES,L.ARRAY_HEADER,L.ARRAY_STRIDE,L.SLOT_STRIDE,L.DATA_BASE_BIAS,L.PAGE_TABLE,L.PAGE_SHIFT,L.PAGE_MASK)==
         (1<<64,1<<63,(1<<63)-1,139264,672,8,8,16,552,144,4096,8,255),
         'physical admission constants equal the complete source address/word formulas')
    dptr=vm.run(exports['dptr'])
    page_address=B.add(4096,B.mul(expr('int.shr.checked',OLD,8),8))
    expected_dptr=B.add(B.read(page_address),B.mul(expr('bit.and',OLD,255),672))
    B.match_returns(dptr,[(expected_dptr,())],'exact complete dptr page/address formula')
    B.calls_only(dptr,{'getw'});B.whole_coverage(dptr,vm.definitions[exports['dptr']])
    resolve=vm.run(exports['object_address'])
    slots=('read','so_uget',W,16,0)
    prefix=B.add(B.mul(slots,552),139408)
    high=expr('compare.ge',OLD,L.TAG)
    mapped=B.add(prefix,expr('bit.and',OLD,L.MASK))
    B.match_returns(resolve,[(mapped,((high,True),)),(OLD,((high,False),))],
                    'exact complete object-address tag guards and resolved formula')
    for event in resolve['events']:
        need(event['operation']=='call','complete object resolver has only the classified calls')
        if event['target'][1]=='so_uget':
            need(event['arguments']==(W,16),'object resolver reads the exact storage-slot header')
        else:
            need(event['target'][1]=='so_data_base' and event['arguments']==(slots,),
                 'object resolver derives its prefix from that same slot count')
    B.whole_coverage(resolve,vm.definitions[exports['object_address']])
    return dict(status='PASS_EXACT_SOURCE_BOUND_PHYSICAL_RESOLUTION',
        complete_traces={'dptr':dptr,'object_address':resolve},
        raw_domains=[dict(lower=0,upper_exclusive=L.TAG,formula='physical=raw'),
                     dict(lower=L.TAG,upper_exclusive=L.MOD,
                          formula='physical=139264+552*slots+144+(raw-2**63)')],
        required_interval_admission='physical_layout_v2.resolve_span',
        raw_span_must_stay_in_one_tag_domain=True,
        raw_interval_endpoint_is_exclusive=True,
        physical_bytes_must_fit_actual_owner=True,translation_header_stability_required=True)

def closure_argument_frames(metadata):
    rows=[]
    forwarded={
      'node_release':{'gradient_gc_enqueue'},
      'gradient_gc_enqueue':{'dtype_original_gradient_gc_enqueue'},
      'dtype_original_gradient_gc_enqueue':{'retained_temporary_root','retained_gc_enqueue_original'}}
    for item in metadata:
        name=item['function'];checked=[]
        for event in item['complete_trace']['events']:
            callee=event['target'][1];arguments=event['arguments']
            if callee in forwarded.get(name,set()):
                need(arguments==(W,OLD),'metadata closure forwards the same admitted descriptor id')
                checked.append(dict(callee=callee,arguments=arguments))
            if name=='retained_gc_enqueue_original' and callee=='putw' and arguments[1] in (3968,3976):
                need(arguments[2]==OLD,'queue headers store the same admitted descriptor id')
                checked.append(dict(queue_header=arguments[1],value=arguments[2]))
        rows.append(dict(function=name,checked_value_bindings=checked))
    return dict(status='PASS_EXACT_METADATA_CALL_AND_QUEUE_ID_BINDINGS',rows=rows,
                initial_queue_tail_validity_remains_a_premise=True)

def cutpoint_guards(rebound):
    entry,outer,inner=rebound['complete_segments']
    seen=('edge_budget_used',);node=('visited_node',)
    count=('stable_parent_count',W,node);index=('parent_index',)
    next_word=B.read(8)
    outer_test=expr('compare.lt',node,next_word)
    admitted=[r for r in outer['returns'] if r.get('target')=='b12']
    need(admitted,'original outer segment includes complete admitted count paths')
    counts={r['values'][7]for r in admitted};need(len(counts)==1,'same exact source parent-count call')
    source_count=next(iter(counts))
    budget_test=expr('compare.gt',source_count,expr('int.sub.wrap',L.BUDGET,seen))
    outer_rows=[]
    for position,row in enumerate(outer['returns']):
        conditions=dict(row['conditions']);target=row.get('target')
        if target in ('b1','b12'):
            need(conditions.get(outer_test) is True,'every continued outer path retains its strict next-node guard')
        if target=='b12':
            need(conditions.get(budget_test) is False,
                 'every admitted inner entry has the exact count<=16777216-seen source guard')
            need(row['values'][5]==B.add(seen,source_count) and row['values'][8]==0,
                 'admitted entry adds the guarded count once and initializes index zero')
        elif target is None and row['values']==(1,):
            need(conditions.get(outer_test) is False,'outer success is exactly exhaustion of the next-node guard')
        elif target is None:
            need(row['values']==(0,) and conditions.get(outer_test) is True and
                 conditions.get(budget_test) is True,
                 'outer failure retains the exact over-budget branch')
        outer_rows.append(dict(path=position,target=target,values=row['values'],conditions=row['conditions']))
    inner_test=expr('compare.lt',index,count);inner_rows=[]
    for position,row in enumerate(inner['returns']):
        conditions=dict(row['conditions']);target=row.get('target')
        if target=='b1':
            need(conditions.get(inner_test) is False,
                 'the exhausted inner branch retains exact index>=count guard')
        else:
            need(conditions.get(inner_test) is True,
                 'every continuing or early-failing inner branch has strict index<count')
        if target=='b12':
            need(row['values'][8]==B.add(index,1) and row['values'][5]==seen,
                 'continuing inner index increments exactly once without changing the budget')
        inner_rows.append(dict(path=position,target=target,values=row['values'],conditions=row['conditions']))
    return dict(status='PASS_COMPLETE_ORIGINAL_LOOP_GUARDS_AND_SUCCESSORS',
        complete_outer_paths=outer_rows,complete_inner_paths=inner_rows,
        integer_invariants=[
          dict(cutpoint='entry',node=1,used=0),
          dict(cutpoint='b1',used_min=0,used_max=L.BUDGET,
               admitted_visit_guard='node<stable next header',array_headers='all admitted counts and pointers stable'),
          dict(cutpoint='b12',index_min=0,index_max='count',count_min=0,count_max=L.BUDGET,
               used_min=0,used_max=L.BUDGET,continuing_guard='index<count'),
          dict(cutpoint='exhausted',index='count',outer_successor='node+1',
               note='Exhausted counters are included; pointee validity is only required for admitted visits.')
        ],
        integer_reasoning=[
          'The initial used budget is zero. Skip/exhausted paths preserve it. The only outer update is seen+count.',
          'Assuming 0<=seen<=16777216, the exact wrapped subtraction equals ordinary 16777216-seen.',
          'The checked false count>remaining branch gives 0<=count<=remaining, hence 0<=seen+count<=16777216 without wrap.',
          'The inner guard and 0<=index<=count imply index+1<=count on every continuing path.',
          'The unchanged strict outer guard and stable next word imply node+1<=next on every admitted advance.'
        ],
        valid_initialized_visited_and_queue_tail_descriptors_remain_required=True)

def effects(definitions,resolutions,exports,include_closures=True):
    vm=Trace(definitions,resolutions)
    edge=B.edge_helpers(vm,exports);metadata=B.metadata(vm,exports)
    held=B.hold_effect(vm,exports);rebound=B.rebind(vm,exports)
    resolution=resolution_source(vm,exports)
    guards=cutpoint_guards(rebound);argument_frames=closure_argument_frames(metadata)
    integer=L.integer_frame_derivation()
    edge['stability_dependency']='Every visited array is admitted by the resolved physical layout. Counts are preserved simultaneously using identical-base sharing or distinct complete-extent separation.'
    edge['physical_dependency']='Complete arrays are separated from complete 672-byte descriptors and all owner metadata; intervals stay inside one raw tag domain and the actual physical owner.'
    rebound['status']='PASS_CONDITIONAL_REBIND_V2_WITH_EXPLICIT_MULTI_ARRAY_FRAME'
    rebound['induction']=[
      'At entry the complete admitted layout, all valid initialized descriptors and initial queue-tail validity are premises.',
      'At b1 all descriptor kinds, array pointer words, all admitted array count words, page-table words, translation slots and the next-node header remain unchanged; 0<=seen<=16777216.',
      'The exact source guard initializes a bounded same-node count and zero index. At b12, 0<=index<=count<=16777216.',
      'A parent write is inside its resolved array extent. Equal-base sharing excludes the shared count; disjoint-base extents exclude every other count. Every complete descriptor and owner metadata interval is excluded.',
      'Metadata/reference/queue writes use the exact checked frames and same admitted descriptor identities. They preserve every array count and pointer, not just those of the current node.',
      'The complete original source guards preserve integer domains and include exhausted cutpoints. Induction covers finite normal and trapping prefixes under these premises.',
      'No claim is made here that constructors, pending release states, command domains or arbitrary owners establish the required initial layout.'
    ]
    rebound['complete_guard_derivation']=guards
    rebound['integer_domain_requirements']=[
      'The explicit physical layout is admitted before the operation, with all declared records equal to the actual memory.',
      'All supplied/visited/queue-tail descriptor identities are valid initialized objects, including unpublished descriptors when used.',
      '0<=seen<=16777216 is proved by the checked entry/outer/inner transitions, not assumed separately at every iteration.',
      'Raw spans stay within one tag domain and do not wrap; resolved complete intervals fit the actual owner.'
    ]
    primitives={n:vm.run(exports[n],{3:0}if n in('memory_fill','so_fill_range')else None)for n in sorted(C.PRIMITIVES)}
    exact=C.check_primitives(primitives)
    closures=[H.effect_closure(n,definitions,resolutions,exports)for n in B.READ_ONLY_ROOTS]if include_closures else []
    return dict(schema='heptatorch.ng3951.history-release-effects.v2',
        status='PASS_CONDITIONAL_HISTORY_RELEASE_V2_WITH_EXPLICIT_LAYOUT',
        edge_relation=edge,metadata_closure=metadata,hold_release=held,rebind=rebound,
        physical_resolution=resolution,metadata_argument_frames=argument_frames,
        integer_frame_derivation=integer,read_only_closures=closures,
        exact_primitives=dict(results=exact,traces=primitives),
        whole_ssa_type_maps=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
        discharged_local_effect_contracts=[],
        conditionally_proved_local_effect_contracts=[
          dict(function='history_rebind_captured_edges',premise='physical_layout_v2 plus valid initialized pointees and caller induction')],
        prepared_but_not_yet_composed_effect_contracts=['hold_release'],
        remaining_modular_contracts=[dict(function=n,contract=v)for n,v in sorted(C.CALLEE_CONTRACTS.items())if n not in H.DISCHARGED],
        global_premises=C.GLOBAL_PREMISES+[
          'All dynamic-array records are complete, source-bound and admitted on resolved physical intervals; different physical bases have disjoint complete extents, equal physical bases share the same count.',
          'Complete arrays are separated from complete descriptors and owner metadata; every raw extent stays within one tag domain with no u64 wrap and every resolved extent fits the owner.',
          'All supplied/visited/queue-tail descriptors remain valid initialized objects. Admission does not prove allocation ownership, initialization, or pending-release state validity.',
          'Storage and slot effects of hold_release require the independent caller-composition proof.'
        ],
        v1_multi_array_stability_claim_withdrawn=True,old_v1_raw_custody_incomplete=True,
        caller_layout_premises_discharged=False,hold_release_imports_composed=False,
        native_executed=False,Torch_executed=False,global_kind_invariant_proved=False,
        global_memory_induction_complete=False,general_address_isolation_proved=False,
        source33_admitted=False,whole_original35_qualified=False,default_runtime_promoted=False,
        original_guard_modified=False,original_guard_4096_steps_and_128_depth_unchanged=True)

def prove(unit_raw,projected,aggregate,manifest):
    need(pin(projected)['sha256']==C.ACTUAL and pin(aggregate)['sha256']==C.FULL,'exact full NG source basis')
    definitions,resolutions,exports,units,calls=linked(unit_raw,manifest)
    projected_definitions=unit_parse(projected)[0]
    need(len(projected_definitions)==3747,'whole projected source population')
    for name,body in projected_definitions.items():
        need(name in exports and definitions[exports[name]]==body,'whole projected function equals actual compiled unit')
    result=effects(definitions,resolutions,exports)
    result.update(projected=pin(projected),aggregate=pin(aggregate),manifest=pin(manifest),
        compiled_units=units,unit_local_definitions=len(definitions),distinct_names=len({name for unit,name in definitions}),
        selected_whole_bodies=[dict(function=name,key=list(exports[name]),**pin(definitions[exports[name]]))for name in SELECTED],
        all_projected_bodies_match_compiled_units=True)
    return result
