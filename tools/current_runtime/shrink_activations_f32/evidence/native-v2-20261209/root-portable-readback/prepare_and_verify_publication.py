from pathlib import Path
import hashlib,json,subprocess,sys,importlib.util,stat

PARENT='79e340255e9cf41708beb6498d0be14913429a31'
M=Path('/tmp/heptatorch-shrink-source-package-v1-index.json');index_raw=M.read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest();save=lambda p,o:p.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
assert sha(index_raw)=='0647021510b3d50108e36850484494feea730beba6d734a343d62f3003fef25b';m=json.loads(index_raw)
P=Path('/tmp/heptatorch-shrink-source-publication-restored-v1');P.mkdir();rows={x['path']:x for x in m['files']};seen=set()
for i in range(17):
 a=json.loads(Path('/tmp/heptatorch-shrink-source-transfer-%d.json'%i).read_bytes())
 assert a['truncated'] is False
 for f in a['files']:
  rel=Path(f['path']).relative_to(m['source_root']).as_posix();r=rows[rel];assert rel not in seen and f['eof'];seen.add(rel);raw=f['text'].encode()
  assert len(raw)==f['size']==r['bytes'] and sha(raw)==f['sha256']==r['sha256'];assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['git_blob_sha1']
  p=P/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
assert seen==set(rows) and len(rows)==86 and sum(x['bytes'] for x in rows.values())==1582450
O=Path('/tmp/heptatorch-shrink-source-git-publication-v1');O.mkdir();F=O/'files';F.mkdir();E='tools/current_runtime/shrink_activations_f32/evidence/native-v2-20261209'
for r in m['files']:
 p=F/r['repository_path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((P/r['path']).read_bytes())
(F/E/'complete-publication-manifest.json').write_bytes(index_raw)
Q=F/E/'root-portable-readback';Q.mkdir();restored=Path('/tmp/heptatorch-shrink-complete-source-restored-v1')
argv=[sys.executable,'-I','-S','-B',str(P/'readback_artifacts.py'),'--directory',str(P),'--expected-manifest-sha256',m['artifact_manifest_sha256'],'--output',str(restored)]
import time
t=time.monotonic();r=subprocess.run(argv,capture_output=True);(Q/'stdout').write_bytes(r.stdout);(Q/'stderr').write_bytes(r.stderr)
save(Q/'process.json',dict(argv=argv,exit_code=r.returncode,elapsed_seconds=time.monotonic()-t,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),actual_local_reader_process=True));assert r.returncode==0 and not r.stderr,r.stderr.decode()
rp=json.loads(r.stdout);assert len(rp['reports'])==m['restored_entities']==27 and sum(x['bytes'] for x in rp['reports'])==m['restored_bytes']==7721705
D=F/'tools/current_runtime/shrink_activations_f32';spec=importlib.util.spec_from_file_location('root_shrink_source_project',D/'project.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
assert sha((D/'project.py').read_bytes())=='36d38c101eac8598ac2573849a77dd5248c3e0721d02c04d0478df2566ee28c6'
contract=json.loads((D/'source-contract.json').read_bytes());assert sha((D/'source-contract.json').read_bytes())=='9cde30500493760d59d4a852f787187bf73ceeb140bf441c7e77279ee7dfa499'
for key in ['kernel_files','local_inputs']:
 for path,digest in contract[key].items():assert sha((D/path).read_bytes())==digest
parent=Path('/tmp/heptatorch-root-canonical972-restored-v1/actual-aggregate.hepta').read_bytes();kernels=b''.join((D/n).read_bytes() for n in q.KERNELS);candidate=q._construct(parent,kernels)
actual=(restored/'complete-aggregate.hepta').read_bytes();assert candidate==actual and sha(actual)==contract['candidate_sha256']=='3eaee2fc7653afa2b36b67a8cfd90c1b98d1324074dbadd8b05fc9966f9a4d54'
manifest=json.loads((restored/'complete-source-manifest.json').read_bytes());assert len(manifest['units'])==21
for unit in manifest['units']:
 raw=(restored/('complete-unit-'+unit['name'].replace('_','-')+'.hepta')).read_bytes();assert sha(raw)==unit['sha256']
projection=json.loads((restored/'complete-source-projection.json').read_bytes());assert projection['whole_source_inverse_verified'] and projection['unchanged_predecessor_functions']==967 and projection['source_sha256']==sha(actual)
physical=json.loads((restored/'complete-physical-two-cold-readback.json').read_bytes());assert physical['status']=='PASS_TWO_INDEPENDENT_978_COLD_BUILDS' and physical['native_tool_processes']==44 and physical['source_sha256']==sha(actual) and physical['complete_extension_projection']==projection and physical['complete_parent_source_ancestry']['whole_actual972_to_original800_source_chain_verified']
assert not physical['original_generic_admission_modified'] and not physical['numerical_qualification_transferred'] and len(physical['full_byte_comparisons'])==44
for rel,digest in [('complete-first-cold-build.json','14c1f807c61a33368c01f10eb1ca1dc0439078b3661d7d9374c7984e8468661d'),('complete-second-cold-build.json','9b619f852c76ab051c0efdefade031706e6af49c5be31d31cb7e60ef447e1622')]:
 raw=(restored/rel).read_bytes();assert sha(raw)==digest;b=json.loads(raw);assert b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==978 and b['units_planned']==21 and len(b['processes'])==22 and b['source_sha256']==sha(actual) and b['native_sha256']==physical['native_sha256'] and not b['objects_reused']
 for process in b['processes']:assert process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF']
derivation=json.loads((D/'project-derivation.json').read_bytes());s=(D/'project.py').read_text()
for c in reversed(derivation['edits']):assert s.count(c['after'])==c['count'];s=s.replace(c['after'],c['before'])
assert s.encode()==(D/'history/project-hard-activations-v4.py').read_bytes() and sha(s.encode())==derivation['original_sha256']
save(Q/'root-source-verification.json',dict(schema='heptatorch.root-complete-shrink-source-readback.v1',status='PASS_COMPLETE_SOURCE_PROJECTION_AND_ALL27_RESTORED_ENTITIES',source_sha256=sha(actual),native_sha256=physical['native_sha256'],functions=978,units=21,full_source_projection_reproduced=True,whole_source_inverse=True,project_template_whole_file_inverse=True,all_contract_local_input_bytes_verified=True,unchanged_original972_functions=967,complete_restored_entities=27,complete_restored_bytes=7721705,all21_stored_source_units_verified=True,two_cold_build_full_reports_verified=True,original44_process_records_preserved=True,full_original_physical_readback_report_preserved=True,physical_readback_report_sha256=sha((restored/'complete-physical-two-cold-readback.json').read_bytes()),original393_external_input_snapshots_not_included=True,objects_and_ELFs_not_included=True,native_or_Torch_executed_by_this_root_reader=False,numerical_qualification_claimed=False))
# Retain this exact local verification and preparation recipe.
(Q/'prepare_and_verify_publication.py').write_bytes(Path(__file__).read_bytes())
def row(p):
 b=p.read_bytes();return dict(path=p.relative_to(F).as_posix(),mode='100644',bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
allfiles=[row(p) for p in sorted(F.rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
indexpath='validation/publication-indexes/20261209-shrink-activations-native-source-and-two-cold.json';p=F/indexpath;p.parent.mkdir(parents=True,exist_ok=True)
save(p,dict(schema='heptatorch.selected-publication-index.v1',parent_commit=PARENT,scope=m['scope'],all_files=allfiles,files_count=len(allfiles),bytes=sum(x['bytes'] for x in allfiles),artifact_manifest_sha256=m['artifact_manifest_sha256'],restored_entities=27,restored_bytes=7721705,root_source_readback_sha256=sha((Q/'root-source-verification.json').read_bytes()),actual_root_portable_reader_exit_code=0,actual_root_whole_aggregate_projection_reproduced=True,numerical_qualification_claimed=False,full_native_raw_included=False,whole_pytorch_native_closed=0,whole_pytorch_derivatives_closed=0,whole_pytorch_system_contracts_closed=0,whole_goal_status='HOLD'))
allfiles.append(row(p));allfiles.sort(key=lambda x:x['path']);save(O/'local-files-manifest.json',dict(files=allfiles));groups=[];current=[]
for x in allfiles:
 e=dict(path=x['path'],mode='100644',type='blob',content=(F/x['path']).read_text())
 if current and len(json.dumps(current+[e],ensure_ascii=False).encode())>240000:groups.append(current);current=[]
 current.append(e)
if current:groups.append(current)
for i,g in enumerate(groups):save(O/f'content-group-{i:02d}.json',g)
meta=dict(directory=str(O),parent_commit=PARENT,files=len(allfiles),bytes=sum(x['bytes'] for x in allfiles),groups=len(groups),group_bytes=[(O/f'content-group-{i:02d}.json').stat().st_size for i in range(len(groups))],index_path=indexpath,index_sha256=sha(p.read_bytes()))
save(O/'prepared-metadata.json',meta);print(json.dumps(meta,sort_keys=True))
