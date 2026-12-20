"""Source-derived allocation/page contract and exact caller/interval composition."""
import collections
import descriptor_copy_ng as C
import history_effects_ng as H
import page_prefix_guards as G
from ssa_paths import Trace,body_parse,expr,linked,need,pin,unit_parse
W=('buffer',0);N=('parameter',1);TAG=1<<63;MAX=(1<<64)-1;PAGE=256*672;CAP=1<<30
def add(a,b):return expr('int.add.wrap',a,b)
def sub(a,b):return expr('int.sub.wrap',a,b)
def mul(a,b):return expr('int.mul.wrap',a,b)
def cmp(op,a,b):return expr('compare.'+op,a,b)
def rd(address,epoch=0,reader='getw'):return('read',reader,W,address,epoch)
def coverage(traces,body):
 need(set().union(*(set(t['blocks_visited'])for t in traces))==set(body_parse(body)[3]),'all complete function blocks covered')
def selected_calls(t,n):return[e for e in t['events']if e['operation']=='call'and e['target'][1]==n]
def sequence(t,p):return[t['events'][i]for i in p['events']]
def names(t,p):return[e['target'][1]for e in sequence(t,p)]
def check_call_value(value,t,event):
 need(isinstance(value,tuple)and value[0]=='call_result'and tuple(value[1])==(t['unit'],t['function'])and value[2:4]==(event['block'],event['position'])and tuple(value[5])==tuple(event['target'])and value[6:]==event['arguments'],'exact same source-call result')
def error_contract(vm,exports):
 t=vm.run(exports['terror']);coverage([t],vm.definitions[exports['terror']])
 need(len(t['returns'])==2 and len(t['events'])==2,'complete sticky-error paths')
 get,put=t['events'];need(get['target'][1]=='getw'and get['arguments']==(W,0),'exact previous error read')
 need(put['target'][1]=='putw'and put['arguments']==(W,0,N),'exact requested error write')
 for p in t['returns']:
  need(p['values']==(0,),'error returns exact zero')
  truth=dict(p['conditions']).get(cmp('eq',rd(0),0))
  need((truth is True and p['events']==(0,1))or(truth is False and p['events']==(0,)),'sticky nonzero error or exact first status')
 return dict(status='PASS_POSITIVE_ERROR_ARGUMENT_IMPLIES_NONZERO_POST_ERROR',complete_trace=t,required_argument='1 <= status <= 2^64-1')
def capacity(vm,exports,defs,res):
 key=exports['storage_capacity'];entry=vm.run(key,cuts=('b16',))
 D=('growth_increment',);OS=('old_slots',);OP=('old_capacity',);NS=('requested_slots',);NP=('candidate_capacity',)
 loop=vm.run(key,start='b16',initial_values=(W,D,OS,OP,NS,NP),cuts=('b16',));ts=[entry,loop];coverage(ts,defs[key])
 readers=('getw','so_uget','so_slot_available','so_extent_room','so_align16','storagegrowth3845_increment')
 closures=[H.effect_closure(n,defs,res,exports)for n in readers]
 need(all(not r['terror_boundary_present']for r in closures),'all capacity helper closures strictly read only')
 classifications=[]
 for t in ts:
  for e in t['events']:
   need(e['operation']=='call'and e['target'][1]in set(readers)|{'putw','terror'},'complete capacity call classification')
   if e['target'][1]=='putw':need(e['arguments'][0]==W and e['arguments'][1]in(48,56),'capacity writes only requested geometry header')
   elif e['target'][1]=='terror':need(e['arguments']==(W,3),'capacity failure has positive status three')
  for p in t['returns']:
   ns=names(t,p);writes=[e for e in sequence(t,p)if e['target'][1]in('putw','terror')]
   if p.get('target'):
    need(p['target']=='b16'and not writes,'capacity loop entry/backedge performs no write')
    if t is loop:
     need(p['values']==(W,D,OS,OP,NS,mul(NP,2))and dict(p['conditions']).get(cmp('lt',NP,add(OP,D)))is True,'exact guarded doubling backedge')
    else:
     values=p['values'];os=rd(16,0,'so_uget');op=rd(24,0,'so_uget');increment=values[1]
     need(values[0]==W and dict(p['conditions']).get(cmp('ne',rd(0),0))is False,'clean initial status reaches pure growth loop')
     need(values[2]==os and values[3]==op and values[5]==op and values[4]in(os,mul(os,2)),'growth loop starts at exact unchanged owner geometry')
     need(dict(p['conditions']).get(cmp('gt',increment,sub(CAP,op)))is False,'growth increment is guarded by remaining capacity before loop')
     growth=[e for e in sequence(t,p)if e['target'][1]=='storagegrowth3845_increment']
     need(len(growth)==1,'one actual growth increment calculation');check_call_value(increment,t,growth[0])
    kind='PURE_LOOP_SEGMENT'
   elif p['values']==(1,):
    need(not writes,'successful capacity check has no writes or error')
    if t is entry:need(dict(p['conditions']).get(cmp('ne',rd(0),0))is False,'capacity success starts with clean error')
    kind='UNCHANGED_SUCCESS'
   else:
    need(p['values']==(0,),'capacity only returns zero or one')
    if 'terror'in ns:need(ns[-1]=='terror','failure ends by setting a positive sticky error');kind='POSITIVE_ERROR_FAILURE'
    else:
     need(t is entry and ns==['getw']and dict(p['conditions']).get(cmp('ne',rd(0),0))is True,'unchanged prior-error failure')
     kind='PRESERVED_PRIOR_ERROR_FAILURE'
   classifications.append(dict(segment=t['segment_start'],target=p.get('target'),result=p['values'],classification=kind,event_indices=p['events']))
 return dict(status='PASS_CAPACITY_HEADER_FRAME_AND_COMPLETE_SUCCESS_FAILURE_CLASSIFICATION',complete_segments=ts,read_only_helper_closures=closures,path_classifications=classifications,
   actual_owner_size_or_slot_geometry_changed=False,migration_performed=False,
   physical_write_intervals=[[0,8],[48,56],[56,64]],success_owner_unchanged=True,
   failure_nonzero_status=True,loop_induction='The b16 backedge contains no memory call and only doubles the candidate request. Therefore every finite loop prefix preserves all owner bytes.',
   loop_integer_argument='Under 16<=old_capacity<=2^30 and admitted increment<=2^30-old_capacity, a true loop guard has candidate<target<=2^30; doubling is below 2^31 and cannot wrap u64. Starting at old_capacity, at most 26 doublings reach the target.',
   requested_capacity_may_exceed_actual_cap=True,
   outer_trial_resize_and_retry_composed=False)

def allocation(vm,exports):
 t=vm.run(exports['alloc']);coverage([t],vm.definitions[exports['alloc']]);prior=C.check_alloc(t)
 e=selected_calls(t,'memory_fill')[0];dest=e['arguments'][1]
 need(isinstance(dest,tuple)and dest[0]=='add','explicit tagged allocation result')
 x=dest[1];extent=selected_calls(t,'so_extent_allocate')[0]
 check_call_value(x,t,extent);need(extent['arguments']==(W,N)and dest==add(x,TAG-1),'tagged pointer is extent-plus-one result minus one')
 cs=selected_calls(t,'storage_capacity');need([e['arguments']for e in cs]==[(W,2,N),(W,6,0)],'both resource capacity checks precede reservation')
 news=selected_calls(t,'so_slot_new');need([e['arguments']for e in news]==[(W,2),(W,6)],'two distinct slot families')
 lookups=selected_calls(t,'so_slot_lookup');need(len(lookups)==2,'both allocated slot handles are resolved')
 h2=lookups[0]['arguments'][2];h6=lookups[1]['arguments'][2]
 need([e['arguments']for e in lookups]==[(W,2,h2),(W,6,h6)],'exact storage/hold handle rows')
 check_call_value(h2,t,news[0]);check_call_value(h6,t,news[1]);r2=('slot',W,2,h2);r6=('slot',W,6,h6)
 writes=selected_calls(t,'so_uput');need(len(writes)==7,'all seven allocation metadata writes')
 aligned=writes[2]['arguments'][2];aligncall=selected_calls(t,'so_align16')
 need(len(aligncall)==1 and aligncall[0]['arguments']==(N,),'align exact requested payload length');check_call_value(aligned,t,aligncall[0])
 expected=[(W,add(r2,16),sub(x,1)),(W,add(r2,24),N),(W,add(r2,32),aligned),(W,add(r2,40),1),(W,add(r2,48),1),(W,add(r6,16),h2),(W,add(r6,24),1)]
 need([e['arguments']for e in writes]==expected,'exact offset, logical bytes, capacity, reference, hold and handle records')
 need([e['arguments']for e in selected_calls(t,'putw')]==[(W,80,h6)],'publish exact fresh hold handle')
 expected_success=['storage_capacity','storage_capacity','so_extent_allocate','so_slot_new','so_slot_new','so_slot_lookup','so_slot_lookup','so_uput','so_uput','so_align16','so_uput','so_uput','so_uput','so_uput','so_uput','putw','memory_fill']
 failure_sequences={('storage_capacity',):'FIRST_CAPACITY_NONZERO_ERROR',('storage_capacity','storage_capacity'):'SECOND_CAPACITY_NONZERO_ERROR',('storage_capacity','storage_capacity','so_extent_allocate','terror'):'EXTENT_FAILURE_STATUS_9',('storage_capacity','storage_capacity','so_extent_allocate','so_slot_new','so_slot_new','terror'):'SLOT_FAILURE_STATUS_9'}
 classifications=[];successes=0
 for p in t['returns']:
  ns=names(t,p)
  if p['values']!=(0,):
   need(p['values']==(dest,)and ns==expected_success,'complete successful allocation ordering')
   need(dict(p['conditions']).get(cmp('eq',x,0))is False,'only positive extent result reaches payload fill')
   need(sequence(t,p)[-1]==e,'full zero fill is final memory operation before success')
   successes+=1;kind='EXACT_TAGGED_ZEROED_SUCCESS'
  else:
   need(tuple(ns)in failure_sequences,'every failure has classified positive-error source');kind=failure_sequences[tuple(ns)]
   need(not any(y['target'][1]=='memory_fill'for y in sequence(t,p)),'no payload fill on failure')
   if ns[-1]=='terror':need(sequence(t,p)[-1]['arguments']==(W,9),'allocator error is positive status nine')
   else:
    last=sequence(t,p)[-1]
    candidates=[c[2]for c,truth in p['conditions']if isinstance(c,tuple)and c[:2]==('compare','eq')and c[3]==0 and truth is True]
    need(any(isinstance(c,tuple)and c[0]=='call_result'and c[2:4]==(last['block'],last['position'])and c[5]==tuple(last['target'])for c in candidates),'failure is guarded by that capacity result equal to zero')
  classifications.append(dict(result=p['values'],classification=kind,event_indices=p['events']))
 need(successes==1 and len(t['returns'])==5,'all exact allocation return paths')
 return dict(status='PASS_ALLOCATION_ZEROING_AND_ERROR_POSTCONDITIONS_COMPOSED_WITH_CAPACITY',complete_trace=t,prior_local_zeroing=prior,path_classifications=classifications,
   success_payload='raw pointer 2^63+q, where so_extent_allocate returned q+1; exactly n bytes cleared before return',
   failure_nonzero_error='Every zero return follows a capacity zero with nonzero error, or terror(9). Sticky-error semantics preserve nonzero status.',
   remaining_imports=['Successful extent allocation returns an aligned q inside the data arena, disjoint from all live extents; extent metadata effects remain outside payload.','so_slot_new and so_slot_lookup obey the published allocator row and generation contracts for families 2 and 6.','Metadata/slot intervals and the exact payload range are valid, nonwrapping and disjoint.'],
   partial_reservation_rollback_proved=False,global_freshness_established=False)
def page(vm,exports):
 t=vm.run(exports['descriptor_page']);coverage([t],vm.definitions[exports['descriptor_page']])
 index=expr('int.shr.checked',N,8);pt=add(mul(index,8),4096);ht=add(mul(index,8),6144)
 allocs=selected_calls(t,'alloc');need(len(allocs)==1 and allocs[0]['arguments']==(W,PAGE),'allocate exactly one complete 256-descriptor page')
 ae=allocs[0];a=('allocation',(t['unit'],t['function']),ae['block'],ae['position'],W,PAGE)
 writes=selected_calls(t,'putw');need(len(writes)==2,'exactly two page publication words')
 need(writes[0]['arguments']==(W,pt,a),'page pointer table receives the exact allocation')
 need(writes[1]['arguments']==(W,ht,rd(80,2)),'ownership table receives the allocated hold handle after pointer publication')
 expected=[((1,),['getw'],False,None),((1,),['getw','alloc','getw','putw','getw','putw'],True,False),((0,),['getw','alloc','getw'],True,True)]
 found=[]
 for p in t['returns']:
  c=dict(p['conditions']);row=(p['values'],names(t,p),c.get(cmp('eq',rd(pt),0)),c.get(cmp('ne',rd(0,1),0)))
  need(row in expected,'every exact page success/existing/failure path')
  found.append(row)
 need(len(found)==3 and all(row in found for row in expected),'all page alternatives retained')
 pr=vm.run(exports['descriptor_page'],{1:('interval',0,65535,'valid_node_id')});old=C.check_page(pr)
 return dict(status='PASS_PAGE_PUBLICATION_COMPOSED_WITH_ALLOCATION',complete_trace=t,full_node_domain_trace=pr,prior_table_ranges=old,
   failed_allocation_never_publishes='All allocation failures have nonzero error; the checked post-allocation error guard reaches no page table write.',
   new_page_zeroed_before_publication=True,existing_page_branch_read_only=True,
   hold_header_preserved_during_pointer_publication='For node<65536 the pointer table word lies in [4096,6144), disjoint from hold header [80,88).',
   inherited_global_premise='A previously published page already has valid live geometry; a newly allocated extent is disjoint from all existing live objects.')

def geometry(vm,exports):
 d=vm.run(exports['dptr']);o=vm.run(exports['object_address']);coverage([d],vm.definitions[exports['dptr']]);coverage([o],vm.definitions[exports['object_address']])
 pageindex=expr('int.shr.checked',N,8);offset=expr('bit.and',N,255)
 table=add(mul(pageindex,8),4096);expected=add(rd(table),mul(offset,672))
 need(len(d['returns'])==1 and d['returns'][0]['values']==(expected,),'exact dptr page and in-page offset formula')
 need(len(d['events'])==1 and d['events'][0]['target'][1]=='getw'and d['events'][0]['arguments']==(W,table),'exact sole page table read')
 slots=rd(16,0,'so_uget');physical=add(add(139264,add(mul(slots,552),144)),expr('bit.and',N,TAG-1));condition=cmp('ge',N,TAG)
 actual={(p['values'],frozenset(p['conditions']))for p in o['returns']}
 wanted={((physical,),frozenset(((condition,True),))),((N,),frozenset(((condition,False),)))}
 need(actual==wanted,'exact physical resolution of tagged and untagged addresses')
 need(all(e['operation']=='call'and e['target'][1]in('so_uget','so_data_base')for e in o['events']),'complete object-address reader effects')
 descriptor_rows=[]
 for k in range(256):
  start=672*k;end=start+672;kind_start=start+40;kind_end=start+48
  need(0<=start<end<=PAGE and start<=kind_start<kind_end<=end,'all descriptor and kind intervals fit in a whole page')
  if k:need(672*(k-1)+672==start,'every neighboring descriptor interval is disjoint')
  descriptor_rows.append(dict(slot=k,descriptor=[start,end],kind=[kind_start,kind_end],page_tail_after_kind=PAGE-kind_end))
 for node in range(65536):
  p=node>>8;k=node&255;need(node==256*p+k and 0<=p<256 and 0<=k<256,'entire finite node domain decomposes without wrap')
  need(4096<=4096+8*p and 4096+8*p+8<=6144 and 6144<=6144+8*p and 6144+8*p+8<=8192,'all page/owner header words remain in disjoint tables')
 need(PAGE==172032 and PAGE%16==0 and TAG+CAP<(1<<64),'whole page extent and tagged no-wrap bound')
 maxend=139264+144+552*65536+CAP
 need(maxend<(1<<64)and 139264+144+552*4>8192,'all owner metadata/address arithmetic is below u64 wrap')
 return dict(status='PASS_EXACT_CALLER_DOMAIN_PAGE_GEOMETRY',dptr_complete_trace=d,object_address_complete_trace=o,
  complete_descriptor_intervals=descriptor_rows,complete_node_ids_checked=65536,
  page_bytes=PAGE,page_table=[4096,6144],owner_table=[6144,8192],maximum_physical_owner_end=maxend,
  remaining_inputs=dict(actual_slots='4 <= S <= 65536',actual_capacity='16 <= P <= 2^30',positive_page_allocation='0 <= q and q+172032 <= P',owner_length='139264+144+552*S+P <= len(owner)',fresh_extent='[q,q+172032) is disjoint from every live allocation'),
  derivation=[
   'The raw returned page is TAG+q. Since q+PAGE<=P<=2^30<TAG, every raw in-page offset stays in the same tagged half and below 2^64.',
   'For each 0<=j<PAGE, object_address(TAG+q+j)=139264+144+552*S+q+j; the complete page lies inside the original data arena.',
   'Each complete descriptor lies within the allocated page. Its eight-byte kind interval is included in the exact successful zero fill.',
   'The page starts at or beyond the complete owner metadata end. Fresh-extent separation supplies disjointness from all pre-existing live pages; this premise is not inferred from buffer bounds alone.',
   'All 65536 node IDs map to the two disjoint 256-word tables. The complete CFG proof establishes that bound at all four actual call sites.'
  ],global_live_extent_invariant_proved=False)
def effects(defs,res,exports,calls,include_callers=True):
 vm=Trace(defs,res)
 primitive_traces={n:vm.run(exports[n],{3:0}if n in('memory_fill','so_fill_range')else None)for n in sorted(C.PRIMITIVES)}
 primitive=C.check_primitives(primitive_traces)
 error=error_contract(vm,exports);cap=capacity(vm,exports,defs,res);alloc=allocation(vm,exports);published=page(vm,exports);shape=geometry(vm,exports)
 callerguards=G.prove(defs,res,exports,calls)if include_callers else None
 return dict(schema='heptatorch.page-allocation-composition.v1',status='PASS_CONDITIONAL_PAGE_ALLOCATION_AND_COMPLETE_CALLER_RANGE',
  exact_primitives=dict(results=primitive,traces=primitive_traces),sticky_error=error,capacity_frame=cap,
  allocation=alloc,page_publication=published,geometry=shape,complete_page_caller_domains=callerguards,
  whole_ssa_type_maps=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
  discharged_local_obligations=['all four descriptor_page caller node bounds','storage_capacity direct mutation frame and success/failure error convention','alloc full zero fill and positive-error failure classification','descriptor_page failure guard and exact successful publication','dptr/object_address page-internal nonwrapping geometry under explicit valid-extent inputs'],
  remaining_global_obligations=['initial and inductively preserved live/free extent separation','published allocator slot/extent contracts composed at each reservation step','outer trial-owner resize, migration, retry and failure rollback','all dynamic edge-array physical layout conditions'],
  native_executed=False,Torch_executed=False,global_owner_invariant_proved=False,global_kind_invariant_proved=False,
  source33_admitted=False,whole_original35_qualified=False,default_runtime_promoted=False,
  original_guard_modified=False,original_guard_4096_steps_and_128_depth_unchanged=True)
def prove(units,runtime,aggregate,manifest):
 need(pin(runtime)['sha256']==C.ACTUAL and pin(aggregate)['sha256']==C.FULL,'exact whole NG sources')
 defs,res,exports,unit_rows,calls=linked(units,manifest);projected=unit_parse(runtime)[0]
 need(len(projected)==3747,'complete projected source population')
 for name,b in projected.items():need(name in exports and defs[exports[name]]==b,'complete projected/compiled definition identity')
 result=effects(defs,res,exports,calls);result.update(whole_runtime=pin(runtime),whole_aggregate=pin(aggregate),manifest=pin(manifest),
   compiled_units=unit_rows,unit_local_definitions=len(defs),all_projected_functions_matched=True)
 return result

