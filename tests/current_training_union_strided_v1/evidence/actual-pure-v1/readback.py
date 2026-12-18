from pathlib import Path
import hashlib,json
INPUT=Path('/tmp/HeptaTorch-current3168-strided-pure-publication-input.json')
OUT=Path('/tmp/HeptaTorch-current3168-strided-pure-publication-v1')
PREFIX=Path('tests/current_training_union_strided_v1/evidence/actual-pure-v1')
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
assert a['job_id']==stream['job_id']=='1a286b0bfe8-774e-3c48' and a['state']=='succeeded' and a['exit_code']==0 and not a['timed_out'] and a['output_complete'] and a['output_durable']
for name in ('stdout','stderr'):
 q=stream[name];raw=bytes.fromhex(q['bytes_hex']);assert raw==q['text'].encode();assert q['offset']==0 and q['size']==q['next_offset']==len(raw) and q['eof']
 assert a['log_synced'][name] and not a['log_truncated'][name] and a['log_errors'][name] is None and a['log_bytes'][name]['seen']==a['log_bytes'][name]['stored']==len(raw)
 assert pin(read('control/runner.'+name))==dict(bytes=process[name+'_bytes'],sha256=process[name+'_sha256'])
assert stream['stderr']['size']==0 and process['stderr_bytes']==0
lines=[json.loads(x) for x in stream['stdout']['text'].splitlines()]
summary=json.loads(read('control/runner.stdout'))
assert lines[0]==summary==dict(status='PASS_56_NATIVE_F64_STRIDED_SGD_CASES_FULL_RAW_REPLAY',cases=56,failed_cases=0,frames=12254,owner_reads=33516)
assert lines[1]['status']==outer['status']==summary['status'] and lines[1]['mode']==outer['mode']=='replay'
assert lines[1]['report']==outer['report']==dict(bytes=info['size'],sha256=info['sha256'])==dict(bytes=42239132,sha256='eabfbd4556acef3b759e8d435f982bba3c0cb3f887cca3b13293a6b184d78c11')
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
result=dict(schema='heptatorch.training-union3168.strided56.actual-pure-small-readback.v1',status='PASS_ACTUAL56_PURE_AUTHORITY_FULL_STREAMS_RESOURCE_AND_WHOLE_REPORT_IDENTITY',job_id=a['job_id'],request_digest='045505e8452f13fbe05bfede24723a3d55a8e77a860fa06f1746cd4eb5ceaeda',actual_native=dict(bytes=11833344,sha256='ff6341f8dfe41a9f99b471e7e2c24cdd40baff221f96296cab968b5a9af5ac23'),actual_source=dict(bytes=10356583,sha256='d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09'),cases=56,failed_cases=0,frames=12254,owner_reads=33516,elapsed_seconds=outer['elapsed_seconds'],whole_numerical_report=outer['report'],whole_report_bytes_locally_downloaded=False,full_raw_replay='Actual original full 56-case replay succeeded; all 12254 frames and 33516 Owner endpoints passed the unchanged predicates. This small reader validates terminal streams, resource controls and the complete report file identity; the large report is not downloaded here.',Library_raw_archive='PENDING; exact raw originals remain on H.',all_original_resource_limits_and_guards_retained=True,all_actual_input_identities_unchanged=True,original_reference_recollected=False,prior_image_qualification_transferred=False)
save(OUT/PREFIX/'independent-readback.json',result)
write(OUT/PREFIX/'readback.py',Path(__file__).read_bytes())
def entry(p):
 raw=p.read_bytes();return dict(path=str(p.relative_to(OUT)),**pin(raw),git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest())
rows=[entry(p) for p in sorted((OUT/PREFIX).rglob('*')) if p.is_file()]
save(OUT/PREFIX/'publication-manifest.json',dict(schema='heptatorch.training-union3168.strided56.actual-pure-publication.v1',status='ACTUAL_NATIVE_AND_FULL_RAW_REPLAY_PASS',files=rows,source_reference='21cfe23702a070eb8cb130f896d41495f276b194',actual_source_reference='a89a1b24b8f822f9aa8e704e33329a96b5ba416d',full_raw_Library_custody='PENDING'))
print(json.dumps(dict(status=result['status'],cases=56,frames=12254,owner_reads=33516,files=sum(x.is_file() for x in OUT.rglob('*')),output=str(OUT))))
