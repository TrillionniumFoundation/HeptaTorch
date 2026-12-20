"""Conditional frame of the allocating dropout prefix before history capture."""
from ssa_paths import Trace,expr,need,body_parse,MAX
import history_effects_ng as H
from join_layout import one,whole_segments,call_events,add,mul,result_matches
W=('buffer',0)
SRC=('descriptor',W,('source_node',))
DST=('descriptor',W,('fresh_result_node',))

def typed_rank_bound(vm,exports):
    rows=[];names=('typed_descriptor','unifiedhalf2876_previous_typed_descriptor','f64ad_previous_typed_descriptor')
    targets=(*names[1:],'scalar_previous_typed_descriptor')
    args=(W,('parameter',1),('parameter',2),0,1,0)
    for name,target in zip(names,targets):
        tr=vm.run(exports[name],{3:0,4:1,5:0})
        events=tr['events'];need(len(events)==1 and events[0]['target']==list(exports[target])
            and events[0]['arguments']==args,'complete zero-grad F32 wrapper forwards exact rank/shape/own')
        need(len(tr['returns'])==1 and result_matches(tr['returns'][0]['values'][0],events[0],exports[name]),
             'complete wrapper returns the same constructed identity')
        rows.append(tr)
    high=vm.run(exports['scalar_previous_typed_descriptor'],
          {1:('interval',5,MAX,('whole_unsigned_ranks_above_four',)),3:0,4:1,5:0})
    need(high['returns'] and all(r['values']==(0,)for r in high['returns']),
         'every rank from 5 through 2**64-1 is source-rejected in this exact F32 constructor domain')
    need(not call_events(high,'alloc')and not call_events(high,'descriptor_page'),
         'high-rank refusal precedes descriptor/data allocation')
    return dict(status='PASS_NONZERO_EXACT_F32_TYPED_RESULT_IMPLIES_RANK_0_TO_4',
        exact_argument_domain=dict(requires_grad=0,own=1,dtype=0),
        wrapper_traces=rows,whole_high_rank_interval_trace=high,
        constructor_live_object_and_migration_frame_still_an_import=True)

def axis_orders(vm,exports,sink=None):
    key=exports['rng_axis_order'];prefix=vm.run(key,cuts=('b1',))
    entered=one([r for r in prefix['returns']if r.get('target')=='b1'],'whole axis-order initialization')
    need(entered['values']==(W,('parameter',1),('read','getw',W,('parameter',1),0),0,0),
         'rank read is exact supplied descriptor rank; both counters initialize zero')
    all_traces=[prefix];rows=[];orders={}
    for rank in range(5):
        tr=vm.run(key,start='b1',initial_values=(W,SRC,rank,0,0))
        values=set()
        for row in tr['returns']:
            need(len(row['values'])==1 and type(row['values'][0])is int,
                 'every complete bounded-rank sort returns a concrete byte permutation')
            value=row['values'][0];digits=[(value>>(8*i))&255 for i in range(rank)]
            need(sorted(digits)==list(range(rank))and value>>(8*rank)==0,
                 'whole return is exactly a permutation of the valid axes')
            values.add(value)
        for e in tr['events']:
            need(e['operation']=='call'and e['target'][1]=='getw','axis order has only original word reads')
            need(e['arguments'][0]==W,'all axis reads use same owner')
            allowed={add(SRC,base+8*i)for base in(96,128)for i in range(rank)}
            need(e['arguments'][1]in allowed,'every axis read stays within complete source descriptor fields')
        orders[rank]=sorted(values);all_traces.append(dict(blocks_visited=tr['blocks_visited']))
        retained=sink('axis-order-rank-'+str(rank),tr)if sink else tr
        rows.append(dict(rank=rank,complete_trace=retained,all_returned_orders=sorted(values)))
    return orders,dict(status='PASS_COMPLETE_ALL_RANK_0_TO_4_AXIS_PERMUTATIONS',
        entry=prefix,rank_derivations=rows,coverage=whole_segments(key,vm.definitions,all_traces),
        no_stride_or_shape_numeric_sampling=True)

def dense_frame(vm,exports,orders):
    key=exports['dist_dense_layout'];prefix=vm.run(key,cuts=('b5','b8'))
    allowed={'dptr','getw','is_dense','rng_axis_order'}
    need(all(e['operation']=='call'and e['target'][1]in allowed for e in prefix['events']),
         'complete dense-layout prefix call effects classified')
    entries=[r for r in prefix['returns']if r.get('target')in('b5','b8')]
    need(entries and {r['target']for r in entries}=={'b5','b8'},'both actual layout loops are included')
    S=('descriptor',W,('parameter',2));D=('descriptor',W,('parameter',1))
    N=('read','getw',W,S,0)
    order_event=one(call_events(prefix,'rng_axis_order'),'one actual nondense axis-order source')
    need(order_event['arguments']==(W,S),'axis order reads exact original descriptor')
    for row in entries:
        if row['target']=='b5':need(row['values']==(W,S,D,N,0),'exact dense loop initial state')
        else:
            values=row['values']
            need(values[:4]==(W,S,D,N)and values[-2:]==(1,0)
                 and result_matches(values[4],order_event,key),'exact nondense loop uses source axis order and original rank')
    traces=[prefix];rows=[]
    for rank in range(5):
        direct=vm.run(key,start='b5',initial_values=(W,SRC,DST,rank,0))
        cases=[('dense',None,direct)]
        for order in orders[rank]:
            cases.append(('permuted',order,vm.run(key,start='b8',initial_values=(W,SRC,DST,rank,order,1,0))))
        for label,order,tr in cases:
            writes=call_events(tr,'putw')
            need(len(writes)==rank,'one complete stride write for each admitted axis')
            for e in writes:
                need(e['arguments'][0]==W and e['arguments'][1]in{add(DST,128+8*i)for i in range(rank)},
                     'every layout write stays in fresh descriptor stride words [128,160)')
            need(all(e['target'][1]in('getw','putw')for e in tr['events']),
                 'bounded complete layout loop has no omitted callee')
            need(all(r['values']==(1,)for r in tr['returns']),'complete bounded layout loop returns original success')
            traces.append(tr);rows.append(dict(rank=rank,order_kind=label,order=order,complete_trace=tr))
    return dict(status='PASS_CONDITIONAL_DROPOUT_LAYOUT_WRITES_ONLY_FRESH_STRIDES',
       prefix=prefix,rank_and_order_cases=rows,coverage=whole_segments(key,vm.definitions,traces),
       write_interval_relative_to_fresh_descriptor=[128,160],
       disjoint_fields=[dict(name='kind',interval=[40,48]),dict(name='array_pointer',interval=[184,192]),
                        dict(name='array_hold',interval=[264,272])],
       old_rank_stability_through_constructor_required=True)

def prove(definitions,resolutions,exports,sink=None):
    vm=Trace(definitions,resolutions)
    bound=typed_rank_bound(vm,exports);orders,axis=axis_orders(vm,exports,sink)
    layout=dense_frame(vm,exports,orders)
    readonly=[H.effect_closure(n,definitions,resolutions,exports)for n in('is_dense','rng_axis_order')]
    return dict(status='PASS_CONDITIONAL_ALLOCATING_DROPOUT_CAPTURE_PREFIX',
      rank_bound=bound,axis_orders=axis,dense_layout=layout,read_only_closures=readonly,
      whole_ssa_type_maps=[dict(key=k,proof=v)for k,v in sorted(vm.type_proofs.items())],
      remaining_imports=['The nonzero constructor returns a fresh full 672-byte descriptor with kind zero.',
        'Any capacity/slot growth preserves the complete admitted existing owner layout under resolved addresses.',
        'The source descriptor rank is stable across constructor execution.',
        'The fresh descriptor is physically disjoint from every existing descriptor and complete edge array.',
        'All existing arrays and live allocation ownership are supplied by the global caller invariant.'],
      native_executed=False,global_live_free_separation_proved=False,source33_admitted=False)

