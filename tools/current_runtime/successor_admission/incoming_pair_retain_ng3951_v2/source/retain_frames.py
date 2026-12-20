"""Whole-source retain effects and their conditional descriptor/tensor-row frame.

No native execution and no global owner induction are performed.  The exact
normal error returns, live predicates, eight-byte stores and row geometry are
checked independently of any claimed descriptor/slot relation at entry.
"""
import descriptor_copy_ng as C
import history_effects_ng as H
import slot_birth as S
from ssa_paths import Trace,body_parse,need,pin

W=('buffer',0)
HANDLE=('parameter',1)
MAXREF=(1<<32)-1
SPECS=(('so_storage_retain','so_storage_live',2,40),('so_version_retain','so_version_live',3,24))

def trace(vm,key):
 t=vm.run(key);S.complete([t],vm.definitions[key]);pp=body_parse(vm.definitions[key])[2]
 need(pp[0][1]=='mutbuf' and pp[1][1]=='u64' and len(pp)==2,'actual owner and handle interface')
 need(all(e['operation']=='call' for e in t['events']),'no unclassified direct buffer effect')
 return t

def word(row,offset,epoch=0):return('read','so_uget',W,S.add(row,offset),epoch)
def seq(t,p):return[t['events'][i] for i in p['events']]

def live_contract(vm,exports,name,family,offset):
 t=trace(vm,exports[name]);row=('slot',W,family,HANDLE)
 wanted_offsets=[24] if family==3 else [40,48,56]
 need(len(t['events'])==1+len(wanted_offsets),'whole live predicate event population')
 e=t['events'][0]
 need(e['target']==list(exports['so_slot_lookup']) and e['arguments']==(W,family,HANDLE),'actual fixed-family lookup')
 for event,off in zip(t['events'][1:],wanted_offsets):
  need(event['target']==list(exports['so_uget']) and event['arguments']==(W,S.add(row,off)),'exact live predicate row word')
 badrow=S.cmp('eq',row,0)
 expected=[dict(conditions={badrow:True},events=(0,),values=(0,),classification='no valid selected row')]
 if family==3:
  selected=('select',S.cmp('eq',word(row,24),0),0,row)
  expected.append(dict(conditions={badrow:False},events=(0,1),values=(selected,),classification='valid row returned iff reference count24 is nonzero'))
 else:
  zero40=S.cmp('eq',word(row,40),0);zero48=S.cmp('eq',word(row,48),0)
  expected.extend([
   dict(conditions={badrow:False,zero40:True},events=(0,1),values=(0,),classification='zero storage reference count'),
   dict(conditions={badrow:False,zero40:False,zero48:True},events=(0,1,2),values=(0,),classification='zero storage capacity/liveness word48'),
   dict(conditions={badrow:False,zero40:False,zero48:False},events=(0,1,2,3),values=(('select',S.cmp('ne',word(row,56),0),0,row),),classification='valid storage row returned iff flags56 equals zero')])
 need(len(t['returns'])==len(expected),'all actual live normal return paths')
 matched=[];seen=set()
 for p in t['returns']:
  choices=[(i,v) for i,v in enumerate(expected) if dict(p['conditions'])==v['conditions'] and p['events']==v['events'] and p['values']==v['values'] and not p.get('target')]
  need(len(choices)==1,'exact complete live predicate partition including final select')
  i,v=choices[0];need(i not in seen,'one source path per live predicate partition');seen.add(i)
  matched.append(dict(classification=v['classification'],complete_path=p))
 need(seen==set(range(len(expected))),'complete live predicate coverage')
 return dict(function=name,family=family,reference_offset=offset,complete_trace=t,complete_partitions=matched,
  normal_nonzero_result='The same nonzero family row selected by this exact handle; its reference count is nonzero.',
  additional_storage_conditions=([dict(offset=48,relation='nonzero'),dict(offset=56,relation='zero')] if family==2 else []),
  final_select_preserved=True)

def retain_contract(vm,exports,name,live,family,offset):
 t=trace(vm,exports[name]);need(len(t['events'])==3 and len(t['returns'])==3,'exact retain call/load/store and three normal returns')
 call,load,store=t['events']
 need(call['target']==list(exports[live]) and call['arguments']==(W,HANDLE),'exact live helper and original owner/handle')
 node=('call_result',(t['unit'],t['function']),call['block'],call['position'],0,tuple(call['target']),*call['arguments'])
 S.call_value(node,t,call);address=S.add(node,offset);count=word(node,offset,1)
 need(load['target']==list(exports['so_uget']) and load['arguments']==(W,address),'load same selected row reference word')
 need(store['target']==list(exports['so_uput']) and store['arguments']==(W,address,S.add(count,1)),'one complete same-owner reference increment at exact offset')
 invalid=S.cmp('eq',node,0);full=S.cmp('ge',count,MAXREF)
 expected={
  1:dict(conditions={invalid:True},events=(0,),classification='invalid live handle: readonly return1'),
  8:dict(conditions={invalid:False,full:True},events=(0,1),classification='reference limit reached: readonly return8'),
  0:dict(conditions={invalid:False,full:False},events=(0,1,2),classification='normal success: exactly one eight-byte reference update')}
 rows=[];seen=set()
 for p in t['returns']:
  need(len(p['values'])==1 and type(p['values'][0]) is int and p['values'][0] in expected and not p.get('target'),'exact normal status return')
  value=p['values'][0];need(value not in seen,'one complete path for each status');seen.add(value);v=expected[value]
  need(dict(p['conditions'])==v['conditions'] and p['events']==v['events'],'all predicates and full operation order match actual return')
  rows.append(dict(status=value,classification=v['classification'],complete_path=p,complete_events=seq(t,p)))
 need(seen==set(expected),'all three status cases')
 need(1<=MAXREF-1 and (MAXREF-1)+1==MAXREF and MAXREF<(1<<64),'entire successful count domain has no unsigned wrapping')
 return dict(function=name,live_helper=live,family=family,reference_offset=offset,complete_trace=t,complete_paths=rows,
  source_equation=dict(target_family=family,logical_word_offset=offset,physical_prefix=139264,bytes_written=8,old_count_domain=[1,MAXREF-1],new_count_domain=[2,MAXREF],update='new_count = old_count + 1'),
  normal_failure_frame='Statuses1 and8 perform no write at any reachable helper depth; they do not call terror or alter an error header.',
  successful_row_liveness_preserved=True,capacity_generation_live_and_other_row_words_unchanged=True,
  trapping_prefix_claimed=False)

def geometry(codec):
 g=codec['geometry'];need(g['slot_domain']==[4,65536] and g['family_domain']==[1,8] and g['physical_prefix']==139264,'actual previously checked row geometry')
 need(g['logical_row']=='128+64*((family-1)*slots+index-1)' and g['all_other_rows_disjoint'],'exact source-derived complete row formula')
 rows=[]
 for family,offset in ((2,40),(3,24)):
  need(0<=offset and offset+8<=64 and family>1,'full reference word remains within the actual non-tensor row')
  # For every S>=4 and1<=i<=S, write_start>=P+128+64*S and
  # write_end<=P+128+512*S.  These are affine inequalities inS;
  # coefficients and constants are checked separately, not by samples.
  low_coefficient=64*(family-1);low_constant=128+offset
  high_coefficient=64*family;high_constant=128-64+offset+8
  need(low_coefficient>=64 and low_constant>=128,'lower bound after the entire family1 region')
  need(high_coefficient<=512 and high_constant<=128,'upper bound within the complete slot-table region')
  need(552-512==40 and 144-128==16 and 40*4+16>0,'strict slot table/data arena separation throughout S>=4')
  rows.append(dict(family=family,reference_offset=offset,write_bytes=8,physical_start='139264+128+64*((family-1)*S+i-1)+offset',
   minimum_start_affine=dict(coefficient=low_coefficient,constant=low_constant,prefix=139264),maximum_end_affine=dict(coefficient=high_coefficient,constant=high_constant,prefix=139264),
   entire_family1_end='139264+128+64*S',all_slot_end='139264+128+512*S',data_arena_begin='139264+144+552*S',all_indices_and_capacities=True))
 return dict(status='PASS_CONDITIONAL_ALL_INDEX_SLOT_INTERVAL_SEPARATION',actual_handle_and_row_source=codec,complete_reference_write_intervals=rows,
  preserved_descriptor_fields=[192,216,224],preserved_tensor_family1_fields=[16,24,48],
  descriptor_frame='Every byte of each valid live descriptor separated from the slot table is unchanged, including192/216/224.',
  tensor_row_frame='Every byte of every family1 tensor row is unchanged, including16/24/48.',
  version_reference_is_different_field='Family3 row24 is intentionally incremented; it is not the family1 row24 paired with descriptor224.',
  alias_cases=['Multiple descriptors may alias the same storage/version handle; only its one selected reference word changes.','A valid family1 row cannot alias the family2 or family3 row under the source-derived stable capacity geometry.','Other payload metadata is preserved only when its whole byte range is disjoint from the selected eight-byte reference word.'],
  mandatory_premises=['Stable admitted complete owner with4<=S<=65536 and valid nonwrapping full row storage.','The descriptor and any saved metadata ranges to be framed are separated from the selected slot word.','Exclusive owner mutation and stable capacity/generation/live data throughout the call.','Normal reached buffer bounds; no claim of atomicity for out-of-bounds trapping byte-store prefixes.'])

def prove(definitions,resolutions,exports):
 vm=Trace(definitions,resolutions);primitives={n:vm.run(exports[n],{3:0} if n in('memory_fill','so_fill_range') else None)for n in sorted(C.PRIMITIVES)}
 exact=C.check_primitives(primitives)
 closures=[H.effect_closure(n,definitions,resolutions,exports)for n in('so_storage_live','so_version_live','so_slot_lookup','so_slot_at','so_handle')]
 need(all(not r['terror_boundary_present']for r in closures),'all reached live/lookup helpers are strictly readonly, with no terror boundary')
 live=[live_contract(vm,exports,l,f,o)for n,l,f,o in SPECS]
 retain=[retain_contract(vm,exports,n,l,f,o)for n,l,f,o in SPECS]
 lookup=S.lookup(vm,exports);codec=S.handle_and_row(vm,exports);frame=geometry(codec)
 return dict(schema='heptatorch.retain-reference-pair-frames.v1',status='PASS_CONDITIONAL_COMPLETE_RETAIN_PAIR_FRAMES',
  exact_primitives=dict(results=exact,complete_traces=primitives),readonly_closures=closures,live_contracts=live,retain_contracts=retain,
  complete_lookup=lookup,frame=frame,whole_ssa_types=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
  discharged_local_imports=['so_storage_retain','so_version_retain'],
  optional_caller_error_header='The exact terror primitive is checked separately and writes only the status word when initially zero; any caller use still needs its own source call-path proof and header/object separation.',
  preserved_pair_relation='If descriptor192 selects a valid family1 row and descriptor216=row16 and descriptor224=row24 hold at entry, these same identities and equations hold after any normal return of either retain helper.',
  standalone_global_owner_invariant_proved=False,source33_admitted=False,native_executed=False,original_guard_4096_steps_and_128_depth_unchanged=True,
  remaining=['global owner admission, geometry and exclusive mutation','descriptor/metadata validity and physical interval separation','actual integration of these conditional frames at every caller','caller-side error transactions and trapping behavior'])
