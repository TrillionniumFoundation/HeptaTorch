#!/usr/bin/env python3
"""New read-only audit of the complete preserved df backward12 output; no application replay."""
import copy,hashlib,importlib.util,json,os,resource,signal,struct,time,traceback
from pathlib import Path
R=Path('/home/qq/HeptaTorch-work/root-df393480-native-r68-v1')
V=Path('/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1')
WORKER=(22669,'ee9edeca9a98352d4887fc8ac7199b2b69cbb9741d4a2292db9b4ee7febd65c4')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def load(p):
 sp=importlib.util.spec_from_file_location('_readonly_'+p.name.replace('.','_'),p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
def timeout(*unused):raise TimeoutError('original 15 wall bound')
signal.signal(signal.SIGALRM,timeout);signal.setitimer(signal.ITIMER_REAL,15);t=time.monotonic();cpu=time.process_time()
out=V/'readonly-exact-fallback-audit-v3';out.mkdir(exist_ok=False)
result=dict(status='FAIL',original_report_unchanged=True,original_native_execution_formal_status='FAIL',native_executed=False,Torch_executed=False,VM_executed=False,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19),cases=[])
bound=[]
def exact(p,want):
 b=p.read_bytes();assert(len(b),hashlib.sha256(b).hexdigest())==want,(str(p),pin(b),want);bound.append((p,b));return b
try:
 rb=exact(R/'backward12-native-v1/result/REPORT.json',(876522,'917f22a7f9f65f78e29bb589c052806909f8fd14756082f71f590a724f777cd7'));original=json.loads(rb)
 qb=exact(R/'backward12-controls-v1/REQUEST.json',(6180,'69b2b56abcc040f748c256bec6c4c849235d2c39afe68750cd138dbaa918151b'));q=json.loads(qb)
 wp=V/'controls/CHECK_NATIVE_BACKWARD12.C8_VIEW.v3.py';wb=exact(wp,WORKER);W=load(wp)
 for n in('SUM_COMMON.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PLAN_BACKWARD12.v1.json','FIXED_REFERENCE12_REPORT.json'):
  row=next(x for x in q['control_inputs']if Path(x['path']).name==n);p=Path(row['path']);b=exact(p,(row['content']['bytes'],row['content']['sha256']));assert pin(b)==row['content']
 C=W.load(q,'SUM_COMMON.py');P=W.load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py')
 for client in(Path(q['client']),Path('/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/client-cast14-v1/client')):
  for n in('_tensor.py','_rankn.py'):
   p=client/'heptatorch'/n;bound.append((p,p.read_bytes()))
  W._check_fallback_client_sources(C,client)
 plan=json.loads(Path(q['plan']['path']).read_bytes());reference=json.loads(Path(q['reference']['path']).read_bytes())
 assert len(original['cases'])==len(plan['cases'])==len(reference['cases'])==12
 for cr,spec,want in zip(original['cases'],plan['cases'],reference['cases']):
  assert cr['case']==spec['case']==want['case'];assert C.enc(cr['spec'])==C.enc(spec)==C.enc(want['spec'])
  trace=R/'backward12-native-v1/result'/('case-%02d'%cr['case'])
  expected=cr['complete_saved_files'];assert set(expected)=={p.name for p in trace.iterdir()if p.is_file()}
  files={}
  for n,w in expected.items():
   p=trace/n;b=p.read_bytes();assert pin(b)==w;bound.append((p,b));files[n]=w
  qs=P.frames((trace/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=P.frames((trace/'responses.frames.bin').read_bytes(),b'HTOWNS01')
  assert len(qs)==len(rs)
  entry=dict(case=cr['case'],original_status=cr['status'],original_failure=cr.get('failure'),original_finish_ok=cr['finish_ok'],complete_saved_files=files,frames=len(qs),completed_stages=len(cr['stages']))
  assert all(x['differences']==[]for x in cr['comparisons'])
  for i,stage in enumerate(cr['stages']):assert C.differences(stage,want['stages'][i])==[]
  assert cr['remaining_children']==[] and cr['native_pid_after_cleanup']is None and type(cr['native_exit_after_cleanup'])is int
  entry['original_native_exit_after_cleanup']=cr['native_exit_after_cleanup']
  if cr['case']<8:
   assert cr['native_exit_after_cleanup']==0 and len(cr['stages'])==len(cr['comparisons'])==4
   row=copy.deepcopy(cr);wire=W.audit_wire(C,P,trace,row,spec,original['image_content'])
   assert len(wire['actual_exact_rankn_fallbacks'])==2
   assert sorted(x['probe_opcode']for x in wire['actual_exact_rankn_fallbacks'])==[13,41]
   entry.update(status='PASS_DERIVED_READONLY_COMPLETE_OBSERVATIONS_AND_EXACT_FALLBACKS',wire=wire,actual_public53_intervals=row['public53'])
  else:
   assert len(cr['stages'])==2
   failures=[]
   for i,((request,_),(response,_))in enumerate(zip(qs,rs)):
    header=struct.unpack_from('<8s3Q',response)
    if header[3]:
     failures.append(dict(frame=i+1,status=header[3],words=list(struct.unpack_from('<8Q',request,32)),request=pin(request),response=pin(response)))
   assert len(failures)==1 and failures[0]['status']==9 and failures[0]['words'][0]==57
   failed=failures[0];index=failed['frame']-1
   assert qs[index][0]==struct.pack('<8s11Q',b'HTORCH03',1,96,0,57,cr['output_handle'],cr['seed_handles'][0],1,0,0,0,0)
   assert rs[index][0]==struct.pack('<8s3Q',b'HTORSP03',3,0,9)
   try:W._audit_exact_rankn_fallback(C,qs,rs,index)
   except AssertionError as e:
    assert str(e)=='only original metadata/release probe with reserved fields zero'
    entry['exact_fallback_rejected_original57_status9']=str(e)
   else:raise AssertionError('real backward refusal cannot be a metadata/release fallback')
   try:W.audit_wire(C,P,trace,copy.deepcopy(cr),spec,original['image_content'])
   except AssertionError as e:
    entry.update(status='PASS_ORIGINAL_REAL_BACKWARD_STATUS9_STILL_REJECTED',preserved_complete_audit_rejection=str(e),original_native_refusals=failures)
   else:raise AssertionError('real backward failure must not be excused')
  result['cases'].append(entry)
 result.update(derived_completed_cases=8,derived_completed_stages=32,derived_successful_backward=16,derived_successful_public53=32,derived_exact_fallbacks=16,
   derived_complete_frame_count=sum(x['frames']for x in result['cases'][:8]),original_real_failure_cases=4,all_original_frames=sum(x['frames']for x in result['cases']),
   original_report=pin(rb),original_request=pin(qb),new_audit_worker=pin(wb))
 assert result['derived_complete_frame_count']==3033 and result['all_original_frames']==3549
 assert all(p.read_bytes()==b for p,b in bound),'complete original byte readback after'
 result['complete_bound_inputs']=[dict(path=str(p),content=pin(b))for p,b in bound]
 result['status']='PASS_READONLY_EXACT_FALLBACK_AUDIT_AND_REAL_FAILURE_PRESERVATION'
except BaseException as e:result['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
result.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-t)
if result['CPU_seconds']>10 or result['wall_seconds']>15:result['semantic_status_before_resource_check']=result['status'];result['status']='FAIL_ORIGINAL_RESOURCE_BOUND'
put(out/'REPORT.json',enc(result));signal.setitimer(signal.ITIMER_REAL,0)
print(json.dumps({k:result.get(k)for k in('status','derived_completed_cases','derived_completed_stages','derived_exact_fallbacks','derived_complete_frame_count','all_original_frames','CPU_seconds','wall_seconds','failure')}),flush=True)
raise SystemExit(0 if result['status'].startswith('PASS_')else 1)
