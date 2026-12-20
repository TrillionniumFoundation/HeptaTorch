"""Whole-source semantic mutation controls; originals are never edited."""
import sys,json,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial_common as C
import whole_units as U
import trial_owner_flow as T
import semantic_error_selection as S
import semantic_error_propagation as P
import capacity_error_status as K
import object_address_conditions as O
import address_word_derivation as E
import allocator_loop_derivation as L

def main():
 root,out,paths,before=C.begin();b=C.parse(C.read(root/'inputs/basis/runtime.hepta'));owner=U.unit(C.read(root/'inputs/basis/units/owners.hepta'),'owners');sig={n:U.signature(r)for n,r in dict(owner['externals'],**owner['definitions']).items()};step=owner['definitions']['step_impl']['raw'];rows=[]
 def run(label,domain,name,old,new):
  original=step if domain=='owner'else b[name];assert original.count(old.encode())==1,(label,'exact one mutation location');changed=original.replace(old.encode(),new.encode());assert changed!=original
  if domain=='owner':T.validate(changed,sig);fn=lambda:T.prove(changed,sig)
  else:
   modified=dict(b);modified[name]=changed
   if domain=='selector':
    names=set(O.FUNCTIONS)|{'getr','native_targeted_grad_error_single_request','native_targeted_grad_commit_error','native_targeted_grad_error_eligible','native_targeted_grad_error_clear_reply','native_softmin_protocol_reply'};selected={n:modified[n]for n in names};fn=lambda:S.prove(selected)
   elif domain=='propagation':fn=lambda:P.prove(modified)
   elif domain=='capacity':fn=lambda:K.prove(modified)
   else:raise ValueError('unknown control domain')
  rejected=False
  try:fn()
  except ValueError as error:rejected=True;message=str(error)
  assert rejected,('semantic source change unexpectedly accepted',label)
  rows.append(dict(label=label,domain=domain,function=name,original=C.pin(original),mutated=C.pin(changed),full_mutated_source=changed.decode(),old=old,new=new,status='PASS_MUTATION_REJECTED',actual_rejection=message))
 for label,old,new in[
  ('failed_drops_original','  _ = owner.drop(trialf)\n','  _ = owner.drop(originalf)\n'),
  ('failed_leaks_trial','  _ = owner.drop(trialf)\n',''),
  ('retry_uses_unsigned_minimum','more_slots11:bool = compare.gt(hs11,slots11)','more_slots11:bool = compare.lt(hs11,slots11)'),
  ('retry_swaps_selection_arms','ns11:u64 = select(more_slots11,hs11,slots11)','ns11:u64 = select(more_slots11,slots11,hs11)'),
  ('semantic_select_guard_reversed','semantic_selected:bool = compare.ne(semantic_status,semantic_zero)','semantic_selected:bool = compare.eq(semantic_status,semantic_zero)'),
  ('missing_trial_loan_end','  _ = loan.end(m8)\n',''),
  ('entry_mutates_original_owner','m8:mutbuf = borrow.mut(trial8)','m8:mutbuf = borrow.mut(original8)'),
  ('retry_wrong_error_code','space10:u64 = const() {"value":3}','space10:u64 = const() {"value":6}'),
  ('swapped_requested_capacities','call(st7,slots7,pool7) {"function":"make_trial"}','call(st7,pool7,slots7) {"function":"make_trial"}')]:run(label,'owner','step_impl',old,new)
 for label,name,old,new in[
  ('allocation_error_wrongly_selected','native_targeted_grad_commit_error','v17:u64 = const() {"value":6}','v17:u64 = const() {"value":3}'),
  ('nonzero_reply_status_wrongly_selected','native_targeted_grad_commit_error','v39:u64 = const() {"value":0}','v39:u64 = const() {"value":1}'),
  ('request_length_changed','native_targeted_grad_error_single_request','v2:usize = const() {"value":96}','v2:usize = const() {"value":95}'),
  ('producer_accepts_allocation_error','native_targeted_grad_error_eligible','v13:u64 = const() {"value":10}','v13:u64 = const() {"value":3}'),
  ('marker_reset_not_zero','native_targeted_grad_error_clear_reply','v6:u64 = const() {"value":0}','v6:u64 = const() {"value":1}'),
  ('error_preserves_reply_marker','native_softmin_protocol_reply','actual_value:u64 = select(failed,zero,value)','actual_value:u64 = select(failed,value,zero)')]:run(label,'selector',name,old,new)
 for label,name,old,new in[
  ('materialize_returns_unrelated_node','native_targeted_grad_materialize','  ret(v72)\n','  ret(v71)\n'),
  ('failure_suffix_clears_error','publish_tensor','  v49:u64 = const() {"value":0}\n  ret(v49)\n','  v49:u64 = const() {"value":0}\n  erased:u64 = call(v39,v49,v49) {"function":"putw"}\n  ret(v49)\n'),
  ('cleanup_returns_unrelated_counter','native_targeted_grad_execute','  ret(v1350)\n','  ret(v1352)\n')]:run(label,'propagation',name,old,new)
 for label,name,old,new in[
  ('capacity_wrong_failure_code','storage_capacity','v68:u64 = const() {"value":3}','v68:u64 = const() {"value":6}'),
  ('hint_store_aliases_error_word','storage_capacity','v200:u64 = const() {"value":48}','v200:u64 = const() {"value":0}'),
  ('unknown_write_in_readonly_room','so_extent_room','block b1(v4:mutbuf)\n','block b1(v4:mutbuf)\n  changed_at:usize = const() {"value":0}\n  changed_value:u8 = const() {"value":0}\n  _ = buffer.store(v4,changed_at,changed_value)\n')]:run(label,'capacity',name,old,new)
 # Guard against the earlier class of analyzer error that assumed argument0
 # was the destination of every helper. This is a generic analyzer control.
 memory=L.Memory();first=E.variable('readonly_first','readbuf');second=E.variable('mutable_second','mutbuf');effects=P.Effects(forced_zero=['second_argument_writer']);returned=effects('second_argument_writer',(first,second),memory);assert L.same(returned,E.constant(0))and len(memory.writes)==1 and memory.writes[0]['owner']==second and memory.writes[0]['payload'][-1]==1
 effect_control=dict(status='PASS_SECOND_MUTABLE_ARGUMENT_EFFECT_RETAINED',complete_effect_log=L.payload(memory.writes),first_argument_type='readbuf',second_argument_type='mutbuf')
 result=dict(schema='heptatorch.trial-source-semantic-controls.v1',status='PASS_COMPLETE_SOURCE_MUTATION_CONTROLS',mutations=rows,mutation_count=len(rows),unknown_effect_control=effect_control,no_original_source_modified=True,no_native_or_historical_qualification=True,source33_admitted=False);raw=C.enc(result);C.put(out/'proof.json',raw);C.finish(out,paths,before,dict(status=result['status'],proof=C.pin(raw),mutation_controls=len(rows),all_mutations_rejected=True,unknown_mutbuf_destination_control=True,source33_admitted=False))
if __name__=='__main__':main()
