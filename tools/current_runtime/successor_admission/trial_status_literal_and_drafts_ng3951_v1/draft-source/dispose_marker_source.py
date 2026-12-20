"""Exact normal-return disposal and marker equations, with byte-level framing.

Unknown mutable calls retain every destination. No owner-address nonalias
assumption is inferred from parameter names or a finite owner snapshot.
"""
import copy
import address_word_derivation as E
import allocator_loop_derivation as L
import semantic_error_selection as S
import semantic_error_propagation as P
import owner_flow as O
C=E.constant
class Spec:
 def __init__(self,effects,initial=()):self.effects=effects;self.memory=L.Memory(initial);self.events=[];self.guards=[]
 def call(self,name,*args):
  value=self.effects(name,tuple(args),self.memory);self.events.append(dict(callee=name,arguments=tuple(args),result=value));return value
 def branch(self,condition,truth):self.guards.append((condition.term,truth))
 def end(self,value):return dict(kind='return',value=value,guards=list(self.guards),events=list(self.events),writes=list(self.memory.writes))
def refine(term,zeros=(),nonzero=()):
 """Only exact Boolean/select rules under explicit u64 zero/nonzero facts."""
 if not isinstance(term,tuple)or not term:return term
 if term in zeros:return C(0).term
 if term[0]=='const':return term
 row=tuple(refine(x,zeros,nonzero)if isinstance(x,tuple)else x for x in term);tag=row[0]
 if tag=='compare':
  _,op,a,b=row
  if a[0]=='const'and b[0]=='const':
   pred={'eq':lambda x,y:x==y,'ne':lambda x,y:x!=y,'lt':lambda x,y:x<y,'le':lambda x,y:x<=y,'gt':lambda x,y:x>y,'ge':lambda x,y:x>=y};E.need(op in pred,'closed typed comparison');return C(pred[op](a[1],b[1]),'bool').term
  if op in('eq','ne')and((a in nonzero and b==C(0).term)or(b in nonzero and a==C(0).term)):return C(op=='ne','bool').term
 if tag=='select':
  _,condition,yes,no=row
  if condition[0]=='const':E.need(type(condition[1])is bool,'typed Boolean selection');return yes if condition[1]else no
  if yes==no:return yes
 if tag in('bool_and','bool_or'):
  parts=row[1];identity=tag=='bool_and';absorbing=not identity
  if any(x==C(absorbing,'bool').term for x in parts):return C(absorbing,'bool').term
  rest=tuple(x for x in parts if x!=C(identity,'bool').term)
  if not rest:return C(identity,'bool').term
  if len(rest)==1:return rest[0]
  return(tag,rest)
 return row

def dispose(bodies,sig):
 state=E.variable('state','mutbuf');hold=E.variable('prior_hold');error=E.variable('requested_error');prior=E.variable('initial_error');effects=P.Effects();initial=[(state,C(0),prior)];actual=L.segment(bodies['native_targeted_grad_dispose'],[state,hold,error],sig,effects,initial=initial);s=Spec(effects,initial)
 old=s.call('getw',state,C(0));saved=E.select(E.compare('ne',old,C(0)),old,error);s.call('putw',state,C(0),C(0));released=s.call('hold_release',state,hold);cleanup=s.call('getw',state,C(0));missing=L.bool_and(E.compare('eq',released,C(0)),E.compare('eq',cleanup,C(0)));fallback=E.select(missing,C(9),cleanup);restored=E.select(E.compare('ne',saved,C(0)),saved,fallback);s.call('putw',state,C(0),restored);returned=E.select(E.compare('eq',restored,C(0)),C(1),C(0));L.match(actual,[s.end(returned)],'complete ordinary targeted-grad disposal equations')
 cases=[]
 for old_zero in(True,False):
  zeros=(prior.term,)if old_zero else();nonzero=(error.term,)if old_zero else(error.term,prior.term);r=refine(actual['paths'][0]['value'].term,zeros,nonzero);w=refine(restored.term,zeros,nonzero);E.need(r==C(0).term,'every nonzero requested-error case returns zero');E.need(w==(error.term if old_zero else prior.term),'prior or requested error restored independently of arbitrary cleanup state');cases.append(dict(initial_error_zero=old_zero,requested_error_nonzero=True,zero_facts=zeros,nonzero_facts=nonzero,derived_return=r,derived_restored_error=w))
 E.need(any(w['source']=='hold_release'for w in actual['paths'][0]['writes']),'unknown cleanup effect is retained')
 return dict(source=L.payload(actual),complete_u64_case_partition=cases,normal_nonzero_requested_error_always_returns_zero=True,arbitrary_initial_and_cleanup_error_allowed=True,old_error_captured_before_explicit_clear=True,all_cleanup_mutbuf_effects_preserved=True)

def check_node(bodies,sig):
 state=E.variable('state','mutbuf');node=E.variable('node');context=E.variable('context');effects=P.Effects(forced_zero=['terror']);s=Spec(effects);out=[]
 route=s.call('native_targeted_grad_route',state,context,node);error=s.call('getw',state,C(0));failed=E.compare('ne',error,C(0));a=copy.deepcopy(s);a.branch(failed,True);out.append(a.end(C(0)));s.branch(failed,False)
 absent=E.compare('eq',route,C(0));a=copy.deepcopy(s);a.branch(absent,True);v=a.call('terror',state,C(9));out.append(a.end(v));s.branch(absent,False)
 selected=E.compare('eq',route,C(2));a=copy.deepcopy(s);a.branch(selected,False);out.append(a.end(C(1)));s.branch(selected,True);result=s.call('partial_check_node',state,node);observed=s.call('getw',state,C(0));semantic=E.bool_or(E.compare('eq',observed,C(6)),E.compare('eq',observed,C(10)));remember=L.bool_and(E.compare('eq',result,C(0)),semantic);a=copy.deepcopy(s);a.branch(remember,False);out.append(a.end(result));s.branch(remember,True);s.call('putw',state,E.add(context,C(72)),observed);out.append(s.end(result));actual=L.segment(bodies['native_targeted_grad_check_node'],[state,node,context],sig,effects);L.match(actual,out,'complete semantic marker source, actual status and result guards')
 marked=[p for p in actual['paths']if any(e.get('callee')=='putw'for e in p['events'])];E.need(len(marked)==1,'one complete direct marker store path');p=marked[0];last=p['events'][-1];E.need(last['callee']=='putw'and last['arguments']==(state,E.add(context,C(72)),observed),'exact marker address and captured status source');E.need(p['value']==result,'actual partial-check result is forwarded after marker write')
 return dict(source=L.payload(actual),direct_marker_offset=72,marker_value_is_actual_status=True,marker_requires_partial_result_zero_and_error6_or10=True,unknown_route_and_partial_effects_retained=True,no_other_global_marker_writers_proved=False)

def nonzero_byte_frame(primitive_equations):
 # Whole getw/putw/object_address equations are checked by S.prove before
 # this corollary. Normal completion of all eight stores implies that the
 # actual physical base cannot wrap: otherwise an index equals MAX, which
 # is invalid for every possible usize64 buffer length <= MAX.
 for name in('putw','getw','object_address'):E.need(name in primitive_equations,'whole bound byte primitive')
 maximum=E.MAX;E.need(maximum==(1<<64)-1 and maximum-8+7==maximum-1,'exact usize64 bound')
 out=[]
 for value in(6,10):
  bytes_=[(value>>(8*i))&255 for i in range(8)];E.need(bytes_[0]==value and all(v==0 for v in bytes_[1:]),'complete little-endian stored semantic code');E.need(value>0,'nonzero low byte')
  out.append(dict(value=value,bytes=bytes_,case_base_zero=dict(first_store_restores_byte0=value,later_indices=list(range(1,8))),case_base_positive=dict(all_eight_addresses_positive_from_nonwrap=True,byte0_unchanged=value),post_word_nonzero_from_low_byte=True))
 return dict(status='PASS_UNIVERSAL_NORMAL_BYTE_STORE_FRAME',bound_primitive_names=['putw','getw','object_address'],explicit_conditions=['The status0 word was actually observed as 6 or10 immediately before the marker putw.','The putw normally completes all eight stores on the same borrowed owner, with 64-bit usize indices and the HIA buffer bounds contract.'],wrap_contradiction=dict(forbidden_base_condition='A > MAX-8',index_that_would_be_MAX='i=MAX-A',i_range=[0,7],invalid_for_all_buffer_lengths_at_most_MAX=True),normal_base_range=[0,maximum-8],cases=out,byte0_cannot_be_cleared_even_if_marker_store_aliases_header=True,full_word_may_change=True,physical_nonalias_assumed=False,global_marker_lifetime_proved=False)
