from pathlib import Path
import hashlib,json,subprocess,sys,importlib.util,time
PARENT='f0913bd6f4667dd29698ff90b25280b79827bfb5'
M=Path('/tmp/heptatorch-hard-layout-source-package-v1-index.json');index_raw=M.read_bytes();sha=lambda r:hashlib.sha256(r).hexdigest()
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
assert sha(index_raw)=='65511895c65ea8f52bffe738c92bd8353ffa5f07ceeafcfb1c71ba1087c87ad8';m=json.loads(index_raw)
P=Path('/tmp/heptatorch-hard-layout-source-publication-restored-v1');P.mkdir(exist_ok=False)
local=Path('/tmp/heptatorch-hard-layout-worktree/tools/current_runtime/hard_sigmoid_swish_layout_f32')
rows={x['path']:x for x in m['files']};seen={};transport_roles={}
for rel,row in rows.items():
 if rel.startswith('sources/'):
  raw=(local/rel.removeprefix('sources/')).read_bytes();seen[rel]=raw;transport_roles[rel]='exact original local producer bytes matched to authoritative remote package index'
for i in range(13):
 a=json.loads(Path('/tmp/heptatorch-hard-layout-source-transfer-%d.json'%i).read_bytes());assert not a['truncated']
 for f in a['files']:
  rel=Path(f['path']).relative_to(m['source_root']).as_posix();assert rel not in seen and f['eof'];raw=f['text'].encode();assert len(raw)==f['size'] and sha(raw)==f['sha256'];seen[rel]=raw;transport_roles[rel]='complete remote UTF-8 file read'
assert set(seen)==set(rows) and len(rows)==116 and sum(x['bytes'] for x in rows.values())==2386256
for rel,raw in seen.items():
 row=rows[rel];assert len(raw)==row['bytes'] and sha(raw)==row['sha256'];assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha1']
 p=P/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
O=Path('/tmp/heptatorch-hard-layout-source-git-publication-v1');O.mkdir(exist_ok=False);F=O/'files';F.mkdir()
E='tools/current_runtime/hard_sigmoid_swish_layout_f32/evidence/layout-v1-20261209'
for row in m['files']:
 p=F/row['repository_path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(seen[row['path']])
(F/E/'complete-publication-manifest.json').write_bytes(index_raw)
Q=F/E/'root-portable-readback';Q.mkdir();restored=Path('/tmp/heptatorch-hard-layout-complete-source-restored-v1')
argv=[sys.executable,'-I','-S','-B',str(P/'readback_artifacts.py'),'--directory',str(P),'--expected-manifest-sha256',m['artifact_manifest_sha256'],'--output',str(restored)]
t=time.monotonic();r=subprocess.run(argv,capture_output=True);(Q/'stdout').write_bytes(r.stdout);(Q/'stderr').write_bytes(r.stderr)
save(Q/'process.json',dict(argv=argv,exit_code=r.returncode,seconds=time.monotonic()-t,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),actual_local_reader_process=True));assert r.returncode==0 and not r.stderr,r.stderr.decode()
rp=json.loads(r.stdout);assert len(rp['reports'])==m['restored_entities']==27 and sum(x['bytes'] for x in rp['reports'])==m['restored_bytes']==7733285
D=F/'tools/current_runtime/hard_sigmoid_swish_layout_f32'
spec=importlib.util.spec_from_file_location('root_hard_layout_projection',D/'project.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
assert sha((D/'project.py').read_bytes())=='745d12fffafc6231fa9f0907831dbb5f1faa00c14a1c26aeddcaa03126528a8a'
contract=json.loads((D/'source-contract.json').read_bytes());assert sha((D/'source-contract.json').read_bytes())=='e88de9aa89c19a08e2e98ba6947f970f79623c743fe5bc9c9fe93d2f467605a7'
for key in ['kernel_files','local_inputs']:
 for path,digest in contract[key].items():assert sha((D/path).read_bytes())==digest
parent=Path('/tmp/heptatorch-root-canonical972-restored-v1/actual-aggregate.hepta').read_bytes();assert sha(parent)==contract['predecessor_sha256']
kernels=b''.join((D/n).read_bytes() for n in q.KERNELS);actual=(restored/'complete-aggregate.hepta').read_bytes();assert actual==q._construct(parent,kernels) and sha(actual)==contract['candidate_sha256']=='96df054b083da006fee88bf0a81d9d5f02c2171b8583c12a788ec489826453d8'
H=D/'history/original-hard978-layout-failure-v1';spec2=importlib.util.spec_from_file_location('root_original_hard_projection',H/'project.py');prior=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(prior)
old=prior._construct(parent,b''.join((H/n).read_bytes() for n in prior.KERNELS));assert sha(old)=='c0321ac4e9c03f3bd9be5b36c454b4fa94d7cbe15137e3f9fb67d9480e339cfe'
layout=(D/'layout.hepta').read_bytes();new_forward=(D/'forward.hepta').read_bytes();old_forward=(H/'forward.hepta').read_bytes();assert actual.endswith(layout) and actual.count(new_forward)==1
assert actual[:-len(layout)].replace(new_forward,old_forward)==old
manifest=json.loads((restored/'complete-source-manifest.json').read_bytes());assert len(manifest['units'])==21
for unit in manifest['units']:
 raw=(restored/('complete-unit-'+unit['name'].replace('_','-')+'.hepta')).read_bytes();assert sha(raw)==unit['sha256']
projection=json.loads((restored/'complete-source-projection.json').read_bytes());assert projection['whole_source_inverse_verified'] and projection['unchanged_predecessor_functions']==967 and projection['source_sha256']==sha(actual)
physical_raw=(restored/'complete-physical-two-cold-readback.json').read_bytes();assert sha(physical_raw)=='3231c18fedca595d0ebb7c353015e8b1e7e4ba0fcd5d553c6e71fedfd8e444e9';physical=json.loads(physical_raw)
assert physical['status']=='PASS_TWO_INDEPENDENT_979_COLD_BUILDS' and physical['native_tool_processes']==44 and physical['source_sha256']==sha(actual) and physical['complete_extension_projection']==projection
assert physical['complete_parent_source_ancestry']['whole_actual972_to_original800_source_chain_verified'] and not physical['original_generic_admission_modified'] and not physical['numerical_qualification_transferred'] and len(physical['full_byte_comparisons'])==44
for rel,digest in [('complete-first-cold-build.json','1e7eddc1adf90d2d00ebd74f4da25457bf8ee68526e5bda4865a475b0c547d02'),('complete-second-cold-build.json','0086d9fe0a8ceeae362b620c6f8e17898541689b597b028520014ae0232670c9')]:
 raw=(restored/rel).read_bytes();assert sha(raw)==digest;b=json.loads(raw);assert b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==979 and b['units_planned']==21 and len(b['processes'])==22 and b['source_sha256']==sha(actual) and b['native_sha256']==physical['native_sha256'] and not b['objects_reused']
 for process in b['processes']:assert process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF']
derivation=json.loads((D/'project-derivation.json').read_bytes());s=(D/'project.py').read_text()
for c in reversed(derivation['edits']):assert s.count(c['after'])==c['count'];s=s.replace(c['after'],c['before'])
assert s.encode()==(H/'project.py').read_bytes() and sha(s.encode())==derivation['before_sha256']
import ast
asserts=lambda raw:[ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(raw)) if isinstance(n,ast.Assert)]
assert asserts((D/'qualify.py').read_bytes())==asserts((H/'qualify.py').read_bytes()) and len(asserts((D/'qualify.py').read_bytes()))==67
hook=json.loads((D/'capture-derivation.json').read_bytes());s=(D/'qualify.py').read_text()
for c in reversed(hook['edits']):assert s.count(c['after'])==c['count'];s=s.replace(c['after'],c['before'])
assert sha(s.encode())==hook['parent_sha256']=='28acb9e18eba2a9f180020e35f0ce8c5e14344551fee141ab0f910a01e91149d'
failure=json.loads((H/'process.json').read_bytes());assert failure['exit_code']==1 and not failure['timed_out'] and failure['qualification_report'] is None and failure['capture_manifest'] is None
assert sha((H/'runner.stderr').read_bytes())==failure['stderr_sha256']
save(Q/'root-source-verification.json',dict(schema='heptatorch.root-complete-hard-layout-source-readback.v1',status='PASS_COMPLETE_SOURCE_PROJECTION_AND_ALL27_RESTORED_ENTITIES',source_sha256=sha(actual),native_sha256=physical['native_sha256'],functions=979,units=21,full_source_projection_reproduced=True,whole979_to978_and972_source_inverse=True,project_whole_file_inverse=True,all_contract_local_input_bytes_verified=True,unchanged_original972_functions=967,complete_restored_entities=27,complete_restored_bytes=7733285,all21_stored_source_units_verified=True,two_cold_build_full_reports_verified=True,original44_process_records_preserved=True,full_original_physical_readback_report_preserved=True,physical_readback_report_sha256=sha(physical_raw),original67_assert_ASTs_preserved=True,original_failed978_process_still_failed=True,local_producer_sources_matched_to_remote_package=53,complete_remote_files_read=63,transport_roles=transport_roles,original393_external_input_snapshots_not_included=True,objects_and_ELFs_not_included=True,native_or_Torch_executed_by_this_root_reader=False,numerical_qualification_claimed=False))
(Q/'prepare_and_verify_publication.py').write_bytes(Path(__file__).read_bytes())
def row(p):
 b=p.read_bytes();return dict(path=p.relative_to(F).as_posix(),mode='100644',bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
allfiles=[row(p) for p in sorted(F.rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
indexpath='validation/publication-indexes/20261209-hard-activation-tensoriterator-layout979-and-two-cold.json';p=F/indexpath
save(p,dict(schema='heptatorch.selected-publication-index.v1',parent_commit=PARENT,scope=m['scope'],all_files=allfiles,files_count=len(allfiles),bytes=sum(x['bytes'] for x in allfiles),artifact_manifest_sha256=m['artifact_manifest_sha256'],restored_entities=27,restored_bytes=7733285,root_source_readback_sha256=sha((Q/'root-source-verification.json').read_bytes()),actual_root_portable_reader_exit_code=0,actual_root_whole_aggregate_projection_reproduced=True,numerical_qualification_claimed=False,full_native_raw_included=False,whole_pytorch_native_closed=0,whole_pytorch_derivatives_closed=0,whole_pytorch_system_contracts_closed=0,whole_goal_status='HOLD'))
allfiles.append(row(p));allfiles.sort(key=lambda x:x['path']);save(O/'local-files-manifest.json',dict(files=allfiles));groups=[];current=[]
for x in allfiles:
 e=dict(path=x['path'],mode='100644',type='blob',content=(F/x['path']).read_text())
 if current and len(json.dumps(current+[e],ensure_ascii=False).encode())>240000:groups.append(current);current=[]
 current.append(e)
if current:groups.append(current)
for i,g in enumerate(groups):save(O/f'content-group-{i:02d}.json',g)
meta=dict(directory=str(O),parent_commit=PARENT,files=len(allfiles),bytes=sum(x['bytes'] for x in allfiles),groups=len(groups),group_bytes=[(O/f'content-group-{i:02d}.json').stat().st_size for i in range(len(groups))],index_path=indexpath,index_sha256=sha(p.read_bytes()))
save(O/'prepared-metadata.json',meta);print(json.dumps(meta,sort_keys=True))
