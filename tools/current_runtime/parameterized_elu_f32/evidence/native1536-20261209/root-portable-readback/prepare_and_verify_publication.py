from pathlib import Path
import base64,hashlib,importlib.util,json,lzma,subprocess,sys,time
P=Path('/tmp/heptatorch-elu-f32-publication-v1');O=Path('/tmp/heptatorch-elu-git-publication-v1');O.mkdir();F=O/'files';F.mkdir();E='tools/current_runtime/parameterized_elu_f32/evidence/native1536-20261209';PARENT='aeceabf60e26a691c1a2b1372c1989e120ee3786'
sha=lambda b:hashlib.sha256(b).hexdigest();gitsha=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();save=lambda p,o:p.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
manifest_raw=(P/'local-files-manifest.json').read_bytes();assert sha(manifest_raw)=='54318a4fde43b4edabfc9d249db20b4ca54419c140c4324e4dcedf0c6058c7d6';m=json.loads(manifest_raw);assert len(m['files'])==m['files_count']==83 and sum(x['bytes'] for x in m['files'])==m['total_bytes']==2048412
for row in m['files']:
 p=Path(row['local_path']);b=p.read_bytes();assert p.is_file() and not p.is_symlink() and len(b)==row['bytes'] and sha(b)==row['sha256'] and gitsha(b)==row['git_blob_sha1'];q=F/row['path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
D=F/'tools/current_runtime/parameterized_elu_f32';Q=F/E/'root-portable-readback';Q.mkdir();restored=Path('/tmp/heptatorch-elu-root-complete-source-restored-v1');script=F/E/'verify_source_capsule.py';archive=F/E/'elu-complete-sources.tar.xz'
argv=[sys.executable,'-I','-S','-B',str(script),str(archive),'--expected-sha256','1e2e7d2981785426312dc5f5b30ee358ce19c78b4774f941ee8747e0cdc2952d','--extract',str(restored),'--output',str(Q/'readback.json')];t=time.monotonic();r=subprocess.run(argv,capture_output=True);(Q/'stdout').write_bytes(r.stdout);(Q/'stderr').write_bytes(r.stderr);save(Q/'process.json',dict(argv=argv,exit_code=r.returncode,elapsed_seconds=time.monotonic()-t,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),actual_local_reader_process=True));assert r.returncode==0 and not r.stderr,r.stderr.decode()
report=json.loads((Q/'readback.json').read_bytes());assert report['all_members']==421 and report['source_members']==420 and report['source_bytes']==16559709 and report['source_input_paths']==411
spec=importlib.util.spec_from_file_location('root_elu_source_projection',D/'project.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q);parent=Path('/tmp/heptatorch-root-canonical972-restored-v1/actual-aggregate.hepta').read_bytes();source,proof=q._construct(parent,{n:(D/n).read_bytes() for n in q.KERNELS});assert source==(restored/'runtime/runtime.hepta').read_bytes() and sha(source)=='05fb69d8a2ef9e863b9af659fe2acc55a0bdd7746091d4b491543e24f97cfe4d';assert proof['whole_source_inverse_verified'] and proof['unchanged_parent_functions']==967 and proof['functions']==994
contract=json.loads((D/'source-contract.json').read_bytes())
for path,digest in contract['local_inputs'].items():assert sha((D/path).read_bytes())==digest
assert proof['added_body_sha256']==contract['added_body_sha256']
references=[]
for name,digest in [('cases.json','ba925aa6522f85bba0c6994e226e910853a48eb48f8ca805aff4d68f42679464'),('observations.jsonl','3e1d684a3e5cc3a99025a8151abafa2529e39ad404750daf418325dbb6b83a89')]:
 packed=(F/E/'reference'/(name+'.xz')).read_bytes();decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256<<20);b=decoder.decompress(packed,max_length=(128<<20)+1);assert decoder.eof and not decoder.unused_data and len(b)<128<<20 and sha(b)==digest
 p=restored/'root-restored-reference'/name;p.parent.mkdir(exist_ok=True);p.write_bytes(b)
 value=json.loads(b) if name.endswith('.json') else [json.loads(line) for line in b.splitlines()];references.append(dict(name=name,bytes=len(b),sha256=sha(b),json_kind=type(value).__name__,rows=len(value) if isinstance(value,list) else None,single_XZ_stream=True))
terminal_rows=[]
for p in sorted((F/E/'metadata').glob('*/terminal-status.json')):
 t=json.loads(p.read_bytes());assert t['state']=='succeeded' and t['exit_code']==0 and t['output_complete'] and t['output_durable']
 for stream in ['stdout','stderr']:assert (p.parent/stream).stat().st_size==t['log_bytes'][stream]['seen']==t['log_bytes'][stream]['stored'] and t['log_synced'][stream] and not t['log_truncated'][stream] and t['log_errors'][stream] is None
 terminal_rows.append(dict(role=p.parent.name,job_id=t['job_id'],state=t['state'],exit_code=t['exit_code']))
assert len(terminal_rows)==7
native=json.loads((F/E/'receipts/elu-native-captured1536-physical-v1/report.json').read_bytes());replay=json.loads((F/E/'receipts/elu-native-captured1536-readback-v1/report.json').read_bytes());assert sha((F/E/'receipts/elu-native-captured1536-physical-v1/report.json').read_bytes())=='41f41eed642f53656bd15de331a74c2c5ee9ca623fb4c023c3ccc47757f74acf';assert replay['cases']==1536 and replay['forwards']==replay['backwards']==1440 and replay['alpha_refusals']==96 and replay['actual_native_frames']==27552 and replay['owner_files']==13932 and replay['owner_raw_bytes']==9738103344 and replay['original_report_sha256']==sha((F/E/'receipts/elu-native-captured1536-physical-v1/report.json').read_bytes())
save(Q/'source-projection.json',proof)
save(Q/'root-verification.json',dict(schema='heptatorch.root-elu-publication-verification.v1',status='PASS_ALL83_SELECTED_FILES_ALL421_SOURCE_MEMBERS_AND_COMPLETE994_PROJECTION',original83_files_unchanged=True,original_local_manifest_sha256=sha(manifest_raw),root_portable_reader_exit_code=0,root_source_members_restored=421,root_source_bytes=16559709,root_all411_input_bindings_verified=True,actual994_source_reconstructed_exactly=True,whole994_to972_source_inverse_reexecuted=True,unchanged_original972_functions=967,source_sha256=sha(source),reference_files=references,terminal_receipts=terminal_rows,actual_native_and_replay_report_anchors_verified=True,root_native_or_Torch_or_numerical_predicate_replay_executed=False,complete_numeric_raw_archive_uploaded=False,wider_ELU_qualification_transferred=False,original_component_README_terminal_count_correction='There are seven preserved authoritative terminal/stream sets, including the additional source-capsule packaging job; the frozen component README says six.'))
(Q/'prepare_and_verify_publication.py').write_bytes(Path(__file__).read_bytes())
def row(p):
 b=p.read_bytes();return dict(path=p.relative_to(F).as_posix(),mode='100644',bytes=len(b),sha256=sha(b),git_blob_sha1=gitsha(b),encoding='base64' if p.suffix=='.xz' else 'utf-8')
files=[row(p) for p in sorted(F.rglob('*')) if p.is_file() and '__pycache__' not in p.parts];ip='validation/publication-indexes/20261209-elu994-native1536-and-complete-source-capsule.json';p=F/ip;p.parent.mkdir(parents=True,exist_ok=True)
save(p,dict(schema='heptatorch.selected-publication-index.v1',parent_commit=PARENT,all_files=files,files_count=len(files),bytes=sum(x['bytes'] for x in files),scope='Native ELU994 exact captured1536 execution and complete physical owner replay; full421-member executed-source capsule with411 input bindings. Wider finite/geometry/lifecycle matrices remain separate.',actual_source_sha256=sha(source),actual_native_sha256=replay['native_sha256'],recorded_cases=1536,recorded_forwards=1440,recorded_backwards=1440,recorded_alpha_refusals=96,recorded_native_processes=48,recorded_native_frames=27552,recorded_owner_files=13932,recorded_owner_raw_bytes=9738103344,root_actual_portable_source_reader_exit_code=0,root_complete994_source_projection_reproduced=True,root_numerical_or_native_execution_performed=False,complete_numeric_raw_archive_uploaded=False,independent_ELU_reference_algorithm_implemented=False,wider_ELU_qualification_claimed=False,whole_pytorch_native_closed=0,whole_pytorch_derivatives_closed=0,whole_pytorch_system_contracts_closed=0,whole_goal_status='HOLD'))
files.append(row(p));files.sort(key=lambda x:x['path']);save(O/'local-files-manifest.json',dict(files=files));binary=[];entries=[]
for x in files:
 if x['encoding']=='base64':
  b64=base64.b64encode((F/x['path']).read_bytes()).decode();parts=[];i=len(binary)
  for j,start in enumerate(range(0,len(b64),380000)):
   target=O/f'blob-{i:02d}-part-{j:02d}.txt';target.write_text(b64[start:start+380000]);parts.append(str(target))
  binary.append(dict(**x,base64_chars=len(b64),parts=parts));entries.append(dict(path=x['path'],mode=x['mode'],type='blob',sha=x['git_blob_sha1']))
 else:entries.append(dict(path=x['path'],mode=x['mode'],type='blob',content=(F/x['path']).read_text()))
save(O/'binary-blobs.json',dict(blobs=binary));groups=[];current=[]
for e in entries:
 if current and len(json.dumps(current+[e],ensure_ascii=False).encode())>240000:groups.append(current);current=[]
 current.append(e)
if current:groups.append(current)
for i,g in enumerate(groups):save(O/f'content-group-{i:02d}.json',g)
meta=dict(directory=str(O),parent_commit=PARENT,files=len(files),bytes=sum(x['bytes'] for x in files),groups=len(groups),group_bytes=[(O/f'content-group-{i:02d}.json').stat().st_size for i in range(len(groups))],binary_blobs=len(binary),index_path=ip,index_sha256=sha(p.read_bytes()))
save(O/'prepared-metadata.json',meta);print(json.dumps(meta,sort_keys=True))
