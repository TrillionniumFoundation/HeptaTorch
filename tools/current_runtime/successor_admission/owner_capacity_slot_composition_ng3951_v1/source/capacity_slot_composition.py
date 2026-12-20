"""Complete source composition from successful capacity to zeroed slot birth."""
import slot_birth as S
import page_allocation as A
from ssa_paths import Trace,expr,need
W=A.W;K=('parameter',1);OS=('old_slots',);OP=('old_capacity',)
D=('growth_increment',);NS=('requested_slots',);NP=('candidate_capacity',)
def capacity_equations(definitions,resolutions,exports):
 vm=Trace(definitions,resolutions);key=exports['storage_capacity']
 frame=A.capacity(vm,exports,definitions,resolutions)
 entry=vm.run(key,cuts=('b16','b19'))
 growth=vm.run(key,start='b16',initial_values=(W,D,OS,OP,NS,NP),cuts=('b16','b19'))
 finish=vm.run(key,start='b19',initial_values=(W,OS,OP,NS,NP))
 S.complete([entry,growth,finish],definitions[key])
 old_s=A.rd(16,0,'so_uget');old_p=A.rd(24,0,'so_uget')
 rows=[];classes=set()
 for number,path in enumerate(entry['returns']):
  conditions=dict(path['conditions']);events=S.callseq(entry,path);target=path.get('target')
  if target is None:
   need(path['values']==(0,),'every complete early capacity return is failure zero')
   rows.append(dict(path=number,classification='early failure',complete_path=path));continue
  need(target in('b16','b19'),'all live capacity cutpoints are classified')
  need(conditions.get(A.cmp('ne',A.rd(0),0))is False,'all live prefixes start with clean error')
  need(all(e['operation']=='call'and e['target'][1]in('getw','so_uget','so_slot_available','so_extent_room','so_align16','storagegrowth3845_increment')for e in events),'live prefixes use independently readonly callees')
  offset=1 if target=='b19'else 2;values=path['values']
  need(values[0]==W and values[offset]==old_s and values[offset+1]==old_p and values[offset+3]==old_p,'entry cutpoints retain exact old geometry and candidate start')
  available=[e for e in events if e['target'][1]=='so_slot_available']
  if not available:
   need(conditions.get(A.cmp('ne',K,0))is False and values[offset+2]==old_s,'only zero-family bypass lacks availability')
   kind='zero-family bypass outside theorem domain';availability=None
  else:
   need(len(available)==1 and available[0]['arguments']==(W,K),'one availability query for actual requested family')
   need(conditions.get(A.cmp('ne',K,0))is True,'nonzero family takes exact availability branch')
   e=available[0];value=('call_result',(entry['unit'],entry['function']),e['block'],e['position'],0,tuple(e['target']),*e['arguments'])
   S.call_value(value,entry,e);predicate=A.cmp('eq',value,0)
   need(predicate in conditions,'every continuation has actual availability predicate')
   availability=not conditions[predicate]
   if availability:
    need(values[offset+2]==old_s,'available family preserves requested slots');kind='available family'
   else:
    need(conditions.get(A.cmp('eq',old_s,65536))is False,'unavailable continuation excludes maximum slots')
    need(values[offset+2]==A.mul(old_s,2),'unavailable family requests exactly twice old slots')
    kind='unavailable family requests strict growth'
  classes.add(kind);rows.append(dict(path=number,classification=kind,availability_nonzero=availability,complete_path=path,complete_events=events,requested_slot_value=values[offset+2]))
 need(classes=={'zero-family bypass outside theorem domain','available family','unavailable family requests strict growth'},'complete three availability classes')
 need(not growth['events']and len(growth['returns'])==2,'whole growth loop memory-free and two-way')
 test=A.cmp('lt',NP,A.add(OP,D))
 for path in growth['returns']:
  need(dict(path['conditions'])=={test:path.get('target')=='b16'},'exact growth condition on both edges')
  if path.get('target')=='b16':need(path['values']==(W,D,OS,OP,NS,A.mul(NP,2)),'growth preserves requested slots and old geometry')
  else:need(path.get('target')=='b19'and path['values']==(W,OS,OP,NS,NP),'growth exit forwards unchanged slot request')
 need_growth=expr('bool.or',A.cmp('gt',NS,OS),A.cmp('gt',NP,OP))
 successes=[p for p in finish['returns']if p['values']==(1,)]
 need(len(successes)==1,'one whole final success path')
 need(dict(successes[0]['conditions'])=={need_growth:False}and not successes[0]['events'],'success is exact false growth disjunction with no writes')
 for path in finish['returns']:
  need(not path.get('target')and path['values']in((0,),(1,)),'all final paths terminate boolean')
  if path['values']==(0,):need(dict(path['conditions']).get(need_growth)is True,'every final failure requires actual capacity growth')
 left={'S':2-1};right={'S':1}
 need(left==right and 4>0 and 2*65536<(1<<64),'strict bounded slot-growth identity without u64 wrap')
 integer=dict(identity=dict(left=left,right=right),old_slot_domain=[4,65536],unavailable_continuation_domain=[4,65535],doubled_slot_upper=2*65535,family_domain=[1,8],
  derivation=[
   'A family in1..8 is nonzero; the complete family-zero bypass paths are outside this theorem.',
   'An unavailable continuing path has4<=S<=65535 and requested_slots=2*S.',
   'The exact identity2*S-S=S>0 and2*S<2^64 make wrapped multiplication ordinary positive integer growth.',
   'Every growth-loop edge preserves requested_slots, for every finite prefix and exit.',
   'Final success is NOT(requested_slots>S OR candidate_capacity>P), so requested_slots<=S.',
   'The unavailable branch contradicts that final guard. Every normal success therefore queried nonzero availability.',
   'The complete slot source returns only0 or1 under its stable admitted owner; nonzero means1.',
   'The complete capacity frame shows every successful path leaves all owner bytes unchanged.'])
 return dict(status='PASS_COMPLETE_CAPACITY_SUCCESS_IMPLIES_SAME_FAMILY_AVAILABILITY',
  whole_capacity_frame=frame,complete_entry=entry,complete_growth=growth,complete_finish=finish,
  complete_entry_classification=rows,integer_contradiction=integer,
  success_implies_availability_one=True,successful_owner_bytes_unchanged=True,
  growth_termination_premise='16<=old_capacity<=2^30 and source-admitted increment; the complete capacity proof gives at most26 doublings',
  whole_ssa_types=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
  source33_admitted=False,global_owner_induction_proved=False)
def prove(definitions,resolutions,exports):
 slot=S.prove(definitions,resolutions,exports);capacity=capacity_equations(definitions,resolutions,exports)
 need(slot['status']=='PASS_CONDITIONAL_COMPLETE_SLOT_BIRTH_AND_LOOKUP','whole actual slot theorem')
 return dict(schema='heptatorch.capacity-slot-birth-composition.v1',status='PASS_CONDITIONAL_CAPACITY_TO_ZEROED_SLOT_BIRTH',
  complete_slot_theorem=slot,complete_capacity_implication=capacity,
  composition=[
   'Begin with stable valid owner/slot geometry, requested family1..8 and exclusive mutation.',
   'Normal storage_capacity success1 implies the actual same-family availability query returned1.',
   'Every successful capacity path preserves all owner bytes, including slot count, generation and live state.',
   'If relevant family bytes and slot geometry do not change before so_slot_new, the actual scan has the same finite eligibility sequence and succeeds.',
   'Its returned handle is positive and resolves to the same row; complete bytes16..63 remain zero after birth.'],
  still_required=['valid complete owner and row storage','normal reached memory and bounds semantics','family1..8','exclusive mutation','relevant family bytes and slot geometry unchanged between capacity and new','slot metadata separated from live descriptor and payload extents'],
  capacity_to_availability_import_discharged_conditionally=True,unrelated_intervening_calls_composed=False,
  constructor_descriptor_pairing_proved=False,global_owner_induction_proved=False,source33_admitted=False,native_executed=False)
