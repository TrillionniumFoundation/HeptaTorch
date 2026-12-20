"""Source-bound failure suffixes and captured-status propagation.

Unknown calls retain effects on every mutbuf argument. A forced result at a
selected call is an explicit conditional callee postcondition, never a claim
that an arbitrary call is effect-free or that its postcondition is reachable.
"""
import copy,json
import address_word_derivation as E
import allocator_loop_derivation as L
import owner_flow as O
import semantic_error_selection as S
C=E.constant
READ_OPS={'const','call','buffer.len','buffer.load','int.cast','int.add.wrap','int.sub.wrap','int.mul.wrap','int.shl.checked','int.shr.checked','bit.and','bit.or','bool.and','bool.or','select','compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge'}

def readonly(bodies,roots):
 sig=S.signatures(bodies);seen=set();todo=list(roots);rows=[]
 while todo:
  name=todo.pop()
  if name in seen:continue
  E.need(name in bodies,'complete actual readonly callee');seen.add(name);raw=bodies[name];_,_,_,_,blocks=O.parse(raw);replacements=[];calls=[]
  for block,(_,lines)in blocks.items():
   for i,line in enumerate(lines):
    m=E.ASSIGN.fullmatch(line)
    if m:
     op=m[2];E.need(op in READ_OPS,'no unrecognized effect in complete readonly closure')
     if op=='call':
      callee=json.loads(m[4])['function'];E.need(callee in bodies,'no unresolved readonly call');calls.append(callee);todo.append(callee)
     elif op=='buffer.load':
      E.need(m[4]is None,'complete actual load has no extra metadata');fake='__actual_readonly_buffer_load';replacements.append((line,line.replace('buffer.load('+m[3]+')','call('+m[3]+') {"function":"'+fake+'"}')))
  # There are only mutbuf loads in the requested helper closure. getr is
  # checked independently from its full eight-byte source in the selector.
  transformed=raw.decode()
  for old,new in replacements:E.need(transformed.count(old)==1,'unique exact full-line load projection');transformed=transformed.replace(old,new)
  inverse=transformed
  for old,new in reversed(replacements):E.need(inverse.count(new)==1,'unique full-line inverse');inverse=inverse.replace(new,old)
  E.need(inverse.encode()==raw,'complete readonly projection inverse');local=dict(sig);local['__actual_readonly_buffer_load']=(('mutbuf','usize'),'u8');checked=L.validate(transformed.encode(),local)
  rows.append(dict(name=name,source=raw.decode(),typed_projection=transformed,complete_inverse=True,changed_lines=[dict(old=a,new=b)for a,b in replacements],validation=checked,actual_calls=sorted(set(calls)),whole_source_readonly=True))
 return dict(roots=sorted(roots),functions=sorted(seen),derivations=sorted(rows,key=lambda x:x['name']),unknown_effects_ignored=False,normal_source_execution_only=True)

class Effects:
 def __init__(self,readonly_names=(),forced_zero=()):self.readonly=set(readonly_names);self.forced=set(forced_zero)
 def __call__(self,name,args,memory):
  if name=='getw':return memory.read(args[0],args[1])
  if name=='so_uget':return memory.read(args[0],E.add(C(E.H),args[1]))
  if name=='putw':
   memory.write(args[0],S.physical(args[0],args[1]),C(8),('little-endian-word',args[2].term),'putw');return args[2]
  if name in self.readonly:return E.V('u64',('complete-readonly-result',name,tuple(a.term for a in args),tuple((p['source'],p['owner'].term,L.normal(p['address'].term),p['payload'])for p in memory.writes)),0,E.MAX)
  # Unknown mutable effects remain in the byte-effect history even when a
  # conditional theorem fixes the returned scalar to zero.
  serial=len(memory.writes)
  for i,a in enumerate(args):
   if a.tp=='mutbuf':memory.write(a,E.variable(('unknown-address',name,serial,i)),E.variable(('unknown-length',name,serial,i)),('unknown-complete-callee-effect',name,tuple(x.term for x in args),i),name)
  if name in self.forced:return C(0)
  return E.V('u64',('opaque-callee-result',name,tuple(a.term for a in args),serial),0,E.MAX)

def arguments(raw,block,state):
 ps=O.parse(raw)[4][block][0];return tuple(state if tp=='mutbuf'else E.variable(block+'_'+n,tp)for n,tp in ps)
def prove_failure_suffixes(bodies,sig,read):
 state=E.variable('state','mutbuf');rows=[]
 for name,start,target in[
  ('retained_publish_original','b10','storage_capacity'),
  ('publish_tensor','b6','retained_publish_original'),
  ('native_targeted_grad_materialize','publish','publish_tensor'),
  ('native_targeted_grad_capture','produce','native_targeted_grad_materialize'),
  ('native_targeted_grad_apply','capture','native_targeted_grad_capture')]:
  effects=Effects(read['functions'],[target]);args=arguments(bodies[name],start,state);r=L.segment(bodies[name],args,sig,effects,start=start);E.need(len(r['paths'])==1,'complete zero-return failure suffix')
  p=r['paths'][0];E.need(p['kind']=='return'and L.same(p['value'],C(0)),'failure scalar forwarded as zero');calls=[e for e in p['events']if e.get('callee')==target];E.need(len(calls)==1,'one selected actual callee');call=calls[0];E.need(call['arguments'][0]==state,'same actual owner reaches failure callee');writes=p['writes'];E.need(len(writes)==1 and writes[0]['source']==target,'callee unknown owner effects retained, no subsequent writes')
  after=p['events'][p['events'].index(call)+1:];E.need(all(e.get('callee')=='getw'for e in after),'failure suffix only performs complete readonly getw calls');rows.append(dict(function=name,start=start,conditional_callee=target,conditional_callee_result=0,arbitrary_callee_poststate_preserved_by_suffix=True,complete_segment=L.payload(r)))
 return rows

def prove_execute_capture(bodies,sig,read):
 raw=bodies['native_targeted_grad_execute'];state=E.variable('state','mutbuf');effects=Effects(read['functions']);args=arguments(raw,'b50',state);r=L.segment(raw,args,sig,effects,start='b50',cuts=('b37',),initial=[(state,C(0),C(3))]);E.need(len(r['paths'])==1,'one whole nonzero allocation-error route after apply');p=r['paths'][0];E.need(p['kind']=='cut'and p['target']=='b37'and not p['writes'],'post-apply error route is readonly until loop boundary');names=[n for n,_ in O.parse(raw)[4]['b37'][0]];captured_index=names.index('v623');E.need(L.same(p['arguments'][captured_index],C(3)),'actual immutable captured error parameter')
 loop=L.segment(raw,p['arguments'],sig,effects,start='b37',cuts=('b41',),initial=[(state,C(0),C(3))]);E.need(len(loop['paths'])==2,'queue empty/nonempty routes both exit on captured error');cleanup=[]
 for a in loop['paths']:
  E.need(a['kind']=='cut'and a['target']=='b41'and not a['writes'],'captured error exits before another node');ns=[n for n,_ in O.parse(raw)[4]['b41'][0]];idx=ns.index('v710');E.need(L.same(a['arguments'][idx],C(3)),'loop exit retains exact captured error scalar');c=L.segment(raw,a['arguments'],sig,effects,start='b41',initial=[(state,C(0),C(3))]);E.need(len(c['paths'])==5,'all cleanup failure/success returns')
  for path in c['paths']:
   E.need(path['kind']=='return'and E.is_constant(path['value'])and path['value'].term[1]in(0,3),'unknown cleanup effects cannot change immutable returned status origin');first=path['events'][0];E.need(first['callee']=='putw'and first['arguments']==(state,C(0),C(0)),'actual explicit sticky-error clear is retained')
   unknown={e['callee']for e in path['events']if e['callee']not in('putw','getw')};E.need(unknown<={'gradient_clear_marks','release_backward_scratch','retained_release_reservations','hold_release'},'only the complete actual cleanup calls');E.need(all(any(w['source']==n for w in path['writes'])for n in unknown),'all actual cleanup mutbuf effects retained')
  cleanup.append(L.payload(c))
 return dict(post_apply=L.payload(r),loop_exit=L.payload(loop),cleanup=cleanup,explicit_premise='actual state error at the post-apply b50 boundary equals 3',derived_all_normal_execute_results=[0,3],selected_semantic_error_codes_excluded_by_separate_selector=True,arbitrary_cleanup_writes_retained=True,callee_failure_poststatus_proved_here=False)

def prove(bodies):
 sig=S.signatures(bodies);read=readonly(bodies,['getw','dptr','so_uget','so_slot_available','so_extent_room','so_align16','storagegrowth3845_increment']);suffixes=prove_failure_suffixes(bodies,sig,read);capture=prove_execute_capture(bodies,sig,read)
 return dict(status='PASS_CONDITIONAL_FAILURE_SUFFIX_AND_CAPTURED_STATUS',complete_readonly_helper_closure=read,failure_suffixes=suffixes,execute_capture=capture,explicit_open_obligations=['Establish the status word at every actual storage_capacity failure in the reachable publisher chain; the conditional result is not an excluding assumption.','Derive all original-state legality and metadata invariants needed by the callers and helpers.','Bind the complete single-request command-dispatch path before transferring this local protocol result to step_impl.'],stale_descriptor_absence_proved=False,whole_owner_induction_proved=False,source33_admitted=False)
