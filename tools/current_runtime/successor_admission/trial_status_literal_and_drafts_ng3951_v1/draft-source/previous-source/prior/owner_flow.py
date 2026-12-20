"""Exact bounded typed owner/loan control flow for make_trial.

This proves source-level argument/status/loan flow. Resource identity,
successful-allocation length/freshness and compiler/OS semantics remain
explicit contracts, not consequences of distinct symbolic names.
"""
import collections,copy,json,re
import address_word_derivation as E
import allocator_loop_derivation as L
ID=E.ID
HEADER=re.compile(r'fn ('+ID+r')\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(('+ID+r')\)\n')
ASSIGN=re.compile(r'  (.+?) = ([A-Za-z_][A-Za-z_0-9.]*)\(([^\n]*)\)(?: (\{[^\n]*\}))?\n')
RET=re.compile(r'  ret\(([^\n]*)\)\n')
SIG={'object_size':(('u64','u64'),('u64',)),'init_state':(('mutbuf','u64','u64'),('u64',)),'clone_state':(('readbuf','mutbuf','u64','u64'),('u64',))}
def parse(raw):
 lines=raw.decode().splitlines(keepends=True);h=HEADER.fullmatch(lines[0]);E.need(h is not None and lines[-1]=='end\n','complete owner-returning body');blocks={};active=None
 for line in lines[1:-1]:
  m=E.BLOCK.fullmatch(line)
  if m:active=m[1];E.need(active not in blocks,'unique complete block');blocks[active]=(E.parameters(m[2]),[])
  else:E.need(active is not None,'line inside actual block');blocks[active][1].append(line)
 args=E.parameters(h[2]);returns=tuple(E.words(h[3]));E.need(h[5]in blocks and blocks[h[5]][0]==args,'actual entry argument identity');return h[1],h[5],args,returns,blocks
def outputs(text):return[]if text=='_'else E.parameters(text)
def validate(raw):
 name,entry,args,returns,blocks=parse(raw);E.need(name=='make_trial'and tuple(t for _,t in args)==('buffer','u64','u64')and returns==('buffer','buffer','u64'),'whole requested function interface');edges={n:set()for n in blocks};count=0
 for block,(params,lines)in blocks.items():
  types=dict(params);E.need(len(types)==len(params),'unique typed parameters');terminated=False
  for i,line in enumerate(lines):
   count+=1;j,b,r=E.JUMP.fullmatch(line),E.BRANCH.fullmatch(line),RET.fullmatch(line)
   if j or b or r:
    E.need(i==len(lines)-1,'last complete terminal');terminated=True
    if r:E.need(tuple(types.get(v)for v in E.words(r[1]))==returns,'complete typed owner returns');continue
    if b:E.need(types.get(b[1])=='bool','typed branch')
    for target,actual in([(j[1],j[2])]if j else[(b[2],b[3]),(b[4],b[5])]):E.need(target in blocks and tuple(types.get(v)for v in E.words(actual))==tuple(t for _,t in blocks[target][0]),'typed whole owner CFG edge');edges[block].add(target)
    continue
   m=ASSIGN.fullmatch(line);E.need(m is not None,'every complete owner instruction parsed');out,op,spelling=m[1],m[2],m[3];av=tuple(types.get(n)for n in E.words(spelling));E.need(None not in av,'all owner operands defined');extra=json.loads(m[4])if m[4]else{};outs=outputs(out);result=tuple(t for _,t in outs);E.need(all(n not in types for n,_ in outs)and len(set(n for n,_ in outs))==len(outs),'unique typed SSA definitions')
   if op=='call':E.need(set(extra)=={'function'}and extra['function']in SIG and(av,result)==SIG[extra['function']],'known complete callee signature and effect')
   elif op=='const':E.need(not av and len(outs)==1 and set(extra)=={'value'},'whole literal');E.constant(extra['value'],outs[0][1])
   elif op=='int.cast':E.need(len(av)==len(result)==1 and av[0]in E.WIDTH and result[0]in E.WIDTH and extra=={'mode':'wrap'},'unsigned exact cast under usize64')
   elif op=='buffer.try_new':E.need(av==('usize',)and result==('buffer','bool')and not extra,'exact two-result allocation')
   elif op=='buffer.len':E.need(av==('buffer',)and result==('usize',)and not extra,'readonly owner length')
   elif op=='compare.eq':E.need(len(av)==2 and av[0]==av[1]and av[0]in E.WIDTH and result==('bool',)and not extra,'exact unsigned equality')
   elif op in('borrow.read','borrow.mut'):E.need(av==('buffer',)and result==(('readbuf',)if op=='borrow.read'else('mutbuf',))and not extra,'typed owner borrowing')
   elif op=='loan.end':E.need(len(av)==1 and av[0]in('readbuf','mutbuf')and not result and not extra,'exact loan end')
   else:raise ValueError('unknown owner operation/effect '+op)
   types.update(outs)
  E.need(terminated,'every owner block terminates')
 seen=set();queue=[entry]
 while queue:
  b=queue.pop()
  if b not in seen:seen.add(b);queue.extend(edges[b]-seen)
 E.need(seen==set(blocks),'complete reachable owner CFG');return dict(name=name,blocks=sorted(blocks),instructions=count,all_operations_typed=True,all_effects_explicit=True)

def state():return dict(loans={},loan_serial=0,allocation_serial=0)
def invoke(op,args,extra,st):
 event=dict(op=op,arguments=tuple(args));results=[]
 if op=='call':
  name=extra['function'];E.need(name in SIG,'no unknown owner call');E.need(tuple(a.tp for a in args)==SIG[name][0],'actual callee argument types')
  for a in args:
   if a.tp in('readbuf','mutbuf'):E.need(a.term in st['loans'],'use only live borrowed resource')
  result=E.V('u64',('call-result',name,tuple(a.term for a in args)),0,E.MAX);results=[result];event.update(callee=name,effect=('pure scalar source-bound object size'if name=='object_size'else'complete unknown destination effects on normal return'),mutable_argument=(None if name=='object_size'else 0 if name=='init_state'else 1))
 elif op=='buffer.try_new':
  n=st['allocation_serial'];st['allocation_serial']+=1;results=[E.V('buffer',('allocation-result',n,args[0].term),0,0),E.V('bool',('allocation-success',n,args[0].term),0,1)];event['effect']='conditional fresh-owner allocation contract required'
 elif op=='buffer.len':results=[E.V('usize',('length',args[0].term),0,E.MAX)];event['effect']='readonly'
 elif op in('borrow.read','borrow.mut'):
  owner=args[0].term;tp='readbuf'if op=='borrow.read'else'mutbuf'
  for loan in st['loans'].values():E.need(loan['owner']!=owner or(tp=='readbuf'and loan['type']=='readbuf'),'no conflicting loans of the same owner token')
  term=('loan',st['loan_serial'],tp,owner);st['loan_serial']+=1;value=E.V(tp,term,0,0);st['loans'][term]=dict(owner=owner,type=tp);results=[value];event['effect']='loan with explicit parent owner token'
 elif op=='loan.end':E.need(args[0].term in st['loans'],'end a currently live loan exactly once');del st['loans'][args[0].term];event['effect']='end exactly this loan'
 else:raise ValueError('unmodeled owner effect '+op)
 event['results']=tuple(results);return tuple(results),event

def execute(raw,arguments):
 checked=validate(raw);name,entry,params,returns,blocks=parse(raw);E.need(tuple(a.tp for a in arguments)==tuple(t for _,t in params),'actual owner entry types');pending=collections.deque([(entry,tuple(arguments),[],[],[],state())]);finished=[];visited=set();steps=0
 while pending:
  label,incoming,guards,events,trace,st=pending.popleft();ps,lines=blocks[label];env=dict(zip((n for n,_ in ps),incoming))
  for i,line in enumerate(lines):
   steps+=1;E.need(steps<=4096,'unchanged owner source step budget');visited.add((label,i));trace=trace+[dict(block=label,position=i,source=line)];j,b,r=E.JUMP.fullmatch(line),E.BRANCH.fullmatch(line),RET.fullmatch(line)
   if j or b or r:
    if r:
     values=tuple(env[n]for n in E.words(r[1]));E.need(not st['loans'],'no borrowed resource remains live at return');owners=[x.term for x in values if x.tp=='buffer'];E.need(len(set(owners))==len(owners),'linear owner returns are distinct resource tokens');finished.append(dict(guards=guards,events=events,values=values,trace=trace,loans_at_return=[],allocation_calls=st['allocation_serial']))
    else:
     choices=[(j[1],j[2],None,None)]if j else[(b[2],b[3],env[b[1]],True),(b[4],b[5],env[b[1]],False)]
     for target,spelling,condition,truth in choices:
      ng=list(guards)
      if condition is not None:
       if E.is_constant(condition):
        if condition.term[1]is not truth:continue
       else:
        if any(L.normal(g)==L.normal(condition.term)and t!=truth for g,t in ng):continue
        if not any(L.normal(g)==L.normal(condition.term)and t==truth for g,t in ng):ng.append((condition.term,truth))
      E.need(len(ng)<=128,'unchanged owner guard depth');pending.append((target,tuple(env[x]for x in E.words(spelling)),ng,list(events),list(trace),copy.deepcopy(st)))
    break
   m=ASSIGN.fullmatch(line);out,op,spelling=m[1],m[2],m[3];args=tuple(env[x]for x in E.words(spelling));extra=json.loads(m[4])if m[4]else{};outs=outputs(out)
   if op=='const':values=(E.constant(extra['value'],outs[0][1]),)
   elif op=='int.cast':values=(E.cast(args[0],outs[0][1]),)
   elif op=='compare.eq':values=(E.compare('eq',*args),)
   else:values,event=invoke(op,args,extra,st);events=events+[event]
   E.need(tuple(v.tp for v in values)==tuple(t for _,t in outs),'whole owner instruction result types')
   env.update((n,v)for(n,_),v in zip(outs,values))
  else:raise ValueError('unterminated owner block')
 E.need(visited=={(b,i)for b,(_,ls)in blocks.items()for i in range(len(ls))},'every complete owner instruction covered')
 return dict(validated=checked,paths=finished,steps=steps,visited=sorted(visited),normal_returns_only=True,usize64_assumed=True,physical_nonalias_from_symbolic_names=False,successful_allocation_resource_contract_assumed=True)

class Spec:
 def __init__(self):self.st=state();self.events=[];self.guards=[]
 def op(self,name,*args,callee=None):
  values,event=invoke(name,args,dict(function=callee)if callee else{},self.st);self.events.append(event);return values
 def branch(self,value,truth):self.guards.append((value.term,truth))
 def end(self,*values):return dict(guards=self.guards,events=self.events,values=values)

def prove(raw):
 owner=E.V('buffer',('owner','state'),0,0);S=E.variable('new_slots');P=E.variable('new_pool');common=Spec();capacity,=common.op('call',S,P,callee='object_size');trial,ok=common.op('buffer.try_new',E.cast(capacity,'usize'));expected=[]
 failed=copy.deepcopy(common);failed.branch(ok,False);expected.append(failed.end(owner,trial,E.constant(3)))
 common.branch(ok,True);length,=common.op('buffer.len',owner);empty=E.compare('eq',length,E.constant(0,'usize'))
 init=copy.deepcopy(common);init.branch(empty,True);target,=init.op('borrow.mut',trial);init.op('call',target,S,P,callee='init_state');init.op('loan.end',target);expected.append(init.end(owner,trial,E.constant(0)))
 clone=copy.deepcopy(common);clone.branch(empty,False);source,=clone.op('borrow.read',owner);target,=clone.op('borrow.mut',trial);status,=clone.op('call',source,target,S,P,callee='clone_state');clone.op('loan.end',target);clone.op('loan.end',source);expected.append(clone.end(owner,trial,status))
 actual=execute(raw,[owner,S,P]);left=[L.payload({k:p[k]for k in('guards','events','values')})for p in actual['paths']];right=[L.payload(p)for p in expected];E.need(len(left)==len(right),'complete make_trial path count')
 for path in left:E.need(right.count(path)==1,'exact make_trial guards, owner origins, call effects and statuses');right.remove(path)
 E.need(not right,'no unchecked make_trial path');return dict(source=actual,allocation_failure_status=3,failure_has_no_borrows=True,initializer_status_is_ignored=True,clone_status_is_forwarded=True,loan_ends_match_parent_owners=True,all_global_owner_invariants_proved=False)
