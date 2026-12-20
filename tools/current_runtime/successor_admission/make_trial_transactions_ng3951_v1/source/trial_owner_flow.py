"""Whole typed owner transactions with explicit loop boundaries and unknown effects.

This module proves source-level ownership routing on normal returns. It does not
claim that an opaque entry callee preserves descriptor invariants. All mutbuf
arguments remain possible write destinations until a separate source proof
provides a readonly contract. Resource tokens alone are not an alias theorem.
"""
import collections,copy,json
import address_word_derivation as E
import allocator_loop_derivation as L
import owner_flow as O

def validate(raw,signatures):
 name,entry,args,returns,blocks=O.parse(raw);edges={b:set()for b in blocks};count=0
 for block,(params,lines)in blocks.items():
  types=dict(params);E.need(len(types)==len(params),'unique complete typed formals');ended=False
  for i,line in enumerate(lines):
   count+=1;j,b,r=E.JUMP.fullmatch(line),E.BRANCH.fullmatch(line),O.RET.fullmatch(line)
   if j or b or r:
    E.need(i==len(lines)-1,'complete final terminator');ended=True
    if r:E.need(tuple(types.get(x)for x in E.words(r[1]))==returns,'complete typed return tuple');continue
    if b:E.need(types.get(b[1])=='bool','typed branch')
    for dst,sp in([(j[1],j[2])]if j else[(b[2],b[3]),(b[4],b[5])]):E.need(dst in blocks and tuple(types.get(x)for x in E.words(sp))==tuple(t for _,t in blocks[dst][0]),'whole actual CFG edge');edges[block].add(dst)
    continue
   m=O.ASSIGN.fullmatch(line);E.need(m is not None,'every instruction parsed');outs=O.outputs(m[1]);op=m[2];av=tuple(types.get(x)for x in E.words(m[3]));rv=tuple(t for _,t in outs);extra=json.loads(m[4])if m[4]else{}
   E.need(None not in av and len(set(n for n,_ in outs))==len(outs)and all(n not in types for n,_ in outs),'defined inputs and unique actual SSA results')
   if op=='call':E.need(set(extra)=={'function'}and extra['function']in signatures and(av,rv)==signatures[extra['function']],'actual complete callee signature')
   elif op=='const':E.need(not av and len(outs)==1 and set(extra)=={'value'},'literal');E.constant(extra['value'],rv[0])
   elif op=='int.cast':E.need(len(av)==len(rv)==1 and av[0]in E.WIDTH and rv[0]in E.WIDTH and extra=={'mode':'wrap'},'unsigned cast; usize64 explicit')
   elif op.startswith('compare.'):
    E.need(op[8:]in('eq','ne','gt','ge','lt','le')and len(av)==2 and av[0]==av[1]and av[0]in set(E.WIDTH)|{'bool'}and rv==('bool',)and not extra,'unsigned or bool comparisons only')
   elif op in('bool.and','bool.or'):E.need(av==('bool','bool')and rv==('bool',)and not extra,'exact Boolean')
   elif op=='select':E.need(len(av)==3 and av[0]=='bool'and av[1]==av[2]and rv==(av[1],)and not extra,'typed selection')
   elif op=='buffer.len':E.need(len(av)==1 and av[0]in('buffer','readbuf','mutbuf')and rv==('usize',)and not extra,'readonly length')
   elif op=='buffer.try_new':E.need(av==('usize',)and rv==('buffer','bool')and not extra,'actual two-result allocation')
   elif op in('borrow.read','borrow.mut'):E.need(av==('buffer',)and rv==(('readbuf',)if op=='borrow.read'else('mutbuf',))and not extra,'owner loan')
   elif op=='loan.end':E.need(len(av)==1 and av[0]in('readbuf','mutbuf')and not rv and not extra,'loan end')
   elif op=='owner.drop':E.need(av==('buffer',)and not rv and not extra,'owner drop')
   else:raise ValueError('unknown typed transaction operation '+op)
   types.update(outs)
  E.need(ended,'each whole block terminates')
 reached=set();todo=[entry]
 while todo:
  b=todo.pop()
  if b not in reached:reached.add(b);todo.extend(edges[b]-reached)
 E.need(reached==set(blocks),'every complete block structurally reachable')
 return dict(name=name,blocks=sorted(blocks),instructions=count,all_operations_typed=True,unknown_mutable_effects_preserved=True)

def resource(tp,name):return E.V(tp,('resource',name),0,0)
def scalar(tp,term):return E.V(tp,term,0,1 if tp=='bool'else(1<<E.WIDTH[tp])-1)
def _initial(arguments):return dict(owners={a.term for a in arguments if a.tp=='buffer'},external={a.term for a in arguments if a.tp in('readbuf','mutbuf')},loans={},serial=0)
def _available(a,st):
 if a.tp=='buffer':E.need(a.term in st['owners'],'live available owner token')
 elif a.tp in('readbuf','mutbuf'):E.need(a.term in st['external']or a.term in st['loans'],'currently live borrowed argument')
def _unborrowed(owner,st):E.need(all(v['owner']!=owner for v in st['loans'].values()),'owner has no active internal loan')
def _boundary(values,st):
 E.need(not st['loans'],'every internal loan ended at boundary')
 owners=[v.term for v in values if v.tp=='buffer'];E.need(len(owners)==len(set(owners))and set(owners)==st['owners'],'every owned token is returned/forwarded exactly once or explicitly dropped')

def effect(op,args,extra,outs,st):
 for a in args:_available(a,st)
 serial=st['serial'];st['serial']+=1;ev=dict(op=op,arguments=args,serial=serial);results=()
 if op=='call':
  fn=extra['function'];ev.update(callee=fn,possible_write_arguments=[i for i,a in enumerate(args)if a.tp in('mutbuf','buffer')],unknown_effects_retained=True)
  if fn=='make_trial':
   E.need(tuple(a.tp for a in args)==('buffer','u64','u64'),'source-bound make_trial interface');old=args[0];_unborrowed(old.term,st);new=resource('buffer',('trial-result',serial));E.need(new.term not in st['owners'],'distinct linear result token');st['owners'].add(new.term)
   results=(old,new,scalar('u64',('call-result',serial,fn,tuple(a.term for a in args),2)));ev.update(contract='complete separately checked make_trial returns original owner plus trial token',requires_bound_make_trial_proof=True,successful_allocation_nonalias_is_explicit_contract=True)
  elif fn=='step_impl':
   E.need(tuple(a.tp for a in args)==('readbuf','mutbuf','buffer','mutbuf'),'source-bound inner transaction interface');_unborrowed(args[2].term,st);st['owners'].remove(args[2].term);owner=resource('buffer',('forwarded-step-result',serial));st['owners'].add(owner.term);results=(owner,scalar('u32',('call-result',serial,fn,tuple(a.term for a in args),1)));ev['requires_bound_step_impl_proof']=True
  else:
   E.need(all(a.tp!='buffer'for a in args)and all(t in E.WIDTH or t=='bool'for _,t in outs),'no implicit owner transfer by unknown call');results=tuple(scalar(tp,('call-result',serial,fn,tuple(a.term for a in args),i))for i,(_,tp)in enumerate(outs))
 elif op=='buffer.len':results=(scalar('usize',('length',args[0].term)),);ev['readonly_intrinsic']=True
 elif op=='buffer.try_new':
  owner=resource('buffer',('allocation-result',serial,args[0].term));E.need(owner.term not in st['owners'],'new linear result token');st['owners'].add(owner.term);results=(owner,scalar('bool',('allocation-success',serial,args[0].term)));ev['conditional_allocation_contract']=True
 elif op in('borrow.read','borrow.mut'):
  owner=args[0].term;tp='readbuf'if op=='borrow.read'else'mutbuf'
  E.need(all(x['owner']!=owner or(tp=='readbuf'and x['type']=='readbuf')for x in st['loans'].values()),'no conflicting internal owner loans');value=E.V(tp,('loan',serial,tp,owner),0,0);st['loans'][value.term]=dict(owner=owner,type=tp);results=(value,);ev['parent_owner']=owner
 elif op=='loan.end':E.need(args[0].term in st['loans'],'end actual internal loan');ev['parent_owner']=st['loans'].pop(args[0].term)['owner']
 elif op=='owner.drop':_unborrowed(args[0].term,st);st['owners'].remove(args[0].term)
 else:raise ValueError('unmodeled transaction effect '+op)
 ev['results']=results;return results,ev

def segment(raw,arguments,signatures,*,start=None,cuts=()):
 checked=validate(raw,signatures);name,entry,params,returns,blocks=O.parse(raw);start=entry if start is None else start;E.need(start in blocks and set(cuts)<=set(blocks),'explicit whole-source segment boundaries');E.need(tuple(x.tp for x in arguments)==tuple(t for _,t in blocks[start][0]),'typed segment inputs')
 q=collections.deque([(start,tuple(arguments),[],[],[],_initial(arguments))]);paths=[];visited=set();steps=0
 while q:
  label,incoming,guards,events,trace,st=q.popleft();params,lines=blocks[label];env=dict(zip((n for n,_ in params),incoming))
  for i,line in enumerate(lines):
   steps+=1;E.need(steps<=4096,'original 4096 source-step budget');visited.add((label,i));trace=trace+[dict(block=label,position=i,source=line)];j,b,r=E.JUMP.fullmatch(line),E.BRANCH.fullmatch(line),O.RET.fullmatch(line)
   if j or b or r:
    if r:
     values=tuple(env[x]for x in E.words(r[1]));_boundary(values,st);paths.append(dict(kind='return',values=values,guards=guards,events=events,trace=trace,live_owners=sorted(st['owners'],key=repr),active_loans=[]))
    else:
     choices=[(j[1],j[2],None,None)]if j else[(b[2],b[3],env[b[1]],True),(b[4],b[5],env[b[1]],False)]
     for target,spelling,c,t in choices:
      ng=list(guards)
      if c is not None:
       if E.is_constant(c):
        if c.term[1]is not t:continue
       else:
        if any(L.normal(x)==L.normal(c.term)and y!=t for x,y in ng):continue
        if not any(L.normal(x)==L.normal(c.term)and y==t for x,y in ng):ng.append((c.term,t))
      E.need(len(ng)<=128,'original 128 guard budget');values=tuple(env[x]for x in E.words(spelling))
      if target in cuts:_boundary(values,st);paths.append(dict(kind='cut',target=target,values=values,guards=ng,events=list(events),trace=list(trace),live_owners=sorted(st['owners'],key=repr),active_loans=[]))
      else:q.append((target,values,ng,list(events),list(trace),copy.deepcopy(st)))
    break
   m=O.ASSIGN.fullmatch(line);outs=O.outputs(m[1]);op=m[2];args=tuple(env[x]for x in E.words(m[3]));extra=json.loads(m[4])if m[4]else{}
   if op=='const':values=(E.constant(extra['value'],outs[0][1]),)
   elif op=='int.cast':values=(E.cast(args[0],outs[0][1]),)
   elif op.startswith('compare.'):values=(E.compare(op[8:],*args),)
   elif op=='bool.and':values=(L.bool_and(*args),)
   elif op=='bool.or':values=(E.bool_or(*args),)
   elif op=='select':values=(E.select(*args),)
   else:values,event=effect(op,args,extra,outs,st);events=events+[event]
   E.need(tuple(v.tp for v in values)==tuple(t for _,t in outs),'complete runtime instruction result types');env.update((n,v)for(n,_),v in zip(outs,values))
  else:raise ValueError('missing complete source terminator')
 return dict(validated=checked,start=start,cuts=sorted(cuts),paths=paths,steps=steps,visited=sorted(visited),usize64_contract=True,normal_return_and_cut_semantics_only=True,implicit_callee_preservation_claimed=False)

def event(path,name):
 values=[x for x in path['events']if x.get('callee')==name];E.need(len(values)==1,'exact source call '+name);return values[0]
def has_guard(path,value,truth):E.need(any(L.normal(g)==L.normal(value.term)and t==truth for g,t in path['guards']),'actual required SSA branch guard')
def same(a,b):E.need(L.same(a,b),'actual full typed SSA expression')
def prove(raw,signatures):
 q=resource('readbuf','request');o=resource('mutbuf','output');old=resource('buffer','original');work=resource('mutbuf','scratch');S=E.variable('requested_slots');P=E.variable('requested_pool');z=E.constant(0)
 prefix=segment(raw,[q,o,old,work],signatures,cuts=('attempt',));loop=segment(raw,[q,o,old,S,P,work],signatures,start='attempt',cuts=('attempt',));E.need(len(prefix['paths'])==5 and len(loop['paths'])==7,'all five admission and seven transaction source paths')
 admission=[]
 for p in prefix['paths']:
  E.need(not any(e['op']=='owner.drop'for e in p['events']),'entry prefix never drops original')
  if p['kind']=='return':same(p['values'][0],old);admission.append(dict(kind='early_return_original',full_path=p));continue
  E.need(p['target']=='attempt'and len(p['values'])==6,'actual attempt edge');same(p['values'][2],old);same(p['values'][0],q);same(p['values'][1],o);same(p['values'][5],work)
  frame=event(p,'frame_valid');header=event(p,'state_header');has_guard(p,E.compare('eq',frame['results'][0],z),True);has_guard(p,E.compare('eq',header['results'][0],z),True)
  reads=[x for x in p['events']if x.get('callee')=='so_uget']
  if reads:
   E.need(len(reads)==2,'two owner capacity reads');same(reads[0]['arguments'][1],E.constant(16));same(reads[1]['arguments'][1],E.constant(24));same(p['values'][3],reads[0]['results'][0]);same(p['values'][4],reads[1]['results'][0]);E.need(all(x['arguments'][0].term[3]==old.term for x in reads),'both capacity reads from original owner loan');kind='nonempty_owner_header_words'
  else:same(p['values'][3],E.constant(64));same(p['values'][4],E.constant(131072));kind='empty_owner_defaults'
  admission.append(dict(kind=kind,full_path=p,header_readonly_and_capacity_admission_separate=True))
 endings=[];kinds=collections.Counter()
 for p in loop['paths']:
  call=event(p,'make_trial');same(call['arguments'][0],old);same(call['arguments'][1],S);same(call['arguments'][2],P);original,trial,status=call['results'];same(original,old);drops=[e for e in p['events']if e['op']=='owner.drop'];E.need(len(drops)==1,'one and only one explicit dropped owner per completed attempt')
  used_entry=any(e.get('callee')=='entry'for e in p['events']);has_guard(p,E.compare('eq',status,z),used_entry)
  if not used_entry:
   kind='make_trial_failure_discard';same(drops[0]['arguments'][0],trial);same(p['values'][0],old)
  else:
   ent=event(p,'entry');E.need(ent['arguments'][2].term[3]==trial.term,'entry only borrows trial owner');same(ent['arguments'][0],q);same(ent['arguments'][1],o);same(ent['arguments'][3],work)
   clear=event(p,'native_targeted_grad_error_clear_reply');E.need(p['events'].index(clear)<p['events'].index(ent),'output semantic marker cleared before entry')
   reads=[e for e in p['events']if e.get('callee')=='getw'];E.need(len(reads)==3,'complete hint and output-status reads');hs,hp,reply=reads;E.need(hs['arguments'][0].term[3]==hp['arguments'][0].term[3]==trial.term,'hints from actual trial loan');same(hs['arguments'][1],E.constant(48));same(hp['arguments'][1],E.constant(56));same(reply['arguments'][0],o);same(reply['arguments'][1],E.constant(24))
   selector=event(p,'native_targeted_grad_commit_error');same(selector['arguments'][0],q);same(selector['arguments'][1],o);same(selector['arguments'][2],E.cast(ent['results'][0],'u64'));sem=E.compare('ne',selector['results'][0],z)
   has_header=any(e.get('callee')=='state_header'for e in p['events']);has_guard(p,sem,has_header)
   if has_header:
    h=event(p,'state_header');E.need(h['arguments'][0].term[3]==trial.term,'semantic validation reads trial owner');committed=L.same(p['values'][0],trial);has_guard(p,E.compare('eq',h['results'][0],z),committed);same(drops[0]['arguments'][0],old if committed else trial);same(p['values'][0],trial if committed else old);kind='semantic_error_commit'if committed else'semantic_header_failure_discard'
   else:
    success=L.same(p['values'][0],trial);has_guard(p,E.compare('eq',reply['results'][0],z),success)
    if success:same(drops[0]['arguments'][0],old);same(p['values'][1],ent['results'][0]);kind='ordinary_success_commit'
    else:
     same(drops[0]['arguments'][0],trial);sc=event(p,'scalartypereply3323_valid_size');same(sc['arguments'][0],q);same(sc['arguments'][1],o);same(sc['arguments'][2],E.cast(ent['results'][0],'u64'));rollback=any(t['block']=='scalar_error_rollback'for t in p['trace']);has_guard(p,E.compare('ne',sc['results'][0],z),rollback)
     if rollback:same(p['values'][0],old);same(p['values'][1],ent['results'][0]);kind='scalar_error_discard'
     else:
      smore=E.compare('gt',hs['results'][0],S);pmore=E.compare('gt',hp['results'][0],P);retry=L.bool_and(E.compare('eq',reply['results'][0],E.constant(3)),E.bool_or(smore,pmore));has_guard(p,retry,p['kind']=='cut')
      if p['kind']=='cut':
       E.need(p['target']=='attempt','only actual retry boundary');same(p['values'][2],old);same(p['values'][0],q);same(p['values'][1],o);same(p['values'][5],work);same(p['values'][3],E.select(smore,hs['results'][0],S));same(p['values'][4],E.select(pmore,hp['results'][0],P));kind='allocation_error_retry_after_discard'
      else:same(p['values'][0],old);kind='ordinary_error_discard'
  kinds[kind]+=1;endings.append(dict(kind=kind,full_path=p))
 E.need(len(kinds)==7 and set(kinds.values())=={1},'every distinct source transaction outcome exactly covered')
 all_sites={(b,i)for b,(_,lines)in O.parse(raw)[4].items()for i in range(len(lines))};E.need(set(map(tuple,prefix['visited']))|set(map(tuple,loop['visited']))==all_sites,'every whole step_impl instruction covered by admission and attempt segments')
 return dict(admission=admission,outcomes=endings,whole_validation=prefix['validated'],prefix_steps=prefix['steps'],attempt_steps=loop['steps'],every_instruction_covered=True,retry_monotonicity=dict(slots='max(requested_slots,hint_slots)',pool='max(requested_pool,hint_pool)',proof_cases=['hint>old: selected hint is greater by the exact unsigned comparison','hint<=old: selected old is equal'],unconditional_unsigned_non_decrease=True,strict_increase_in_at_least_one_coordinate_from_retry_guard=True),conditional_contracts=['64-bit usize','source-bound make_trial owner routing','successful buffer allocation ownership contract','HIA linear owned buffers and borrow rules'],unknown_entry_writes_retained=True,header_capacity_admission_proved=False,all_error_results_roll_back=False,semantic_error_preserves_descriptor_pairing_proved=False,all_retry_capacities_admitted=False,source33_admitted=False)
