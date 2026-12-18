from pathlib import Path
import hashlib,json

INPUT=Path('/tmp/HeptaTorch-training-rankn3271-regressions257-actual-publication-input.json')
OUT=Path('/tmp/HeptaTorch-training-rankn3271-regressions257-actual-publication-v1')
PREFIX=Path('tests/training_rankn3271_regressions257_v1/evidence/actual-native-v1')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==raw
 else:path.write_bytes(raw)
def save(path,obj):write(path,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def read(name):return (OUT/PREFIX/name).read_bytes()
def jread(name):return json.loads(read(name))
files=json.loads(INPUT.read_bytes())['files']
OUT.mkdir(exist_ok=False)
for f in files:
 raw=f['content'].encode();assert not f.get('expected') or pin(raw)==f['expected'],f['path'];write(OUT/f['path'],raw)
authority=jread('official-terminal.json')
assert authority['job_id']=='1a286adb434-774e-3c22'
assert authority['state']=='succeeded' and authority['exit_code']==0 and authority['output_complete'] and authority['output_durable'] and not authority['timed_out']
official={'stdout':bytearray(),'stderr':bytearray()}
for i in range(2):
 data=jread('official-stream-%d.json'%i)
 assert data['job_id']==authority['job_id']
 for name in official:
  q=data[name];raw=bytes.fromhex(q['bytes_hex']);assert raw==q['text'].encode()
  assert q['offset']==len(official[name]);official[name].extend(raw);assert q['next_offset']==len(official[name])
  if i==1:assert q['eof'] and q['next_offset']==q['size']
for name in official:
 q=authority['log_bytes'][name];assert len(official[name])==q['seen']==q['stored'] and authority['log_synced'][name] and not authority['log_truncated'][name] and authority['log_errors'][name] is None
 write(OUT/PREFIX/('official-full.'+name),bytes(official[name]))
assert not official['stderr']
outer=jread('report.json');summary=jread('native257/summary.json');terminal=jread('terminal.json')
assert outer['status']=='PASS_COMPLETE_CURRENT_IMAGE_ORIGINAL257' and outer['actual_terminal']==terminal
assert outer['complete_cold_before']==outer['complete_cold_after']
assert outer['all_complete_inputs_unchanged'] and outer['complete_original_generic_controller_unchanged'] and outer['complete_original_fixture_and_reference_predicates_unchanged'] and outer['complete_original_controller_inverse']
assert pin(read('native257/summary.json'))==outer['report']
assert summary['status']=='PASS_COMPLETE_ORIGINAL257' and summary['cases']==summary['full_population']==257
assert summary['frames']==23901 and summary['complete_owner_endpoints']==47802
assert summary['native']==dict(bytes=12210176,sha256='6acae82ef12e0151621cf2bd1f37bfbbe4a999eab2e51323441900f173cbf571')
assert summary['source']==dict(bytes=10787059,sha256='88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55')
def complete(t,timeout):
 assert t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and t['timeout_seconds']==timeout
 assert not any(t.get(k) for k in ('execution_error','timed_out','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
complete(terminal,21600)
for name in ('stdout','stderr'):assert pin(read('process/runner.'+name))==dict(bytes=terminal[name+'_bytes'],sha256=terminal[name+'_sha256'])
assert bytes(official['stdout']).startswith(read('process/runner.stdout'))
lines=[json.loads(line) for line in read('process/runner.stdout').splitlines()]
case_rows=[x for x in lines if set(x)=={'index','name','status','differences','error'}]
assert len(case_rows)==257 and all(x['status']=='PASS' and x['differences']==0 and x['error'] is None for x in case_rows)
groups=[];offset=0
for group,count in (('numeric92',92),('boundaries153',153),('nonfinite12',12)):
 row=jread('native257/'+group+'/summary.json');t=jread('native257/'+group+'/terminal.json');request=jread('native257/'+group+'/request.json')
 assert row in summary['groups'] and row['group']==group and row['cases']==row['expected_cases']==count and row['status']=='PASS' and row['failed']==[]
 assert request['full_population']==count and request['diagnostic_limit'] is None and request['timeout_seconds']==7200 and request['original_case_and_observer_blobs_unchanged']
 complete(t,7200)
 info=jread(group+'-complete-report-file-info.json')
 assert dict(bytes=info['size'],sha256=info['sha256'])==row['report'] and info['metadata']['link_count']==1
 selected=case_rows[offset:offset+count];assert [x['index'] for x in selected]==list(range(count));offset+=count
 groups.append(dict(group=group,cases=count,frames=row['frames'],complete_owner_endpoints=row['complete_owner_endpoints'],whole_report_identity=row['report'],complete_original_case_records=selected,complete_process_identity=pin(read('native257/'+group+'/terminal.json'))))
assert sum(x['frames'] for x in groups)==summary['frames'] and sum(x['complete_owner_endpoints'] for x in groups)==summary['complete_owner_endpoints']
assert lines[-1]==summary
result=dict(schema='heptatorch.training-rankn3271.original257.independent-small-results-readback.v1',status='PASS_COMPLETE_ORIGINAL257_TERMINAL_STREAMS_AND_REPORT_IDENTITIES',job_id=authority['job_id'],cases=257,frames=23901,complete_owner_endpoints=47802,groups=groups,official_streams={k:pin(bytes(v)) for k,v in official.items()},controller_elapsed_seconds=terminal['elapsed_seconds'],complete_original_controller_and_physical_inputs_checked_by_actual_native_gate=True,full_raw_transport_replayed_by_this_reader=False,large_reports_full_SHA_independently_returned_by_file_info=True,large_reports_and_raw_Owner_originals_preserved_on_H=True,Library_full_archive='PENDING_NOT_TRANSFERRED',prior_image_qualification_transferred=False,Torch_reexecuted=False,full_pytorch_rewrite_complete=False)
save(OUT/PREFIX/'independent-readback.json',result)
write(OUT/PREFIX/'readback.py',Path(__file__).read_bytes())
def entry(p):
 raw=p.read_bytes();return dict(path=str(p.relative_to(OUT)),**pin(raw),git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest())
rows=[entry(p) for p in sorted((OUT/PREFIX).rglob('*')) if p.is_file()]
save(OUT/PREFIX/'publication-manifest.json',dict(schema='heptatorch.training-rankn3271.original257.actual-publication.v1',status='ACTUAL_PASS_COMPLETE_ORIGINAL257',source_reference='fb25ebc7398468693f116707e083743192cfd864',request_reference='930972a309fc134ac2ff5a8a5aaf7371885b62cb',actual_source='88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55',actual_native='6acae82ef12e0151621cf2bd1f37bfbbe4a999eab2e51323441900f173cbf571',files=rows,full_numeric_reports_and_raw_Owner_Library_custody='PENDING; exact originals remain on H; no full archive transfer claimed'))
launch=OUT/'tests/current_training_rankn3271_strided_v1/evidence/H-native-request-v1/launch.json'
save(launch.parent/'launch-publication-manifest.json',dict(schema='heptatorch.training-rankn3271.strided56.actual-native-launch-publication.v1',job_id='1a286bc0fc4-774e-3ce8',request_digest='550d2ff289f763d11f6484018c407265734a24930add0faa52f508850700140a',status='LAUNCHED_NOT_NUMERIC_COMPLETE_AT_CAPTURE',files=[entry(launch)]))
print(json.dumps(dict(status=result['status'],files=sum(p.is_file() for p in OUT.rglob('*')),cases=257,frames=23901,complete_owner_endpoints=47802,output=str(OUT))))
