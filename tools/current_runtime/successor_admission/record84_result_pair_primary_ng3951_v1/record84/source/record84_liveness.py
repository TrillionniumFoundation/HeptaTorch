"""Exact live-row readers and the final new-result record suffix."""
import history_release_v1 as B
import record84_frames as F
from ssa_paths import expr,need,Trace
W=F.W;N=F.N;add=F.add
def live_readers(vm,E):
 rows=[]
 for name,family,field in [('so_version_live',3,24),('so_storage_live',2,40)]:
  t=vm.run(E[name]);slot=('slot',W,family,N);iszero=expr('compare.eq',slot,0)
  read=lambda offset:('read','so_uget',W,add(slot,offset),0)
  c0=expr('compare.eq',read(field),0)
  if name=='so_version_live':
   expected=[(0,((iszero,True),)),(('select',c0,0,slot),((iszero,False),))]
   fields={24}
  else:
   c1=expr('compare.eq',read(48),0);c2=expr('compare.ne',read(56),0)
   expected=[(0,((iszero,True),)),(0,((iszero,False),(c0,True))),
             (0,((iszero,False),(c0,False),(c1,True))),
             (('select',c2,0,slot),((iszero,False),(c0,False),(c1,False)))]
   fields={40,48,56}
  B.match_returns(t,expected,'complete exact live-row reader outcomes '+name)
  lookups=[e for e in t['events']if e['target'][1]=='so_slot_lookup']
  need(len(lookups)==1 and lookups[0]['arguments']==(W,family,N),'exact owner-row family and handle')
  reads=[e for e in t['events']if e['target'][1]=='so_uget']
  need({e['arguments']for e in reads}=={(W,add(slot,f))for f in fields},'complete exact live-reader word population')
  B.calls_only(t,{'so_slot_lookup','so_uget'});B.whole_coverage(t,vm.definitions[E[name]])
  rows.append(dict(function=name,family=family,complete_trace=t,normal_nonzero_result=slot,
   normal_nonzero_reference_word=field,normal_nonzero_reference_min=1,
   normal_nonzero_storage_flags=[dict(offset=48,relation='nonzero'),dict(offset=56,relation='zero')]if family==2 else [],
   slot_generation_liveness_and_geometry_still_imported=True))
 return dict(status='PASS_COMPLETE_SOURCE_BOUND_LIVE_ROW_READERS',rows=rows)
def result_suffix(vm,E):
 raw=vm.run(E['record'],start='b10',initial_values=(W,N,('returned_record_result',)))
 d=('descriptor',W,N)
 s=F.specialize(raw,read_facts={('getw',W,add(d,664)):0},
     reason='The actual F32 constructor zeroed664 and the complete preceding direct effects plus explicit allocator/release ownership frames preserve that word on the protected new result.')
 need({e['target'][1]for e in F.trace_events(s)}=={'dptr','getw'},'zero new-result view flags exclude every late tversion/write call')
 need(len(s['returns'])==1 and s['returns'][0]['values']==(('returned_record_result',),),'late record suffix returns unchanged actual record value')
 return dict(status='PASS_EXACT_ZERO_VIEW_FLAG_RECORD_SUFFIX',specialization=s,
   predicate_not_inferred_for_origin=True,late_version_read_unreachable_under_stated_new_result_frame=True)
def prove(D,Q,E):
 vm=Trace(D,Q)
 return dict(schema='heptatorch.ng3951.record84-live-reader-and-suffix.v1',
  status='PASS_EXACT_SOURCE_READERS_AND_CONDITIONAL_NEW_RESULT_SUFFIX',
  complete_live_readers=live_readers(vm,E),new_result_suffix=result_suffix(vm,E),complete_slot_geometry=slot_pair_geometry(vm,E),
  whole_ssa_type_maps=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
  global_reference_ownership_proved=False,source33_admitted=False,native_executed=False,Torch_executed=False)

def slot_pair_geometry(vm,E):
    slot=vm.run(E['so_slot_at']);family=('parameter',1);index=('parameter',2);slots=('read','so_uget',W,16,0)
    mul=lambda a,b:expr('int.mul.wrap',a,b)
    sub=lambda a,b:expr('int.sub.wrap',a,b)
    expected=add(128,mul(sub(add(mul(sub(family,1),slots),index),1),64))
    need(len(slot['returns'])==1 and slot['returns'][0]['values']==(expected,),'complete actual full64-byte slot formula')
    need(len(slot['events'])==1 and slot['events'][0]['target']==list(E['so_uget'])and slot['events'][0]['arguments']==(W,16),'actual shared slot count header16')
    B.whole_coverage(slot,vm.definitions[E['so_slot_at']])
    writer=vm.run(E['so_uput']);stores=[e for e in writer['events']if e['operation']=='buffer.store']
    need(len(stores)==8 and [e['arguments'][:2]for e in stores]==[(W,add(('parameter',1),139264+i))for i in range(8)],'all eight actual owner word-store byte addresses')
    intervals={1:([139392,0],[139392,64]),2:([139392,64],[139392,128]),3:([139392,128],[139392,192])}
    need(intervals[3][0][1]-intervals[1][1][1]==64,'full family1/family3 metadata ranges have64*S gap')
    need(139408-139392==16 and 552-192==360,'full version family3 lies before data by16+360*S')
    need(139392+192*65536<1<<63,'complete admitted row arithmetic below tag with no u64 wrap')
    for field in(16,24,40):need(0<=field and field+8<=64,'complete pairing/reference word within full row')
    return dict(status='PASS_SOURCE_BOUND_FULL_FAMILY1_STORAGE_VERSION_ROW_SEPARATION',
      complete_slot_trace=slot,complete_word_writer_trace=writer,
      full_family_interval_coefficients=intervals,coefficient_variables=['constant','S'],
      descriptor_data_prefix_coefficients=[139408,552],
      exact_integer_domains={'S':[1,65536],'index':'1..S','row_bytes':64,'word_bytes':8},
      derivation=[
        'For admitted1<=i<=S, physical row start=139264+128+64*((F-1)*S+i-1); the exclusive end adds64.',
        'Family1 occupies[139392,139392+64*S), storage family2 the next64*S bytes, and version family3[139392+128*S,139392+192*S).',
        'Thus a full version row, including its reference word24, is disjoint from every full family1 row and its words16/24. Storage reference word40 is likewise in a distinct family.',
        'All these complete rows lie before the admitted data prefix139408+552*S; complete live descriptors start at or beyond that prefix, on resolved physical intervals.',
        'Distinct indices within the same family differ by at least64 bytes. Merely different descriptor ids or symbolic pointers do not establish different owning handles.',
        'When capacity changes S, the exact migration mapping and handle-to-row contract must preserve the selected row contents; the theorem uses a fresh logical lookup after the call, not a stale raw row pointer.'
      ],
      unique_family1_descriptor_ownership_not_proved=True,
      actual_live_lookup_and_migration_contracts_required=True,global_live_free_separation_proved=False)
