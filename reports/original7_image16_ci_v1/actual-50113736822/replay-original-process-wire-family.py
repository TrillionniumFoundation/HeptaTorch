from pathlib import Path,PurePosixPath
import collections,hashlib,importlib.util,json,lzma,os,tarfile,types,zipfile
root=Path('/dev/shm/heptatorch-original7-hosted-50113736822-c10d-v1')
copies=root/'selected-originals';original='/home/runner/work/_temp/original7-actual-50113736822-1/'
sha=lambda b:hashlib.sha256(b).hexdigest()
same=lambda a,b:json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(',',':'),allow_nan=False)
manifest=json.loads((root/'original-manifest.json').read_bytes())
intent=json.loads((copies/'actual-original7/execution-intent.json').read_bytes())
outer=json.loads((copies/'actual-original7/report.json').read_bytes())
joins=json.loads((copies/'actual-original7/complete-original-case-process-joins.json').read_bytes())
def relative(path):
 assert type(path) is str and path.startswith(original)
 rel=path[len(original):]
 assert str(PurePosixPath(rel))==rel and '..' not in PurePosixPath(rel).parts and rel in manifest
 return rel
need=set()
installations=sorted((copies/'actual-original7/original7').glob('*/adaptation/actual-process-identities/installation.json'))
assert len(installations)==3
for p in installations:
 data=json.loads(p.read_bytes());need.add(relative(data['producer']['path']))
 for name in ('protocol','client'):need.add(relative(data['sources'][name]['path']))
 for launchfile in sorted((p.parent/'sessions').glob('*/launch.json')):
  launch=json.loads(launchfile.read_bytes());need.add(relative(launch['image']['path']))
monitor=relative(intent['observer_argv'][4]);profile=relative(intent['observer_argv'][6])
consumer='build-repository/tools/current_runtime/family_word_watchpoint_v5_v1/family_observation.py'
need.update([monitor,profile,consumer])
with zipfile.ZipFile(root/'HeptaTorch_Original7_50113736822_CompleteOriginals.zip') as z,z.open('complete-originals.tar.xz') as compressed,lzma.LZMAFile(compressed) as decoded,tarfile.open(fileobj=decoded,mode='r|') as t:
 for m in t:
  if m.name not in need:continue
  assert m.isfile();b=t.extractfile(m).read();row=manifest[m.name]
  assert row==dict(kind='file',mode=m.mode,bytes=len(b),sha256=sha(b))
  p=copies/m.name
  if p.exists():assert p.read_bytes()==b and (p.stat().st_mode&511)==m.mode
  else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);os.chmod(p,m.mode)
def whole(path):
 rel=relative(path);p=copies/rel;row=manifest[rel];b=p.read_bytes()
 assert not p.is_symlink() and p.stat().st_nlink==1 and row['kind']=='file'
 assert len(b)==row['bytes'] and sha(b)==row['sha256'] and (p.stat().st_mode&511)==row['mode']
 return b,dict(path=path,bytes=len(b),sha256=sha(b),mode=row['mode'])
def load(path,pin,name):
 raw=path.read_bytes();assert sha(raw)==pin
 module=types.ModuleType(name);module.__file__=str(path)
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
 return module
native_rows=[];process_details=[]
for installation_path in installations:
 installation=json.loads(installation_path.read_bytes())
 producer_path=relative(installation['producer']['path'])
 mod=load(copies/producer_path,'e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b','exact_original_identity_pure_functions')
 for name,pin in [('protocol',mod.PROTOCOL_SHA),('client',mod.CLIENT_SHA)]:
  raw,row=whole(installation['sources'][name]['path']);assert row==installation['sources'][name] and sha(raw)==pin
 rawprotocol=whole(installation['sources']['protocol']['path'])[0];rawclient=whole(installation['sources']['client']['path'])[0]
 assert same(installation['sources']['original_loaded_method_codes'],mod.source_code_manifest(rawprotocol,rawclient,installation['sources']['protocol']['path'],installation['sources']['client']['path']))
 suite=installation_path.relative_to(copies/'actual-original7/original7').parts[0]
 entries=sorted((installation_path.parent/'sessions').iterdir())
 assert [x.name for x in entries]==['%06d'%i for i in range(len(entries))]
 assert len(entries)==joins[suite]['original_cases']==len(joins[suite]['case_processes'])
 suite_expected=[]
 for index,session in enumerate(entries):
  assert {p.name for p in session.iterdir()}=={'birth.proc-stat.bin','launch.json','terminal.json','proof.json'}
  launch=json.loads((session/'launch.json').read_bytes());terminal=json.loads((session/'terminal.json').read_bytes());proof=json.loads((session/'proof.json').read_bytes())
  assert type(launch['index']) is int and launch['index']==index
  assert launch['original_constructor_calls']==1 and launch['original_constructor_completed'] is True
  assert terminal['status']=='PASS_ORIGINAL_FINISH_AND_COMPLETE_TRANSPORT' and terminal['original_finish_calls']==1 and terminal['original_finish_completed'] is True
  raw_birth,birth_file=whole(launch['birth_file']['path'])
  identity=mod.birth(raw_birth,launch['pid'],launch['parent_pid'])
  assert same(identity,launch['birth']) and birth_file==launch['birth_file'] and raw_birth==(session/'birth.proc-stat.bin').read_bytes()
  transport_path=launch['transport_directory']
  raw,tfile=whole(transport_path+'/transport.json');transport=mod.strict_json(raw)
  image,image_file=whole(launch['image']['path']);assert image_file==launch['image'] and image_file['sha256']==launch['expected_image_sha256']
  request_raw,request_file=whole(transport_path+'/requests.frames.bin');response_raw,response_file=whole(transport_path+'/responses.frames.bin')
  requests=mod.frames(request_raw,b'HTOWNR01');responses=mod.frames(response_raw,b'HTOWNS01',response=True)
  assert requests and len(requests)==len(responses)==transport['frames']==terminal['frames']
  assert transport['pid']==identity['pid'] and transport['executable_sha256']==image_file['sha256']
  assert transport['exit_code']==terminal['exit_code']==terminal['expected_exit_code']==0 and transport['responses_before_stdin_eof'] is True
  rows=[dict(frame=i+1,pid=identity['pid'],response_bytes=r['body_bytes'],stdin_open=True) for i,r in enumerate(responses)]
  assert same(rows,transport['rows']) and same(rows,terminal['rows'])
  expected=dict(pid=identity['pid'],start_ticks=identity['start_ticks'],image_sha256=image_file['sha256'],exit_code=transport['exit_code'],minimum_entry_calls=len(requests),wire_sha256_counts=dict(sorted(collections.Counter(r['body_sha256'] for r in requests).items())))
  full=dict(identity=identity,expected_native_process=expected,launch=launch,terminal=terminal,transport=transport,files=dict(birth=birth_file,image=image_file,transport=tfile,requests=request_file,responses=response_file),complete_request_frames=requests,complete_response_frames=responses,original_finish_assertions_preserved=True,original_transport_sources_modified=False,expected_identity_obtained_from_hardware_trace=False)
  assert same(full,proof)
  case=[r for r in joins[suite]['case_processes'] if r['original_transport_path']==transport_path+'/transport.json']
  assert len(case)==1 and case[0]['original_transport_sha256']==tfile['sha256']
  assert same(case[0]['complete_request_frames'],requests) and same(case[0]['complete_response_frames'],responses) and same(case[0]['expected_native_process'],expected)
  suite_expected.append(expected);native_rows.append(expected);process_details.append(full)
 assert same(suite_expected,joins[suite]['expected_native_processes'])
assert len(native_rows)==7 and len({(x['pid'],x['start_ticks']) for x in native_rows})==7
order=lambda rows:sorted(rows,key=lambda r:(r['pid'],r['start_ticks']))
assert same(order(native_rows),order(outer['expected_native_processes']))
reader=load(copies/consumer,'f382cf2ef3532900280de6ede89c19f035c394975fbb311a33331d97ac2e5cf6','exact_original_v5_consumer')
replayed=reader.verify_trace(copies/'actual-original7/family-trace',profile_path=copies/profile,observer_source_path=copies/monitor,expected_root_argv=intent['original_argv'],expected_root_cwd=intent['original_root_cwd'],expected_native_processes=outer['expected_native_processes'])
historical=json.loads((copies/'actual-original7/family-independent-readback.json').read_bytes())
rebased=dict(replayed);rebased['whole_file_reads']={}
for path,row in replayed['whole_file_reads'].items():
 rel=Path(path).relative_to(copies).as_posix();assert rel in manifest
 assert row=={k:manifest[rel][k] for k in ('bytes','sha256','mode')}
 rebased['whole_file_reads'][original+rel]=row
assert same(rebased,historical)
report=dict(status='PASS_TRANSPORTED_ORIGINAL7_COMPLETE_PROCESS_WIRE_AND_V5_REPLAY',
 original_run_id=50113736822,original_head='14fa6bf57fdb8c91c5cd7968eb1d135ff7fa9677',
 native_processes=len(native_rows),original_wire_occurrences=sum(r['minimum_entry_calls'] for r in native_rows),
 original_session_proofs_complete_fields_recomputed=True,full_original_client_method_code_fingerprints_recomputed=True,
 identity_and_wire_rows_derived_from_original_proc_and_transport=True,identity_taken_from_trace=False,
 original_v5_consumer_whole_source_unchanged=True,consumer_source_sha256=sha((copies/consumer).read_bytes()),
 original_complete_family_result_equal_after_explicit_file_copy_path_mapping=True,
 actual_complete_family_replay=replayed,original_process_proofs=process_details,
 copy_path_mapping=dict(original_prefix=original,local_prefix=str(copies)+'/'),
 physical_execution_identity_transferred=False,new_native_execution=False,full_original35_qualified=False)
(root/'independent-complete-process-wire-family-replay.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('actual_complete_family_replay','original_process_proofs')},sort_keys=True))
