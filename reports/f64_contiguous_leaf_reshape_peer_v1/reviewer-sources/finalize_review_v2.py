"""Bind fresh114 complete processes and retained original limitations to the review."""
import hashlib,json,stat
from pathlib import Path
W=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=physical(p);assert stat.S_ISREG(a[2]);b=p.read_bytes();assert a==physical(p);return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert read(p)==b
def main():
 cold=json.loads(read(W/'verification/cold-report.json'));native=read(W/'native-first-v1/heptatorch');assert pin(native)==cold['native']and physical(W/'native-first-v1/heptatorch')==cold['native_physical'];suites=[]
 for name,count,frames in [('flatten46-v1',46,704),('shape68-v1',68,1634)]:
  base=W/'tests'/name;actual=base/'actual';raw=read(actual/'report.json');j=json.loads(raw);terminal=json.loads(read(base/'terminal.json'));request=json.loads(read(base/'request.json'))
  assert j['status']=='PASS'and j['passed']==j['total']==len(j['cases'])==count and all(x['status']=='PASS'for x in j['cases'])
  assert j['sources_before']==j['sources_after']and j['native_before']==j['native_after']==cold['native'];assert not j['host_tensor_numeric_fallback']and not j['full_pytorch_rewrite_complete']
  assert terminal['exit_code']==0 and terminal['process_stopped']and not terminal['timed_out']and terminal['stderr']['bytes']==0 and terminal['native_after']==cold['native']
  assert request['timeout_seconds']==1200 and terminal['runner_after']==request['runner']and terminal['controller_after']==request['controller']
  for key in ('stdout','stderr'):assert pin(read(base/(key+'.bin')))==terminal[key]
  transports=[]
  for case in j['cases']:
   folder=actual/case['name'];traw=read(folder/'transport.json');t=json.loads(traw)
   assert t['clean_eof']and t['exit_code']==0 and t['process_stopped']and t['error']is None and not t['cleanup_errors']and t['automatic_request_retry']is False
   assert t['attempted_frames']==t['completed_frames']==case['frames']and t['binary_before']==t['binary_after']==cold['native']
   for field in ('frames.jsonl','requests.frames.bin','responses.frames.bin','stderr','stdout_after_responses'):
    filename={'stderr':'stderr.bin','stdout_after_responses':'stdout-after-responses.bin'}.get(field,field);assert pin(read(folder/filename))==t[field]
   assert len(read(folder/'frames.jsonl').splitlines())==case['frames']and t['stderr']['bytes']==0 and t['stdout_after_responses']['bytes']==0
   transports.append(dict(name=case['name'],frames=case['frames'],transport=pin(traw),all_complete_stream_pins_verified=True,clean_eof=True,exit_code=0))
  assert len(list(actual.rglob('transport.json')))==count and sum(x['frames']for x in transports)==frames
  suites.append(dict(name=name,passed=count,total=count,frames=frames,report=pin(raw),controller_terminal=pin(read(base/'terminal.json')),elapsed_seconds=terminal['elapsed_seconds'],cases=transports))
 before=json.loads(read(W/'verification/restored-before.json'));after=json.loads(read(W/'verification/restored-after.json'));assert before==after and len(before)==1205
 public_copies=json.loads(read(W/'capture/public-copy-ledger.json'));public_after=[]
 for row in public_copies:
  p=Path(row['destination']);b=read(p);assert pin(b)=={k:row['source'][k]for k in('bytes','sha256')}and physical(p)==row['physical'];public_after.append(dict(path=str(p),physical=physical(p),**pin(b)))
 save(W/'verification/public-copies-after.json',enc(public_after))
 focused=W/'restored/tests/f64-focused20-v1';fraw=read(focused/'report.json');fj=json.loads(fraw);assert fj['passed']==19 and fj['total']==20 and fj['status']=='FAIL'
 failed=[x for x in fj['cases']if x['status']!='PASS'];assert len(failed)==1 and failed[0]['name']=='clone-parent-release'and 'status 9'in failed[0]['error'];ft=json.loads(read(focused/'clone-parent-release/transport.json'))
 assert ft['clean_eof']is False and ft['exit_code']==-15 and ft['binary_after']is None and ft['completed_frames']==15
 observations=[]
 for name in ('basis-clone-release-only-v1','basis-clone-as-strided-release-v1','candidate-clone-as-strided-release-v1','candidate-clone-reshape-release-v1'):
  p=W/'restored/tests'/name/'report.json';b=read(p);j=json.loads(b);release=next(x for x in j['observations']if x['name']=='release-clone-parent');assert j['status']=='OBSERVATION_ONLY'and not j['numerical_case_pass']and j['terminal']['exit_code']==0 and j['terminal']['clean_eof']
  if name=='basis-clone-release-only-v1':assert release['outcome']=='RETURNED'
  else:assert release['outcome']=='NATIVE_STATUS'and release['native_status']==9
  observations.append(dict(name=name,report=pin(b),release=release,original_scope_only=True,reexecuted_here=False))
 save(W/'verification/retained-original-limitations.json',enc(dict(focused_report=pin(fraw),passed=19,total=20,failed_case=failed[0],failed_transport=ft,observations=observations,original_physical_qualification_transferred=False,reexecuted_here=False)))
 result=dict(status='PASS_INDEPENDENT_MATERIALIZATION_COLD_BUILD_AND_FROZEN114_WITH_RETAINED_ORIGINAL_FAILURE',reviewed_commit='cd13f5fceff12887e1219ba73b24cd2e1eeb6d49',public_files_verified=141,restored_originals=1205,restored_bytes=188273116,all_restored_inputs_physically_unchanged=True,materialized_files=33,cold_build=cold,tests=suites,total_new_numerical_cases=114,total_new_native_frames=2338,retained_original_focused=dict(passed=19,total=20,failure='clone-parent-release',native_status=9,failed_native_exit=-15,clean_eof=False,reexecuted_here=False),retained_original_observations=observations,source33_qualified=False,original35_qualified=False,default_image_changed=False,full_pytorch_rewrite_complete=False,torch_executed=False,old_owner_proof_qualification_transferred=False)
 save(W/'review-summary.json',enc(result));print(json.dumps({k:result[k]for k in('status','restored_originals','materialized_files','total_new_numerical_cases','total_new_native_frames','retained_original_focused')},sort_keys=True),flush=True)
if __name__=='__main__':main()
