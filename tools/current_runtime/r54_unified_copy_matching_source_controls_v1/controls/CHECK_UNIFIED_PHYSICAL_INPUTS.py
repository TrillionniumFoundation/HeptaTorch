"""Genuine local endpoint and whole four-function controls, not full SOURCE.
No e09/prior47 parser object or required historical delta is manufactured.
"""
import ast,copy,hashlib,json,resource,signal,time,types
from pathlib import Path
D=Path(__file__).resolve().parent.parent
E=Path('/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge/source110-v1/expected')
ND=Path('/tmp/heptatorch-copy-materialization-prepared-v2/expected')
OLD=Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate')
NEW=Path('/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge/client-bridge-v1/candidate')
RUNTIME_OLD=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/runtime.hepta')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(name,raw):
 m=types.ModuleType(name);m.__file__=name+'.py';exec(compile(raw,m.__file__,'exec'),m.__dict__);return m
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30));signal.alarm(90)
 start=time.monotonic_ns();cpu=time.process_time_ns();read_rows=[]
 def read(p,expected=None):
  b=p.read_bytes()
  if expected is not None:need(pin(b)=={k:expected[k]for k in('bytes','sha256')},'entire real local input '+str(p))
  read_rows.append(dict(local_path=str(p),result=pin(b)));return b
 gate_raw=read(D/'prepared/CURRENT_PHYSICAL_GATE.py',dict(bytes=150327,sha256='35a1b5659cfd80791f713c56b56d3f8c01d401cbd988aab4971575badb6563a9'))
 original=read(D/'inputs/PHYSICAL_GATE.original.py',dict(bytes=41736,sha256='483e6a2109f0e2e2104ec82b5265644b261de70e5aff89f4f607284e640a24ba'))
 inv_raw=read(D/'prepared/WHOLE_UNIFIED_PHYSICAL_GATE_INVERSE.json');inv=json.loads(inv_raw)
 need(gate_raw[:len(original)]==original and inv['before']['text'].encode()==original and inv['after']['text'].encode()==gate_raw,'complete original physical gate and inverse endpoints')
 step=inv['whole_prefix_append'];need(step['offset']==len(original)and step['before']==''and original+step['after'].encode()==gate_raw,'whole prefix append inverse')
 cursor=inv['current_gate_function_after']['text'].encode()
 for e in reversed(inv['current_gate_function_edits']):
  a,b=e['before'].encode(),e['after'].encode();at=e['offset'];need(pin(cursor)==e['output']and cursor[at:at+len(b)]==b,'whole physical callable inverse stage')
  cursor=cursor[:at]+a+cursor[at+len(b):];need(pin(cursor)==e['input'],'whole physical callable inverse identity')
 need(cursor==inv['current_gate_function_before']['text'].encode(),'entire original current64 callable restored')
 G=mod('_actual_unified_physical_inputs',gate_raw)
 numeric_raw={k:read(ND/n,G.UNIFIED_BINDING_K['numeric_endpoint'][k])for k,n in [('source_index','SOURCE_INDEX.json'),('original_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json')]}
 current_raw={k:read(E/n,G.UNIFIED_BINDING_K['endpoint'][k])for k,n in [('source_index','SOURCE_INDEX.prepared.json'),('original_index','ORIGIN_SOURCE_INDEX.prepared.json'),('member_path_map','MEMBER_PATH_MAP.prepared.json')]}
 ni,no,nm=(json.loads(numeric_raw[k])for k in('source_index','original_index','member_path_map'))
 ci,co,cm=(json.loads(current_raw[k])for k in('source_index','original_index','member_path_map'))
 groups=[('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)]
 before={};after={}
 for g,d,count in groups:
  need(len(ni[g])==len(ci[g])==count and set(ni[g])==set(ci[g]),'whole actual local member population')
  before[g]={n:read(OLD/d/n,r)for n,r in ni[g].items()}
  after[g]={n:read(NEW/d/n,r)for n,r in ci[g].items()}
 parser=before['source82']['tools/current_runtime/build.py'];need(parser==after['source82']['tools/current_runtime/build.py'],'whole actual original parser retained')
 M=mod('_whole_original_physical_parser',parser)
 numeric=dict(endpoint=G.UNIFIED_BINDING_K['numeric_endpoint'],index=ni,origin=no,index_raw=numeric_raw['source_index'],origin_raw=numeric_raw['original_index'],map=nm,map_raw=numeric_raw['member_path_map'],actual_local_members={g:dict(ni[g])for g,d,c in groups},after=before)
 binding=dict(current_endpoint=G.UNIFIED_BINDING_K['endpoint'],source_index_raw=current_raw['source_index'],origin_index_raw=current_raw['original_index'],member_path_map_raw=current_raw['member_path_map'],actual_local_members={g:dict(ci[g])for g,d,c in groups},counts=G.UNIFIED_CURRENT_COUNTS)
 lineage={key:read(E/n,G.UNIFIED_BINDING_K[r])for key,n,r in [('derivation_raw','COMPLETE110_DERIVATION.json','derivation'),('patch_inverse_raw','CLIENT_PATCH_WHOLE_INVERSE.json','tensor_inverse'),('client_manifest_raw','MATCHING_CLIENT_CANDIDATE.json','tensor_manifest')]}
 result=G.unified_endpoint_relation(M,binding,numeric,lineage,after)
 need(len(result['members'])==110 and result['unchanged_members']==109 and result['whole_forward_inverse']is True,'whole local numeric-to-merged endpoint passed')
 negatives=[]
 def reject(label,edit,expected):
  b=copy.deepcopy(binding);n=copy.deepcopy(numeric);l=copy.deepcopy(lineage);a=copy.deepcopy(after)
  edit(b,n,l,a)
  try:G.unified_endpoint_relation(M,b,n,l,a)
  except AssertionError as exc:
   need(str(exc)==expected,'exact semantic refusal '+label);negatives.append(dict(id=label,exception='AssertionError',message=str(exc)))
  else:raise AssertionError('mutant accepted '+label)
 reject('extra_endpoint_role',lambda b,n,l,a:b.update(extra=True),'six complete endpoint input roles')
 reject('current_endpoint_path',lambda b,n,l,a:b['current_endpoint']['source_index'].update(path=b['current_endpoint']['source_index']['path']+'.copy'),'three exact unified current endpoint rows')
 reject('numeric_endpoint_path',lambda b,n,l,a:n['endpoint']['source_index'].update(path=n['endpoint']['source_index']['path']+'.copy'),'three exact actual numeric source endpoint rows')
 reject('missing_lineage_input',lambda b,n,l,a:l.pop('patch_inverse_raw'),'three full unified lineage input roles')
 reject('changed_current_index',lambda b,n,l,a:b.update(source_index_raw=b['source_index_raw']+b'\n'),'entire fixed unified source_index')
 reject('changed_numeric_index',lambda b,n,l,a:n.update(index_raw=n['index_raw']+b'\n'),'entire fixed unified numeric source_index')
 reject('changed_parsed_numeric_map',lambda b,n,l,a:n['map'].update(changed_members=5),'entire parsed numeric endpoint equals actual complete input map')
 reject('changed_requested_count',lambda b,n,l,a:b['counts'].update(instructions=b['counts']['instructions']+1),'all exact numeric and unified aggregate counts')
 reject('changed_current_member',lambda b,n,l,a:a['client14'].__setitem__('heptatorch/_tensor.py',a['client14']['heptatorch/_tensor.py']+b'\n'),'entire current and numeric member identities and real byte comparison')
 reject('changed_numeric_member',lambda b,n,l,a:n['after']['client14'].__setitem__('heptatorch/_tensor.py',n['after']['client14']['heptatorch/_tensor.py']+b'\n'),'entire current and numeric member identities and real byte comparison')
 reject('current_member_path',lambda b,n,l,a:b['actual_local_members']['client14']['heptatorch/_tensor.py'].update(path='/tmp/wrong'),'actual merged member agrees with both new indexes')
 reject('numeric_member_path',lambda b,n,l,a:n['actual_local_members']['client14'].__setitem__('heptatorch/_tensor.py',dict(n['actual_local_members']['client14']['heptatorch/_tensor.py'],path='/tmp/wrong')),'actual numeric member agrees with both indexes and complete mapping')
 reject('complete_derivation_changed',lambda b,n,l,a:l.update(derivation_raw=l['derivation_raw']+b'\n'),'entire fixed unified entire110 derivation')
 reject('complete_inverse_changed',lambda b,n,l,a:l.update(patch_inverse_raw=l['patch_inverse_raw']+b'\n'),'entire fixed unified whole client inverse')
 reject('complete_manifest_changed',lambda b,n,l,a:l.update(client_manifest_raw=l['client_manifest_raw']+b'\n'),'entire fixed unified whole client manifest')
 old_runtime=read(RUNTIME_OLD,G.UNIFIED_BINDING_K['prior_physical']);new_runtime=after['source82'][G.RP]
 ap=M.parse_source(old_runtime);bp=M.parse_source(new_runtime)
 parsed_old,parsed_new,four=G.unified_four_function_relation(M,old_runtime,new_runtime,ap,bp)
 need(parsed_old==ap and parsed_new==bp and len(four['prior_matching_to_unified']['rows'])==4470 and len(four['complete_source_rows'])==4,'whole parser and all4470 actual source rows')
 del parsed_old,parsed_new
 source_negatives=[]
 for label,oldraw,newraw,x,y,expected in [
  ('old_runtime_bytes',old_runtime+b'\n',new_runtime,ap,bp,'both complete physical runtime identities'),
  ('new_runtime_bytes',old_runtime,new_runtime+b'\n',ap,bp,'both complete physical runtime identities'),
  ('supplied_old_parse',old_runtime,new_runtime,dict(ap,functions=4469),bp,'both independently parsed whole physical sources equal supplied complete objects'),
  ('supplied_current_parse',old_runtime,new_runtime,ap,dict(bp,instructions=bp['instructions']+1),'both independently parsed whole physical sources equal supplied complete objects')]:
  try:G.unified_four_function_relation(M,oldraw,newraw,x,y)
  except AssertionError as exc:
   need(str(exc)==expected,'exact full source refusal '+label);source_negatives.append(dict(id=label,exception='AssertionError',message=str(exc)))
  else:raise AssertionError('whole source mutant accepted '+label)
 checks=dict(schema='r54.unified.actual-local-input-and-four-source-check.v1',status='PASS_COMPLETE_LOCAL220_MEMBERS_AND4470_DELTA_ONLY',controller=pin(gate_raw),original41736_gate=pin(original),original_parser=pin(parser),whole_original_gate_prefix_equal=True,whole_current_gate_callable_forward_inverse=True,endpoint_result=result,complete_four_function_relation=four,endpoint_negative_controls=negatives,physical_source_negative_controls=source_negatives,local_reads=read_rows,counts=dict(member_files_read=220,endpoint_negatives=len(negatives),physical_source_negatives=len(source_negatives),all_functions=4470,changed_functions=4,unchanged_functions=4466),original_e09_or_prior47_parser_facts_manufactured=False,complete_original_physical_gate_executed=False,full_SOURCE_admission=None,H_process_executed=False,model_executed=False,native_executed=False,elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 raw=enc(checks);p=D/'prepared/LOCAL_PHYSICAL_INPUT_CONTROLS_ACTUAL.json'
 with p.open('xb')as f:f.write(raw)
 need(p.read_bytes()==raw,'entire actual local proof readback')
 print(json.dumps(dict(status=checks['status'],report=dict(path=str(p),**pin(raw)),counts=checks['counts'],full_SOURCE_admission=None),sort_keys=True))
if __name__=='__main__':main()
