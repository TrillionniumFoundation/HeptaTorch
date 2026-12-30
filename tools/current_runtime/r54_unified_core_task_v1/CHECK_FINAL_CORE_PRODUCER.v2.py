"""Bounded local review of exact Core/Task production sources and Graph relation.

This executes the pure producer and the exact Graph baseline function on complete
old/new client files. It does not execute SOURCE, the Graph model, or Owner/Adjoint.
"""
import ast,copy,hashlib,importlib.util,json,resource,signal,sys,time
from pathlib import Path

D=Path(__file__).resolve().parent.parent
CLIENT=Path('/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge/client-inputs-v1')
CANDIDATE=Path('/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge/client-bridge-v1/candidate')
OLD=Path('/workspace/scratch/d5c0a953b5f8/source-recovery-v3/core-graph-repair-v1/model-fixture/current')
GS_PATH=Path('/workspace/scratch/d5c0a953b5f8/source-recovery-v3/core-graph-repair-v1/originals/GRAPH_SPEC.json')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
READS=[]
def read(p,expected=None):
 b=Path(p).read_bytes()
 if expected is not None:need(pin(b)==expected,'complete fixed local input '+str(p))
 READS.append(dict(path=str(p),**pin(b)));return b
def source_function(raw,name):
 t=raw.decode();ns=[n for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)and n.name==name]
 need(len(ns)==1,'one production function '+name);return ast.get_source_segment(t,ns[0])
def source_inverse(raw):
 q=json.loads(raw);before=q['before']['text'].encode();after=q['after']['text'].encode()
 need(pin(before)=={k:q['before'][k]for k in ('bytes','sha256')}and pin(after)=={k:q['after'][k]for k in ('bytes','sha256')},'whole source inverse endpoints')
 value=before
 for e in q['edits']:
  a=e['before'].encode();b=e['after'].encode();at=e['offset']
  need(pin(value)==e['input']and value[at:at+len(a)]==a,'entire forward source span')
  value=value[:at]+b+value[at+len(a):];need(pin(value)==e['output'],'entire forward source pin')
 need(value==after,'entire source forward result')
 for e in reversed(q['edits']):
  a=e['before'].encode();b=e['after'].encode();at=e['offset']
  need(pin(value)==e['output']and value[at:at+len(b)]==b,'entire reverse source span')
  value=value[:at]+a+value[at+len(b):];need(pin(value)==e['input'],'entire reverse source pin')
 need(value==before,'entire source reverse result')
 return dict(before=pin(before),after=pin(after),steps=len(q['edits']),forward=True,reverse=True)
def metadata_inverse(raw,text_key):
 q=json.loads(raw);b=q['before'][text_key].encode();a=q['after'][text_key].encode()
 need(pin(b)=={k:q['before'][k]for k in ('bytes','sha256')}and pin(a)=={k:q['after'][k]for k in ('bytes','sha256')},'whole metadata endpoints')
 current=json.loads(b)
 for e in q['edits']:
  node=current
  for k in e['path'][:-1]:node=node[k]
  k=e['path'][-1]
  if e.get('before_exists',True):need(node[k]==e['before'],'complete metadata forward original')
  else:need(k not in node,'complete metadata new field absent')
  node[k]=copy.deepcopy(e['after'])
 need(enc(current)==a,'complete metadata forward bytes')
 for e in reversed(q['edits']):
  node=current
  for k in e['path'][:-1]:node=node[k]
  k=e['path'][-1];need(node[k]==e['after'],'complete metadata inverse original')
  if e.get('before_exists',True):node[k]=copy.deepcopy(e['before'])
  else:del node[k]
 need(enc(current)==b,'complete metadata inverse bytes')
 return dict(before=pin(b),after=pin(a),steps=len(q['edits']),forward=True,reverse=True)
def functions(raw):
 t=raw.decode();rows={};occurrences={}
 def walk(node,path=()):
  if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
   path=path+(node.name,)
   if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
    ordinal=occurrences.get(path,0);occurrences[path]=ordinal+1
    key=path+(ordinal,);need(key not in rows,'unique complete ordered Python definition');rows[key]=ast.get_source_segment(t,node).encode()
  for child in ast.iter_child_nodes(node):walk(child,path)
 walk(ast.parse(t));return rows
def reject(name,fn,message):
 try:fn()
 except AssertionError as e:
  need(str(e)==message,'exact rejection for '+name)
  return dict(id=name,error_type=type(e).__name__,message=str(e),expected=message,passed=True)
 raise AssertionError('accepted negative '+name)

def main(output):
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
 start=time.monotonic();cpu=time.process_time();out=Path(output);need(not out.exists(),'fresh review output')
 builder=read(D/'BUILD_CORE_TASK.final-v1.py',dict(bytes=19774,sha256='ea47a2cf9fbe18e04a3881156da8f9d93730bd8354b473e39ae8e7b838e44d85'))
 spec=importlib.util.spec_from_file_location('_frozen_unified_core_producer',D/'BUILD_CORE_TASK.final-v1.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
 supplied=read(CLIENT/'CURRENT_ASSETS.client_layer.prepared.json',dict(bytes=16165,sha256='732367687048b8d56a87268b36270d0349fd2400b9192e9c13c65363f0d0eec6'))
 contract=json.loads(read(CLIENT/'CLIENT_ASSET_LAYER_CONTRACT.json',dict(bytes=19953,sha256='edaf9ea2bf21f19772cae4311654c6f619f454b2608ac99a25aae460de084eb1')))
 built=B.build(supplied)
 filenames=dict(core='FULL_SEMANTIC_CORE_CURRENT.py',task='CORE_GROUP_TASK_CURRENT.py',manifest='CURRENT_ASSETS.json',core_inverse='WHOLE_CORE_INVERSE.json',task_inverse='WHOLE_TASK_INVERSE.json',manifest_inverse='WHOLE_MANIFEST_INVERSE.json',fact='PRODUCER_CONTRACT.json')
 for k,n in filenames.items():need(read(D/'prepared-final-v1'/n)==built[k],'entire frozen generated output '+k)
 sources=dict(builder=source_inverse(read(D/'WHOLE_FINAL_CORE_BUILDER_INVERSE.json')),core=source_inverse(built['core_inverse']),task=source_inverse(built['task_inverse']))
 metadata=dict(client_layer=metadata_inverse(read(CLIENT/'CURRENT_ASSETS_CLIENT_LAYER_WHOLE_METADATA_INVERSE.json'),'whole_utf8'),owner_adjoint_layer=metadata_inverse(built['manifest_inverse'],'text'))
 supplied_obj=json.loads(supplied);negatives=[]
 cases=[
  ('wrong_source_unit',lambda q:q.__setitem__('source_unit','wrong.service'),'one explicit unified physical endpoint and unit'),
  ('wrong_physical_body',lambda q:q['physical_runtime'].__setitem__('sha256','0'*64),'one explicit unified physical endpoint and unit'),
  ('wrong_physical_population',lambda q:q['physical_expected'].__setitem__('functions',4461),'one explicit unified physical endpoint and unit'),
  ('changed_timeout',lambda q:q['resource'].__setitem__('timeout_seconds',181),'original whole SOURCE180s2GiB resource'),
  ('changed_memory',lambda q:q['resource'].__setitem__('memory_max_bytes',4294967296),'original whole SOURCE180s2GiB resource'),
  ('removed_original_owner',lambda q:q['owner']['current_layer'].pop('difference'),'Owner and Adjoint original fixed inputs are supplied unchanged'),
  ('changed_original_adjoint',lambda q:q['adjoint']['inputs']['current_semantic_runtime'].__setitem__('sha256','0'*64),'Owner and Adjoint original fixed inputs are supplied unchanged'),
  ('false_source_qualification',lambda q:q.__setitem__('full_SOURCE_admission',True),'unqualified full-model preparation only'),
  ('false_preparation_state',lambda q:q.__setitem__('preparation_state','PASS'),'unqualified full-model preparation only'),
  ('extra_manifest_field',lambda q:q.__setitem__('unexpected',None),'all original five-group manifest fields')]
 for name,mutate,message in cases:
  q=copy.deepcopy(supplied_obj);mutate(q);raw=enc(q)
  r=reject(name,lambda raw=raw:B.build(raw),message);r['complete_mutant_utf8']=raw.decode();r['mutant']=pin(raw);negatives.append(r)
 malformed=json.dumps(supplied_obj,separators=(',',':')).encode()
 r=reject('noncanonical_manifest',lambda:B.build(malformed),'whole canonical supplied client manifest');r.update(mutant=pin(malformed),complete_mutant_utf8=malformed.decode());negatives.append(r)
 old_core=read(D/'inputs/CORE.original.py',dict(bytes=105232,sha256='4968f4edbda86cd9d0309dae1a8deeddbf37c613a8126600d84452488e1e9161'))
 gs_raw=read(GS_PATH,dict(bytes=2065,sha256='5220557c180865589f353cfdaed9436390ee6d84bc68af7adf15c06dc1327fda'));gs=json.loads(gs_raw)
 scopes={}
 for name,raw in [('old',old_core),('new',built['core'])]:
  scope={'hashlib':hashlib,'json':json}
  source='\n\n'.join(source_function(raw,n)for n in ('need','pin','once','graph_current_request_baseline'))+'\n'
  exec(compile(source,name+'-exact-production-graph-functions','exec'),scope);scopes[name]=scope
 roles=[('client14','client14'),('canonical_client14','canonical-client14')];graph=[];graph_neg=[];modules={}
 original_pins={'client14':dict(bytes=199341,sha256='71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d'),'canonical_client14':dict(bytes=144255,sha256='5480278d302e9da620b98a2591d6d33a3cdda94cc155dd1aac7e38fb428bdd87')}
 for role,folder in roles:
  old=read(OLD/folder/'heptatorch/_tensor.py',original_pins[role]);current=read(CANDIDATE/folder/'heptatorch/_tensor.py',contract['current_module_pins'][role]);modules[role]=current
  old_baseline,old_relation=scopes['old']['graph_current_request_baseline'](role,old,gs)
  baseline,relation=scopes['new']['graph_current_request_baseline'](role,current,gs)
  req=relation['current_after_request']['whole_utf8'].encode();before=gs['whole_before_utf8'].encode()
  need(current.count(req)==1 and baseline==current.replace(req,before,1)and baseline.count(before)==1 and baseline.replace(before,req,1)==current,'independent complete request forward and reverse')
  old_functions=functions(current);new_functions=functions(baseline);need(set(old_functions)==set(new_functions),'whole function population retained')
  changed=[k for k in old_functions if old_functions[k]!=new_functions[k]];need(len(changed)==1 and changed[0][-2]=='_request','only original request method changes')
  for k in old_functions:
   if k[-2]=='to':need(old_functions[k]==new_functions[k],'merged copy-entry method wholly retained')
  need(relation['original_before_request']==old_relation['original_before_request']and relation['original_after_request']==old_relation['original_after_request']and relation['current_after_request']==old_relation['current_after_request'],'original243/638 and current896 request bytes unchanged')
  graph.append(dict(role=role,old_complete_relation=old_relation,new_complete_relation=relation,changed_functions=[list(k)for k in changed],all_other_functions_equal=True,copy_entry_to_method_unchanged=True,whole_forward_inverse=True))
  graph_neg.append(reject(role+'_old_module',lambda role=role,old=old:scopes['new']['graph_current_request_baseline'](role,old,gs),'whole current graph client identity'))
  graph_neg.append(reject(role+'_mutated_module',lambda role=role,current=current:scopes['new']['graph_current_request_baseline'](role,current+b'\n',gs),'whole current graph client identity'))
  graph_neg.append(reject(role+'_nonbytes_module',lambda role=role,current=current:scopes['new']['graph_current_request_baseline'](role,current.decode(),gs),'whole current graph client identity'))
 for role,_ in roles:
  other='canonical_client14'if role=='client14'else'client14'
  graph_neg.append(reject(role+'_swapped_role_body',lambda role=role,other=other:scopes['new']['graph_current_request_baseline'](role,modules[other],gs),'whole current graph client identity'))
 graph_neg.append(reject('unknown_graph_role',lambda:scopes['new']['graph_current_request_baseline']('client',modules['client14'],gs),'one exact current graph client role'))
 for key in ('whole_after_utf8','whole_before_utf8'):
  q=copy.deepcopy(gs);q[key]+='\n'
  graph_neg.append(reject('changed_'+key,lambda q=q:scopes['new']['graph_current_request_baseline']('client14',modules['client14'],q),'complete original graph specification endpoints'))
 scope={'hashlib':hashlib,'json':json}
 exec('\n\n'.join(source_function(built['core'],n)for n in ('need','pin','ident','current_asset_rows')),scope)
 rows=scope['current_asset_rows'](json.loads(built['manifest']));fact=json.loads(built['fact'])
 need([rows[p]for p in sorted(rows)]==fact['complete_current_asset_rows']and len(rows)==46 and sum(r['bytes']for r in rows.values())==106148052,'actual production recursive asset collection exact46')
 need(fact['current_collection_role_count']==131 and fact['original85_base_role_count_unchanged']and fact['original77_collection_roles_unchanged'],'complete original role body and explicit final131 binding')
 result=dict(schema='r54.unified.final-core-producer-local-controls.v1',status='PASS_EXACT_PRODUCER_AND_PURE_GRAPH_RELATION_ONLY',source_inverses=sources,metadata_inverses=metadata,manifest_negative_controls=negatives,graph_complete_relations=graph,graph_negative_controls=graph_neg,production_asset_rows=[rows[p]for p in sorted(rows)],inputs=READS,producer_contract=fact,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=60,alarm_seconds=90,memory_max_bytes=536870912),full_SOURCE_admission=None,full_Graph40plus4_model_executed=False,Owner_or_Adjoint_model_executed=False,H_process_executed=False)
 out.mkdir(parents=False,exist_ok=False);raw=enc(result)
 with(out/'COMPLETE_ACTUAL.json').open('xb')as f:f.write(raw)
 need((out/'COMPLETE_ACTUAL.json').read_bytes()==raw,'complete review readback')
 print(json.dumps(dict(status=result['status'],result=pin(raw),manifest_negatives=len(negatives),graph_positives=len(graph),graph_negatives=len(graph_neg),assets=len(rows),collection_roles=131,elapsed_seconds=result['elapsed_seconds'],cpu_seconds=result['cpu_seconds'],maxrss_kib=result['maxrss_kib'],full_SOURCE_admission=None),sort_keys=True))
if __name__=='__main__':main(sys.argv[1])
