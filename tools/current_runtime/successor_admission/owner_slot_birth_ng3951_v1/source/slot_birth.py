"""Complete source contract for zeroed slot birth, matching availability and handle lookup.

The theorem is conditional on a stable admitted owner and exclusive mutation.
All source blocks and normal paths are retained; there is no bound increase.
"""
import json
import descriptor_copy_ng as C
import history_effects_ng as H
from ssa_paths import Trace,body_parse,expr,need,pin,MAX
W=('buffer',0);K=('family',);I=('index',);S=('slots',);G=('generation',);A=('active',);ROW=('selected_slot_row',)
MAXG=(1<<32)-1
def add(a,b):return expr('int.add.wrap',a,b)
def sub(a,b):return expr('int.sub.wrap',a,b)
def mul(a,b):return expr('int.mul.wrap',a,b)
def cmp(n,a,b):return expr('compare.'+n,a,b)
def callseq(t,p):return[t['events'][i]for i in p['events']]
def call_value(v,t,e):
 need(isinstance(v,tuple)and len(v)>=6 and v[0]=='call_result','actual source call expression')
 need(v[1]==(t['unit'],t['function'])and v[2:4]==(e['block'],e['position'])and v[5]==tuple(e['target'])and v[6:]==e['arguments'],'exact source call identity and arguments')
def complete(ts,body):
 need(set().union(*(set(t['blocks_visited'])for t in ts))==set(body_parse(body)[3]),'all complete function source blocks covered')
def canon(v):
 if not isinstance(v,tuple):return v
 if v and v[0]=='call_result':
  need(v[5][1]=='so_slot_at'and v[6:]==(W,K,I),'only selected row expression normalized')
  need(v[4]==0,'selected row called before any mutable operation');return ROW
 if v and v[0]=='read':
  need(v[1]=='so_uget'and v[2]==W,'only exact owner word reads normalized')
  address=canon(v[3])
  if address==16:need(v[4]==0,'capacity read precedes the row calculation');return S
  if address==ROW:need(v[4]==1,'generation is read before all writes');return G
  if address==add(ROW,8):need(v[4]==1,'live word is read before all writes');return A
  raise ValueError('unclassified row read')
 return tuple(canon(x)for x in v)

def scan(vm,exports,name):
 key=exports[name]
 entry=vm.run(key,cuts=('b1',));loop=vm.run(key,start='b1',initial_values=(W,K,I),cuts=('b1',))
 complete([entry,loop],vm.definitions[key])
 need(not entry['events']and len(entry['returns'])==1 and entry['returns'][0]['target']=='b1'and entry['returns'][0]['values']==(W,('parameter',1),1),'scan starts at exact index one')
 expected={
  'exhausted':{cmp('le',I,S):False},
  'occupied':{cmp('le',I,S):True,cmp('eq',A,0):False},
  'generation_exhausted':{cmp('le',I,S):True,cmp('eq',A,0):True,cmp('lt',G,MAXG):False},
  'eligible':{cmp('le',I,S):True,cmp('eq',A,0):True,cmp('lt',G,MAXG):True}}
 rows=[];seen=set()
 for p in loop['returns']:
  conditions={canon(k):v for k,v in p['conditions']};matches=[n for n,c in expected.items()if conditions==c]
  need(len(matches)==1,'exact complete slot eligibility partition');case=matches[0];need(case not in seen,'one path per slot eligibility case');seen.add(case)
  es=callseq(loop,p);need(all(e['operation']=='call'for e in es),'all slot operations are explicit calls');names=[e['target'][1]for e in es]
  if case=='exhausted':
   need(p['values']==(0,)and not p.get('target')and names==['so_uget']and es[0]['arguments']==(W,16),'exhaustion is readonly zero return')
  else:
   need(names[:3]==['so_uget','so_slot_at','so_uget'],'exact stable capacity and row/live prefix')
   need(es[0]['arguments']==(W,16)and es[1]['arguments']==(W,K,I),'same owner, family and loop index')
   row=es[2]['arguments'][1];need(isinstance(row,tuple)and row[0]=='add'and row[2]==8,'live word exact row plus eight');row=row[1];call_value(row,loop,es[1])
   need(es[2]['arguments']==(W,add(row,8)),'complete live word read')
   if case in('occupied','generation_exhausted'):
    want=['so_uget','so_slot_at','so_uget']+(['so_uget']if case=='generation_exhausted'else[])
    need(names==want and p.get('target')=='b1'and p['values']==(W,K,add(I,1)),'readonly exact advancing edge')
    if case=='generation_exhausted':need(es[3]['arguments']==(W,row),'same row generation predicate')
   elif name=='so_slot_available':
    need(names==['so_uget','so_slot_at','so_uget','so_uget']and es[3]['arguments']==(W,row)and p['values']==(1,)and not p.get('target'),'availability exactly recognizes eligible row without writes')
   else:
    need(names==['so_uget','so_slot_at','so_uget','so_uget','so_uget','so_fill_range','so_uput','so_uput','so_handle'],'complete slot birth event order')
    need(es[3]['arguments']==es[4]['arguments']==(W,row),'both generation reads precede zero fill')
    need(es[5]['arguments']==(W,row,64,0),'whole selected row zeroed')
    newgen=es[6]['arguments'][2];need(canon(newgen)==add(G,1),'exact guarded generation increment')
    need(es[6]['arguments']==(W,row,newgen)and es[7]['arguments']==(W,add(row,8),1),'only generation and live words restored after full zero')
    need(es[8]['arguments']==(K,I,newgen),'exact generation/family/index handle arguments');need(len(p['values'])==1 and not p.get('target'),'successful birth returns only its handle');call_value(p['values'][0],loop,es[8])
  rows.append(dict(classification=case,path=p,events=es))
 need(seen==set(expected),'all four slot cases covered')
 return dict(function=name,complete_segments=[entry,loop],complete_partition=rows,loop_domain='1 <= index <= slots+1; 4 <= slots <= 65536',no_write_on_backedge_or_exhaustion=True)

def handle_and_row(vm,exports):
 K0=('parameter',0);I1=('parameter',1);G2=('parameter',2)
 handle=vm.run(exports['so_handle']);complete([handle],vm.definitions[exports['so_handle']])
 want=expr('bit.or',expr('bit.or',expr('int.shl.checked',G2,32),expr('int.shl.checked',K0,24)),I1)
 need(not handle['events']and len(handle['returns'])==1 and handle['returns'][0]['values']==(want,),'complete actual handle encoding')
 row=vm.run(exports['so_slot_at']);complete([row],vm.definitions[exports['so_slot_at']])
 need(len(row['events'])==1 and row['events'][0]['target'][1]=='so_uget'and row['events'][0]['arguments']==(W,16),'row geometry reads exact stable capacity')
 rs=('read','so_uget',W,16,0);k=('parameter',1);i=('parameter',2)
 want=add(mul(sub(add(mul(sub(k,1),rs),i),1),64),128)
 need(len(row['returns'])==1 and row['returns'][0]['values']==(want,),'complete slot-relative address formula')
 # All index and family cases are finite; generation stays symbolic through its
 # exact high-word interval. No sampled generations stand in for that interval.
 count=0;maximum_low=0
 for family in range(1,9):
  for index in range(1,65537):
   low=(family<<24)|index
   need(low==family*(1<<24)+index and (low&((1<<24)-1))==index and ((low>>24)&255)==family and low<(1<<32),'all bounded low-word encodings')
   count+=1;maximum_low=max(maximum_low,low)
 need((MAXG<<32)+maximum_low<=MAX and (1<<32)>maximum_low,'whole symbolic high-word separation and nonwrapping handle range')
 max_row_end=139264+128+512*65536
 need(max_row_end<139264+144+552*65536 and max_row_end<1<<64,'complete stable owner row upper bound')
 return dict(handle_source=handle,row_source=row,universal_handle_decomposition=dict(low_word_cases=count,maximum_low_word=maximum_low,generation_domain=[1,MAXG],formula='h = generation*2^32 + family*2^24 + index',high_word='floor(h/2^32) = generation because 0 <= low < 2^32',family='(h>>24)&255 = family',index='h&(2^24-1) = index',strictly_positive=True,checked_shifts_nontrapping=True),
  geometry=dict(slot_domain=[4,65536],family_domain=[1,8],index_domain='1 <= index <= slots',logical_row='128+64*((family-1)*slots+index-1)',lower_bound=128,logical_upper_end='128+512*slots',all_other_rows_disjoint=True,physical_prefix=139264,maximum_physical_row_end=max_row_end,full_owner_and_pool_separation_still_required=True))

def lookup(vm,exports):
 t=vm.run(exports['so_slot_lookup']);complete([t],vm.definitions[exports['so_slot_lookup']])
 k=('parameter',1);h=('parameter',2);index=expr('bit.and',h,(1<<24)-1);generation=expr('int.shr.checked',h,32)
 slot_calls=[e for e in t['events']if e['target'][1]=='so_slot_at'];need(len(slot_calls)==1 and slot_calls[0]['arguments']==(W,k,index),'lookup resolves exact decoded family and index')
 candidates=[p for p in t['returns']if p['values']!=(0,)];need(len(candidates)==1,'one complete conditional lookup candidate')
 selected=candidates[0]['values'][0]
 need(isinstance(selected,tuple)and len(selected)==4 and selected[0]=='select'and selected[2]==0,'actual final live-word select is retained')
 value=selected[3];call_value(value,t,slot_calls[0]);need(value[4]==0,'lookup geometry is unchanged')
 bad=[cmp('eq',k,0),cmp('gt',k,8),cmp('ne',expr('bit.and',expr('int.shr.checked',h,24),255),k),cmp('eq',index,0),cmp('gt',index,('read','so_uget',W,16,0)),cmp('eq',generation,0),cmp('ne',('read','so_uget',W,value,1),generation),cmp('ne',('read','so_uget',W,add(value,8),1),1)]
 wanted={condition:False for condition in bad[:-1]}
 need(dict(candidates[0]['conditions'])==wanted and selected==('select',bad[-1],0,value),'complete guarded prefix and exact final live select')
 for p in t['returns']:
  conditions=dict(p['conditions']);need(set(conditions)<=set(bad),'no omitted lookup predicate')
  need(all(e['operation']=='call'and e['target'][1]in('so_uget','so_slot_at')for e in callseq(t,p)),'whole lookup has only proved readonly primitives')
  if p['values']==(0,):need(any(conditions.get(c)is True for c in bad),'every zero return rejects an actual bad predicate')
 return dict(complete_trace=t,success_predicate_count=len(bad),same_handle_after_birth_resolves_same_row_under_stable_owner=True)

def prove(definitions,resolutions,exports):
 vm=Trace(definitions,resolutions)
 closure=[H.effect_closure(n,definitions,resolutions,exports)for n in('so_slot_at','so_handle','so_slot_available')]
 need(all(not row['terror_boundary_present']for row in closure),'all slot eligibility helpers strictly readonly')
 primitive_traces={n:vm.run(exports[n],{3:0}if n in('memory_fill','so_fill_range')else None)for n in sorted(C.PRIMITIVES)}
 primitives=C.check_primitives(primitive_traces)
 available=scan(vm,exports,'so_slot_available');new=scan(vm,exports,'so_slot_new');codec=handle_and_row(vm,exports);resolved=lookup(vm,exports)
 return dict(schema='heptatorch.slot-birth-source.v1',status='PASS_CONDITIONAL_COMPLETE_SLOT_BIRTH_AND_LOOKUP',whole_ssa_types=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],readonly_closures=closure,exact_memory_primitives=dict(results=primitives,traces=primitive_traces),available=available,birth=new,handle_and_geometry=codec,lookup=resolved,
 induction=dict(initial_index=1,step='Every nonterminal loop edge is readonly and increments index by exactly one.',variant='slots+1-index',terminal='An eligible row returns, or index=slots+1 exhausts; at most slots examined rows.',same_eligibility='Both functions have the exact same four partitions and readonly preceding rows, so availability=1 implies subsequent birth succeeds if relevant owner bytes are unchanged.',zero_fields='Successful birth clears all 64 bytes, writes only generation[0,8) and live[8,16), and leaves every byte[16,64) zero.',frame='Under the stable valid row geometry, no byte outside the selected complete row is written.'),
 mandatory_premises=['stable admitted owner with 4<=slots<=65536 and valid complete row storage','family in 1..8','exclusive mutable access, with relevant bytes unchanged between availability and birth','all live descriptors and pool allocations separated from slot metadata'],global_memory_induction_complete=False,source33_admitted=False,original_guard_budgets_unchanged=True,native_executed=False)
