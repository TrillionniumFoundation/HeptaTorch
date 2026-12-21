"""Read preserved preparation/recorder failures and verify the explicit fixture correction."""
import argparse,difflib,hashlib,importlib.util,json,os,struct,sys
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--current',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 root=a.current;primitive=load('failure_record_primitives',root/'frozen-v3/shape113/source/record_primitives.py');sys.addaudithook(primitive.deny_execution)
 primitive.package(root/'frozen-v3/bindings/python/heptatorch');N=sys.modules['heptatorch._native']
 def j(p):return json.loads((root/p).read_bytes())
 preparation=j('preparation-control-v2/terminal.json');assert preparation['exit_code']==1 and preparation['process_stopped'] and preparation['stdout_EOF'] and preparation['stderr_EOF']
 stderr=(root/'preparation-control-v2/stderr.bin').read_bytes();assert pin(stderr)==preparation['stderr'] and b'TypeError: object supporting the buffer API required' in stderr
 capture=j('baseline14-control-v1/terminal.json');assert capture['exit_code']==1 and capture['stdout_EOF'] and capture['stderr_EOF']
 raw_stderr=(root/'baseline14-control-v1/stderr.bin').read_bytes();assert pin(raw_stderr)==capture['stderr'] and b'AssertionError' in raw_stderr
 trace=root/'baseline14-v1/complex64_transpose_copy/trace';t=json.loads((trace/'transport.json').read_bytes())
 assert t['exit_code']==-15 and not t['clean_eof'] and t['process_stopped'] and t['binary_after'] is None
 assert t['error']=='session aborted; request not retried' and not t['automatic_request_retry'] and not t['cleanup_errors']
 assert t['attempted_frames']==t['completed_frames']==11
 for file,key in [('frames.jsonl','frames.jsonl'),('requests.frames.bin','requests.frames.bin'),('responses.frames.bin','responses.frames.bin'),('stderr.bin','stderr'),('stdout-after-responses.bin','stdout_after_responses')]:
  b=(trace/file).read_bytes();assert pin(b)==t[key]
  if file in ('stderr.bin','stdout-after-responses.bin'):assert not b
 events=[json.loads(x) for x in (trace/'frames.jsonl').read_text().splitlines()];assert len(events)==11
 with (trace/'requests.frames.bin').open('rb') as qf,(trace/'responses.frames.bin').open('rb') as rf:
  for i,e in enumerate(events,1):
   assert e['frame']==i and 'transport_error' not in e;q=qf.read(e['request']['bytes']);r=rf.read(e['response']['bytes']);assert pin(q)==e['request'] and pin(r)==e['response']
   assert q[:8]==b'HTOWNR01' and struct.unpack_from('<Q',q,8)[0]==len(q)-16
   assert r[:8]==b'HTOWNS01' and struct.unpack_from('<Q',r,8)[0]==len(r)-16
   try:response=N._parse_response(r[16:])
   except N.NativeError as error:assert e['status']==error.status==7
   else:assert e['status']==0
  assert not qf.read(1) and not rf.read(1)
 assert response[-1].opcode==54 and len(response[-1].payload)==96
 family_counts=list(struct.unpack('<12Q',response[-1].payload))[5:11];assert family_counts==[0,1,0,0,0,1]
 before=(root/'source/run_successor14_v1.py').read_bytes();after=(root/'source/run_successor14_v2.py').read_bytes();change=j('source/successor14-statistics-correction-v2.json')
 assert pin(before)==change['before_source'] and pin(after)==change['after_source'] and change['whole_source_inverse']
 patch=''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='run_successor14_v1.py',tofile='run_successor14_v2.py')).encode()
 assert patch==(root/'source/successor14-statistics-correction-v2.patch').read_bytes()
 f0=(root/'frozen-v3/cases.json').read_bytes();f1=(root/'frozen14-v2/cases.json').read_bytes();assert pin(f0)==change['before_fixture'] and pin(f1)==change['after_fixture']
 old,new=json.loads(f0),json.loads(f1);assert old['cases']==new['cases'] and len(new['cases'])==14
 old['policy']['final_live_families']=new['policy']['final_live_families'];assert old==new
 baseline=j('baseline14-v2/report.json');candidate=j('candidate14-v2/report.json');assert baseline['passed']==0 and baseline['failed']==14 and baseline['frames']==214
 assert candidate['passed']==14 and candidate['failed']==0 and candidate['frames']==554
 assert [r['case'] for r in baseline['rows']]==[r['case'] for r in candidate['rows']]==new['cases']
 for row in baseline['rows']:
  assert row['status']=='FAIL'
  if row['case']['kind']=='same_frame_rollback':assert row['message']=="('rollback status', 7)"
  else:assert row['native_status']==7
 gap=j('frozen-v3/historical-custody-gap.json');assert gap['new_fixture_and_runs_are_independent_successors'] and not gap['historical_run']['complete_originals_available_now'] and gap['old_physical_identity_not_recreated']
 report={'status':'PASS_PRESERVED_FAILURE_AND_CORRECTION_EVIDENCE','preparation_failure_exit':1,'recorder_failure_exit':1,'aborted_native_exit':-15,'aborted_complete_frames':11,'private_session_families_observed':family_counts,'all14_case_expectations_unchanged_by_recorder_correction':True,'new_baseline14_failed':14,'new_candidate14_passed':14,'unavailable_older14_gap_preserved':True,'native_executed':False,'Torch_executed':False,'source33_qualified':False}
 with (a.output/'report.json').open('xb') as f:f.write((json.dumps(report,indent=2,sort_keys=True)+'\n').encode());f.flush();os.fsync(f.fileno())
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
