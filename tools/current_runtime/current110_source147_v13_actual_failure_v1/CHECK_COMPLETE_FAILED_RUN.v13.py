"""Preserve the complete listed v13 failure files and genuine terminal receipt."""
from pathlib import Path
import base64,hashlib,json
W=Path(__file__).resolve().parent;A=W/'actual-source'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
AR=H+'/r56-current110-source147-actual-v13';PR=H+'/r56-current110-source147-proposal-v13'
JOB='1a2cc87c8d3-13a23-4e20'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return json.loads(p.read_bytes())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
records={};rows=[]
def keep(path,b):
 assert path not in records
 if path.startswith(AR+'/'):local=A/path[len(AR)+1:]
 else:assert path.startswith(PR+'/');local=W/'proposal-source'/path[len(PR)+1:]
 save(local,b);records[path]=b;rows.append(dict(path=path,local=str(local),**pin(b)))
for file,count in [('H_READ_ALL11.raw.json',11),('H_PARTIAL13.raw.json',13)]:
 result=read(A/file);assert len(result['files'])==count and result['truncated']is False
 for r in result['files']:
  b=r['text'].encode();assert r['eof']is True and pin(b)==dict(bytes=r['size'],sha256=r['sha256']);keep(r['path'],b)
for label in ['CORE_INPUTS','QUERY_INPUTS','QUERY_RESULT']:
 d=A/'full-pages';before=read(d/('H_'+label+'_BEFORE.raw.json'));assert before==read(d/('H_'+label+'_AFTER.raw.json'));parts=[];offset=0
 for p in sorted(d.glob('H_'+label+'_PAGE_*.raw.json')):
  r=read(p);b=base64.b64decode(r['data_base64'],validate=True);assert r['path']==before['path']and r['size']==before['size']and r['version']==before['version']and r['offset']==offset and pin(b)['sha256']==r['chunk_sha256'];offset+=len(b);assert r['next_offset']==offset and r['eof']==(offset==before['size']);parts.append(b)
 b=b''.join(parts);assert offset==before['size']and pin(b)==dict(bytes=before['size'],sha256=before['sha256']);keep(before['path'],b)
assert len(rows)==27
start=read(W/'source-start-reconciliation/H_START_RECONCILED_01.raw.json')
status,streams=[read(A/n)for n in ['H_STATUS_01.raw.json','H_STREAMS_01.raw.json']]
assert start['job']['id']==status['job_id']==streams['job_id']==JOB
assert start['reused']is True and start['retried_launch']is False and start['launch']is None
assert start['job']['launch_state']=='launched'and start['job']['launch_error']is None
assert start['job']['request_digest']=='43e12472b1ef97c6c41fbbf0c0944ea3942faa12279582949d7b9e8e61393262'
assert start['status']=={k:v for k,v in status.items()if k!='audit_recorded'}
timeout=(W/'source-start-reconciliation/H_START_TIMEOUT_01.raw.txt').read_bytes()
assert pin(timeout)==dict(bytes=123,sha256='1ecaff253b64969266baca1a580b42f3238b03ccba0214e0d47a51df43541cd0')
assert b'MCP request timed out'in timeout
launch=read(W/'prepared/SOURCE_EXECUTION_ARGS.json');assert all(start['job'][k]==launch[k]for k in ['args','cwd','executable','host','idempotency_key'])
assert status['state']=='failed'and status['exit_code']==1 and status['timed_out']is False and status['cancelled']is False
assert all(status[k]is True for k in ['output_complete','output_durable','terminal_publication_confirmed'])
for name,size in [('stdout',977),('stderr',0)]:
 r=streams[name];assert r['offset']==0 and r['next_offset']==r['size']==size and r['eof']is True and bytes.fromhex(r['bytes_hex'])==r['text'].encode()
 assert status['log_bytes'][name]==dict(seen=size,stored=size)and status['log_synced'][name]is True and status['log_truncated'][name]is False and status['log_errors'][name]is None
receipt=read(A/'receipts/r56-current110-source147-ci-v1/RECEIPT.json');assert receipt['memory_max_bytes']==2147483648 and receipt['timeout_seconds']==180 and receipt['supervisor_timeout']is False and receipt['observation_check']is True and receipt['output_complete']is True and receipt['exit_code']==1
unit=read(A/'receipts/r56-current110-source147-ci-v1/UNIT_AFTER.json');properties=dict(x.split('=',1)for x in unit['stdout'].splitlines()if '='in x)
assert properties['Result']=='oom-kill'and properties['ExecMainStatus']=='9'and properties['ExecMainCode']=='2'and properties['MainPID']=='0'and properties['ControlGroup']==''and properties['MemoryMax']=='2147483648'and properties['RuntimeMaxUSec']=='3min'
service=read(A/'H_UNIT_SERVICE_02.raw.json')['services'][0];assert service['resolution_complete']is True and service['properties']['InvocationID']=='dc43ad79a575497ea53349cbd889239c'
core=read(W/'proposal-source/core-group-child/ACTUAL.json');query=read(W/'proposal-source/query-group-child/ACTUAL.json')
assert core['status']=='FAIL_CORE_PREPARATION_OR_ORIGINAL_MODELS'and core['exit_code']==1 and core['model_gate_authorized']is False and core['barrier_calls']==0 and core['error']['type']=='ParentCancelled'
assert query['status']=='PASS_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP'and query['exit_code']==0 and query['full_original_results_written']is True
for r in [core['input'],query['input'],query['result']]:assert pin(records[r['path']])=={k:r[k]for k in ['bytes','sha256']}
for name in ['REPORT','HANDOFF']:assert 'FileNotFoundError' in(A/('H_MISSING_'+name+'.raw.json')).read_text()
outer=read(A/'FINAL_REPORT.json');assert outer['full_SOURCE_admission']is None and outer['status']=='FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS'
report=dict(schema='heptatorch.source147.v13.complete-failed-run-readback.v1',status='FAIL_ACTUAL_SOURCE_ORIGINAL_2GIB_OOM',source_job=JOB,source_invocation='dc43ad79a575497ea53349cbd889239c',complete_files=len(rows),files=rows,all_whole_pins_verified=True,actual_Query_completed=True,actual_Core_completed=False,inner_REPORT_and_HANDOFF_officially_absent=True,original_resource=dict(memory_max_bytes=2147483648,timeout_seconds=180),original_outer_resource=dict(memory_max_bytes=2147483648,timeout_seconds=420),scope='All 11 outer failure files and the explicitly listed 16 child/memory files; other produced proposal/candidate outputs are not claimed archived by this manifest.',ready_launch=None,full_SOURCE_admission=None,original32_admission=None)
save(A/'COMPLETE_FAILED_RUN_READBACK.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(status=report['status'],complete_files=len(rows),all_whole_pins_verified=True,actual_Query_completed=True,actual_Core_completed=False,full_SOURCE_admission=None)))
