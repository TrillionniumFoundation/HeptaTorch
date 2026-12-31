from pathlib import Path
import base64,hashlib,io,json,zipfile
R=Path(__file__).resolve().parent
EXPECTED=json.loads((R/'ROOT_EXPECTED.json').read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
raw=(R/'ORIGINAL.zip').read_bytes();assert pin(raw)==EXPECTED['archive']
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert set(z.namelist())=={'COMPLETE_INPUTS.json','FINAL_INPUT_VERSIONS.json','PROCESS.json','READER_REPORT.json','stdout.log','stderr.log'} and len(z.infolist())==6
 files={}
 for i in z.infolist():
  body=z.read(i);assert len(body)==i.file_size;files[i.filename]=body
initial=json.loads(files['COMPLETE_INPUTS.json']);final=json.loads(files['FINAL_INPUT_VERSIONS.json'])
assert set(initial)=={'all_transport','controls','initial_physical_versions'}
assert len(initial['all_transport'])==341 and len(initial['controls'])==6
expected=EXPECTED['expected_complete_inputs'];assert len(expected)==347
seen={}
for f in initial['all_transport']:
 assert f['name'] not in seen
 assert {k:f[k] for k in ('bytes','sha256','git_blob_sha')}==expected[f['name']]
 seen[f['name']]=True
for name,p in initial['controls'].items():
 assert name not in seen and p=={k:expected[name][k] for k in ('bytes','sha256')};seen[name]=True
assert set(seen)==set(expected)==set(initial['initial_physical_versions'])==set(final)
assert initial['initial_physical_versions']==final
fields={'ctime_ns','device','gid','inode','mode','mtime_ns','nlink','size','uid'}
for name,v in final.items():
 assert set(v)==fields and all(type(x)is int for x in v.values()) and v['size']==expected[name]['bytes']
p=json.loads(files['PROCESS.json']);r=json.loads(files['READER_REPORT.json'])
assert p['head']==EXPECTED['head'] and p['run_id']==EXPECTED['run_id'] and p['attempt']==1
assert p['exit_code']==0 and not p['timed_out'] and p['child_started'] and p['child_reaped']
assert p['stdout_EOF'] and p['stderr_EOF'] and p['complete_input_versions_unchanged']
assert p['child_limits']==dict(address_space_bytes=1073741824,cpu_seconds=90,wall_alarm_seconds=120) and p['outer_capture_seconds']==130
assert 0<p['child_elapsed_seconds']<120 and 0<p['child_user_seconds']+p['child_system_seconds']<90
assert p['child_maxrss_KiB']*1024<1073741824
assert p['stdout']==pin(files['stdout.log']) and p['stderr']==pin(files['stderr.log']) and files['stderr.log']==b''
assert p['complete_reader_report']==pin(files['READER_REPORT.json'])
assert json.loads(files['stdout.log'])==r
assert p['status']=='PASS_COMPLETE_RETAINED_FAILURE_READER'
assert r['status']=='PASS_COMPLETE_RETAINED_FAILURE_BYTES_EVENTS_AND_CENSUSES'
counts={'all_original_ZIP_census_members':18808,'all_original_ZIP_uncompressed_bytes':1411261276,'complete_original_Owner_replay_reports':6,'complete_original_compressed_Owner_members':8107,'complete_original_frame_events':1515145,'complete_original_index_records':8974,'complete_original_members':18388,'complete_original_owner_censuses':10130,'complete_original_wire_sessions':15,'complete_unindexed_census_content_relations':1156,'logical_files':18394,'unique_content_members':14321}
for k,v in counts.items():assert r[k]==v
for k in ('all_complete_and_partial_replay_prefixes_equal','all_original_pending_tails_equal','previous_full_original_Owner_decoder_result_bound'):assert r[k] is True
for k in ('actual_original3043_pass','full_Owner_decoder_reexecuted_by_this_reader','native_executed','original_partial_index_present','original_partial_pointer_inferred','partial_final_cleanup_inferred','whole_original_ZIP_embedded'):assert r[k] is False
assert p['native_executed'] is False and p['original3043_pass'] is False
result=dict(schema='heptatorch.zero-custody.root-full-actual-CI-review.v1',status='PASS_COMPLETE_ACTUAL_READER_ORIGINAL_LIMITS_AND_EXACT_INPUT_VERSIONS',head=p['head'],run_id=p['run_id'],job_id=EXPECTED['job_id'],artifact_id=EXPECTED['artifact_id'],archive=pin(raw),complete_members=[dict(name=n,**pin(b),git_blob_sha=git(b)) for n,b in files.items()],decoded_bytes=sum(map(len,files.values())),all_members_CRC_and_exact_EOF_verified=True,all341_transport_files_equal_published_originals=True,all6_controls_equal_published_originals=True,all347_nine_integer_versions_exactly_equal=True,no_integer_rounding=True,actual_process=p,actual_reader_report=r,root_reexecuted_native=False,root_reexecuted_owner_decoder=False,root_reexecuted_custody_reader=False)
encoded=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();(R/'ROOT_REVIEW.json').write_bytes(encoded)
envelope=dict(schema='heptatorch.complete-original-zip-base64.v1',encoding='base64',archive=pin(raw),git_blob_sha=git(raw),data_base64=base64.b64encode(raw).decode())
(R/'ORIGINAL_ARCHIVE.json').write_text(json.dumps(envelope,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(review=pin(encoded),status=result['status'],members=6,versions=347,actual_elapsed_seconds=p['child_elapsed_seconds'],actual_child_cpu_seconds=p['child_user_seconds']+p['child_system_seconds'])))
