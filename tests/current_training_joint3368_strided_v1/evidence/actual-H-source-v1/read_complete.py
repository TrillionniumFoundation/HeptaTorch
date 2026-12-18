from pathlib import Path
import hashlib,json
R=Path('/tmp/HeptaTorch-training-joint3368-consumers-primary-v1/repository')
Q=Path('/tmp/HeptaTorch-joint3368-strided56-actual-source-and-native-v2-payload.json')
q=json.loads(Q.read_bytes());E=R/q['source_evidence'];U=R/q['unknown_evidence'];N=R/q['native_evidence']
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==b
 else:path.write_bytes(b)
for row in q['files']:
 b=row['content'].encode()
 if 'expected' in row:assert pin(b)==row['expected']
 write(R/row['path'],b)
def obj(path):return json.loads(path.read_bytes())
def tool(path):return json.loads(next(x['text'] for x in obj(path)['content'] if x['type']=='text'))
a=tool(E/'authority.json');s=tool(E/'official-stream.json');b=obj(E/'bootstrap-report.json');r=obj(E/'reference-readback/report.json');p=obj(E/'reference-readback/readback/report.json');plan=obj(E/'reference-readback/plan.json')
assert a['state']=='succeeded' and a['exit_code']==0 and a['output_complete'] and a['output_durable'] and not a['timed_out']
for channel in ('stdout','stderr'):
 actual=s[channel];raw=bytes.fromhex(actual['bytes_hex']);assert actual['eof'] and actual['offset']==0 and actual['next_offset']==actual['size']==len(raw);assert raw.decode()==actual['text'];assert a['log_bytes'][channel]==dict(seen=len(raw),stored=len(raw));assert a['log_synced'][channel] and not a['log_truncated'][channel] and a['log_errors'][channel] is None
 write(E/('official.'+channel),raw)
assert s['stderr']['size']==0 and s['stdout']['size']==2804
assert b['status']=='PASS_COMPLETE_SOURCE_AND_PHYSICAL_REFERENCE_ONLY' and b['all_source_files']==312 and b['all_complete_inputs_unchanged'] and not b['Torch_executed'] and not b['native_executed']
def process(p,d):
 assert p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF']
 assert not any(p.get(k) for k in ('execution_error','timed_out','forced_cleanup','cleanup_errors','running_descendants_after_cleanup','terminated_process_groups','resource_violation'))
 for channel in ('stdout','stderr'):assert pin((d/('runner.'+channel)).read_bytes())==dict(bytes=p[channel+'_bytes'],sha256=p[channel+'_sha256'])
 assert p['stderr_bytes']==0
assert len(b['source_preflight_processes'])==5
for row in b['source_preflight_processes']:
 assert row['process']['timeout_seconds']==90;process(row['process'],E/('process-'+row['label']))
process(r['process'],E/'reference-readback/process')
assert r['status']=='PASS_COMPLETE_STRIDED56_PHYSICAL_REFERENCE_ONLY' and r['cases']==56 and r['events']==392 and r['actual_warning_events']==1
assert pin((E/'reference-readback/readback/report.json').read_bytes())=={k:r['complete_reference'][k] for k in ('bytes','sha256')}
assert p['status']=='PASS_COMPLETE_STRIDED56_REFERENCE_ONLY' and p['cases']==56 and p['events']==392 and not p['Torch_executed'] and not p['native_executed']
w=p['proof']['complete_actual_warning_admission'];assert w['all_warning_bytes_checked'] and w['all_three_complete_sources_and_physical_identities_checked'] and len(w['warnings'])==1
limits=plan['limits'];assert limits['startup_disk_bytes']==3<<30 and limits['startup_memory_bytes']==3<<30 and limits['disk_reserve_bytes']==2<<30 and limits['memory_reserve_bytes']==2<<30 and limits['timeout_seconds']==600 and limits['group_output_cap_bytes']==1536<<20 and limits['stop_before_group_bytes']==1408<<20
f=tool(U/'official-fence.json');units=tool(U/'exact-unit-status.json')
assert f['future_original_launch_fenced'] and f['original_request_must_not_be_replayed'] and f['historical_execution_outcome']=='unknown'
assert len(units['services'])==1
u=units['services'][0];assert u['resolution']=='not_found' and u['resolution_complete']
assert {x['scope'] for x in u['observations']}=={'system','user'}
for o in u['observations']:assert o['observation_complete'] and o['properties']['MainPID']=='0' and o['properties']['LoadState']=='not-found' and o['properties']['ActiveState']=='inactive'
assert 'Path not found: ssh://desktop/tmp/HeptaTorch-current3368-strided56-native-v1' in obj(U/'output-absence.json')['content'][0]['text']
result=dict(schema='heptatorch.training-joint3368.strided56.complete-H-source-primary-readback.v1',status='PASS_COMPLETE_SOURCE_REFERENCE_AND_FENCED_SUCCESSOR_INPUTS',source_files=312,shared_sources=197,whole_source_and_three_help_processes=5,actual_physical_reference=dict(cases=56,events=392,backwards=168,warnings=1,report=pin((E/'reference-readback/readback/report.json').read_bytes())),source_elapsed_seconds=b['elapsed_seconds'],source_authority=pin((E/'authority.json').read_bytes()),historical_native_v1='UNKNOWN_FUTURE_FENCED',new_native_v2='PREPARED_NOT_EXECUTED',all_source_and_reference_resources_preserved=True,original_raw_json_text_preserved=True,Torch_executed=False,native_qualification_transferred=False)
write(E/'complete-readback.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode());write(E/'read_complete.py',Path(__file__).read_bytes())
paths={R/x['path'] for x in q['files']}|{E/'official.stdout',E/'official.stderr',E/'complete-readback.json',E/'read_complete.py'}
files=[]
for path in sorted(paths):
 raw=path.read_bytes();files.append(dict(path=str(path.relative_to(R)),**pin(raw),git_blob_sha=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest(),content=raw.decode()))
manifest=dict(schema='heptatorch.training-joint3368.strided56.actual-source-and-successor-publication.v1',scope='Actual whole312 sources and original physical56 reference passed. First native launch remains historical UNKNOWN, officially future-fenced with complete unit/output absence. V2 request only changes output/key. No numerical qualification.',files=[{k:v for k,v in row.items() if k!='content'} for row in files])
mp=R/q['manifest_path'];raw=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode();write(mp,raw);files.append(dict(path=q['manifest_path'],**pin(raw),git_blob_sha=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest(),content=raw.decode()))
print(json.dumps(dict(result=result,files=files)))
