"""Conditional complete release frame, source transition composition and legal-state duties."""
import copy
import release_callers as C
import caller_integer_bounds as B
E,L,A=C.E,C.L,C.A
P=B.P
v=E.variable;c=E.constant;add=E.add;sub=E.subtract;mul=E.multiply

def tup(x):return tuple(tup(y)for y in x)if isinstance(x,list)else x
def expr(p):return L.payload(p.word())['expression']
def same_json(a,b):return L.normal(tup(a))==L.normal(tup(b))
def guard(path,left,op,right,truth=True):
 condition=E.compare(op,left.word(),right.word()).term
 return any(L.normal(tup(g))==L.normal(condition)and t is truth for g,t in path['guards'])

def positive_conjunct(path,left,op,right):
 wanted=L.normal(E.compare(op,left.word(),right.word()).term)
 def present(g):
  if L.normal(tup(g))==wanted:return True
  return g[0]=='bool_and'and any(present(x)for x in g[1])
 return any(t is True and present(g)for g,t in path['guards'])

def remove_source(b):
 sig=L.callsignatures(C.scalars(b));w=v('owner','mutbuf');S=A.bounded('slots',4,65536);F=A.bounded('count',1,65537);J=A.bounded('index',0,65536);Q=A.bounded('next_offset',0,1<<30);Z=A.bounded('next_length',16,1<<30);base=A.free_base(S);row=A.free_row(S,J);nextrow=A.free_row(S,add(J,c(1)))
 initial=[(w,A.physical(c(16)),S),(w,A.physical(c(32)),F),(w,A.physical(nextrow),Q),(w,A.physical(add(nextrow,c(8))),Z)]
 sp=C.Spec(initial);sp.call('so_uget',w,c(16));sp.call('so_uget',w,c(32));entry=C.segment(b['so_extent_remove'],[w,J],sig,cuts=('b1',),initial=initial);L.match(entry,[sp.end(target='b1',arguments=[w,base,F,J])],'complete conditional remove entry')
 advance=C.Spec(initial);advance.branch(E.compare('lt',add(J,c(1)),F),True);q=advance.call('so_uget',w,nextrow);advance.call('so_uput',w,row,q);z=advance.call('so_uget',w,add(nextrow,c(8)));E.need(L.same(z,Z),'complete next-word read unaffected by preceding destination word');advance.call('so_uput',w,add(row,c(8)),z)
 end=C.Spec(initial);end.branch(E.compare('lt',add(J,c(1)),F),False);end.call('so_fill_range',w,A.free_row(S,sub(F,c(1))),c(16),c(0));end.call('so_uput',w,c(32),sub(F,c(1)))
 loop=C.segment(b['so_extent_remove'],[w,base,F,J],sig,start='b1',cuts=('b1',),initial=initial);L.match(loop,[advance.end(target='b1',arguments=[w,base,F,add(J,c(1))]),end.end(c(0))],'complete conditional remove loop and last-row clear')
 _,_,_,blocks=E.parse(b['so_extent_remove']);sites={(n,i)for n,(_,lines)in blocks.items()for i in range(len(lines))};visited={tuple(t)for r in(entry,loop)for t in r['visited']};E.need(sites==visited,'every remove source site accounted for')
 return dict(entry=entry,loop=loop,all_source_sites_covered=True,preconditions=['0 <= original_index < F <= S+1','original_index <= J <= F-1','all complete rows lie in admitted owner'],enclosing_writes=['count word [H+32,H+40)','free suffix [H+B+16*original_index,H+B+16*F)'],unchanged_slot_rows=True,ownership_hypotheses_proved_here=False)

def release_frame(proof):
 E.need(proof['status']=='PASS_CONDITIONAL_COMPLETE_RELEASE_TRANSITIONS'and proof['all_typed_source_instructions_covered'],'complete release source transitions required')
 E.need(proof['complete_blocks']==33 and proof['complete_instructions']==210 and proof['source_transition_step_budget']==4096 and proof['source_guard_depth_budget']==128,'fixed complete source and budgets')
 S,F,J=P.var('slots'),P.var('free_count'),P.var('index');H=E.H;B0=128+512*S;free=H+B0+16*J;count=H+32;rows=[];segments=proof['complete_segments']
 E.need(set(segments)=={'entry','overlap-loop','adjacency-loop','insertion-loop','coalescing-loop'},'all complete source segments')
 for name,segment in sorted(segments.items()):
  for i,path in enumerate(segment['paths']):
   for w in path['writes']:
    E.need(w['owner']['type']=='mutbuf'and w['owner']['expression']==['var','owner'],'same actual mutable owner')
    E.need(w['address']['type']==w['length']['type']=='u64','typed complete write interval')
    source=w['source'];address=w['address']['expression'];length=w['length']['expression'];classification=None
    if source in('so_uput','so_extent_remove:conditional-count-postword')and same_json(address,expr(P.const(count)))and same_json(length,expr(P.const(8))):classification='count word'
    elif source=='so_uput'and same_json(length,expr(P.const(8)))and any(same_json(address,expr(free+k))for k in(0,8)):
     if name=='adjacency-loop':E.need(guard(path,J,'lt',F),'active current row before store')
     elif name=='coalescing-loop':E.need(guard(path,J+1,'lt',F),'two current rows before coalescing store')
     elif name=='insertion-loop':pass # The preserved cutpoint invariant below supplies 0<=J<=F<=S.
     else:raise ValueError('unproved row writer segment')
     classification='whole free row'
    elif source=='so_extent_remove:conditional-enclosing-footprint':
     E.need(name in('adjacency-loop','coalescing-loop')and guard(path,J+1,'lt',F),'remove valid-index caller guard')
     E.need(same_json(address,expr(free+16))and same_json(length,expr(16*(F-J-1))),'exact complete remove suffix');classification='free suffix'
    else:raise ValueError('write outside complete proved release frame')
    rows.append(dict(segment=name,path=i,classification=classification,write=w,guards=path['guards']))
 E.need(rows,'nonempty complete release write population')
 # Check the actual edge into insertion carries J=F under F<S+1.
 incoming=[]
 for path in segments['adjacency-loop']['paths']:
  if path['kind']=='cut'and path['target']=='b24':
   E.need(guard(path,F,'ge',S+1,False),'only nonfull free count enters insertion');E.need(same_json(path['arguments'][4]['expression'],expr(F))and same_json(path['arguments'][5]['expression'],expr(F)),'insertion starts exactly at count');incoming.append(path)
 E.need(len(incoming)==1,'one complete insertion entry')
 for path in segments['insertion-loop']['paths']:
  if path['kind']=='cut'and path['target']=='b24':
   actual=path['arguments'][5]['expression'];E.need(same_json(actual,expr(J))or same_json(actual,expr(J-1)),'only stop or backward insertion transition')
   E.need(same_json(path['arguments'][4]['expression'],expr(F)),'insertion count unchanged on backedge')
   if same_json(actual,expr(J-1)):E.need(positive_conjunct(path,J,'gt',P.const(0)),'backward step cannot underflow')
 # Exact may-have-written fixed point over all actual cutpoint edges.
 starts={r['start']:name for name,r in segments.items()};E.need(len(starts)==5,'unique complete cutpoint starts');pending=[(segments['entry']['start'],False)];seen=set();terminals=[]
 while pending:
  start,prior=pending.pop()
  if(start,prior)in seen:continue
  seen.add((start,prior))
  for i,path in enumerate(segments[starts[start]]['paths']):
   changed=prior or bool(path['writes'])
   if path['kind']=='cut':E.need(path['target']in starts,'every continuation covered');pending.append((path['target'],changed))
   else:
    value=path['value']['expression'];E.need(value in(['const',0],['const',9]),'all normal source statuses covered');E.need(value==['const',0]or not changed,'nonzero normal return has no preceding write');terminals.append(dict(segment=starts[start],path=i,status=value[1],may_have_written=changed))
 return dict(complete_writes=rows,write_records=len(rows),actual_insertion_entries=incoming,normal_return_phase_fixed_point=dict(states=sorted(seen),terminals=terminals,all_normal_nonzero_returns_preserve_owner=True),conditional_frame=dict(count=[H+32,H+40],free_start='H+128+512*S',free_end='H+144+528*S',preserves=['S and P headers','all eight families of complete slot rows','all data pool bytes','physical prefix before H'],premises=['admitted stable owner layout','legal initial free count and sorted disjoint free list','valid-index remove contract','exclusive mutable access throughout normal call']),global_ownership_proved=False)
