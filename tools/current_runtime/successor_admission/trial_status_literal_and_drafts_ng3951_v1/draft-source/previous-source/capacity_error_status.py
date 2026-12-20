"""Complete normal-return status contract of storage_capacity.

This proves error-code effects without asserting loop termination, capacity
admission of every hint, or zero status at an enclosing call site.
"""
import copy
import address_word_derivation as E
import allocator_loop_derivation as L
import owner_flow as O
import semantic_error_selection as S
import semantic_error_propagation as P
C=E.constant
def terror(bodies,sig):
 state=E.variable('state','mutbuf');code=E.variable('error_code');status=E.variable('initial_status');memory=[(state,C(0),status)];r=L.segment(bodies['terror'],[state,code],sig,S.delegate,initial=memory);expected=[]
 for zero in(True,False):
  spec=S.Spec();spec.memory=L.Memory(memory);prior=spec.call('getw',state,C(0));spec.branch(E.compare('eq',prior,C(0)),zero)
  if zero:spec.call('putw',state,C(0),code)
  expected.append(spec.end(C(0)))
 L.match(r,expected,'complete sticky-error source contract');return L.payload(r)
class CapacityEffects(P.Effects):
 def __call__(self,name,args,memory):
  if name=='terror':
   state,code=args;prior=memory.read(state,C(0));E.need(E.is_constant(prior),'only an explicitly known initial status may instantiate sticky-error summary')
   if prior.term[1]==0:memory.write(state,C(0),C(8),('little-endian-word',code.term),'terror')
   return C(0)
  E.need(name in self.readonly or name in('getw','so_uget','putw'),'no capacity callee effect is left unknown');return super().__call__(name,args,memory)
def prove(bodies):
 sig=S.signatures(bodies);read=P.readonly(bodies,['getw','so_uget','so_slot_available','so_extent_room','so_align16','storagegrowth3845_increment']);sticky=terror(bodies,sig);state=E.variable('state','mutbuf');raw=bodies['storage_capacity'];effects=CapacityEffects(read['functions']);request_args=[state,E.variable('slot_family'),E.variable('allocation_bytes')];old=E.variable('prior_error')
 head=L.segment(raw,request_args,sig,effects,cuts=('b1','b2'),initial=[(state,C(0),old)]);E.need(len(head['paths'])==2,'whole status-admission partition')
 for path in head['paths']:
  E.need(path['kind']=='cut'and path['target']in('b1','b2')and not path['writes'],'status check has no writes');truth=path['target']=='b1';E.need(path['guards']==[(E.compare('ne',old,C(0)).term,truth)],'actual nonzero-sticky early-return guard')
 early=L.segment(raw,[state],sig,effects,start='b1');E.need(len(early['paths'])==1 and early['paths'][0]['kind']=='return'and L.same(early['paths'][0]['value'],C(0))and not early['paths'][0]['writes']and not early['paths'][0]['events'],'preexisting nonzero status is left untouched')
 initial=L.segment(raw,request_args,sig,effects,start='b2',cuts=('b16',),initial=[(state,C(0),C(0))]);args=P.arguments(raw,'b16',state);loop=L.segment(raw,args,sig,effects,start='b16',cuts=('b16',),initial=[(state,C(0),C(0))]);returns=[];cuts=[]
 for stage,r in [('initial',initial),('growth_iteration',loop)]:
  for i,path in enumerate(r['paths']):
   writes=path['writes'];E.need(all(w['owner']==state and E.is_constant(w['address'])and w['address'].term[1]in(0,48,56)and L.same(w['length'],C(8))for w in writes),'all actual writes are exact disjoint status or two hint words')
   if path['kind']=='cut':E.need(path['target']=='b16'and not writes,'all growth-loop entry/backedge paths preserve status without writes');cuts.append(dict(stage=stage,path=i));continue
   E.need(E.is_constant(path['value'])and path['value'].term[1]in(0,1),'all complete normal returns are success one or failure zero');sw=[w for w in writes if w['address'].term==C(0).term]
   if path['value'].term[1]==0:
    E.need(len(sw)==1 and sw[0]['source']=='terror'and sw[0]['payload']==('little-endian-word',C(3).term),'every new capacity failure writes exactly code 3');code=3
   else:E.need(not sw,'capacity success does not change status');code=0
   returns.append(dict(stage=stage,path=i,result=path['value'].term[1],post_status=code))
 all_sites={(b,i)for b,(_,ls)in O.parse(raw)[4].items()for i in range(len(ls))};covered=set()
 for r in(head,early,initial,loop):covered|=set(map(tuple,r['visited']))
 E.need(covered==all_sites,'whole capacity source covered by admission, early return and exact loop cutpoint segments')
 return dict(status='PASS_COMPLETE_CAPACITY_NORMAL_RETURN_ERROR_STATUS',source=raw.decode(),whole_readonly_helper_closure=read,sticky_error_source=sticky,admission=L.payload(head),preexisting_error=L.payload(early),zero_status_prefix=L.payload(initial),zero_status_growth_iteration=L.payload(loop),normal_returns=returns,loop_cutpoints=cuts,every_instruction_covered=True,zero_input_status_and_zero_return_implies_post_status_3=True,nonzero_input_status_is_preserved_on_immediate_zero_return=True,successful_return_preserves_zero_status=True,all_growth_loops_terminate_proved=False,all_retry_capacities_admitted=False,caller_zero_status_premise_proved=False,descriptor_pairing_proved=False,source33_admitted=False)
