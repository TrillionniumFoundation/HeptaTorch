from pathlib import Path,PurePosixPath
import base64,hashlib,io,json,lzma,subprocess,sys,tarfile,time
P=Path('/tmp/heptatorch-f64-final972-publication-v1');O=Path('/tmp/heptatorch-f64-final972-git-publication-v1');O.mkdir();F=O/'files';F.mkdir()
PARENT='856965a8e8e96f27687db27711d13d11f3ad0f30';E='tools/current_runtime/f64_tensor_exha_972/evidence/original279-final972-20261209'
sha=lambda b:hashlib.sha256(b).hexdigest();gitsha=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();save=lambda p,o:p.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
raw=(P/'ready-files-manifest.json').read_bytes();assert sha(raw)=='c3979e3f5e051d43c6509e5696528f70dd74cc7b56152d903b1ea94bbf3aa055';m=json.loads(raw);assert m['count']==len(m['files'])==147 and m['bytes']==7337909
seen=set()
for row in m['files']:
 rel=PurePosixPath(row['path']);assert not rel.is_absolute() and '..' not in rel.parts and str(rel) not in seen;seen.add(str(rel));p=Path(row['local_path']);b=p.read_bytes();assert p.is_file() and not p.is_symlink() and len(b)==row['bytes'] and sha(b)==row['sha256'] and gitsha(b)==row['sha'] and row['mode']=='100644';b.decode();q=F/str(rel);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
Q=F/E/'root-portable-readback';Q.mkdir();bundle=F/E
script=bundle/'read_selected_archive.py';assert sha(script.read_bytes())=='bebdd845ce1109abd4a313afbdb724b98a3e7f238ebc32022c0d0eb451de39fe'
argv=[sys.executable,'-I','-S','-B',str(script),str(bundle),'--output',str(Q/'readback.json')];t=time.monotonic();r=subprocess.run(argv,capture_output=True);(Q/'stdout').write_bytes(r.stdout);(Q/'stderr').write_bytes(r.stderr);save(Q/'process.json',dict(argv=argv,exit_code=r.returncode,elapsed_seconds=time.monotonic()-t,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),actual_local_reader_process=True));assert r.returncode==0 and not r.stderr,r.stderr.decode()
assert (Q/'readback.json').read_bytes()==(P/'portable-readback.json').read_bytes();report=json.loads((Q/'readback.json').read_bytes());assert report['selected_files']==519 and report['selected_bytes']==47125606 and report['recorded_native_rne_qualification']=='FAIL' and report['recorded_rne_deviations']==10260
# Restore all exact selected entities into independent files, without executing them.
index=json.loads((bundle/'archive.json').read_bytes());compressed=b''.join(base64.b64decode((bundle/x['path']).read_bytes(),validate=True) for x in index['parts']);assert len(compressed)==4729984 and sha(compressed)=='f971b1b7b857257684157aff3f5a98c074d48dbccf94b2733aaa967e310f577f'
decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256<<20);tar=decoder.decompress(compressed,max_length=index['tar_bytes']+1);assert decoder.eof and not decoder.unused_data and len(tar)==index['tar_bytes'] and sha(tar)==index['tar_sha256'];selection=json.loads((bundle/'selection.json').read_bytes());assert sha((bundle/'selection.json').read_bytes())==index['selection_sha256']
restored=Path('/tmp/heptatorch-f64-final972-complete-selected-restored-v1');restored.mkdir();restored_rows=[]
with tarfile.open(fileobj=io.BytesIO(tar),mode='r:') as tf:
 members=tf.getmembers();assert len(members)==520 and members[0].name=='selection.json' and tf.extractfile(members[0]).read()==(bundle/'selection.json').read_bytes()
 for i,row in enumerate(selection['entries']):
  member=members[i+1];assert member.isreg() and member.name=='entities/entry-%06d.bin'%i and member.size==row['bytes'] and member.mode==row['source_mode'];b=tf.extractfile(member).read();assert len(b)==row['bytes'] and sha(b)==row['sha256'] and gitsha(b)==row['git_blob_sha'];rel=PurePosixPath(row['path']);assert not rel.is_absolute() and '..' not in rel.parts;out=restored/str(rel);out.parent.mkdir(parents=True,exist_ok=True)
  with out.open('xb') as stream:stream.write(b)
  out.chmod(row['source_mode']);assert sha(out.read_bytes())==row['sha256'];restored_rows.append(dict(path=str(rel),bytes=len(b),sha256=sha(b),mode=oct(row['source_mode'])))
assert len(restored_rows)==519 and sum(x['bytes'] for x in restored_rows)==47125606
ci=json.loads((restored/'actual-run/ci.json').read_bytes());physical=json.loads((restored/'actual-run/physical-readback/readback.json').read_bytes());actual=json.loads((restored/'actual-run/qualification/result.json').read_bytes())
assert ci['functions']==972 and ci['objects']==21 and ci['frozen_inputs']==768 and ci['case_count']==279 and ci['elements']==620524 and ci['protocol_frames']==8684 and physical['complete_original_qualification_replayed'] and len(actual['cases'])==279
assert (restored/'actual-run/qualification/torch-outputs.bin').read_bytes()==(restored/'actual-run/qualification/native-outputs.bin').read_bytes();assert not (restored/'actual-run/qualification/strict-torch-mismatches.jsonl').read_bytes();assert len((restored/'actual-run/qualification/rne-deviations.jsonl').read_bytes().splitlines())==10260
save(Q/'complete-restored-files.json',dict(schema='heptatorch.root-restored-selected-files.v1',files=restored_rows,files_count=519,total_bytes=47125606,archived_source_executed=False,native_or_Torch_or_compiler_executed=False))
save(Q/'root-verification.json',dict(schema='heptatorch.root-f64-final972-publication-check.v1',status='PASS_ALL147_PUBLICATION_FILES_AND_ALL519_SELECTED_ENTITIES',all_original147_files_unchanged=True,original_publication_manifest_sha256='c3979e3f5e051d43c6509e5696528f70dd74cc7b56152d903b1ea94bbf3aa055',root_portable_readback_matches_agent_and_remote_exactly=True,root_portable_reader_sha256=sha(script.read_bytes()),root_portable_readback_sha256=sha((Q/'readback.json').read_bytes()),complete_selected_files=519,complete_selected_bytes=47125606,complete_selected_entities_physically_restored=True,all_selected_original_modes_preserved=True,full_Torch_and_native_output_streams_equal=True,complete_RNE10260_rows_retained=True,actual_CI_recorded_full_original_predicate_replay_PASS=True,root_did_not_rerun_numerical_or_physical_predicate_qualification=True,previous967_qualification_transferred=False,whole_goal_status='HOLD'))
(Q/'prepare_and_verify_publication.py').write_bytes(Path(__file__).read_bytes())
def frow(p):
 b=p.read_bytes();return dict(path=p.relative_to(F).as_posix(),mode='100644',bytes=len(b),sha256=sha(b),git_blob_sha1=gitsha(b))
allfiles=[frow(p) for p in sorted(F.rglob('*')) if p.is_file()];ip='validation/publication-indexes/20261209-f64-final972-original279-complete-selected.json';p=F/ip;p.parent.mkdir(parents=True,exist_ok=True)
save(p,dict(schema='heptatorch.selected-publication-index.v1',parent_commit=PARENT,all_files=allfiles,files_count=len(allfiles),bytes=sum(x['bytes'] for x in allfiles),scope='Actual frozen972 original279 strict-Torch qualification and complete original physical replay; entire selected519-entity lossless archive with all RNE failures preserved.',actual_source_sha256=ci['source_sha256'],actual_native_sha256=ci['native_sha256'],recorded_actual_matrix_cases=279,recorded_actual_elements=620524,recorded_actual_frames=8684,recorded_actual_strict_Torch_gate='PASS',recorded_independent_RNE_gate='FAIL',RNE_deviations=10260,root_actual_portable_reader_exit_code=0,root_complete_selected_files_restored=519,root_complete_selected_bytes_restored=47125606,complete_capture_included=False,complete_installed_wheel_included=False,complete_input_snapshots_included=False,root_additional_numerical_qualification_performed=False,previous967_qualification_transferred=False,whole_pytorch_native_closed=0,whole_pytorch_derivatives_closed=0,whole_pytorch_system_contracts_closed=0,whole_goal_status='HOLD'))
allfiles.append(frow(p));allfiles.sort(key=lambda x:x['path']);save(O/'local-files-manifest.json',dict(files=allfiles));groups=[];current=[]
for x in allfiles:
 e=dict(path=x['path'],mode='100644',type='blob',content=(F/x['path']).read_text())
 if current and len(json.dumps(current+[e],ensure_ascii=False).encode())>240000:groups.append(current);current=[]
 current.append(e)
if current:groups.append(current)
for i,g in enumerate(groups):save(O/f'content-group-{i:02d}.json',g)
sizes=[(O/f'content-group-{i:02d}.json').stat().st_size for i in range(len(groups))];assert max(sizes)<510000
meta=dict(directory=str(O),parent_commit=PARENT,files=len(allfiles),bytes=sum(x['bytes'] for x in allfiles),groups=len(groups),group_bytes=sizes,index_path=ip,index_sha256=sha(p.read_bytes()))
save(O/'prepared-metadata.json',meta);print(json.dumps(meta,sort_keys=True))
