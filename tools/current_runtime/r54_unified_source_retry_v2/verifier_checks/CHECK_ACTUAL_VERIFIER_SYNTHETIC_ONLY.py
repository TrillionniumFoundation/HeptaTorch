"""Test the actual-report verifier against an explicitly synthetic in-memory fixture only."""
import copy,hashlib,json,time
from pathlib import Path
D=Path('/dev/shm/heptatorch-unified-source-retry-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 code=(D/'VERIFY_RETRY_INSTALL_ACTUAL.py').read_bytes();ns={'__name__':'_checker_synthetic_fixture_only'}
 exec(compile(code,'/immutable/VERIFY_RETRY_INSTALL_ACTUAL.py','exec'),ns)
 request_raw=(D/'REQUEST.ready.json').read_bytes();proof_raw=(D/'EXPECTED_RETRY_PROOF.json').read_bytes()
 prior_raw=Path('/tmp/heptatorch-unified-source27-install-actual-v1/REPORT.json').read_bytes()
 outer=(D/'SOURCE_EXECUTION_ARGS.json').read_bytes()
 q=json.loads(request_raw)['request'];proof=json.loads(proof_raw);prior=json.loads(prior_raw)
 versions={x['input']['path']:x['version']for x in prior['runtime_input_readback']}
 synthetic_paths=[]
 for i,r in enumerate(proof['whole_input_rows']):
  if r['path']not in versions:
   synthetic_paths.append(r['path'])
   versions[r['path']]=dict(st_dev=987654321,st_ino=i+1,st_size=r['bytes'],st_mtime_ns=1900000000000000001+i,st_ctime_ns=1900000000000000001+i)
 assert len(synthetic_paths)==32
 fixture=dict(proof,
  runtime_input_readback=[dict(input=r,result={k:r[k]for k in('bytes','sha256')},version=versions[r['path']])for r in proof['ordered_whole_input_reads']+proof['whole_input_rows']],
  all_outputs_whole_readback=True,all_inverse_checks_before_creation=True,
  output_rows={n:dict(path=q['stage']+'/'+n,**v)for n,v in sorted(q['output_pins'].items())},
  stage_atomic_publish_completed=True,audit_output=q['audit'])
 def handoff(rraw):
  return encoded(dict(schema='r54.matching-inspection.source-stage-install-handoff.v2',status=proof['status'],
   report=dict(path=q['audit']+'/REPORT.json',**pin(rraw)),stage=q['stage'],manifest=fixture['output_rows']['CONTROL_MANIFEST.json'],
   outer_launch=q['outer_launch'],current_endpoint=q['current_endpoint'],full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None))
 raw=encoded(fixture);positive=ns['verify'](request_raw,proof_raw,prior_raw,raw,handoff(raw),outer)
 assert positive['ordered_actual_reads']==3735
 cases=[]
 def rejected(name,mutate):
  r=copy.deepcopy(fixture);o=outer
  o=mutate(r,o)or o;rraw=encoded(r);error=None
  try:ns['verify'](request_raw,proof_raw,prior_raw,rraw,handoff(rraw),o)
  except (ValueError,KeyError,TypeError)as e:error=dict(type=type(e).__name__,message=str(e))
  assert error is not None,name
  cases.append(dict(name=name,rejected=True,error=error))
 rejected('missing-final-physical-read',lambda r,o:r['runtime_input_readback'].pop()and None)
 def reorder(r,o):r['runtime_input_readback'][-1],r['runtime_input_readback'][-2]=r['runtime_input_readback'][-2],r['runtime_input_readback'][-1]
 rejected('reordered-final-reads',reorder)
 rejected('wrong-read-result-hash',lambda r,o:r['runtime_input_readback'][-1]['result'].update(sha256='0'*64))
 rejected('rounded-float-nanosecond-version',lambda r,o:r['runtime_input_readback'][-1]['version'].update(st_mtime_ns=float(r['runtime_input_readback'][-1]['version']['st_mtime_ns'])))
 def changed(r,o):
  target=r['runtime_input_readback'][-1]
  target['version']=dict(target['version'],st_ctime_ns=target['version']['st_ctime_ns']+1)
 rejected('changed-after-read-version',changed)
 def prior_changed(r,o):
  p=next(iter(json.loads(prior_raw)['runtime_input_readback']))['input']['path']
  for v in r['runtime_input_readback']:
   if v['input']['path']==p:v['version']=dict(v['version'],st_ino=v['version']['st_ino']+1)
 rejected('all-before-after-equal-but-not-prior-original-version',prior_changed)
 rejected('missing-output-role',lambda r,o:r['output_rows'].pop('AI_SOURCE_IO.py')and None)
 rejected('extra-output-role',lambda r,o:r['output_rows'].update(UNDECLARED=dict(path=q['stage']+'/UNDECLARED',bytes=0,sha256='0'*64)))
 rejected('old-SOURCE-launch-instead-of-current639',lambda r,o:Path('/tmp/heptatorch-unified-source27-install-actual-v1/SOURCE_EXECUTION_ARGS.json').read_bytes())
 rejected('transferred-full-SOURCE-qualification',lambda r,o:r.update(full_SOURCE_admission='PASS'))
 result=dict(schema='r54.unified.source27.retry-actual-checker-local-synthetic-tests.v1',
  status='PASS_LOCAL_CHECKER_SYNTHETIC_FIXTURE_AND_REJECTIONS_ONLY',verifier=pin(code),request=pin(request_raw),
  expected_proof=pin(proof_raw),prior_actual_report=pin(prior_raw),
  positive_fixture_passed=True,synthetic_only=True,synthetic_new_path_versions=32,
  synthetic_fixture_or_handoff_saved_as_actual=False,remote_install_pass_claimed=False,
  tested_record_count=3735,tested_output_count=27,rejections=cases,rejection_count=len(cases),
  H_executed=False,full_SOURCE_admission=None)
 b=encoded(result)
 with(D/'ACTUAL_CHECKER_SYNTHETIC_TESTS_ONLY.json').open('xb')as f:f.write(b)
 print(json.dumps(dict(status=result['status'],result=pin(b),rejections=len(cases))))
if __name__=='__main__':main()
