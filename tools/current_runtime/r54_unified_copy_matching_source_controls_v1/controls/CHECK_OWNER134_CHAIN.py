"""Exercise the new bridge on whole actual records, without running any model."""
import copy,hashlib,json,resource,signal,sys,types
from pathlib import Path
D=Path(__file__).resolve().parents[1]
W=Path('/workspace/scratch/d5c0a953b5f8')
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
 code=(D/'prepared/OWNER134_CHAIN_RELATION.py').read_bytes();original=(D/'inputs/OWNER130_RELATION.original.py').read_bytes()
 need(code[:len(original)]==original and pin(original)==dict(bytes=10812,sha256='1992482f3994434dd325f9a2daaf2e9463f93771060eebf9ecb8a12830ac77c8'),'entire original130 source prefix')
 M=types.ModuleType('_exact_owner134_chain');exec(compile(code,'OWNER134_CHAIN_RELATION.py','exec'),M.__dict__)
 base=Path('/tmp/heptatorch-precision-owner134-actual-v1')
 current_raw=(base/'COMPLETE_OWNER_RETURNED_RESULT.json').read_bytes()
 difference=(base/'COMPLETE_OWNER_DIFFERENCE.json').read_bytes()
 relation134=(base/'COMPLETE_CURRENT134_TO_PRIOR132_OWNER_RELATION.json').read_bytes()
 previous_dir=W/'precision-semantic-recovery-v1/owner-actual-v1'
 relation132=(previous_dir/'COMPLETE_CURRENT132_TO_PRIOR130_OWNER_RELATION.json').read_bytes()
 actual132_raw=(previous_dir/'COMPLETE_OWNER_RETURNED_RESULT.json').read_bytes()
 current=json.loads(current_raw);actual132=json.loads(actual132_raw);r132=json.loads(relation132)
 need(pin(actual132_raw)==M.OWNER134_CHAIN_PINS['previous132'],'actual previous132 complete return')
 previous130=copy.deepcopy(actual132);previous130['spec']=r132['previous_spec'];previous130['full_function_inverses']=r132['original130_inverse_rows'];previous130_raw=enc(previous130)
 need(pin(previous130_raw)==M.OWNER134_CHAIN_PINS['previous130'],'complete prior130 exact reconstruction from actual132 relation')
 args=(current,current_raw,difference,relation134,relation132,previous130_raw)
 normalized,proof=M.normalize_owner134_to130(*args)
 need(enc(normalized)==previous130_raw and proof['previous130']==pin(previous130_raw),'whole actual134-to132-to130 output')
 native=copy.deepcopy(current)
 for i in range(2):
  for j in range(2):
   row=native['lifecycles'][i]['events'][j]['descriptors84'];need(set(row)=={'3','4'},'original four integer-key dictionaries')
   native['lifecycles'][i]['events'][j]['descriptors84']={int(k):v for k,v in row.items()}
 need(enc(native)==current_raw,'original native integer-key encoding exactly retained')
 normalized_native,native_proof=M.normalize_owner134_to130(native,*args[1:]);need(enc(normalized_native)==previous130_raw and native_proof==proof,'both actual original key representations produce the same full record')
 controls=[]
 def rejected(label,action,fixture,fragment):
  try:action()
  except AssertionError as e:
   need(fragment in str(e),'exact refusal for '+label)
   controls.append(dict(id=len(controls)+1,name=label,fixture=fixture,rejected=True,error=dict(type=type(e).__name__,message=str(e))));return
  raise AssertionError('unexpected acceptance '+label)
 def path_value(v,path):
  for k in path:v=v[k]
  return v
 def mutate_result(label,path,value):
  mutated=copy.deepcopy(current);node=mutated
  for k in path[:-1]:node=node[k]
  old=copy.deepcopy(node[path[-1]]);need(old!=value,'nontrivial complete result mutation');node[path[-1]]=value
  mutated_raw=enc(mutated)
  rejected(label,lambda:M.normalize_owner134_to130(mutated,*args[1:]),dict(kind='entire_actual_result_leaf',path=path,before=old,after=value,complete_before=pin(current_raw),complete_after=pin(mutated_raw)),'entire fresh original Owner134 result equals')
 helper=sorted(current['complete_real_helpers'])[0];new_helper=sorted(current['new_helpers'])[0];fn=sorted(current['full_function_inverses'])[0]
 mutate_result('status', ['status'],'FAIL_TRACKED_COMPLEX_OWNER_MODEL_DRAFT')
 mutate_result('spec-digest',['spec','sha256'],'0'*64)
 mutate_result('complete-inverse-row',['full_function_inverses',fn,'after','bytes'],current['full_function_inverses'][fn]['after']['bytes']+1)
 mutate_result('new-helper-row',['new_helpers',new_helper,'bytes'],current['new_helpers'][new_helper]['bytes']+1)
 mutate_result('executed-helper-source',['complete_real_helpers',helper,'whole_utf8'],current['complete_real_helpers'][helper]['whole_utf8']+'\n')
 words=['lifecycles',0,'events',0,'descriptors84','3',0];word=path_value(current,words);need(type(word)is int,'actual whole descriptor word')
 mutate_result('complete-lifetime-word',words,word^1)
 called=sorted(current['readonly_controls'][0]['calls'])[0]
 mutate_result('complete-call-counter',['readonly_controls',0,'calls',called],current['readonly_controls'][0]['calls'][called]+1)
 mutate_result('full-original-step-counter',['readonly_controls',0,'steps'],current['readonly_controls'][0]['steps']+1)
 for label,at,value,fragment in [('wrong-reference-observation',1,previous130_raw,'entire actual Owner bridge input current134'),('adjacent-relations-swapped',3,relation132,'entire actual Owner bridge input relation134'),('wrong-prior132-relation',4,relation134,'entire actual Owner bridge input relation132'),('extra-difference-byte',2,difference+b' ','entire actual Owner bridge input difference134')]:
  changed=list(args);changed[at]=value
  rejected(label,lambda changed=changed:M.normalize_owner134_to130(*changed),dict(kind='one_whole_fixed_input',argument=at,before=pin(args[at]),after=pin(value)),fragment)
 relation=json.loads(relation134);name=M.OWNER134_NEW_NAMES[1]
 for label,kind,fragment in [('removed-required-source-edit','drop','whole added Owner source forward equality'),('rebound-source-text-without-edit','text','whole added Owner source forward equality'),('wrong-source-row-digest','digest','whole Owner source row identities'),('undeclared-source-function','extra','exact two whole additional Owner source rows')]:
  altered=copy.deepcopy(relation);row=altered['exact_two_additional_source_rows'][name]
  if kind=='drop':row['exact_edits']=row['exact_edits'][1:]
  elif kind=='text':row['after']['text']+='\n';row['after'].update(pin(row['after']['text'].encode()))
  elif kind=='digest':row['before']['sha256']='0'*64
  else:altered['exact_two_additional_source_rows']['undeclared_extra_function']=copy.deepcopy(row)
  rejected(label,lambda altered=altered:M.owner_chain_source_rows(altered,M.OWNER134_NEW_NAMES),dict(kind='whole_source_relation_mutation',before=pin(relation134),after=pin(enc(altered)),changed_function=name,complete_after=altered),fragment)
 need(len(controls)==16 and all(r['rejected']for r in controls),'all16 exact boundary controls')
 record=dict(schema='r54.unified.actual-owner134-bridge-local-controls.v1',status='PASS_WHOLE_ACTUAL134_TO132_TO130_AND16_REFUSALS',checker=pin(Path(__file__).read_bytes()),relation_module=pin(code),original_relation_prefix=pin(original),actual_current134=pin(current_raw),actual_prior132=pin(actual132_raw),actual_prior130_reconstructed=pin(previous130_raw),complete_original_integer_key_variant=True,complete_positive_relation=proof,controls=controls,negative_count=16,whole_source_bridge_NOT_executed=True,original633_relation_NOT_executed=True,model_executed=False,H_process_executed=False,full_SOURCE_admission=None)
 b=enc(record);p=D/'prepared/OWNER134_LOCAL_CONTROL_ACTUAL.json'
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete local control readback');signal.alarm(0);print(json.dumps(dict(status=record['status'],report=dict(path=str(p),**pin(b)),negatives=len(controls)),sort_keys=True))
if __name__=='__main__':main()
