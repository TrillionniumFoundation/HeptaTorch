"""Whole typed functions plus symbolic ordered-read cuts; no native execution.

getw is the sole explicit cut: each call can return an independent u64, mutate
the abstract state, or trap.  Exact original prefix and suffix stay byte equal.
"""
from pathlib import Path
import copy,hashlib,importlib.util,json,random,re
D=Path(__file__).resolve().parent
VM_PATH=Path('/workspace/scratch/d5c0a953b5f8/precision-copy112-autograd-v1/TYPED_CFG_VALIDATOR_V2.py')
spec=importlib.util.spec_from_file_location('ordered_original_vm',VM_PATH);T=importlib.util.module_from_spec(spec);spec.loader.exec_module(T)
runtime=Path('/tmp/heptatorch-copy112-complex-logical-not-source110-v1/candidate/source82/tools/current_runtime/source/runtime.hepta').read_text()
HEAD=re.compile(r'^fn \w+[^\n]* entry\([^\n]*\)$',re.M)
signatures={h['name']:h for h in (T.signature(x[0])for x in HEAD.finditer(runtime))};assert len(signatures)==4470
packet=json.loads((D/'ORDERED_COMPACTION_CANDIDATES.json').read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
class ExternalTrap(Exception):pass
class Symbol:
 def __init__(self,terms,trace,truth):self.terms=frozenset(terms);self.trace=trace;self.truth=truth
 def __or__(self,other):
  if type(other)is int:assert other==0;return self
  assert isinstance(other,Symbol) and self.trace is other.trace and self.truth==other.truth
  return Symbol(self.terms|other.terms,self.trace,self.truth)
 def __ror__(self,other):return self.__or__(other)
 def __eq__(self,other):
  assert type(other)is int and other==0
  self.trace.append(dict(predicate='bitwise_or_of_independent_u64_words_equals_zero',terms=sorted(self.terms)))
  return not self.terms or self.truth
def run(text,params,words=None,trap=None,symbolic_truth=False):
 name=T.signature(text)['name'];state=bytearray(b'\x31\x72\xb1\x44');addresses=[];predicates=[]
 def getw(s,addr):
  assert s is state;index=len(addresses);addresses.append(dict(ordinal=index,address=addr,state_before=list(state)))
  s[index%4]=(s[index%4]+index*17+29)&255
  if trap==index:raise ExternalTrap('selected original getw refusal')
  return Symbol({index},predicates,symbolic_truth)if words is None else words[index]
 vm=T.VM({name:text},externals={'getw':getw},cuts={(name,'g31'),(name,'g356'),(name,'bad')},maximum_steps=10000)
 vm.functions[name]=copy.deepcopy(vm.functions[name]);vm.functions[name]['entry']='g149'
 try:vm.run(name,[state,*params]);raise AssertionError('unobserved exit')
 except T.Cut as c:outcome=dict(kind='original_successor',block=c.block,args=['state'if x is state else x for x in c.args_at_cut])
 except ExternalTrap as e:outcome=dict(kind='external_trap',ordinal=trap,message=str(e))
 return dict(reads=addresses,predicates=predicates,state_after=list(state),exit=outcome)
def complete_check(item,after=None,quick=False):
 old=item['before']['whole_utf8'];new=after or item['after']['whole_utf8'];name=item['function']
 oldtyped=T.validate(T.parse(old),signatures);newtyped=T.validate(T.parse(new),signatures)
 e=item['edits'][0];pos=e['offset'];end=pos+len(e['before_utf8']);assert old[:pos]==new[:pos]
 if after is None:
  assert old[end:]==new[pos+len(e['after_utf8']):] and old[:pos]+e['after_utf8']+old[end:]==new
  assert new[:pos]+e['before_utf8']+new[pos+len(e['after_utf8']):]==old
  assert pin(old.encode())=={k:item['before'][k]for k in('bytes','sha256')} and pin(new.encode())=={k:item['after'][k]for k in('bytes','sha256')}
 boundaries=[(0,0,0),(9,1,5),((1<<64)-1,(1<<64)-1,64),(5,(1<<64)-24,(1<<64)-1),(17,(1<<64)-665,0)]
 symbolic=[]
 for params in boundaries:
  for truth in (False,True):
   x=run(old,params,symbolic_truth=truth);y=run(new,params,symbolic_truth=truth);assert x==y,('symbolic exact trace',name,params,truth,x,y)
   assert len(x['reads'])==51 and x['predicates']==[dict(predicate='bitwise_or_of_independent_u64_words_equals_zero',terms=item['included_ordinals'])]
   symbolic.append(dict(params=list(params),zero_predicate_branch=truth,result=x))
 traps=[]
 for i in range(51):
  params=(0x123456789abcdef0,(1<<64)-300,0x778899);x=run(old,params,trap=i);y=run(new,params,trap=i);assert x==y,('all getw trap prefixes',name,i)
  traps.append(dict(trap=i,result=x))
 concrete=[];wordsets=[[0]*51,[(1<<64)-1]*51]
 if not quick:
  for at in range(51):
   for v in (1,1<<31,1<<63,(1<<64)-1):
    w=[0]*51;w[at]=v;wordsets.append(w)
  rng=random.Random(180051)
  wordsets.extend([[rng.getrandbits(64)for _ in range(51)]for _ in range(16)])
 for i,w in enumerate(wordsets):
  params=(187,(1<<64)-32,64);x=run(old,params,words=w);y=run(new,params,words=w);assert x==y,('concrete exact trace',name,i,x,y)
  concrete.append(dict(input_words=w,result=x))
 return dict(function=name,whole_before=pin(old.encode()),whole_after=pin(new.encode()),original_typed=oldtyped,current_typed=newtyped,complete_symbolic_boundaries=symbolic,all_external_trap_prefixes=traps,concrete_boundaries=concrete,original_prefix_and_suffix_byte_equal=True,proof_scope='complete typed source; sole explicit getw cut inside exact metadata block; no native or full-owner qualification')

results=[complete_check(item)for item in packet['functions']]
mutants=[]
def mutation(item,label,old,new):
 text=item['after']['whole_utf8'];assert text.count(old)==1 and old!=new;changed=text.replace(old,new,1);T.validate(T.parse(changed),signatures)
 try:
  for words in ([0]*51,[(1<<64)-1]*51):
   assert run(item['before']['whole_utf8'],(187,(1<<64)-32,64),words=words)==run(changed,(187,(1<<64)-32,64),words=words),('concrete boundary counterexample',label,words)
  complete_check(item,changed,quick=True)
 except (AssertionError,T.Trap,IndexError)as error:mutants.append(dict(function=item['function'],label=label,whole_mutant_utf8=changed,mutant=pin(changed.encode()),rejection_type=type(error).__name__,rejection=str(error)[:1600]))
 else:raise AssertionError(('mutation accepted',label))
for item in packet['functions']:
 m=item['allow_mask'];mutation(item,'flip field0 contribution',f'om_allow_mask:u64 = const() {{"value":{m}}}',f'om_allow_mask:u64 = const() {{"value":{m^1}}}')
item=packet['functions'][0]
mutation(item,'wrong initial address','om_first:u64 = const() {"value":24}','om_first:u64 = const() {"value":32}')
mutation(item,'short read population','om_last:u64 = const() {"value":50}','om_last:u64 = const() {"value":49}')
mutation(item,'extra read population','om_last:u64 = const() {"value":50}','om_last:u64 = const() {"value":51}')
mutation(item,'skip index','om_next_index:u64 = int.add.wrap(index_om,om_one)','om_next_index:u64 = int.add.wrap(index_om,om_four)')
mutation(item,'nonterminating index','om_next_index:u64 = int.add.wrap(index_om,om_one)','om_next_index:u64 = int.add.wrap(index_om,om_zero)')
mutation(item,'discard all reads','om_contribution:u64 = select(om_allowed,om_word,om_zero)','om_contribution:u64 = select(om_allowed,om_zero,om_zero)')
mutation(item,'wrong zero contribution','om_zero:u64 = const() {"value":0}','om_zero:u64 = const() {"value":1}')
mutation(item,'wrong OR mask shift','om_allow_bits:u64 = int.shr.checked(om_allow_mask,index_om)','om_allow_bits:u64 = int.shr.checked(om_allow_mask,om_next_index)')
mutation(item,'wrong step lane','om_shift:u64 = int.mul.wrap(om_nibble,om_four)','om_shift:u64 = int.mul.wrap(om_nibble,om_eight)')
mutation(item,'wrong step mask','om_step_units:u64 = bit.and(om_step_bits,om_fifteen)','om_step_units:u64 = bit.and(om_step_bits,om_one)')
value=item['packed_step_constants'][0];mutation(item,'corrupt packed complete step table',f'om_steps0:u64 = const() {{"value":{value}}}',f'om_steps0:u64 = const() {{"value":{value+16}}}')
mutation(item,'duplicate effectful read','  om_word:u64 = call(s_om,om_address) {"function":"getw"}','  om_word_duplicate:u64 = call(s_om,om_address) {"function":"getw"}\n  om_word:u64 = call(s_om,om_address) {"function":"getw"}')
mutation(item,'wrong node successor','g31(s_om_done,node_om_done,p_om_done,rank_om_done)','g31(s_om_done,rank_om_done,p_om_done,rank_om_done)')
mutation(item,'wrong successor predicate','branch om_done_ok g31(s_om_done,node_om_done,p_om_done,rank_om_done) bad()','branch om_done_ok bad() g31(s_om_done,node_om_done,p_om_done,rank_om_done)')
report=dict(schema='r54.copy112.ordered-metadata-loop.complete-cut-check.v1',status='PASS_LOCAL_WHOLE_TYPED_AND_EXPLICIT_READ_CUTS',source=packet['source'],vm=pin(VM_PATH.read_bytes()),functions=results,negative_mutants=mutants,production_source_tree_modified=False,compiled=False,native_executed=False,measured_image_size=None,all_copy7_after_bytes_unchanged=True,all_complex_and_logical_not_bytes_unchanged=True)
import gzip
result=enc(report);(D/'COMPLETE_ORDERED_COMPACTION_CHECK.json').write_bytes(result);packed=gzip.compress(result,mtime=0);(D/'COMPLETE_ORDERED_COMPACTION_CHECK.json.gz').write_bytes(packed)
summary=dict(status=report['status'],functions=len(results),symbolic_boundaries=sum(len(x['complete_symbolic_boundaries'])for x in results),trap_prefixes=sum(len(x['all_external_trap_prefixes'])for x in results),concrete_cases=sum(len(x['concrete_boundaries'])for x in results),typed_mutants_rejected=len(mutants),result=pin(result),compressed=pin(packed),source=packet['source'],compiled=False,native_executed=False)
(D/'LOCAL_SUMMARY.json').write_bytes(enc(summary));print(json.dumps(summary,sort_keys=True))

