"""Meaningful source/effect regressions for the new migration composition."""
import copy,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'basis'))
import migration_common as D
import owner_flow as O
import clone_flow as K
import migration_zero_tail as T
import initializer_composition as INIT
import caller_integer_bounds as IB
E,L,A,C=K.E,K.L,K.A,K.C

def clone_observe(b):
 src=E.variable('source','readbuf');dst=E.variable('destination','mutbuf');S0=A.bounded('old_slots',4,65536);S1=A.bounded('new_slots',4,65536);P0=A.bounded('old_pool',16,1<<30);P1=A.bounded('new_pool',16,1<<30);initial=[(src,A.physical(E.constant(16)),S0),(src,A.physical(E.constant(24)),P0)];before=K.M.Memory;K.M.Memory=lambda bindings=():C.Memory(bindings,[(src,dst)])
 try:return K.M.segment(b['clone_state'],[src,dst,S1,P1],L.callsignatures(C.scalars(b)),K.summary,initial=initial)
 finally:K.M.Memory=before

def main():
 root,out,paths,before,b,old,deps=D.begin();rows=[]
 try:
  owner_source=b['make_trial'];clone_source=b['clone_state'];migration_source=b['so_state_migrate']
  specifications=[
   ('allocation-failure-status','make_trial','"value":3','"value":0',True,'exact make_trial'),
   ('allocation-request-origin','make_trial','int.cast(capacity)','int.cast(pool)',True,'exact make_trial'),
   ('initializer-capacity-order','make_trial','call(m2,slots2,pool2)','call(m2,pool2,slots2)',True,'exact make_trial'),
   ('initializer-target-owner','make_trial','borrow.mut(t2)','borrow.mut(s2)',True,'exact make_trial'),
   ('initializer-status-policy','make_trial','ret(s2,t2,good2)','ret(s2,t2,initialized)',True,'exact make_trial'),
   ('clone-status-swallowed','make_trial','ret(s3,t3,good3)','ret(s3,t3,slots3)',True,'exact make_trial'),
   ('conflicting-read-write-loan','make_trial','borrow.mut(t3)','borrow.mut(s3)',True,'no conflicting loans'),
   ('duplicate-loan-end','make_trial','_ = loan.end(target3)','_ = loan.end(source3)',True,'end a currently live loan'),
   ('duplicate-linear-owner-return','make_trial','ret(s3,t3,good3)','ret(s3,s3,good3)',True,'linear owner returns'),
   ('unknown-owner-callee','make_trial','"function":"clone_state"','"function":"unknown_effect"',False,'known complete callee'),
   ('clone-prefix-crosses-slot-region','clone_state','"value":139264','"value":140000',True,'complete guards/results/effects/arguments'),
   ('clone-capacity-comparison','clone_state','compare.eq(v18,v10)','compare.ne(v18,v10)',True,'complete guards/results/effects/arguments'),
   ('migration-status-swallowed','clone_state','ret(v37)','ret(v33)',True,'complete guards/results/effects/arguments'),
   ('same-size-copy-emptied','clone_state','buffer.copy_range(v21,v20,v31,v31,v32)','buffer.copy_range(v21,v20,v31,v31,v31)',True,'complete guards/results/effects/arguments'),
   ('prefix-source-offset-shifted','clone_state','buffer.copy_range(v25,v24,v35,v35,v36)','buffer.copy_range(v25,v24,v35,v36,v36)',True,'complete guards/results/effects/arguments'),
   ('slots-compared-to-pool','clone_state','compare.eq(v5,v2)','compare.eq(v5,v3)',True,'complete guards/results/effects/arguments'),
   ('unknown-clone-callee','clone_state','"function":"so_state_migrate"','"function":"unknown_effect"',False,'no unknown callee/effect'),
   ('free-clear-width','so_state_migrate','int.mul.wrap(v14,v4)','int.mul.wrap(v14,v9)',True,'complete guards/results/effects/arguments'),
   ('copy-new-width-over-tail','so_state_migrate','int.mul.wrap(v38,v50)','int.mul.wrap(v36,v50)',True,'complete guards/results/effects/arguments'),
   ('ninth-family-loop','so_state_migrate','"value":8','"value":9',True,'complete guards/results/effects/arguments'),
   ('released-suffix-reversed','so_state_migrate','int.sub.wrap(v78,v80)','int.sub.wrap(v80,v78)',True,'complete guards/results/effects/arguments')]
  for label,name,old_text,new_text,typed,message in specifications:
   raw=b[name];a,z=old_text.encode(),new_text.encode();assert raw.count(a)==1;mutated=raw.replace(a,z,1);other=dict(b);other[name]=mutated;D.put(out/'controls'/label/'source.hepta',mutated)
   validator=O.validate if name=='make_trial'else(lambda r:K.M.validate(r,L.callsignatures(C.scalars(other))))if name=='clone_state'else(lambda r:L.validate(r,L.callsignatures(C.scalars(other))))
   try:validation=validator(mutated);was_typed=True
   except ValueError as e:validation=dict(type=type(e).__name__,message=str(e));was_typed=False
   assert was_typed is typed
   observation=None
   if name in('make_trial','clone_state')and was_typed:
    try:observation=O.execute(mutated,[E.V('buffer',('owner','state'),0,0),E.variable('new_slots'),E.variable('new_pool')])if name=='make_trial'else clone_observe(other)
    except ValueError as e:observation=dict(type=type(e).__name__,message=str(e))
   try:
    result=O.prove(mutated)if name=='make_trial'else K.prove(other)if name=='clone_state'else C.migration(other)
   except ValueError as e:error=dict(type=type(e).__name__,message=str(e));assert message in str(e)
   else:raise AssertionError('semantic source control unexpectedly accepted: '+label)
   record=dict(label=label,function=name,typed=was_typed,validation=validation,source=D.pin(mutated),source_path='controls/'+label+'/source.hepta',actual_observation=L.payload(observation),rejection=error,hash_only_rejection=False);D.put(out/'controls'/label/'record.json',D.enc(record));rows.append(record)
  baseline=deps['caller-source.json'];composition=deps['caller-composition.json'];release=deps['release-source.json'];effects=[]
  def rejected(label,document,checker,message):
   D.put(out/'controls'/label/'complete-input.json',D.enc(document))
   try:checker(document)
   except ValueError as e:error=dict(type=type(e).__name__,message=str(e));assert message in str(e)
   else:raise AssertionError('effect control unexpectedly accepted: '+label)
   record=dict(label=label,input=D.pin(D.enc(document)),input_path='controls/'+label+'/complete-input.json',rejection=error,hash_only_rejection=False);effects.append(record);D.put(out/'controls'/label/'record.json',D.enc(record))
  extra=copy.deepcopy(baseline);extra['so_state_migrate']['segments']['prefix']['paths'][0]['writes'].append(dict(owner=dict(type='mutbuf',expression=['var','destination'],conservative_range=[0,0]),address=dict(type='u64',expression=['const',139648],conservative_range=[139648,139648]),length=dict(type='u64',expression=['const',8],conservative_range=[8,8]),payload=['unknown_effect'],source='unknown_helper_write'))
  rejected('unknown-migration-write-retained',extra,lambda x:T.write_closure(x,release,composition),'no unclassified migration byte effect')
  badzero=copy.deepcopy(deps['zero-contract.json']);badzero['opcode']['semantic_rule']='uninitialized_allocation_or_empty_owner_false';rejected('zero-semantic-contract-changed',badzero,T.zero_contract,'whole opcode semantic contract')
  badrelease=copy.deepcopy(release);target=badrelease['complete_segments']['entry']['paths'][0];target['writes'].append(dict(owner=dict(type='mutbuf',expression=['var','owner'],conservative_range=[0,0]),address=dict(type='u64',expression=['const',139280],conservative_range=[139280,139280]),length=dict(type='u64',expression=['const',8],conservative_range=[8,8]),payload=['word',['const',0]],source='so_uput'));rejected('release-capacity-field-write',badrelease,lambda x:T.F.release_frame(x),'write outside complete proved release frame')
  owner=json.loads(D.enc(L.payload(O.prove(b['make_trial']))));badinit=copy.deepcopy(baseline)
  for p in badinit['primitive_basis']['initialization']['segments']['init_state']['paths']:
   if p['value']['expression']==['const',1]:p['value']=dict(type='u64',expression=['const',0],conservative_range=[0,0])
  rejected('initializer-success-result-changed',badinit,lambda x:INIT.prove(x,owner),'admitted initializer actually returns1')
  badheader=copy.deepcopy(baseline)
  for w in badheader['so_state_migrate']['segments']['prefix']['paths'][0]['writes']:
   if w['address']['expression']==['const',139280]:w['payload']=['word',['var','old_slots']]
  rejected('migration-new-capacity-not-established',badheader,lambda x:T.local_geometry(x,T.write_closure(x,release,composition),T.INT.prove()),'actual initializer establishes unique new capacity header')
  algebra=[]
  for label,coefficient,target,factor in[('wrong-polynomial-identity',1,IB.P.var('x')+1,'x>=0'),('negative-certificate-weight',-1,IB.P.var('x'),'x>=0'),('undeclared-growth-factor',1,IB.P.var('x'),'not_admitted')]:
   cert=IB.Certificates();cert.context('test',{'x>=0':(IB.P.var('x'),'explicit test premise')})
   try:cert.claim(label,'test',target,[(coefficient,[factor])])
   except ValueError as e:algebra.append(dict(label=label,type=type(e).__name__,message=str(e),rejected=True))
   else:raise AssertionError('invalid arithmetic certificate accepted')
  assert T.same_document({'a':('const',0)},{'a':['const',0]})and not T.same_document({'a':False},{'a':0})and not T.same_document({'a':0},{'a':0,'omitted':1})
  unknown=('unknown-callee-result',('var','owner'));assert INIT.Rewrite([]).run(unknown)==unknown
  proof=dict(schema='heptatorch.migration-zero-tail-controls.v1',status='PASS_SOURCE_EFFECT_AND_INTEGER_CONTROLS',source_controls=rows,effect_controls=effects,integer_controls=algebra,representation_controls=dict(tuple_list_only_normalization=True,boolean_numeric_distinction_preserved=True,unknown_fields_not_ignored=True,unknown_expression_not_simplified=True),source_controls_count=len(rows),well_typed_source_controls=sum(r['typed']for r in rows),effect_controls_count=len(effects),integer_controls_count=len(algebra),global_owner_induction_proved=False,source33_admitted=False)
  D.put(out/'proof.json',D.enc(proof));D.finish(out,paths,before,dict(status=proof['status'],proof=D.pin(D.enc(proof)),source_controls=len(rows),well_typed_source_controls=proof['well_typed_source_controls'],effect_controls=len(effects),integer_controls=len(algebra),source33_admitted=False))
 except BaseException as e:D.put(out/'failure.json',D.enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
