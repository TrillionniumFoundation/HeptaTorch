"""Verify every exact constructor inverse and original request refusal before H."""
import ast,copy,hashlib,json,types
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/'precision-semantic-recovery-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(path,name):
 b=path.read_bytes();ast.parse(b);m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),'exec'),m.__dict__);return m,b
def main():
 C,c=load(D/'RUN_COPY_PHASE64_SEMANTIC_CONSTRUCTION.py','_copy_phase64_prepared_controller')
 F,f=load(D/'COPY_PHASE64_COMPLETE_SEMANTIC_UNION_FACTORY.py','_copy_phase64_prepared_factory')
 B,b=load(D/'COPY_PHASE64_PHYSICAL_SOURCE_BINDING.py','_copy_phase64_prepared_binder')
 q=json.loads((D/'REQUEST.json').read_bytes());launch=json.loads((D/'EXECUTION_ARGS.json').read_bytes());delivery=json.loads((D/'EXACT_CREATE_ONLY_DELIVERY.json').read_bytes())
 need(f[:45725]==(OLD/'SMALLINT_COMPLETE_SEMANTIC_UNION_FACTORY.py').read_bytes()and b[:13335]==(OLD/'inputs/SMALLINT_PHYSICAL_SOURCE_BINDING.py').read_bytes(),'both complete original source prefixes')
 need(f[:26755]==(OLD/'inputs/R54_C8FD_COMPLETE_SEMANTIC_UNION_FACTORY.v1.py').read_bytes(),'entire original26755 factory prefix')
 need(F.COPY_PHASE64_PHYSICAL_BINDER==pin(b)and pin(b[:13335])==F.SMALLINT_PHYSICAL_BINDER,'both full physical binder identities')
 need(C.FACTORY==q['factory']and C.BINDER==q['physical_binder']and pin(f)==B.ident(C.FACTORY)and pin(b)==B.ident(C.BINDER),'all complete producer executable identities')
 need(pin(c)==B.ident(q['controller'])and q['controller']['path']==C.CONTROL+'/RUN_COPY_PHASE64_SEMANTIC_CONSTRUCTION.py','entire current controller identity')
 need(launch['host']=='ai395'and launch['executable']=='/usr/bin/python3'and launch['args']==['-I','-S','-B',q['controller']['path']]and launch['cwd']==C.ROOT and launch['stdin'].encode()==(D/'REQUEST.json').read_bytes(),'exact executable and raw stdin request')
 need(launch['timeout_seconds']==95 and launch['memory_max_bytes']==2147483648 and launch['nice']==19 and C.RESOURCE==dict(cpu_seconds=60,wall_seconds=90,memory_bytes=2147483648),'all original construction resource limits')
 need(launch['idempotency_key']=='r54-smallint-copy-phase64-semantic-construction-v1','fresh explicit idempotency identity')
 resource=b'resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)'
 need(c.count(resource)==1 and (OLD/'RUN_SMALLINT_SEMANTIC_CONSTRUCTION.py').read_bytes().count(resource)==1,'original resource statement exactly retained')
 inverses=[]
 for name,expected in [('COMPLETE_PHYSICAL_BINDER_INVERSE.json',b),('COMPLETE_SEMANTIC_FACTORY_INVERSE.json',f),('COMPLETE_CONSTRUCTION_CONTROLLER_INVERSE.json',c)]:
  inv=json.loads((D/name).read_bytes());before=inv['before']['whole_utf8'].encode();after=inv['after']['whole_utf8'].encode();need(pin(before)==B.ident(inv['before'])and pin(after)==B.ident(inv['after'])and after==expected,'whole inverse document endpoints')
  current=before
  for e in inv['steps']:
   x=e['before_utf8'].encode();y=e['after_utf8'].encode();at=e['offset'];need(pin(current)==e['input']and current[at:at+len(x)]==x,'whole forward stage preimage');current=current[:at]+y+current[at+len(x):];need(pin(current)==e['output'],'whole forward stage endpoint')
  need(current==after,'entire forward endpoint')
  for e in reversed(inv['steps']):
   x=e['before_utf8'].encode();y=e['after_utf8'].encode();at=e['offset'];need(pin(current)==e['output']and current[at:at+len(y)]==y,'whole reverse stage preimage');current=current[:at]+x+current[at+len(y):];need(pin(current)==e['input'],'whole reverse stage endpoint')
  need(current==before,'entire reverse endpoint');inverses.append(dict(name=name,steps=len(inv['steps']),before=pin(before),after=pin(after),complete_forward_inverse=True))
 need(len(delivery['files'])==3 and sum(x['row']['bytes']for x in delivery['files'])==delivery['total_source_bytes']==len(b)+len(c)+len(f),'all three exact create-only payloads')
 need({x['row']['path']:x['whole_utf8'].encode()for x in delivery['files']}=={C.FACTORY['path']:f,C.BINDER['path']:b,q['controller']['path']:c},'all installed bytes equal final frozen source')
 old_functions={n.name:ast.get_source_segment((OLD/'RUN_SMALLINT_SEMANTIC_CONSTRUCTION.py').read_text(),n)for n in ast.parse((OLD/'RUN_SMALLINT_SEMANTIC_CONSTRUCTION.py').read_bytes()).body if isinstance(n,ast.FunctionDef)and n.name!='main'}
 new_functions={n.name:ast.get_source_segment(c.decode(),n)for n in ast.parse(c).body if isinstance(n,ast.FunctionDef)and n.name!='main'};need(old_functions==new_functions,'all original controller helper bodies unchanged')
 effects=[]
 def denied(*args,**kwargs):effects.append('unexpected');raise RuntimeError('unexpected side effect')
 C.bootstrap_reader=denied;C.resource=types.SimpleNamespace(setrlimit=denied,RLIMIT_CPU=1,RLIMIT_AS=2);C.signal=types.SimpleNamespace(alarm=denied)
 cases=[]
 def refuse(label,path,value,message):
  v=copy.deepcopy(q);node=v
  for k in path[:-1]:node=node[k]
  before=copy.deepcopy(node.get(path[-1]));node[path[-1]]=value
  try:C.main(v)
  except AssertionError as error:
   need(str(error)==message and effects==[],'exact original request refusal before side effects');cases.append(dict(label=label,path=path,before=before,after=value,error=dict(type=type(error).__name__,text=str(error)),before_reader_and_resource_effects=True))
  else:raise AssertionError('mutant accepted '+label)
 shape='complete exact construction request';ready='genuine fixed recovery request';fixed='fixed original resources and every endpoint';running='one fixed running controller path'
 refuse('schema',['schema'],'other',ready);refuse('unbound',['ready'],False,ready);refuse('extra-field',['extra'],0,shape)
 refuse('cpu-budget',['resource','cpu_seconds'],61,fixed);refuse('wall-budget',['resource','wall_seconds'],91,fixed);refuse('memory-budget',['resource','memory_bytes'],2147483649,fixed)
 refuse('output-path',['output'],q['output']+'-other',fixed);refuse('factory-whole-hash',['factory','sha256'],'0'*64,fixed);refuse('physical-binder-whole-size',['physical_binder','bytes'],13334,fixed)
 refuse('original-reader-whole-hash',['reader','sha256'],'0'*64,fixed);refuse('prior-index-path',['prior_index','path'],q['prior_index']['path']+'-other',fixed);refuse('recovery-report-path',['recovery_report','path'],q['recovery_report']['path']+'-other',fixed);refuse('recovery-report-whole-hash',['recovery_report','sha256'],'0'*64,fixed)
 refuse('controller-path',['controller','path'],q['controller']['path']+'-other',running);refuse('controller-extra-field',['controller'],dict(q['controller'],extra=0),running)
 try:C.parse(b'{"a":1,"a":2}')
 except AssertionError as error:need(str(error)=='duplicate JSON key','original duplicate-key rejection')
 else:raise AssertionError('duplicate-key accepted')
 need(len(cases)==15 and effects==[],'all15 original request refusals retained')
 result=dict(schema='r54.copy-phase64.full-prepared-interface-check.v1',status='PASS_ENTIRE_SOURCE_INVERSES_AND_ORIGINAL_REQUEST_REFUSALS',checker=pin(Path(__file__).read_bytes()),files=delivery['files']and[x['row']for x in delivery['files']],whole_inverses=inverses,original_helpers_unchanged=sorted(old_functions),original15_refusals=cases,original_duplicate_key_refusal=True,complete_original_factory_prefix_retained=True,complete_original_binder_prefix_retained=True,actual_semantic_factory_executed_by_this_checker=False,model_population_executed=False,H_process_executed=False,full_SOURCE_admission=None)
 out=D/'COMPLETE_PREPARED_INTERFACE_CHECK.json';raw=enc(result)
 with out.open('xb')as f:f.write(raw)
 print(json.dumps(dict(status=result['status'],report=pin(raw),inverses=[x['steps']for x in inverses],original_refusals=len(cases)),sort_keys=True))
if __name__=='__main__':main()
