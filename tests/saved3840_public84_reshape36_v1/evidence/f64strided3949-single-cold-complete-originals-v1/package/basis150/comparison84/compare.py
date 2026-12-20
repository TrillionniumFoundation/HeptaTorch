#!/usr/bin/env python3
"""Compare all original84 public AD observations to the unchanged fixed Torch reference."""
from pathlib import Path
import argparse,collections,copy,hashlib,importlib.util,json,struct,sys
HERE=Path(__file__).resolve().parent
FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
REFERENCE=dict(bytes=420259,sha256='60cc78e989732e61e7d668e23bdd5005185b7d54cc8f4d5b3a211cc32d1d585a')
CASE_PIN=dict(bytes=26784,sha256='6480672335a595ba0c5f97bf3666505fb987af74028cb34cdcc25c803feb63ea')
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
def source():
 lock=json.loads((HERE/'source-lock.json').read_bytes())
 need(not any(p.is_symlink()for p in HERE.rglob('*')),'no source symlinks')
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={'source-lock.json'}|{r['path']for r in lock['files']},'closed pure reader source')
 for r in lock['files']:
  p=HERE/r['path'];need(pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')}and p.stat().st_mode&511==420,'complete pure source and mode')
 need(pin((HERE/'cases.json').read_bytes())==CASE_PIN,'unchanged original84 population')
 need(pin((HERE/'raw_replay.py').read_bytes())==dict(bytes=6404,sha256='d630942cd59781887333029b2eb8272ecbbdf2abe6d791a8ff6f90aa21645d9d'),'whole original raw replay engine')
 need(pin((HERE/'reference_recover.py').read_bytes())==dict(bytes=6481,sha256='c75804e69356201f3f12fe769561c3658d0e7283c9d24596a836c216ac018892'),'whole complete reference reader')
 return lock
def flatten(row):
 tensors={};gradients={}
 def put(name,t):
  need(name not in tensors,'unique actual snapshot label');tensors[name]=t
 def ancestors(prefix,values):
  need(isinstance(values,list),'ancestor array')
  for i,a in enumerate(values):
   label=prefix+'/'+str(i);put(label,a['tensor']);need('gradient_handle'in a,'actual ancestor gradient observation');gradients[label]=a['gradient_handle']
 if 'initial_ancestors'in row:ancestors('initial_ancestors',row['initial_ancestors'])
 stages=set()
 for o in row['observations']:
  name=o['stage'];need(name not in stages,'unique observation stage');stages.add(name)
  need(('tensor'in o)!=('ancestors'in o),'one observation value')
  if 'tensor'in o:put(name,o['tensor'])
  else:ancestors(name,o['ancestors'])
 if 'saved_mutation'in row:
  for name in('before','after'):put('saved_mutation/'+name,row['saved_mutation'][name])
 if 'ancestors_after_mutation_refusal'in row:ancestors('ancestors_after_mutation_refusal',row['ancestors_after_mutation_refusal'])
 return tensors,gradients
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
 need(actual['cases']==reference['cases']==len(actual['rows'])==len(reference['rows'])==len(cases)==84,'all original84 rows')
 need(reference['status']=='OBSERVED_FIXED_TORCH_LEAF_VIEW_AD_PUBLIC84'and reference['snapshots']==504 and reference['successful_backward']==72 and reference['saved_error_count']==12,'complete fixed-reference result')
 need(tuple(reference['original_tensor_fields'])==FIELDS,'original fourteen fields')
 diffs=[];case_results=[];snapshots=fields=actual_snapshots=backward=saved=logical_words=storage_words=0
 def check(index,location,field,a,b):
  if not equal(a,b):diffs.append(dict(case=index,location=location,field=field,actual=a,expected=b,actual_present=a is not None))
 for i,(a,b,c)in enumerate(zip(actual['rows'],reference['rows'],cases)):
  need(i==a['index']==b['index']==c['index']and equal(a['case'],c)and equal(b['case'],c),'whole fixed cases and exact row order')
  need(b['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION'and b['error']is None and b['warnings']==[],'actual successful fixed observation')
  start=len(diffs);aa,ag=flatten(a);bb,bg=flatten(b);need(len(bb)==b['snapshots']==b['snapshot_count'],'all fixed per-case snapshots')
  actual_snapshots+=len(aa);snapshots+=len(bb)
  for name,t in bb.items():
   diffs.extend(tensor_diff(i,name,aa.get(name),t));fields+=len(FIELDS);logical_words+=len(t['logical_hex'])//(2*t['element_size']);storage_words+=len(t['storage_hex'])//(2*t['element_size'])
  for name in sorted(set(aa)-set(bb)):check(i,name,'unexpected_snapshot',aa[name],None)
  for name,g in bg.items():need(g==0,'fixed untracked ancestor has no gradient');check(i,name,'ancestor_gradient_handle',ag.get(name),g)
  check(i,'case','error',a['error'],None)
  wants='REFUSAL_AFTER_OBSERVED_SAVED_INPUT_MUTATION'if c.get('saved_mutation')else'OBSERVED_FORWARD_AND_BACKWARD'if c['requires_grad']else'OBSERVED_NO_GRAD_FORWARD'
  check(i,'case','status',a['status'],wants)
  expected_bw=b['backward'];observed_bw=a['backward'];check(i,'backward','calls',len(observed_bw),len(expected_bw))
  for j,w in enumerate(expected_bw):
   if j<len(observed_bw):
    got=observed_bw[j];check(i,'backward/'+str(j),'cycle',got['cycle'],w['cycle']);check(i,'backward/'+str(j),'retain_graph',got['retain_graph'],w['retain_graph']);check(i,'backward/'+str(j),'success_value',got['value'],1);check(i,'backward/'+str(j),'payload_hex',got['payload_hex'],'')
  backward+=len(observed_bw)
  if c.get('saved_mutation'):
   need(b['saved_error_count']==1 and b['saved_refusal']['type']=='RuntimeError'and'modified by an inplace operation'in b['saved_refusal']['message']and'version'in b['saved_refusal']['message'],'real fixed Saved-version error')
   rr=a.get('saved_refusal');decoded=rr.get('decoded_refusal')if isinstance(rr,dict)else None
   check(i,'saved_refusal','decoded_refusal',decoded,dict(status=6,rows=[]))
   if rr:check(i,'saved_refusal','opcodes',rr['opcodes'],[57]);saved+=1
   if 'saved_mutation'in a:
    check(i,'saved_mutation','payload_hex',a['saved_mutation']['payload_hex'],'')
    need(b['saved_mutation']['after']['version']==b['saved_mutation']['before']['version']+1,'actual fixed public mutation version')
  else:need(b['saved_error_count']==0,'no extra fixed Saved errors')
  for name in('public_audit_before_release','public_audit_after_release'):check(i,name,'result',a.get(name),dict(value=1,payload_hex=''))
  for j,cl in enumerate(a['cleanup']):check(i,'cleanup/'+str(j),'status',cl['status'],'RELEASED');check(i,'cleanup/'+str(j),'value',cl.get('value'),1)
  check(i,'cleanup','cleanup_audit_error',a.get('cleanup_audit_error'),None);check(i,'transport','terminal_error',a.get('terminal_error'),None)
  t=a['transport'];need(t and t['native']==image and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['stdin_closed_normally']and t['only_public_protocol_used']and not t['process_memory_accessed'],'actual public-only image/PID/EOF identity')
  need(t['stderr']['bytes']==t['stdout_after_final_response']['bytes']==0,'whole clean child EOF streams')
  case_results.append(dict(index=i,name=c['name'],status='PASS'if len(diffs)==start else'FAIL',differences=len(diffs)-start,expected_snapshots=len(bb),actual_recorded_snapshots=len(aa)))
 need(snapshots==504 and fields==7056,'all original fixed14 comparison fields')
 counts=collections.Counter(d['field']for d in diffs);missing=collections.Counter(d['field']for d in diffs if not d['actual_present'])
 return dict(status='PASS_FIXED_TORCH_ALL84_PUBLIC_AD14'if not diffs else'FAIL_FIXED_TORCH_ALL84_PUBLIC_AD14',cases=84,passed=sum(x['status']=='PASS'for x in case_results),failed=sum(x['status']=='FAIL'for x in case_results),expected_snapshots=504,actual_recorded_snapshots=actual_snapshots,actual_reported_snapshots=actual['snapshots'],fields=fields,logical_words=logical_words,storage_words=storage_words,successful_backward=backward,expected_successful_backward=72,Saved_errors=saved,expected_Saved_errors=12,field_differences=dict(counts),missing_fields=dict(missing),difference_count=len(diffs),differences=diffs,results=case_results,mathematical_or_metadata_tolerance=0,expected_cases_changed=False,reference_reexecuted=False,native_executed=False,Torch_executed=False,original35_qualified=False,original_Owner_tables_qualified=False)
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
 for label,mutate in [('drop_case',lambda x:x['rows'].pop()),('reorder_cases',lambda x:x['rows'].reverse()),('change_case',lambda x:x['rows'][0]['case'].update(dtype=4)),('change_image',lambda x:x['rows'][0]['transport']['native'].update(bytes=image['bytes']+1))]:
  changed=copy.deepcopy(actual);mutate(changed)
  try:compare(changed,reference,cases,image)
  except ValueError:controls.append(dict(control=label,rejected=True))
  else:raise ValueError('invalid population/identity accepted '+label)
 need(len(controls)==18,'all strict comparison controls');return controls
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('package','actual','reference-archive','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--report-bytes',type=int,required=True);p.add_argument('--report-sha256',required=True)
 p.add_argument('--image-bytes',type=int,required=True);p.add_argument('--image-sha256',required=True)
 a=p.parse_args();source();sys.addaudithook(audit);a.output.mkdir(parents=True,exist_ok=False)
 R=module(HERE/'reference_recover.py','ad84_original_reference_reader')
 refproof=R.recover(a.reference_archive,a.output/'reference-originals')
 raw=(a.output/'reference-originals/actual-provenance/leaf-view-ad-report.json').read_bytes();need(pin(raw)==REFERENCE,'entire fixed actual reference')
 reference=json.loads(raw);araw=(a.actual/'report.json').read_bytes();wanted=dict(bytes=a.report_bytes,sha256=a.report_sha256);need(pin(araw)==wanted,'entire actual native diagnostic')
 actual=json.loads(araw);cases=json.loads((HERE/'cases.json').read_bytes())['cases'];image=dict(bytes=a.image_bytes,sha256=a.image_sha256)
 P=module(HERE/'raw_replay.py','ad84_whole_original_raw_replay');P.run(a.package,a.actual,a.output/'raw-replay',wanted)
 replay_raw=(a.output/'raw-replay/report.json').read_bytes();replay=json.loads(replay_raw)
 need(replay['status']=='PASS_COMPLETE_RAW_PUBLIC_AD_DIAGNOSTIC_REPLAY'and replay['cases']==84,'all original requests, responses and observations replayed')
 result=compare(actual,reference,cases,image);result.update(reference_admission=refproof,reference=REFERENCE,actual=wanted,image=image,raw_replay=pin(replay_raw),frames=replay['frames'],negative_controls=negative_controls(actual,reference,cases,image),forbidden_execution_events=EVENTS)
 need(not EVENTS,'no native/Torch/network execution in strict reader');need((a.actual/'report.json').read_bytes()==araw,'actual report unchanged');source()
 save(a.output/'report.json',result);print(json.dumps({k:result[k]for k in('status','cases','passed','failed','expected_snapshots','fields','difference_count','field_differences','frames','successful_backward','Saved_errors')},sort_keys=True))
 return int(result['status']!='PASS_FIXED_TORCH_ALL84_PUBLIC_AD14')
if __name__=='__main__':raise SystemExit(main())
