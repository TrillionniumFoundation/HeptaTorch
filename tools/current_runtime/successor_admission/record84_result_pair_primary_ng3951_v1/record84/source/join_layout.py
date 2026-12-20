"""Source-bound dynamic edge-array and allocation-hold provenance.

This is a conditional caller lemma. Fresh/live/free separation and the state
induction that supplies all pre-existing arrays are explicit remaining imports.
"""
from ssa_paths import Trace,expr,need,body_parse,pin
import descriptor_copy_ng as C
import history_effects_ng as H
import wire_bound as WB

def add(a,b):return expr('int.add.wrap',a,b)
def mul(a,b):return expr('int.mul.wrap',a,b)
def sub(a,b):return expr('int.sub.wrap',a,b)
def call_events(trace,name):return [e for e in trace['events']if e['operation']=='call'and e['target'][1]==name]
def result_matches(value,event,key):
    return isinstance(value,tuple)and value[0]=='call_result'and value[1:4]==(key,event['block'],event['position'])and type(value[4])is int and value[4]>=0 and value[5:]==(tuple(event['target']),*event['arguments'])
def one(items,label):need(len(items)==1,label);return items[0]
def whole_segments(key,definitions,segments):
    blocks=set(body_parse(definitions[key])[3]);visited=set().union(*(set(t['blocks_visited'])for t in segments))
    need(blocks==visited,'complete source segment coverage including refused/exhausted branches '+key[1])
    return dict(all_blocks=sorted(blocks),visited_blocks=sorted(visited),complete=True)

def allocation_binding(vm,exports):
    key=exports['alloc'];tr=vm.run(key);core=C.check_alloc(tr)
    W=('buffer',0);length=('parameter',1)
    extent=one(call_events(tr,'so_extent_allocate'),'one complete extent allocation')
    need(extent['arguments']==(W,length),'extent gets the exact requested length')
    new=call_events(tr,'so_slot_new')
    need([e['arguments']for e in new]==[(W,2),(W,6)],'storage family2 then hold family6')
    lookups=call_events(tr,'so_slot_lookup')
    need(len(lookups)==2 and [e['arguments'][1]for e in lookups]==[2,6],'same two family lookups')
    handles=[e['arguments'][2]for e in lookups]
    need(all(result_matches(v,e,key)for v,e in zip(handles,new)),'same source allocation handles are looked up')
    storage=('slot',W,2,handles[0]);hold=('slot',W,6,handles[1])
    stores=call_events(tr,'so_uput');need(len(stores)==7,'all seven allocation row writes')
    q=sub(stores[0]['arguments'][2],0)
    need(result_matches(add(q,1),extent,key) or
         (isinstance(q,tuple)and q[0]=='add'and q[2]==(1<<64)-1 and result_matches(q[1],extent,key)),
         'storage data offset is exactly the returned extent minus one')
    aligned=one(call_events(tr,'so_align16'),'one complete aligned length calculation')
    need(aligned['arguments']==(length,),'aligned capacity is computed from the requested length')
    align_trace=vm.run(exports['so_align16'])
    align_expected=expr('bit.and',add(('parameter',0),15),(1<<64)-16)
    need(not align_trace['events']and len(align_trace['returns'])==1
         and align_trace['returns'][0]['values']==(align_expected,),
         'whole actual so_align16 source is exactly (length+15)&~15')
    aligned_value=stores[2]['arguments'][2]
    need(result_matches(aligned_value,aligned,key),'stored capacity is the same align16 result')
    expected=[(W,add(storage,16),q),(W,add(storage,24),length),
      (W,add(storage,32),aligned_value),(W,add(storage,40),1),
      (W,add(storage,48),1),(W,add(hold,16),handles[0]),(W,add(hold,24),1)]
    need([e['arguments']for e in stores]==expected,'complete exact storage/hold field association')
    header=one(call_events(tr,'putw'),'sole allocator runtime header write')
    need(header['arguments']==(W,80,handles[1]),'header80 publishes the same family6 hold')
    fill=one(call_events(tr,'memory_fill'),'same allocation zero-fill')
    pointer=add(1<<63,q)
    need(fill['arguments']==(W,pointer,length,0),'tagged returned data pointer has the exact logical allocation length')
    successes=[r for r in tr['returns']if r['values']!=(0,)]
    need(successes and all(r['values']==(pointer,)for r in successes),'all successful alloc returns are that same tagged interval')
    return dict(status='PASS_EXACT_ARRAY_STORAGE_AND_HOLD_PROVENANCE',complete_trace=tr,
      zero_fill_contract=core,whole_source_coverage=whole_segments(key,vm.definitions,[tr]),
      storage_family=2,hold_family=6,exact_alignment_trace=align_trace,
      bindings=['storage.offset=extent_result-1','storage.length=requested_length',
       'storage.capacity=align16(requested_length)','storage.refs=1','storage.version=1',
       'hold.storage=the same storage handle','hold.count=1','runtime.header80=the same hold handle',
       'returned.raw=2**63+storage.offset; the exact requested bytes are zero-filled'],
      required_callee_contracts=['successful extent fits data pool without wrap',
        'successful new family2/family6 rows are live and their complete metadata rows are disjoint',
        'the returned new data interval is disjoint from every pre-existing live allocation and descriptor',
        'capacity migration preserves all admitted live bytes under the new resolved mapping'],
      no_distinct_symbol_implies_nonalias_assumption=True)

def tensor_join_segments(vm,exports):
    key=exports['tensor_join'];R=('buffer',0);W=('buffer',1)
    K=('parameter',2);O=('parameter',4);N=('read','getr',R,O,0)
    entry=vm.run(key,cuts=('b21',));entered=[r for r in entry['returns']if r.get('target')=='b21']
    need(len(entered)==1,'one complete initialized array loop entry')
    row=entered[0];sequence=[entry['events'][i]for i in row['events']]
    alloc=one([e for e in sequence if e['target'][1]=='alloc'],'one source array allocation per entering path')
    expected_size=add(mul(N,16),8)
    need(alloc['arguments']==(W,expected_size),'full dynamic array is 8+16*same guarded count')
    A=('allocation',key,alloc['block'],alloc['position'],W,expected_size)
    ai=sequence.index(alloc)
    need(ai+2<len(sequence)and sequence[ai+1]['target'][1]=='getw'
         and sequence[ai+1]['arguments']==(W,80),'header80 is captured immediately after the array alloc')
    need(sequence[ai+2]['target'][1]=='putw'and sequence[ai+2]['arguments']==(W,A,N),
         'count word is initialized in that same new array')
    H0=row['values'][4]
    need(isinstance(H0,tuple)and H0[:4]==('read','getw',W,80),'loop hold is the just-captured header80 word')
    need(row['values']==(R,W,K,O,H0,N,A,0),'whole loop initial values bind count, pointer, hold and zero index')
    I=('array_index',);HC=('array_hold',);NC=('array_count',);AC=('array_pointer',)
    loop=vm.run(key,start='b21',initial_values=(R,W,K,O,HC,NC,AC,I),cuts=('b21','b23'))
    need(len(loop['returns'])==2,'all continuing and exhausted array-loop branches')
    strict=expr('compare.lt',I,NC)
    continued=one([r for r in loop['returns']if r.get('target')=='b21'],'one complete continuing loop path')
    exhausted=one([r for r in loop['returns']if r.get('target')=='b23'],'one complete exhausted loop path')
    need(dict(continued['conditions']).get(strict)is True and dict(exhausted['conditions']).get(strict)is False,
         'original strict index<count guard including the exhausted cutpoint')
    need(continued['values']==(R,W,K,O,HC,NC,AC,add(I,1))and
         exhausted['values']==(R,W,K,O,HC,AC),'count/pointer/hold remain exactly unchanged across all loop edges')
    wire=one(call_events(loop,'wire_node'),'same one input handle reader')
    need(wire['arguments']==(R,W,add(add(O,8),mul(I,8))),'input item word at original offset+8+8*i')
    writes=call_events(loop,'putw');need(len(writes)==2,'exact parent and version words, no other direct writes')
    parent=writes[0]['arguments'][2]
    need(result_matches(parent,wire,key),'parent comes from the matching input wire_node call')
    need(writes[0]['arguments']==(W,add(add(AC,8),mul(I,16)),parent),'parent word is inside its exact 16-byte record')
    version=one(call_events(loop,'tversion'),'same parent version reader')
    need(version['arguments']==(W,parent),'version read from that exact parent identity')
    value=writes[1]['arguments'][2]
    need(result_matches(value,version,key)and writes[1]['arguments']==(W,add(add(AC,16),mul(I,16)),value),
         'record second word is that exact parent version')
    need(all(e['target'][1]in('wire_node','putw','tversion')for e in loop['events']),
         'complete element loop call effects classified')
    finish=vm.run(key,start='b23',initial_values=(R,W,K,O,HC,AC))
    tnew=one(call_events(finish,'tnew'),'one result descriptor constructor')
    records=call_events(finish,'record');forwards=call_events(finish,'concat_forward')
    record=one(records,'one record publication');forward=one(forwards,'one forward copy')
    Y=record['arguments'][1];D=('descriptor',W,Y)
    need(result_matches(Y,tnew,key),'recorded result is the same tnew result')
    pointer_writes=[e for e in call_events(finish,'putw')if e['arguments'][1]==add(D,184)]
    hold_writes=[e for e in call_events(finish,'putw')if e['arguments'][1]==add(D,264)]
    need(len(pointer_writes)==len(hold_writes)==1 and pointer_writes[0]['arguments']==(W,add(D,184),AC)
         and hold_writes[0]['arguments']==(W,add(D,264),HC),'descriptor184 and264 retain the original array and hold across tnew')
    all_writes=call_events(finish,'putw')
    need(len(all_writes)==3 and C.address(all_writes[0]['arguments'][1])==( 'descriptor',D,176),
         'only axis176, pointer184 and hold264 direct descriptor words are written')
    wire0=one(call_events(finish,'wire_node'),'one first parent read before record')
    need(wire0['arguments']==(R,W,add(O,8))and result_matches(record['arguments'][3],wire0,key),
         'record first parent is input element zero')
    need(record['arguments'][:3]==(W,Y,K)and record['arguments'][4]==0
         and forward['arguments']==(W,Y,K),'record and forward use exact result/kind identity')
    for r in finish['returns']:
        seq=[finish['events'][n]for n in r['events']]
        if record in seq:
            need(pointer_writes[0]in seq and hold_writes[0]in seq
                 and seq.index(pointer_writes[0])<seq.index(hold_writes[0])<seq.index(record),
                 'complete pointer and hold binding dominates the potentially nested capture in record')
    coverage=whole_segments(key,vm.definitions,[entry,loop,finish])
    return dict(status='PASS_CONDITIONAL_COMPLETE_TENSOR_JOIN_ARRAY_PROVENANCE',
        complete_segments=[entry,loop,finish],whole_source_coverage=coverage,
        array_layout=dict(header=8,stride=16,parent_offset=8,version_offset=16,
                          descriptor_pointer_offset=184,descriptor_hold_offset=264),
        loop_invariant=['0<=i<=n','n, array pointer and captured hold unchanged',
                        'records[0:i] fully initialized from the corresponding input handles/versions'],
        allocation_vs_descriptor_order='Array and all records are initialized before tnew; both descriptor links are set before record.',
        after_record_and_forward_layout_preservation_proved=False,
        additional_imports=['concat_shape scratch frame and read-only helper composition',
          'wire_node and tversion preserve all admitted array count/pointer words except separated error header',
          'tnew returns a fresh complete descriptor and preserves the existing array/hold despite later allocations',
          'record and concat_forward preserve the complete array/count/storage lifetime in all nested calls',
          'all already-live arrays come from a global initialization/ownership induction'])

def arithmetic():
    max_n=(WB.LIMIT-8)//8;bound=8+16*max_n
    need(max_n==131071 and bound==2097144,'public-frame derived exact conservative limits')
    def plus(a,b):return tuple(x+y for x,y in zip(a,b))
    def minus(a,b):return tuple(x-y for x,y in zip(a,b))
    def scale(a,n):return tuple(x*n for x in a)
    onev=(1,0,0);iv=(0,1,0);nv=(0,0,1)
    count_header=scale(onev,8);array_end=plus(count_header,scale(nv,16))
    parent_start=plus(count_header,scale(iv,16));version_start=plus(scale(onev,16),scale(iv,16))
    formulas=[('parent-minus-header',minus(parent_start,count_header),scale(iv,16)),
      ('version-minus-header',minus(version_start,count_header),plus(scale(onev,8),scale(iv,16))),
      ('parent-end-to-array-end',minus(array_end,plus(parent_start,scale(onev,8))),minus(scale(minus(nv,iv),16),scale(onev,8))),
      ('version-end-to-array-end',minus(array_end,plus(version_start,scale(onev,8))),scale(minus(minus(nv,iv),onev),16)),
      ('wire-end-to-list-end',minus(plus(scale(onev,8),scale(nv,8)),plus(scale(onev,16),scale(iv,8))),scale(minus(minus(nv,iv),onev),8))]
    rows=[]
    for label,lhs,rhs in formulas:
      need(lhs==rhs,'complete symbolic affine identity '+label)
      rows.append(dict(label=label,left_coefficients=lhs,right_coefficients=rhs,difference=minus(lhs,rhs)))
    need(all(0<=8+16*n<=bound for n in (0,1,max_n)),'boundary arithmetic')
    return dict(status='PASS_UNIVERSAL_INTEGER_INTERVAL_DERIVATION_UNDER_CHECKED_GUARDS',
       variable_order=['constant','i','n'],affine_identities=rows,
       proof=['Integers obey 0<=i<n<=131071, so n-i>=1.',
        'Both complete 8-byte record words begin at or after byte8, excluding the count.',
        'The displayed upper gaps are nonnegative for every admitted i, not only the boundary fixtures.',
        'All lengths and offsets are below 2**64 before conversion to physical addresses.',
        'resolve_span must still accept the complete interval, in one raw tag domain, within the current owner.',
        'The allocated extent, all complete descriptors and all other distinct-base arrays must be physically disjoint.'],
       maximum_count=max_n,maximum_logical_bytes=bound,maximum_aligned_bytes=2097152)

def prove(definitions,resolutions,exports):
    vm=Trace(definitions,resolutions)
    allocation=allocation_binding(vm,exports)
    join=tensor_join_segments(vm,exports)
    readonly=[H.effect_closure(n,definitions,resolutions,exports)for n in('wire_node','tversion')]
    return dict(schema='heptatorch.ng3951.dynamic-array-caller-binding.v1',
      status='PASS_CONDITIONAL_SOURCE_BINDINGS_WITH_EXPLICIT_LIFETIME_IMPORTS',
      allocation=allocation,tensor_join=join,integer_intervals=arithmetic(),read_only_helpers=readonly,
      whole_ssa_type_maps=[dict(key=k,proof=v)for k,v in sorted(vm.type_proofs.items())],
      public_frame_bound_required=True,all_existing_array_producers_inductively_covered=False,
      global_live_free_separation_proved=False,native_executed=False,Torch_executed=False,
      source33_admitted=False,full_pytorch_rewrite_complete=False)

