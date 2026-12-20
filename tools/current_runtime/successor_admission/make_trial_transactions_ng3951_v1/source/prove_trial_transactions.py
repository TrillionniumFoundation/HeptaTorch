"""Run actual whole owner-source transaction checks in an independent identity."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial_common as C
import address_word_derivation as E
import allocator_loop_derivation as L
import owner_flow as O
import whole_units as U
import trial_owner_flow as T

def main():
 root,out,paths,before=C.begin();raw=C.read(root/'inputs/basis/units/owners.hepta');unit=U.unit(raw,'owners');signatures={n:U.signature(r)for n,r in dict(unit['externals'],**unit['definitions']).items()};bodies={n:r['raw']for n,r in unit['definitions'].items()}
 make_trial=O.prove(bodies['make_trial']);transaction=T.prove(bodies['step_impl'],signatures)
 q=T.resource('readbuf','request');o=T.resource('mutbuf','output');old=T.resource('buffer','original');outer=T.segment(bodies['tensor_step'],[q,o,old],signatures);E.need(len(outer['paths'])==3,'all complete outer tensor transaction paths')
 for p in outer['paths']:
  calls=[e for e in p['events']if e.get('callee')=='step_impl'];allocations=[e for e in p['events']if e['op']=='buffer.try_new'];drops=[e for e in p['events']if e['op']=='owner.drop']
  if not allocations:T.same(p['values'][0],old);E.need(not calls and not drops,'short reply retains owner without allocation');continue
  E.need(len(allocations)==len(drops)==1,'one scratch allocation and matching drop');scratch,ok=allocations[0]['results'];T.same(allocations[0]['arguments'][0],E.constant(5056,'usize'));T.same(drops[0]['arguments'][0],scratch);T.has_guard(p,ok,bool(calls))
  if calls:
   E.need(len(calls)==1,'one delegated inner transaction');call=calls[0];T.same(call['arguments'][0],q);T.same(call['arguments'][1],o);T.same(call['arguments'][2],old);E.need(call['arguments'][3].term[3]==scratch.term,'scratch loan passed to actual inner transaction');T.same(p['values'][0],call['results'][0]);T.same(p['values'][1],call['results'][1])
  else:T.same(p['values'][0],old);err=T.event(p,'reply_error');T.same(err['arguments'][1],E.constant(3))
 sites={(b,i)for b,(_,lines)in O.parse(bodies['tensor_step'])[4].items()for i in range(len(lines))};E.need(set(map(tuple,outer['visited']))==sites,'whole tensor_step instruction coverage')
 proof=dict(schema='heptatorch.actual-trial-owner-transactions.v1',source_unit=C.pin(raw),whole_functions={n:dict(pin=C.pin(bodies[n]),source=bodies[n].decode())for n in('make_trial','step_impl','tensor_step')},make_trial=L.payload(make_trial),step_impl=L.payload(transaction),tensor_step=L.payload(outer),status='PASS_COMPLETE_OWNER_ROUTING_CONDITIONAL_CONTENTS',normal_returns_and_retry_boundaries_only=True,unknown_callee_effects_omitted=False,header_readonly_not_assumed_for_contents=True,all_error_results_rollback=False,all_owner_contents_preserved=False,descriptor_pairing_proved=False,capacity_admission_proved=False,source33_admitted=False)
 b=C.enc(proof);C.put(out/'proof.json',b);C.finish(out,paths,before,dict(status=proof['status'],proof=C.pin(b),step_impl_admission_paths=len(transaction['admission']),step_impl_attempt_paths=len(transaction['outcomes']),tensor_step_paths=len(outer['paths']),all_error_results_rollback=False,descriptor_pairing_proved=False,capacity_admission_proved=False,source33_admitted=False))
if __name__=='__main__':main()
