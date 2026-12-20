"""Specialize full typed size/initializer equations under stated premises.

Only exact admitted unsigned facts and exact call/length substitutions are
used. Unknown terms remain unknown and cannot select a successful path.
"""
import functools,json
import address_word_derivation as E
import allocator_loop_derivation as L
from caller_frame_composition import tup

def word(term):
 E.need(not(term[0]=='const'and type(term[1])is bool),'a Boolean cannot become an unsigned size');return E.V('u64',term,0,E.MAX)
class Rewrite:
 def __init__(self,bindings):self.bindings={L.normal(t):(r,why)for t,r,why in bindings};self.used=[]
 def run(self,term):
  t=tup(term);key=L.normal(t)
  if key in self.bindings:
   result,why=self.bindings[key];self.used.append(dict(actual=term,replacement=result,basis=why));return result
  op=t[0]
  if op in('const','var'):return t
  if op in('add64','mul64'):
   values=[word(self.run(x))for x in t[1]];f=E.add if op=='add64'else E.multiply;return functools.reduce(f,values,E.constant(0 if op=='add64'else 1)).term
  if op=='compare':
   name,a,b=t[1],self.run(t[2]),self.run(t[3]);E.need(name in('eq','ne','lt','le','gt','ge'),'only typed unsigned source comparisons')
   if a[0]==b[0]=='const':
    tp='bool'if type(a[1])is bool else'u64';E.need(type(a[1])is type(b[1]),'same exact constant comparison type');return E.compare(name,E.constant(a[1],tp),E.constant(b[1],tp)).term
   if L.normal(a)==L.normal(b):return('const',name in('eq','le','ge'))
   return('compare',name,a,b)
  if op in('bool_or','bool_and'):
   values=[self.run(x)for x in t[1]];known=[x[1]for x in values if x[0]=='const'and type(x[1])is bool];unknown=[x for x in values if not(x[0]=='const'and type(x[1])is bool)]
   if(op=='bool_or'and True in known)or(op=='bool_and'and False in known):return('const',op=='bool_or')
   if not unknown:return('const',op=='bool_and')
   return unknown[0]if len(unknown)==1 else(op,tuple(unknown))
  if op=='select':
   condition=self.run(t[1]);left,right=self.run(t[2]),self.run(t[3])
   if condition[0]=='const'and type(condition[1])is bool:return left if condition[1]else right
   return('select',condition,left,right)
  # No fresh/zero/readonly assumption is manufactured for an unknown term.
  return t

def prove(caller,owner):
 S=E.variable('slots');P=E.variable('pool');c=E.constant;size=E.add(E.add(c(144),E.multiply(c(552),S)),P);whole=E.add(c(E.H),size)
 facts=[]
 for op,value,bound,why in[('lt',S,4,'admitted S>=4'),('gt',S,65536,'admitted S<=65536'),('lt',P,16,'admitted P>=16'),('gt',P,1<<30,'admitted P<=2^30')]:facts.append((E.compare(op,value,c(bound)).term,('const',False),why))
 facts.extend([(E.bit_and(S,E.subtract(S,c(1))).term,c(0).term,'explicit admitted S&(S-1)==0'),(E.bit_and(P,c(15)).term,c(0).term,'explicit admitted P&15==0')]);rewrite=Rewrite(facts);sources=caller['primitive_basis']['primitives']['complete_source_derivations'];paths=[];admitted=[]
 for p in sources['so_state_size']['paths']:
  guards=[(rewrite.run(g),truth)for g,truth in p['guards']];E.need(all(g[0]=='const'and type(g[1])is bool for g,t in guards),'every actual size admission branch decided from explicit facts');possible=all(g[1]==truth for g,truth in guards);value=rewrite.run(p['value']['expression']);paths.append(dict(actual_path=p,rewritten_guards=guards,rewritten_result=value,admissible=possible))
  if possible:E.need(L.normal(value)==L.normal(size.term),'actual admitted size is exact D(S)+P');admitted.append(p)
 E.need(len(admitted)==1,'exactly one admitted complete size path')
 obj=Rewrite([(E.variable('so_state_size_result').term,size.term,'complete so_state_size result specialized above')]);op=sources['object_size']['paths'];E.need(len(op)==1 and not op[0]['guards'],'whole object size has one unconditional path');ov=obj.run(op[0]['value']['expression']);E.need(L.normal(ov)==L.normal(whole.term),'actual object_size uses the same complete size result')
 loan=E.variable('owner','mutbuf');length=('length',loan.term);abstract=('so_state_size',(S.term,P.term));init=Rewrite([(length,whole.term,'successful allocation exact requested length under explicit pinned resource contract; usize64'),(abstract,size.term,'same complete source-derived so_state_size with same formal arguments')]);ipaths=[];success=[]
 for p in caller['primitive_basis']['initialization']['segments']['init_state']['paths']:
  guards=[(init.run(g),truth)for g,truth in p['guards']];E.need(all(g[0]=='const'and type(g[1])is bool for g,t in guards),'actual initializer mismatch is resolved only after exact allocation-length substitution');possible=all(g[1]==truth for g,truth in guards);ipaths.append(dict(actual_guard=p['guards'],rewritten_guards=guards,actual_result=p['value'],admissible=possible))
  if possible:E.need(p['value']['expression']==['const',1],'admitted initializer actually returns1');success.append(p)
 E.need(len(success)==1,'exactly one admitted initializer path')
 # Bind the caller argument origins; these are not replacements based on names.
 initpaths=[p for p in owner['source']['paths']if any(e.get('callee')=='init_state'for e in p['events'])];E.need(len(initpaths)==1,'one actual initializer caller path');path=initpaths[0];alloc=next(e for e in path['events']if e['op']=='buffer.try_new');objcall=next(e for e in path['events']if e.get('callee')=='object_size');call=next(e for e in path['events']if e.get('callee')=='init_state');E.need(alloc['arguments'][0]['expression']==objcall['results'][0]['expression'],'actual allocation amount comes from actual object_size result');E.need(call['arguments'][1:]==objcall['arguments'],'actual init_state receives identical capacity operands');parent=call['arguments'][0]['expression'];E.need(parent[0]=='loan'and parent[2]=='mutbuf'and parent[3]==alloc['results'][0]['expression'],'actual initializer mutable loan belongs to actual trial allocation')
 E.need(path['values'][2]['expression']==['const',0],'actual caller returns0 after ignored initializer result')
 return dict(status='PASS_COMPLETE_INITIALIZER_LENGTH_AND_STATUS_COMPOSITION',capacity_premise_rewrites=L.payload(facts),complete_size_paths=paths,exact_object_size_rewrite=dict(actual_path=op[0],rewritten_result=ov,substitutions=obj.used),initializer_paths=ipaths,exact_successful_initializer_path=success[0],initializer_length_substitutions=init.used,actual_owner_argument_origin_events=[objcall,alloc,call],ignored_initializer_result_conditionally_discharged=True,admission_bounds_and_bit_conditions_are_explicit_premises=True,allocation_exact_length_is_resource_premise=True,unknown_term_simplification=False,whole_owner_legality_proved=False)
