"""Actual complete110 Query model-inverse and exact collector metadata controls."""
import ast,copy,hashlib,json,os,resource,signal,time,types
from pathlib import Path
ROOT=Path('/tmp/heptatorch-source32-query147-binding-v1')
PACKAGE=Path('/workspace/heptatorch-r56-baseline/runtime/current110')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def mod(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90);started=time.monotonic();cpu=time.process_time()
 prepared=ROOT/'prepared-v4';settings=json.loads((ROOT/'SETTINGS.json').read_bytes());contract=json.loads((ROOT/'materializer-v1/PRODUCER_CONTRACT.json').read_bytes());packet=json.loads((prepared/'PAGE_CURSOR_QUERY_INPUTS.json').read_bytes());page=packet['page_inputs'];qroot=settings['query_root'];reads=[];data={}
 for n,row in contract['all27_rows'].items():
  b=(prepared/n).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'all27 whole frozen files');data[row['path']]=b
 def read(path,row):
  b=data[path];need(pin(b)=={k:row[k]for k in('bytes','sha256')},'closed exact input row');return b
 I=mod('current_query147',data[page['integration']['path']],page['integration']['path']);T=mod('current_query147_task',data[qroot+'/query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py'],qroot+'/query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py')
 profile=json.loads((ROOT/'metadata/PROFILE.json').read_bytes());idx=json.loads((ROOT/'metadata/SOURCE_INDEX.json').read_bytes());origin=json.loads((ROOT/'metadata/ORIGIN_SOURCE_INDEX.json').read_bytes());groups={g:{}for g,n in I.GROUPS};versions={}
 for g,count in I.GROUPS:
  for name,row in idx[g].items():
   directory='canonical-client14'if g=='canonical_client14'else g;p=PACKAGE/directory/name;a=p.stat();b=p.read_bytes();c=p.stat();v=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns);need(v(a)==v(c)and pin(b)=={k:row[k]for k in('bytes','sha256')}==profile['files'][directory+'/'+name],'actual complete fixed canonical member');groups[g][name]=b;versions[str(p)]=v(a);reads.append(dict(path=str(p),logical=row,**pin(b)))
 M=mod('original_current_source_parser',groups['source82']['tools/current_runtime/build.py'],PACKAGE/'source82/tools/current_runtime/build.py');parsed=M.parse_source(groups['source82'][I.RP]);need((parsed['functions'],parsed['blocks'],parsed['instructions'])==(4470,44441,210404),'complete actual namespace parse')
 raw={n:read(row['path'],row)for n,row in page.items()if n!='fixtures'}
 for f in page['fixtures']:raw['fixture:'+f['role']]=read(f['path'],f);raw['census:'+f['role']]=read(f['census']['path'],f['census'])
 historical,restored,inverse,factory_proof,negatives=I.full_inverse(groups,origin,idx,raw,page,parsed)
 need(len(inverse['all110'])==110 and len(inverse['changed'])==3 and inverse['unchanged_files']==107 and inverse['all28_clients_unchanged']is True,'all110 complete model inverse')
 need(enc(factory_proof)==(ROOT/'model-archive/prepared/COMPLETE_FACTORY_PROOF.json').read_bytes(),'whole actual factory proof freshly recomputed')
 need(len(negatives)==12 and all(r['rejected']for r in negatives),'all twelve unchanged factory refusals')
 baseline=restored['source82'][I.RP];need(pin(baseline)==I.K['runtime_before'],'whole target-only baseline');baseline_path=ROOT/'CURRENT_QUERY_BASELINE.hepta'
 if baseline_path.exists():need(baseline_path.read_bytes()==baseline,'existing exact baseline')
 else:
  with baseline_path.open('xb')as f:f.write(baseline)
 gate_raw=Path('/workspace/heptatorch-source32-ci-v2/physical-v3/CURRENT110_PHYSICAL_GATE.py').read_bytes();need(pin(gate_raw)=={k:settings['physical_gate'][k]for k in('bytes','sha256')},'whole gate helper');Gate=mod('canonical_gate',gate_raw,'/immutable/current110/physical.py')
 q=dict(profile_raw=(ROOT/'metadata/PROFILE.json').read_bytes(),source_index_raw=(ROOT/'metadata/SOURCE_INDEX.json').read_bytes(),origin_index_raw=(ROOT/'metadata/ORIGIN_SOURCE_INDEX.json').read_bytes(),member_path_map_raw=(ROOT/'metadata/MEMBER_PATH_MAP.json').read_bytes(),endpoint=packet['current_endpoint'],actual_local_members={g:idx[g]for g,count in I.GROUPS})
 B={k:None for k in Gate.R54_BINDING_KEYS};B.update(schema='r54.c8fd.current-physical-binding.v1',counts=dict(Gate.CI_CURRENT_COUNTS,unit_count=64),current_endpoint=q['endpoint']);B.update({k:q[k]for k in('source_index_raw','origin_index_raw','member_path_map_raw','actual_local_members')})
 current_context=dict(after=groups,ci_source_endpoint=q,current_physical_binding=B);bound=Gate.ci_canonical_source_endpoint(current_context);need(len(bound['members'])==110 and bound['historical_qualification_transferred']is False,'actual canonical110 endpoint helper')
 task=data[qroot+'/query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py'].decode();start=task.index('  endpoint=self.q["page_cursor"]["current_endpoint"]');end=task.index('\n  def check(v):',start);body=task[start:end];ns=dict(T.__dict__);exec(compile('def metadata_check(self):\n'+body+'\n  return aliases\n','<exact-original-task-metadata-block>','exec'),ns)
 map_raw=q['member_path_map_raw'];map_row=packet['current_endpoint']['member_path_map'];metadata={map_row['path']:map_raw}
 class Fixture:
  def __init__(self,endpoint,values):self.q={'page_cursor':{'current_endpoint':endpoint}};self.values=values
  def read(self,path,row):
   b=self.values[path];need(pin(b)=={k:row[k]for k in('bytes','sha256')},'whole exact collector metadata input');return b
 aliases=ns['metadata_check'](Fixture(packet['current_endpoint'],metadata));need(set(aliases)=={packet['current_endpoint'][n]['path']for n in('source_index','original_index')}and all(a==b for a,b in aliases.values()),'exact two metadata aliases only')
 rejects=[]
 for label,change in [('wrong-endpoint-row',lambda e,m:e['source_index'].__setitem__('sha256','0'*64)),('wrong-map-original-pin',lambda e,m:m['original_source_index'].__setitem__('sha256','0'*64)),('wrong-profile-pin',lambda e,m:m['canonical_profile'].__setitem__('bytes',21725)),('extra-map-role',lambda e,m:m.__setitem__('unknown',True)),('missing-map-member',lambda e,m:m['members'].pop()),('borrowed-full-SOURCE',lambda e,m:m.__setitem__('full_SOURCE_admission','PASS'))]:
  e=copy.deepcopy(packet['current_endpoint']);m=json.loads(map_raw);change(e,m);changed=enc(m);e['member_path_map'].update(pin(changed));local_ns=dict(ns);local_ns['MATCHING_SOURCE_LINEAGE']=copy.deepcopy(T.MATCHING_SOURCE_LINEAGE)
  if label!='wrong-endpoint-row':local_ns['MATCHING_SOURCE_LINEAGE']['current_endpoint']=e
  f=types.FunctionType(ns['metadata_check'].__code__,local_ns)
  try:f(Fixture(e,{e['member_path_map']['path']:changed}))
  except(AssertionError,ValueError,KeyError)as err:rejects.append(dict(name=label,rejected=True,error_type=type(err).__name__,error=str(err)))
  else:raise AssertionError('collector metadata negative accepted '+label)
 for p,v in versions.items():
  s=Path(p).stat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==v,'all real input versions unchanged')
 report=dict(schema='heptatorch.current110.query147-binding-local-controls.v1',status='PASS_COMPLETE110_CURRENT_MODEL_INVERSE_AND_EXACT_METADATA_CONTROLS_ONLY',actual_local_source_reads=reads,full_function_count=4470,all110_target_model_inverse=inverse,complete_factory_proof=pin(enc(factory_proof)),factory_refusals=negatives,complete_canonical_endpoint=bound,exact_collector_metadata_aliases=aliases,collector_metadata_refusals=rejects,collector_block=pin(body.encode()),current_baseline=dict(path=str(baseline_path),**pin(baseline)),original_prior_endpoint_executed=False,original_four_query_groups_executed=False,complete_query_replay_executed=False,models_executed=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None,resource=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)
 p=ROOT/'QUERY_BINDING_LOCAL_CONTROLS.json'
 with p.open('xb')as f:f.write(enc(report))
 print(json.dumps(dict(status=report['status'],source_reads=len(reads),factory_refusals=len(negatives),metadata_refusals=len(rejects),cpu_seconds=report['cpu_seconds'],report=pin(enc(report)))))
if __name__=='__main__':main()
