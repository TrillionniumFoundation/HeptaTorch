"""Re-run the genuine full binding and test explicitly altered local records."""
import copy
import hashlib
import json
from pathlib import Path
import resource
import signal

C=Path(__file__).parent
ROOT=Path('/tmp/heptatorch-unified-alias-recovery-actual-v1')

def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 source=(C/'BIND_ORIGINAL_INSTALLER_AFTER_RECOVERY.py').read_bytes();N={'__name__':'actual-recovery-binder-local-controls'}
 exec(compile(source,'<whole-frozen-binder>','exec'),N);pin=N['pin'];parse=N['parse'];encoded=N['encoded']
 assert pin(source)=={'bytes':22094,'sha256':'c9c5b6c22559f1ec954bb6e7c2982c0a98ade06377e8629bea5f7171e79f9933'}
 q=parse((ROOT/'bound/BINDER_REQUEST.ready.json').read_bytes());paths={k:ROOT/'inputs'/(k+'.json')for k in ['original_launch','original_request','recovery_launch','retry_template','report','handoff','journal','start','status','streams']}
 paths.update(recovery_controller=C/'RECOVER_EXACT_ALIASES.v2.py',recovery_spec=C/'RECOVERY_SPEC.json',original_census=C/'INPUT_CENSUS.original.json',local_transaction_check=C/'LOCAL_TRANSACTION_CHECK.v2.json')
 data={k:p.read_bytes()for k,p in paths.items()}
 def reader(row):
  b=data[row['name']];assert pin(b)==N['ident'](row);return b
 args,proof=N['derive'](reader,q)
 assert args==(ROOT/'bound/ORIGINAL_INSTALLER_RETRY_EXECUTION_ARGS.json').read_bytes()and proof==(ROOT/'bound/ACTUAL_BINDING_PROOF.json').read_bytes()
 cases=[]
 def refuse(name,role,mutate,contains):
  qq=copy.deepcopy(q);obj=[parse(x)for x in data[role].splitlines()if x]if role=='journal'else parse(data[role]);mutate(obj)
  changed={role:b''.join((json.dumps(x,sort_keys=True)+'\n').encode()for x in obj)if role=='journal'else encoded(obj)}
  if role=='report':
   h=parse(data['handoff']);h['report'].update(pin(changed['report']));changed['handoff']=encoded(h)
  for k,b in changed.items():qq['inputs'][k]=dict(name=k,**pin(b),git_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
  def fixture_reader(row):
   b=changed.get(row['name'],data[row['name']]);assert pin(b)==N['ident'](row);return b
  error=None
  try:N['derive'](fixture_reader,qq)
  except (ValueError,KeyError)as e:error=dict(type=type(e).__name__,message=str(e))
  assert error is not None and contains in error['message'],(name,error)
  cases.append(dict(name=name,primary_role=role,refused=True,error=error,altered_records_are_local_test_fixtures_only=True,fixture_pins={k:pin(b)for k,b in changed.items()},original_pins={k:pin(data[k])for k in changed}))
 refuse('recovery-cannot-grant-source','report',lambda x:x.__setitem__('full_SOURCE_admission',True),'recovery never grants')
 refuse('changed-integer-before-version','report',lambda x:x['complete_preflight']['read_rows'][0]['version'].__setitem__('st_mtime_ns',x['complete_preflight']['read_rows'][0]['version']['st_mtime_ns']+1),'every repeated actual read')
 refuse('missing-after-read','report',lambda x:x['complete_after_verification']['whole_after_readback'].pop(),'complete ordered original read population')
 refuse('extra-original-directory-member','report',lambda x:next(iter(x['complete_after_verification']['complete_closed_directories'].values())).append('extra-file'),'all 26 complete unchanged original directory inventories')
 refuse('rounded-marker-inode','report',lambda x:x['transaction']['original_marker_states'][0]['before']['version'].__setitem__('st_ino',float(x['transaction']['original_marker_states'][0]['before']['version']['st_ino'])),'lossless integer versions')
 refuse('changed-journal-status','journal',lambda x:x[-1].__setitem__('status','PREPARED_ONLY'),'complete durable thirteen-record transaction journal')
 refuse('preflight-handoff-is-not-apply','handoff',lambda x:x.__setitem__('mode','preflight'),'whole actual report locator')
 refuse('failed-terminal-never-ready','status',lambda x:(x.__setitem__('state','failed'),x.__setitem__('exit_code',1)),'known successful terminal')
 refuse('incomplete-stream','streams',lambda x:x['stdout'].__setitem__('eof',False),'complete stream starts at zero and ends at EOF')
 refuse('raised-resource-refused','report',lambda x:x['resource'].__setitem__('cpu_seconds',16),'unchanged recovery resource')
 refuse('changed-actual-launch','start',lambda x:x['job']['args'].__setitem__(0,'-E'),'actual launch exact field args')
 r=dict(schema='r54.unified.original-installer-after-real-recovery.actual-binding-checks.v1',status='PASS_COMPLETE_ACTUAL_BINDER_AND_ELEVEN_REFUSALS',binder=pin(source),actual_job='1a2c8676b43-49c7-26a4d',actual_report=pin(data['report']),actual_request=pin((ROOT/'bound/BINDER_REQUEST.ready.json').read_bytes()),actual_positive=pin(proof),exact_retry=pin(args),complete_actual_evidence_inputs=14,complete_fixed_inputs=1833,original_closed_directories=26,before_reads=3684,after_reads=1845,complete_journal_records=13,refusals=cases,original_actual_bytes_preserved=True,altered_test_evidence_not_published=True,original_installer_executed=False,H_executed=False,full_SOURCE_admission=None)
 raw=encoded(r);p=ROOT/'bound/ACTUAL_BINDER_CHECKS.json'
 with p.open('xb')as f:f.write(raw)
 signal.alarm(0);print(json.dumps(dict(name='alias-recovery-v1/actual-bound/ACTUAL_BINDER_CHECKS.json',local_path=str(p),**pin(raw),git_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),status=r['status'],refusals=len(cases))))

if __name__=='__main__':main()
