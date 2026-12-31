"""Execute the complete unchanged original Adjoint source model and relation."""
import copy,hashlib,json,os,resource,signal,time,types,zlib
from pathlib import Path
ROOT=Path('/workspace/heptatorch-source32-ci-v2')
READY=Path('/tmp/heptatorch-source32-adjoint147-ready-v1')
RECOVERY=Path('/tmp/heptatorch-source32-ci-recovery-v2')
SEMANTIC=Path('/tmp/heptatorch-source32-restored147-v1/original-outputs')
OLD=Path('/dev/shm/heptatorch-source32-adjoint147-recovery-v1')
OUT=READY/'actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return{k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def version(s):return dict(st_dev=s.st_dev,st_ino=s.st_ino,st_size=s.st_size,st_mtime_ns=s.st_mtime_ns,st_ctime_ns=s.st_ctime_ns)
def put(name,b):
 p=OUT/name
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'entire create-only output');return dict(path=str(p),**pin(b))
def module(name,raw):
 m=types.ModuleType(name);m.__file__='/immutable/source147/adjoint/'+name+'.py';exec(compile(raw,m.__file__,'exec'),m.__dict__);return m
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(180,180));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(180)
 started=time.monotonic();cpu=time.process_time();need(not OUT.exists(),'fresh isolated model output');OUT.mkdir()
 request=json.loads((ROOT/'core147-prepared-v2/CURRENT_ASSETS.json').read_bytes())['adjoint']['inputs']
 locations=dict(current_semantic_runtime=SEMANTIC/'CURRENT_SEMANTIC_VIEW.hepta',original_effective_spec=ROOT/'owner147-bridge/original/ADJOINT_SPEC.original.json',original_model=ROOT/'owner147-bridge/original/ADJOINT_MODEL.original.py',original_vm=ROOT/'owner147-bridge/original/ADJOINT_VM.original.py',primitive_delta=READY/'ADJOINT_ADD_WORD_EXACT_DELTA.v1.json',prior_complete_relation=OLD/'PRIOR_COMPLETE_SOURCE_RELATION.original.json.zlib',prior_composed_spec=RECOVERY/'adjoint147-originals/PRIOR_COMPOSED_SPEC.original.json')
 old_result=(RECOVERY/'adjoint147-originals/PRIOR_COMPLETE_RESULT.original.json').read_bytes();need(pin(old_result)==ident(request['prior_complete_result']['decoded']),'whole recovered prior result')
 alternatives=[(level,zlib.compress(old_result,level))for level in range(10)];matches=[(level,b)for level,b in alternatives if pin(b)==ident(request['prior_complete_result']['compressed'])];need(len(matches)==1,'exact original compressed stream reproduced');level,result_packed=matches[0]
 packed_path=READY/'PRIOR_COMPLETE_RESULT.original.json.zlib'
 if packed_path.exists():need(packed_path.read_bytes()==result_packed,'preexisting exact prior compressed result')
 else:
  with packed_path.open('xb')as f:f.write(result_packed)
 locations['prior_complete_result']=packed_path
 logical={};reads=[];initial={}
 for name,path in locations.items():
  row=request[name]['compressed']if name.startswith('prior_complete_')else request[name]
  need(row['path']not in logical,'all exact unique logical paths');logical[row['path']]=(row,path)
 def read(path,wanted):
  need(path in logical and logical[path][0]==wanted,'closed eight exact input rows');row,p=logical[path];a=version(p.stat());b=p.read_bytes();c=version(p.stat());need(a==c and pin(b)==ident(row),'entire unchanged original input');need(path not in initial or initial[path]==a,'stable original input version');initial[path]=a;reads.append(dict(logical_input=row,local_path=str(p),result=pin(b),version=a));return b
 relation_path=ROOT/'owner147-bridge/ADJOINT_CURRENT147_RELATION.py';relation_raw=relation_path.read_bytes();need(pin(relation_raw)==dict(bytes=29484,sha256='55cad7150d242386d9306804157b02740eaacf70e6da428455a6850957ed7819'),'whole frozen original current relation')
 put('REQUEST.json',enc(dict(schema='heptatorch.current110.original-adjoint147-isolated-request.v1',original_logical_request=request,local_locations={k:str(v)for k,v in locations.items()},relation=dict(path=str(relation_path),**pin(relation_raw)),original_compressed_result_level=level,resource=dict(cpu_seconds=180,alarm_seconds=180,address_space_bytes=2147483648),full_SOURCE_admission=None,original32_admission=None)))
 Adj=module('current_adjoint_relation',relation_raw);context=Adj.prepare(read,request)
 AM=module('original_adjoint_model',context['model_raw']);current=AM.verify(context['runtime_raw'],context['spec_raw'],context['vm_raw'])
 need(current['status']=='PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL','actual complete original model status')
 e09,proof=Adj.normalize(current,context);negative=Adj.negative_controls(context,current)
 historical=context['prior_results']['original'];complete=copy.deepcopy(e09);identity_changes=[]
 for field in ('runtime','spec'):
  old_pin=historical[field];new_pin=e09[field];identity_changes.append(dict(path='/'+field,before=old_pin,after=new_pin));complete[field]=copy.deepcopy(old_pin)
 need(enc(complete)==enc(historical),'every original historical result field compared')
 need(identity_changes==context['prior_results']['only_source_identities_changed'],'original historical identity records preserved')
 need(len(negative['controls'])==17 and all(r['rejected']is True for r in negative['controls']),'all original seventeen relation negatives')
 for logical_path,(row,path)in logical.items():read(logical_path,row)
 need(relation_path.read_bytes()==relation_raw,'whole relation source unchanged')
 data={'COMPLETE_MODEL_RESULT.json':enc(current),'COMPLETE_NORMALIZED_E09_RESULT.json':enc(e09),'COMPLETE_CURRENT_RELATION_PROOF.json':enc(proof),'RELATION_NEGATIVES.json':enc(negative),'COMPLETE_HISTORICAL_IDENTITY_RELATION.json':enc(dict(exact_identity_changes=identity_changes,all_other_complete_fields_equal=True,original_historical_result=pin(enc(historical)))),'CURRENT_ADJOINT_COMPOSED_SPEC.json':context['spec_raw']}
 source_raw=enc(context['source_relation']);source_compressed=zlib.compress(source_raw,9);d=zlib.decompressobj();decoded=d.decompress(source_compressed,len(source_raw)+1)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and decoded==source_raw,'whole current source relation compression')
 outputs={n:put(n,b)for n,b in data.items()};outputs['COMPLETE_SOURCE_SPEC_RELATION.json.zlib']=dict(compressed=put('COMPLETE_SOURCE_SPEC_RELATION.json.zlib',source_compressed),decoded=pin(source_raw))
 report=dict(schema='heptatorch.current110.original-adjoint147-isolated-actual.v1',status='PASS_COMPLETE_ORIGINAL_ADJOINT1115_745_AND17_RELATION_CONTROLS',original_model=pin(context['model_raw']),original_vm=pin(context['vm_raw']),original_relation=pin(relation_raw),current_semantic=pin(context['semantic_raw']),current_model_base=pin(context['runtime_raw']),original_controls=current['total_controls'],original_legacy_complete_trace_matches=current['legacy_complete_trace_matches'],original_semantic_mutants=len(current['mutants']),relation_rejections=len(negative['controls']),all_complete_current_to_e09_to_historical_fields_compared=True,original_model_and_vm_bytes_unchanged=True,all_input_readbacks=reads,distinct_input_count=len(initial),outputs=outputs,resource=dict(cpu_seconds=180,alarm_seconds=180,address_space_bytes=2147483648),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,isolated_original_source_model_executed=True,complete_SOURCE_aggregate_executed=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None)
 put('REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],controls=report['original_controls'],legacy=report['original_legacy_complete_trace_matches'],negative=report['relation_rejections'],cpu_seconds=report['cpu_seconds'],elapsed_seconds=report['elapsed_seconds'])))
if __name__=='__main__':main()
