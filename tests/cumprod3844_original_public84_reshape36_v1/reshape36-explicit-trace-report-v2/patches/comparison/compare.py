#!/usr/bin/env python3
"""Compare all fixed24 public F64 reshape observations and12 preserved ordinary refusals."""
from pathlib import Path
import argparse,collections,copy,hashlib,importlib.util,json,struct,sys
HERE=Path(__file__).resolve().parent
FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
REFERENCE=dict(bytes=171643,sha256='3d899fc986e4e2dcbaab3cb4276bcb47629dc9d0e1c2220397122c2035c116a5')
CASE_PIN=dict(bytes=16817,sha256='9491e7e09225d1cce04a186521fa0d40e0dec23662d0f7baaf1697bebaf5a1ca')
REFERENCE_CASE_PIN=dict(bytes=13893,sha256='02cd3172034806aa79db8dc9b9645e43f9679dc497cf4968ff620b268b54379b')
EVENTS=[]
def audit(event,args):
 if event in('subprocess.Popen','os.system','os.exec','os.posix_spawn','os.fork','ctypes.dlopen','socket.connect'):
  EVENTS.append(event);raise RuntimeError('pure reader denies process/native/network execution')
 if event=='import'and args and isinstance(args[0],str)and(args[0]=='torch'or args[0].startswith('torch.')):
  EVENTS.append(event);raise RuntimeError('pure reader denies Torch')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 with p.open('x')as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def module(p,n):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def equal(a,b):
 if type(a)is not type(b):return False
 if isinstance(a,dict):return set(a)==set(b)and all(equal(a[k],b[k])for k in a)
 if isinstance(a,list):return len(a)==len(b)and all(equal(x,y)for x,y in zip(a,b))
 return a==b
def whole_inverse(before,after,record):
 need(pin(before)==record['original']and pin(after)==record['derived'],'whole original and derived reader pins')
 x=before.decode()
 for e in record['changes']:
  need(x.count(e['before'])==e['count'],'complete forward reader edit');x=x.replace(e['before'],e['after'])
 need(x.encode()==after,'whole reader forward derivation')
 for e in reversed(record['changes']):
  need(x.count(e['after'])==e['count'],'complete reverse reader edit');x=x.replace(e['after'],e['before'])
 need(x.encode()==before,'whole original reader recovered')
def source():
 lock=json.loads((HERE/'source-lock.json').read_bytes())
 need(not any(p.is_symlink()for p in HERE.rglob('*')),'no source symlinks')
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={'source-lock.json'}|{r['path']for r in lock['files']},'closed pure reader source')
 for r in lock['files']:
  p=HERE/r['path'];need(pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')}and p.stat().st_mode&511==420,'complete pure source and mode')
 need(pin((HERE/'cases.json').read_bytes())==CASE_PIN,'unchanged complete36 population')
 need(pin((HERE/'reference-cases.json').read_bytes())==REFERENCE_CASE_PIN,'unchanged fixed positive24 population')
 cases=json.loads((HERE/'cases.json').read_bytes())['cases'];positive=json.loads((HERE/'reference-cases.json').read_bytes())['cases']
 need(len(cases)==36 and len(positive)==24 and equal(cases[:24],positive),'all fixed positive and original refusal cases')
 need(pin((HERE/'raw_replay.py').read_bytes())==dict(bytes=6424,sha256='3c84b1165f8bcdee2494cf5055a1b8020466588074de70a44356b66c9f315f4c'),'whole36 raw replay engine')
 need(pin((HERE/'reference_recover.py').read_bytes())==dict(bytes=6502,sha256='d158a8bc4d876ee616c8d9d96c6fcd04cbbd84d9cbd2984eee8dbc7450461547'),'whole complete fixed24 reference reader')
 for before,after,record in [('basis-ad84-compare.py','basis-compare3838.py','comparison-whole-inverse.json'),('basis-raw_replay.py','raw_replay.py','raw-replay-inverse.json'),('basis-reference_recover.py','reference_recover.py','reference-reader-whole-inverse.json')]:
  whole_inverse((HERE/before).read_bytes(),(HERE/after).read_bytes(),json.loads((HERE/record).read_bytes()))
 whole_inverse((HERE/'basis-compare3838.py').read_bytes(),(HERE/'basis-compare3840.py').read_bytes(),json.loads((HERE/'saved3840-compare-inverse.json').read_bytes()))
 old_lock=(HERE/'basis-source-lock3838.json').read_bytes()
 need(pin(old_lock)==dict(bytes=2052,sha256='0b9243056e709d3d362218118bbb94ba2196e990d61b7c895800e6bb3eae0de9'),'whole original3838 pure source lock')
 for row in json.loads(old_lock)['files']:
  name='basis-compare3838.py'if row['path']=='compare.py'else row['path']
  need(pin((HERE/name).read_bytes())=={k:row[k]for k in('bytes','sha256')},'every unchanged original pure source and whole reader inverse')
 whole_inverse((HERE/'basis-compare3840.py').read_bytes(),(HERE/'basis-compare3844-v1.py').read_bytes(),json.loads((HERE/'cumprod3844-compare-inverse.json').read_bytes()))
 previous_lock=(HERE/'basis-source-lock3840.json').read_bytes()
 need(pin(previous_lock)==dict(bytes=2800,sha256='47e27762555bc87f09414a5b7a0c333408ccac9a116e35038955e7df2d6efba5'),'whole completed3840 pure source lock')
 previous_rows=json.loads(previous_lock)['files'];need(len(previous_rows)==14,'complete15 original3840 pure sources')
 for row in previous_rows:
  name='basis-compare3840.py'if row['path']=='compare.py'else row['path']
  need(pin((HERE/name).read_bytes())=={k:row[k]for k in('bytes','sha256')},'every complete actual3840 comparison source member')
 whole_inverse((HERE/'basis-compare3844-v1.py').read_bytes(),(HERE/'compare.py').read_bytes(),json.loads((HERE/'elapsed-compare-inverse.json').read_bytes()))
 old=json.loads((HERE/'basis-source-lock3844-v1.json').read_bytes());need(len(old['files'])+1==18,'complete frozen3844 pure reader18')
 for row in old['files']:
  path='basis-compare3844-v1.py'if row['path']=='compare.py'else row['path'];need(pin((HERE/path).read_bytes())=={k:row[k]for k in('bytes','sha256')},'whole original pure member '+row['path'])
 need(pin((HERE/'parent_reproduction.py').read_bytes())=={'bytes': 3555, 'sha256': '41da748d402883f83dc7645f4d86ede3e2167e06a16e952cf8faa72e3182b1b1'} and pin((HERE/'trace_controls.py').read_bytes())=={'bytes': 2848, 'sha256': '8af018051d746c0cccd9b4e405526fc051c98d8aa1482e2e3543d73be5b293cd'},'fixed complete report inverse and18 controls')
 Q=module(HERE/'parent_reproduction.py','reshape36_strict_trace_contract');C=module(HERE/'trace_controls.py','reshape36_strict_trace_controls');need(len(C.run(Q)['rejected'])==18,'all18 explicit pure report controls')
 return lock
def flatten(row):
 tensors={};order=[]
 need(isinstance(row['observations'],list),'complete observation array')
 for o in row['observations']:
  need(isinstance(o,dict)and set(o)=={'stage','role','tensor'},'complete observation record')
  need(isinstance(o['stage'],str)and isinstance(o['role'],str)and '/'not in o['stage']and '/'not in o['role'],'unambiguous observation label')
  name=o['stage']+'/'+o['role'];need(name not in tensors,'unique actual snapshot label');tensors[name]=o['tensor'];order.append(name)
 return tensors,order
def tensor_diff(index,name,actual,expected):
 need(isinstance(expected,dict)and set(expected)==set(FIELDS),'complete fixed14 Tensor snapshot')
 result=[]
 if actual is not None and (not isinstance(actual,dict)or set(actual)!=set(FIELDS)):
  result.append(dict(case=index,location=name,field='snapshot_keys',actual=sorted(actual)if isinstance(actual,dict)else type(actual).__name__,expected=sorted(FIELDS)))
 for f in FIELDS:
  present=isinstance(actual,dict)and f in actual
  if not present or not equal(actual[f],expected[f]):
   result.append(dict(case=index,location=name,field=f,actual=actual.get(f)if isinstance(actual,dict)else None,expected=expected[f],actual_present=present))
 return result
def compare(actual,reference,cases,image):
 need(actual['cases']==len(actual['rows'])==len(cases)==36,'all declared36 public rows')
 need(reference['cases']==len(reference['rows'])==24 and reference['status']=='OBSERVED_FIXED_TORCH_F64_RESHAPE113_PUBLIC24'and reference['snapshots']==160 and reference['successful_backward']==reference['saved_error_count']==0,'entire fixed24 ordinary reference')
 need(tuple(reference['original_tensor_fields'])==FIELDS,'original fourteen fields')
 need(reference['case_source']==REFERENCE_CASE_PIN,'actual fixed case source identity')
 diffs=[];case_results=[];snapshots=fields=actual_snapshots=logical_words=storage_words=0;atomic_fields=refusals=negative_snapshots=0
 def check(index,location,field,a,b):
  if not equal(a,b):diffs.append(dict(case=index,location=location,field=field,actual=a,expected=b,actual_present=a is not None))
 for i,(a,c)in enumerate(zip(actual['rows'],cases)):
  need(i==a['index']==c['index']and equal(a['case'],c),'whole fixed cases and exact row order')
  start=len(diffs);aa,order=flatten(a);expected_count=0
  check(i,'case','error',a.get('error'),None)
  if i<24:
   b=reference['rows'][i];need(b['index']==i and equal(b['case'],c),'exact fixed reference row and factory')
   need(b['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION'and b['error']is None and b['warnings']==[],'actual successful fixed observation')
   need(b['backward']==[]and b['successful_backward']==b['saved_error_count']==0,'ordinary untracked reference scope')
   bb,expected_order=flatten(b);expected_count=len(bb);need(expected_count==b['snapshots']==b['snapshot_count']==c['expected_snapshot_count'],'all fixed per-case snapshots')
   actual_snapshots+=len(aa);snapshots+=expected_count
   check(i,'observations','order',order,expected_order)
   for name,t in bb.items():
    diffs.extend(tensor_diff(i,name,aa.get(name),t));fields+=len(FIELDS);logical_words+=len(t['logical_hex'])//(2*t['element_size']);storage_words+=len(t['storage_hex'])//(2*t['element_size'])
   for name in sorted(set(aa)-set(bb)):check(i,name,'unexpected_snapshot',aa[name],None)
   check(i,'case','status',a['status'],'PASS_COMPLETE_PUBLIC_RESHAPE_OBSERVATION')
   check(i,'case','snapshots',a['snapshots'],expected_count)
  else:
   need(c.get('negative')is True and c['expected_status']in(1,2,7,100),'frozen public refusal contract')
   check(i,'case','status',a['status'],'PASS_EXACT_PUBLIC_REFUSAL')
   check(i,'observations','order',order,[])
   rr=a.get('refusal');decoded=rr.get('decoded_refusal')if isinstance(rr,dict)else None
   check(i,'refusal','decoded_refusal',decoded,dict(status=c['expected_status'],rows=[]))
   check(i,'refusal','opcodes',rr.get('opcodes')if isinstance(rr,dict)else None,[96]if c['operation']=='legacy_query2'else[113])
   check(i,'refusal','unexpected_acceptance',a.get('unexpected_acceptance'),None)
   if c['dtype']==4:
    before=a.get('before_refusal');need(isinstance(before,dict)and set(before)==set(FIELDS),'complete original before-refusal14 observation')
    expected_count=1
    if c['operation']!='stale':
     diffs.extend(tensor_diff(i,'after_refusal',a.get('after_refusal'),before));atomic_fields+=len(FIELDS);expected_count+=1
    else:check(i,'refusal','unexpected_after_stale',a.get('after_refusal'),None)
   else:
    check(i,'refusal','unexpected_before_half',a.get('before_refusal'),None);check(i,'refusal','unexpected_after_half',a.get('after_refusal'),None)
   actual_snapshots+=int('before_refusal'in a)+int('after_refusal'in a)+len(aa)
   negative_snapshots+=expected_count;check(i,'case','snapshots',a['snapshots'],expected_count)
   if decoded==dict(status=c['expected_status'],rows=[]):refusals+=1
  for name in('public_audit_before_release','public_audit_after_release'):check(i,name,'result',a.get(name),dict(value=1,payload_hex=''))
  for j,cl in enumerate(a['cleanup']):check(i,'cleanup/'+str(j),'status',cl['status'],'RELEASED');check(i,'cleanup/'+str(j),'value',cl.get('value'),1)
  check(i,'cleanup','cleanup_audit_error',a.get('cleanup_audit_error'),None);check(i,'transport','terminal_error',a.get('terminal_error'),None)
  t=a['transport'];need(t and t['native']==image and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['stdin_closed_normally']and t['only_public_protocol_used']and not t['process_memory_accessed'],'actual public-only image/PID/EOF identity')
  need(t['stderr']['bytes']==t['stdout_after_final_response']['bytes']==0,'whole clean child EOF streams')
  case_results.append(dict(index=i,name=c['name'],status='PASS'if len(diffs)==start else'FAIL',differences=len(diffs)-start,expected_snapshots=expected_count,actual_recorded_snapshots=a['snapshots'],scope='fixed_Torch14'if i<24 else'exact_public_refusal'))
 need(snapshots==160 and fields==2240 and negative_snapshots==19 and atomic_fields==126,'complete24 reference and12 refusal populations')
 check(-1,'population','reported_snapshots',actual['snapshots'],179)
 check(-1,'population','reported_counts',actual['counts'],dict(collections.Counter(r['status']for r in actual['rows'])))
 counts=collections.Counter(d['field']for d in diffs);missing=collections.Counter(d['field']for d in diffs if not d['actual_present'])
 return dict(status='PASS_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12'if not diffs else'FAIL_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12',cases=36,positive_cases=24,refusal_cases=12,passed=sum(x['status']=='PASS'for x in case_results),failed=sum(x['status']=='FAIL'for x in case_results),fixed_reference_snapshots=160,expected_snapshots=179,actual_recorded_snapshots=actual_snapshots,actual_reported_snapshots=actual['snapshots'],fields=fields,negative_atomic_fields=atomic_fields,negative_snapshots=negative_snapshots,logical_words=logical_words,storage_words=storage_words,exact_refusals=refusals,field_differences=dict(counts),missing_fields=dict(missing),difference_count=len(diffs),differences=diffs,results=case_results,mathematical_or_metadata_tolerance=0,expected_cases_changed=False,reference_reexecuted=False,native_executed=False,Torch_executed=False,tracked_F64_reshape_qualified=False,original35_qualified=False,original_Owner_tables_qualified=False)
def negative_controls(actual,reference,cases,image):
 first=reference['rows'][0]['observations'][0]['tensor'];got=actual['rows'][0]['observations'][0]['tensor'];need(tensor_diff(0,'control',got,first)==[],'real exact control snapshot')
 controls=[]
 for name in FIELDS:
  changed=copy.deepcopy(got);x=changed[name]
  if isinstance(x,bool):changed[name]=not x
  elif isinstance(x,int):changed[name]=x+1
  elif isinstance(x,list):changed[name]=x+[0]
  elif isinstance(x,str):changed[name]=('01'if x[:2]!='01'else'02')+x[2:]
  else:raise ValueError('unhandled fixed field type')
  d=tensor_diff(0,'control',changed,first);need(len(d)==1 and d[0]['field']==name,'exact14 field mutation rejected');controls.append(dict(control='mutate_'+name,rejected=True))
 for label,mutate in [('drop_case',lambda x:x['rows'].pop()),('reorder_cases',lambda x:x['rows'].reverse()),('change_case',lambda x:x['rows'][0]['case'].update(target=[1])),('change_image',lambda x:x['rows'][0]['transport']['native'].update(bytes=image['bytes']+1))]:
  changed=copy.deepcopy(actual);mutate(changed)
  try:compare(changed,reference,cases,image)
  except ValueError:controls.append(dict(control=label,rejected=True))
  else:raise ValueError('invalid population/identity accepted '+label)
 for label,mutate in [('wrong_refusal',lambda x:x['rows'][28]['refusal']['decoded_refusal'].update(status=7)),('mutated_rejected_version',lambda x:x['rows'][28]['after_refusal'].update(version=x['rows'][28]['before_refusal']['version']+1)),('missing_positive_snapshot',lambda x:x['rows'][0]['observations'].pop())]:
  changed=copy.deepcopy(actual);mutate(changed);result=compare(changed,reference,cases,image)
  need(result['status']=='FAIL_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12'and result['difference_count']>0,'strict public reshape/refusal control rejected');controls.append(dict(control=label,rejected=True))
 need(len(controls)==21,'all strict comparison controls');return controls
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('package','actual','reference-archive','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--report-bytes',type=int,required=True);p.add_argument('--report-sha256',required=True)
 p.add_argument('--image-bytes',type=int,required=True);p.add_argument('--image-sha256',required=True)
 a=p.parse_args();source();sys.addaudithook(audit);a.output.mkdir(parents=True,exist_ok=False)
 R=module(HERE/'reference_recover.py','reshape24_original_reference_reader')
 refproof=R.recover(a.reference_archive,a.output/'reference-originals')
 raw=(a.output/'reference-originals/actual-provenance/reshape113-report.json').read_bytes();need(pin(raw)==REFERENCE,'entire fixed actual reference')
 reference=json.loads(raw);araw=(a.actual/'report.json').read_bytes();wanted=dict(bytes=a.report_bytes,sha256=a.report_sha256);need(pin(araw)==wanted,'entire actual native diagnostic')
 actual=json.loads(araw);cases=json.loads((HERE/'cases.json').read_bytes())['cases'];image=dict(bytes=a.image_bytes,sha256=a.image_sha256)
 need(actual['status']=='COMPLETE_ORDINARY_PUBLIC_RESHAPE_OBSERVATION'and actual['native_executed']is True and actual['Torch_executed']is False,'actual native observation scope')
 admitted=actual['complete_image_admission'];after=actual['complete_after_admission'];Q=module(HERE/'parent_reproduction.py','reshape36_actual_report_contract');C=module(HERE/'trace_controls.py','reshape36_actual_report_controls');controls=C.run(Q)
 trace=a.actual.parent/(a.actual.name+'-admission-reproduction');names={'admission-before-api.json','admission-before-boundary.json','admission-boundary-scope.json','admission-after-api.json','admission-reproduction.json'}
 need(not any(p.is_symlink()for p in trace.rglob('*'))and{p.relative_to(trace).as_posix()for p in trace.rglob('*')if p.is_file()}==names,'all exact persistent before/after API artifacts')
 artifacts={}
 for name in names:
  path=trace/name;raw=path.read_bytes();need(path.stat().st_mode&511==420,'complete API artifact0644');artifacts[name]=raw
 need(artifacts['admission-before-api.json']==Q.encode(admitted)and artifacts['admission-after-api.json']==Q.encode(after),'both persisted complete API dictionaries equal the original observation report')
 boundary=Q.encode(dict(admitted,audit=dict(process_attempts=0,Torch_import_attempts=0)));need(artifacts['admission-before-boundary.json']==boundary,'exact explicitly attached zero API-boundary audit')
 reproduction=Q.compare_parent(after,boundary);need(equal(reproduction,actual['complete_admission_reproduction'])and equal(controls,actual['admission_trace_controls']),'complete explicit report inverse and controls independently reexecuted')
 need(json.loads(artifacts['admission-reproduction.json'])==dict(**reproduction,before_api=pin(Q.encode(admitted)),after_api=pin(Q.encode(after)),trace_controls=controls,zero_audit_origin='Explicit read-only API boundary, not a standalone original report'),'whole separately persisted inverse proof')
 scope=json.loads(artifacts['admission-boundary-scope.json']);need(scope==dict(schema='heptatorch.explicit-api-report-comparison.v1',before_api=pin(Q.encode(admitted)),before_with_boundary_audit=pin(boundary),audit_origin='Explicit zero process/Torch execution facts at the read-only J API boundary; this is not a recovered standalone original.',original_standalone_report=False,native_observation_excluded_from_audit=True),'whole explicit audit provenance')
 need(admitted['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and admitted['native']==image,'both complete actual image admissions')
 need(admitted['source']==dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')and admitted['units']==31 and admitted['products_per_side']==66 and admitted['processes']==64 and admitted['original_global_patch_capacity']==32768,'actual3844 source and unchanged complete cold limits')
 P=module(HERE/'raw_replay.py','reshape36_whole_original_raw_replay');P.run(a.package,a.actual,a.output/'raw-replay',wanted)
 replay_raw=(a.output/'raw-replay/report.json').read_bytes();replay=json.loads(replay_raw)
 need(replay['status']=='PASS_COMPLETE_RAW_PUBLIC_RESHAPE36_REPLAY'and replay['cases']==36,'all original requests, responses and observations replayed')
 result=compare(actual,reference,cases,image);result.update(reference_admission=refproof,reference=REFERENCE,actual=wanted,image=image,raw_replay=pin(replay_raw),frames=replay['frames'],negative_controls=negative_controls(actual,reference,cases,image),forbidden_execution_events=EVENTS)
 need(not EVENTS,'no native/Torch/network execution in strict reader');need((a.actual/'report.json').read_bytes()==araw,'actual report unchanged');source()
 save(a.output/'report.json',result);print(json.dumps({k:result[k]for k in('status','cases','passed','failed','expected_snapshots','fields','negative_atomic_fields','difference_count','field_differences','frames','exact_refusals')},sort_keys=True))
 return int(result['status']!='PASS_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12')
if __name__=='__main__':raise SystemExit(main())
