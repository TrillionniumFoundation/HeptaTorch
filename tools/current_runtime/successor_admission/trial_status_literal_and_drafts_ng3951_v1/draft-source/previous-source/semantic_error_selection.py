"""Exact source equations for the intentional semantic-error commit protocol.

Byte readers and writers are re-derived from complete source. These equations
bind the selector's narrow domain; they do not assert that the selected trial
has a valid descriptor graph or that every error path rolls back.
"""
import copy
import address_word_derivation as E
import allocator_loop_derivation as L
import object_address_conditions as O
import owner_flow as F
C=E.constant
def both(*args):
 r=C(True,'bool')
 for a in args:r=L.bool_and(r,a)
 return r
def eq(a,b):return E.compare('eq',a,b)
def word(owner,address):return E.V('u64',('word64',owner.term,L.normal(address.term),()),0,E.MAX)
def length(owner):return E.V('usize',('length',owner.term),0,E.MAX)
def predicate(owner):return E.V('u64',('proved-single-request-predicate',owner.term),0,1)
def physical(owner,address):
 if E.is_constant(address)and address.term[1]<E.T:return address
 return E.V('u64',('actual-object-address',owner.term,L.normal(address.term)),0,E.MAX)
def delegate(name,args,memory):
 if name in('getr','getw'):
  E.need(len(args)==2,'bound complete byte-reader arguments');return memory.read(args[0],args[1])
 if name=='native_targeted_grad_error_single_request':E.need(len(args)==1,'bound whole single request');return predicate(args[0])
 if name=='putw':
  E.need(len(args)==3,'bound whole writer');memory.write(args[0],physical(args[0],args[1]),C(8),('little-endian-word',args[2].term),'putw');return args[2]
 raise ValueError('unknown semantic-selection callee/effect '+name)
class Spec:
 def __init__(self):self.memory=L.Memory();self.events=[];self.guards=[]
 def call(self,name,*args):
  v=delegate(name,tuple(args),self.memory);self.events.append(dict(callee=name,arguments=tuple(args),result=v));return v
 def length(self,owner):
  v=length(owner);self.events.append(dict(intrinsic='buffer.len',arguments=(owner,),result=v));return v
 def branch(self,c,truth):self.guards.append((c.term,truth))
 def end(self,v):return dict(kind='return',value=v,events=list(self.events),guards=list(self.guards),writes=list(self.memory.writes))
def split(spec,c,out):
 other=copy.deepcopy(spec);other.branch(c,False);out.append(other.end(C(0)));spec.branch(c,True)
def signatures(bodies):
 result={}
 for n,b in bodies.items():
  actual,_,ps,rs,_=F.parse(b)
  E.need(actual==n,'whole named source')
  if rs==('u64',):result[n]=(tuple(t for _,t in ps),'u64')
 return result
def getr_equation(raw):
 q=E.variable('request','readbuf');at=E.variable('offset');r=E.execute(raw,[q,at]);value=C(0);events=[]
 for i in range(8):
  a=E.cast(E.add(at,C(i)),'usize');byte=E.V('u8',('load8',q.term,a.term,0),0,255);events.append(dict(op='buffer.load',arguments=[q.term,a.term],result=byte.term));value=E.bit_or(value,E.shift(E.cast(byte,'u64'),C(8*i),left=True))
 E.need(len(r['paths'])==1,'complete bounded reader path');p=r['paths'][0];E.need(p['guards']==[]and p['value'].term==value.term and p['events']==events,'all eight actual little-endian byte reads');return E.serializable(r)
def prove(bodies):
 sig=signatures(bodies);q=E.variable('request','readbuf');o=E.variable('reply','mutbuf');state=E.variable('state','mutbuf');n=E.variable('returned_size');at=E.variable('reply_at');opcode=E.variable('opcode');value=E.variable('value');payload=E.variable('payload_bytes');context=E.variable('context');command_pos=E.variable('command_pos');reply_pos=E.variable('reply_pos');code=E.variable('execute_result');proof={}
 primitives=O.derive({n:bodies[n]for n in O.FUNCTIONS},E);reader=getr_equation(bodies['getr'])
 def check(name,args,expected):
  actual=L.segment(bodies[name],args,sig,delegate);L.match(actual,expected,'whole semantic source '+name);E.need(set(map(tuple,actual['visited']))=={(b,i)for b,(_,ls)in E.parse(bodies[name])[3].items()for i in range(len(ls))},'every semantic source instruction covered');proof[name]=L.payload(actual)
 # Fixed 96-byte single-command request. No fixture-derived restriction.
 s=Spec();out=[];split(s,eq(s.length(q),C(96,'usize')),out);conditions=[]
 for offset,constant in[(0,3688527548797375560),(8,1),(16,96),(24,0),(32,142)]:conditions.append(eq(s.call('getr',q,C(offset)),C(constant)))
 conditions.append(E.compare('le',s.call('getr',q,C(80)),C(1)));conditions.append(eq(s.call('getr',q,C(88)),C(0)));mode=s.call('getr',q,C(72));conditions.append(E.bool_or(eq(mode,C(1)),eq(mode,C(2))));out.append(s.end(E.select(both(*conditions),C(1),C(0))));check('native_targeted_grad_error_single_request',[q],out)
 # Commit selector: full reply identity, selector codes and request predicate.
 s=Spec();out=[];split(s,eq(n,C(64)),out);split(s,eq(s.call('native_targeted_grad_error_single_request',q),C(1)),out);split(s,E.compare('ge',s.length(o),C(64,'usize')),out);status=s.call('getw',o,C(40));conditions=[E.bool_or(eq(status,C(6)),eq(status,C(10)))]
 for offset,constant in[(0,3688536413609874504),(8,3),(16,1),(24,0),(32,142),(48,6072914162617762865),(56,0)]:conditions.append(eq(s.call('getw',o,C(offset)),C(constant)))
 out.append(s.end(E.select(both(*conditions),status,C(0))));check('native_targeted_grad_commit_error',[q,o,n],out)
 # Producer-side eligibility independently checks the captured error scalar.
 s=Spec();out=[];status=s.call('getw',state,C(0));initial=both(eq(command_pos,C(32)),eq(reply_pos,C(32)),E.bool_or(eq(code,C(6)),eq(code,C(10))),eq(status,C(0)));split(s,initial,out);split(s,eq(s.call('native_targeted_grad_error_single_request',q),C(1)),out);saved=s.call('getw',state,E.add(context,C(72)));prefix=s.call('getw',state,E.add(context,C(80)));out.append(s.end(E.select(both(eq(saved,code),eq(prefix,C(1))),C(1),C(0))));check('native_targeted_grad_error_eligible',[state,q,command_pos,reply_pos,context,code],out)
 # Reused output bytes are cleared before entry; complete writes are retained.
 s=Spec();cap=s.length(o);short=copy.deepcopy(s);short.branch(E.compare('ge',cap,C(64,'usize')),False);s.branch(E.compare('ge',cap,C(64,'usize')),True)
 for off in(32,40,48,56):s.call('putw',o,C(off),C(0))
 check('native_targeted_grad_error_clear_reply',[o],[short.end(C(1)),s.end(C(1))])
 # Reply producer suppresses the marker and payload whenever sticky status !=0.
 s=Spec();status=s.call('getw',state,C(0));failed=E.compare('ne',status,C(0));actual_value=E.select(failed,C(0),value);actual_payload=E.select(failed,C(0),payload)
 for off,v in[(0,opcode),(8,status),(16,actual_value),(24,actual_payload)]:s.call('putw',o,E.add(at,C(off)),v)
 check('native_softmin_protocol_reply',[state,o,at,opcode,value,payload],[s.end(E.add(E.add(at,C(32)),actual_payload))])
 return dict(status='PASS_EXACT_SEMANTIC_ERROR_SELECTION_EQUATIONS',whole_primitive_equations=primitives,getr_complete_byte_equation=reader,complete_source_derivations=proof,selection_codes=[6,10],capacity_error_code_3_not_selected=True,zero_execute_result_not_eligible=True,read_word_addresses_are_complete_source_logical_arguments=True,logical_word_reads_are_normalized_observations_not_global_alias_proofs=True,word_writes_use_actual_object_address_contract=True,conditional_contracts=['64-bit usize','HIA buffer access bounds and complete normal source execution','the observed owner/readbuf contents at each actual call'],stale_descriptor_absence_proved=False,all_error_results_rollback=False,whole_owner_induction_proved=False,source33_admitted=False)
