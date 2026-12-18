from pathlib import Path
import hashlib,json
INPUT=Path('/tmp/HeptaTorch-current3271-strided-native-publication-input.json')
OUT=Path('/tmp/HeptaTorch-current3271-strided-native-publication-v1')
PREFIX=Path('tests/current_training_rankn3271_strided_v1/evidence/actual-native-v1')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==raw
 else:path.write_bytes(raw)
def save(path,obj):write(path,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
OUT.mkdir(exist_ok=False)
for f in json.loads(INPUT.read_bytes())['files']:
 raw=f['content'].encode();assert not f.get('expected') or pin(raw)==f['expected'];write(OUT/f['path'],raw)
def read(name):return (OUT/PREFIX/name).read_bytes()
def load(name):return json.loads(read(name))
a=load('official-terminal.json');stream=load('official-streams.json');outer=load('report.json');process=load('control/runner.json');resource=load('control/resource-report.json');initial=load('resource-start.json');info=load('complete-report-file-info.json')
assert a['job_id']==stream['job_id']=='1a286bc0fc4-774e-3ce8' and a['state']=='succeeded' and a['exit_code']==0 and not a['timed_out'] and a['output_complete'] and a['output_durable']
for name in ('stdout','stderr'):
 q=stream[name];raw=bytes.fromhex(q['bytes_hex']);assert raw==q['text'].encode();assert q['offset']==0 and q['size']==q['next_offset']==len(raw) and q['eof']
 assert a['log_synced'][name] and not a['log_truncated'][name] and a['log_errors'][name] is None and a['log_bytes'][name]['seen']==a['log_bytes'][name]['stored']==len(raw)
 assert pin(read('control/runner.'+name))==dict(bytes=process[name+'_bytes'],sha256=process[name+'_sha256'])
assert stream['stderr']['size']==0 and process['stderr_bytes']==0
lines=[json.loads(x) for x in stream['stdout']['text'].splitlines()]
summary=json.loads(read('control/runner.stdout'))
assert lines[0]==summary==dict(status='PASS_56_NATIVE_F64_STRIDED_SGD_CASES',cases=56,failed_cases=0,frames=12254,owner_reads=33516)
assert lines[1]['status']==outer['status']==summary['status'] and lines[1]['mode']==outer['mode']=='native'
assert lines[1]['report']==outer['report']==dict(bytes=info['size'],sha256=info['sha256'])==dict(bytes=42646503,sha256='814baded44ac931efc37061020e0b23b9f501a9c2a9e17ae641cb0f36859ef48')
assert outer['all_inputs_unchanged'] and outer['process']==process
assert process['started'] and process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF'] and process['timeout_seconds']==3600
assert not any(process.get(k) for k in ('timed_out','execution_error','forced_cleanup','resource_violation','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
assert resource['actual_process_resource_violation'] is None and resource['final_resource_violation'] is None
assert resource['profile']==initial['profile']
p=initial['profile']
assert p['startup_disk_bytes']==p['startup_memory_bytes']==3<<30
assert p['disk_reserve_bytes']==p['memory_reserve_bytes']==2<<30
assert p['group_output_cap_bytes']==1536<<20 and p['stop_before_group_bytes']==1408<<20 and p['timeout_seconds']==3600 and p['sample_interval_seconds']==2
assert p['original_native_numeric_Owner_Saved_reference_and_rollback_predicates_unchanged']
assert initial['actual']['disk_free_bytes']>=p['startup_disk_bytes'] and initial['actual']['memory_available_bytes']>=p['startup_memory_bytes']
assert resource['complete_original_process_inverse']['complete_original_file_inverse'] and resource['complete_original_process_inverse']['original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged']
assert resource['complete_original_process_inverse']['original_bytes']==9586 and resource['complete_original_process_inverse']['original_sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
assert info['metadata']['link_count']==1
result=dict(schema='heptatorch.training-rankn3271.strided56.actual-native-small-readback.v1',status='PASS_ACTUAL56_NATIVE_AUTHORITY_FULL_STREAMS_RESOURCE_AND_WHOLE_REPORT_IDENTITY',job_id=a['job_id'],request_digest='550d2ff289f763d11f6484018c407265734a24930add0faa52f508850700140a',actual_native=dict(bytes=12210176,sha256='6acae82ef12e0151621cf2bd1f37bfbbe4a999eab2e51323441900f173cbf571'),actual_source=dict(bytes=10787059,sha256='88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55'),cases=56,failed_cases=0,frames=12254,owner_reads=33516,elapsed_seconds=outer['elapsed_seconds'],whole_numerical_report=outer['report'],whole_report_bytes_locally_downloaded=False,full_raw_replay='Separate original request job1a286c4f3f2-774e-3d67 is launched; no result inferred here.',Library_raw_archive='PENDING; exact raw originals remain on H.',all_original_resource_limits_and_guards_retained=True,all_actual_input_identities_unchanged=True,original_reference_recollected=False,prior_image_qualification_transferred=False)
save(OUT/PREFIX/'independent-readback.json',result)
write(OUT/PREFIX/'readback.py',Path(__file__).read_bytes())
def entry(p):
 raw=p.read_bytes();return dict(path=str(p.relative_to(OUT)),**pin(raw),git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest())
rows=[entry(p) for p in sorted((OUT/PREFIX).rglob('*')) if p.is_file()]
save(OUT/PREFIX/'publication-manifest.json',dict(schema='heptatorch.training-rankn3271.strided56.actual-native-publication.v1',status='ACTUAL_NATIVE_PASS_PURE_SEPARATE',files=rows,source_reference='52ff107fe85498d6fd469893dd0dceaeba750a64',actual_source_reference='7c2ccb88e03eff3fbd48b82e8bbf194985ba6a3b',full_raw_Library_custody='PENDING'))
launch=OUT/'tests/current_training_rankn3271_strided_v1/evidence/H-pure-request-v1/launch.json'
save(launch.parent/'launch-publication-manifest.json',dict(schema='heptatorch.training-rankn3271.strided56.actual-pure-launch-publication.v1',request_reference='32e9e934e1e9cfbd66ed62104817228ad7b47045',job_id='1a286c4f3f2-774e-3d67',request_digest='791f2d0507a20e939a6fa75b981263de4acb7e6b9373f4b238387a85e82a3b6f',status='LAUNCHED_NO_REPLAY_RESULT_INFERRED',files=[entry(launch)]))
print(json.dumps(dict(status=result['status'],cases=56,frames=12254,owner_reads=33516,files=sum(x.is_file() for x in OUT.rglob('*')),output=str(OUT))))
