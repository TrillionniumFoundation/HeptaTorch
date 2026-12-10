#!/usr/bin/env python3
"""Package complete GELU original evidence with a verified deduplicated container."""
import copy,hashlib,importlib.util,io,json,lzma,math,os,stat,sys,tarfile,traceback
from pathlib import Path
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
R=B/'HeptaTorch'
OUT=B/'publication-gelu-complete-source-v1'
EVIDENCE='evidence/gelu-source-model-and-qualification-20261210'
SCHEMA='heptatorch.gelu-source-reference-model.cas.v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def gitsha(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path,pin=None):
 path=Path(path);before=path.lstat()
 assert path.resolve()==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1
 raw=path.read_bytes();after=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 assert key(before)==key(after) and (pin is None or sha(raw)==pin)
 return raw,stat.S_IMODE(before.st_mode)
def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as stream:stream.write(raw)
 path.chmod(mode)
def dump(path,value):save(path,data(value))
def main():
 assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 assert 'torch' not in sys.modules and Path.cwd()==R
 OUT.mkdir(exist_ok=False)
 save(OUT/'executed-packager.py',Path(__file__).read_bytes())
 try:
  review,review_mode=read(B/'gelu-independent-complete-review-v1/report.json','9c73fe4394c98faa310b68b9b9c0da18379557de80d8c7ce0caba0e64d141ac1')
  assert json.loads(review)['status']=='PASS_INDEPENDENT_COMPLETE_GELU_SOURCE_AND_RECORD_REVIEW_ONLY'
  previous=B/'restore-celu-source-evidence-v1.py'
  previous_raw,_=read(previous,'248232dbef8b9f4c33286b81e430e2c1a5a5dd981288e649419d2a4cec7b0b45')
  restored=previous_raw;edits=[]
  for before,after in [
   (b'Restore a fully pinned CELU source/reference/model archive',b'Restore a fully pinned GELU source/reference/model archive'),
   (b'heptatorch.celu-source-reference-model.cas.v1',SCHEMA.encode())]:
   assert restored.count(before)==1
   offset=restored.index(before)
   restored=restored[:offset]+after+restored[offset+len(before):]
   edits.append(dict(before=before.decode(),after=after.decode(),after_byte_offset=offset))
  inverse=restored
  for row in reversed(edits):
   at=row['after_byte_offset'];after=row['after'].encode();before=row['before'].encode()
   assert inverse[at:at+len(after)]==after
   inverse=inverse[:at]+before+inverse[at+len(after):]
  assert inverse==previous_raw
  restorer=B/'restore-gelu-source-evidence-v1.py'
  save(restorer,restored)
  derivation=dict(original_path=str(previous),original_sha256=sha(previous_raw),original_bytes=len(previous_raw),
   derived_path=str(restorer),derived_sha256=sha(restored),derived_bytes=len(restored),edits=edits,
   whole_original_bytes_recovered=True,all_restoration_safety_and_byte_checks_unchanged=True)
  derivation_path=B/'restore-gelu-source-evidence-v1.derivation.json'
  dump(derivation_path,derivation)
  roots=[
   B/'gelu-native-draft-v1',B/'gelu-component-preflight-v1',
   B/'gelu-reference-backend-audit-v1',B/'gelu-reference-backend-audit-v2',
   B/'gelu-independent-complete-review-v1',B/'gelu-evidence-authoritative-records-v1',
   B/'gelu-qualification-preflight-v1',B/'gelu-qualification-preflight-v2',
   R/'tools/current_runtime/gelu_f32',R/'tools/current_runtime/gelu_f32_qualification_draft_v1',
   R/'tools/current_runtime/gelu_f32_qualification_v1',R/'tools/current_runtime/gelu_f32_qualification_v2']
  paths=set()
  root_counts={}
  for root in roots:
   assert root.is_dir() and root.resolve()==root
   group=[]
   for path in sorted(root.rglob('*')):
    if path.is_dir():assert not path.is_symlink();continue
    raw,mode=read(path);group.append(path);paths.add(path)
   root_counts[str(root)]=dict(files=len(group),bytes=sum(p.stat().st_size for p in group))
  for path in [
   B/'audit-gelu-fixed-backend-v1.py',B/'audit-gelu-fixed-backend-v2.py',
   B/'audit-gelu-fixed-backend-v2-derivation.json',
   B/'review-gelu-complete-source-and-records-v1.py',
   B/'nan-to-num-source-model-recovered-v2/phase_model.py',
   previous,restorer,derivation_path,Path(__file__)]:
   read(path);paths.add(path)
  objects={};rows=[];path_sources={}
  for path in sorted(paths):
   raw,mode=read(path);relative=str(path.relative_to(B));digest=sha(raw)
   assert relative not in path_sources and not relative.startswith('/') and '..' not in Path(relative).parts
   assert digest not in objects or objects[digest]==raw
   objects[digest]=raw
   rows.append(dict(path=relative,bytes=len(raw),mode=mode,sha256=digest))
   path_sources[relative]=path
  rows.sort(key=lambda row:row['path'])
  manifest=dict(schema=SCHEMA,files=rows,file_count=len(rows),original_bytes=sum(row['bytes'] for row in rows),
   unique_objects=len(objects),unique_bytes=sum(len(raw) for raw in objects.values()),
   native_qualification_transferred=False,all_original_failures_preserved=True,
   independent_regular_file_restore_required=True)
  manifest_raw=data(manifest)
  manifest_path=OUT/'complete-evidence-manifest.json'
  save(manifest_path,manifest_raw)
  archive_path=OUT/'complete-evidence.tar.xz'
  with lzma.open(archive_path,'xb',preset=6,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64) as compressed:
   with tarfile.open(fileobj=compressed,mode='w',format=tarfile.USTAR_FORMAT) as archive:
    for name,raw in [('manifest.json',manifest_raw)]+[('objects/'+digest,objects[digest]) for digest in sorted(objects)]:
     member=tarfile.TarInfo(name);member.size=len(raw);member.mode=0o400;member.mtime=0;member.uid=member.gid=0
     member.uname=member.gname='';archive.addfile(member,io.BytesIO(raw))
  archive_path.chmod(0o644)
  archive_raw=archive_path.read_bytes();archive_sha=sha(archive_raw)
  spec=importlib.util.spec_from_file_location('gelu_complete_archive_restorer',restorer)
  module=importlib.util.module_from_spec(spec)
  exec(compile(restored,str(restorer),'exec',dont_inherit=True,optimize=0),module.__dict__)
  roundtrip=module.restore(archive_path,manifest_path,archive_sha,sha(manifest_raw),OUT/'complete-roundtrip')
  refusals=[]
  for label,mutation in [
   ('absolute-member-path',lambda m:m['files'][0].update(path='/escaped')),
   ('parent-traversal-member',lambda m:m['files'][0].update(path='../escaped')),
   ('duplicate-member',lambda m:m['files'][1].update(path=m['files'][0]['path'])),
   ('special-mode',lambda m:m['files'][0].update(mode=0o4644)),
   ('invalid-object-digest',lambda m:m['files'][0].update(sha256='g'*64)),
   ('wrong-original-byte-total',lambda m:m.update(original_bytes=m['original_bytes']+1))]:
   damaged=copy.deepcopy(manifest);mutation(damaged)
   try:module.validate_manifest(data(damaged))
   except (ValueError,KeyError):refusals.append(label)
   else:raise AssertionError('invalid container manifest admitted: '+label)
  try:module.restore(archive_path,manifest_path,archive_sha,sha(manifest_raw),OUT/'complete-roundtrip')
  except ValueError:refusals.append('existing-output-not-overwritten')
  else:raise AssertionError('existing restoration overwritten')
  try:module.restore(archive_path,manifest_path,'0'*64,sha(manifest_raw),OUT/'bad-hash-must-not-exist')
  except ValueError:refusals.append('wrong-whole-container-digest')
  else:raise AssertionError('wrong archive digest admitted')
  assert not (OUT/'bad-hash-must-not-exist').exists() and len(refusals)==8
  roundtrip.update(actual_refusals=refusals,whole_parent_restorer_inverse_sha256=sha(data(derivation)))
  for row in rows:
   raw,mode=read(path_sources[row['path']],row['sha256'])
   recovered,recovered_mode=read(OUT/'complete-roundtrip'/row['path'],row['sha256'])
   assert raw==recovered and mode==recovered_mode==row['mode'] and len(raw)==row['bytes']
  dump(OUT/'roundtrip-report.json',roundtrip)
  entries=[];files=[];binary=[]
  def publish(path,raw,mode=0o644,binary_value=False):
   assert path not in {x['path'] for x in files}
   destination=OUT/'files'/path
   save(destination,raw,mode)
   entry=dict(path=path,mode='100755' if mode&0o111 else '100644',type='blob')
   digest=gitsha(raw)
   if binary_value:
    entry['sha']=digest;binary.append(dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=digest))
   else:entry['content']=raw.decode('utf-8')
   entries.append(entry)
   files.append(dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=digest,mode=entry['mode'],
    physical_mode=mode,source_path=str(destination),binary=binary_value))
  component=R/'tools/current_runtime/gelu_f32'
  component_contract=json.loads(read(component/'source-contract.json')[0])
  component_names=set(component_contract['kernel_files'])|set(component_contract['local_inputs'])|{'source-contract.json','README.md','NOTICE.md'}
  assert len(component_names)==38
  for name in sorted(component_names):
   raw,mode=read(component/name)
   publish(str((component/name).relative_to(R)),raw,mode)
  for name in ('gelu_f32_qualification_draft_v1','gelu_f32_qualification_v1','gelu_f32_qualification_v2'):
   folder=R/'tools/current_runtime'/name
   selected=[path for path in sorted(folder.iterdir()) if path.is_file() and not path.name.startswith('.')]
   expected={'gelu_f32_qualification_draft_v1':8,'gelu_f32_qualification_v1':21,'gelu_f32_qualification_v2':22}[name]
   assert len(selected)==expected,(name,len(selected),expected)
   for path in selected:
    raw,mode=read(path);publish(str(path.relative_to(R)),raw,mode)
  small={
   'independent-review.json':B/'gelu-independent-complete-review-v1/report.json',
   'all-19-math-body-identities.json':B/'gelu-independent-complete-review-v1/all-19-math-body-identities.json',
   'model-v1-failure-report.json':B/'gelu-native-draft-v1/math-model-v1/report.json',
   'model-v2-report.json':B/'gelu-native-draft-v1/math-model-v2/report.json',
   'backend-label-correction.json':B/'gelu-reference-backend-audit-v2/backend-label-correction.json',
   'backend-source-audit.json':B/'gelu-reference-backend-audit-v2/report.json',
   'original-reference-report.json':B/'gelu-native-draft-v1/reference-execution-v1/report.json',
   'complete-reference-report.json':B/'gelu-native-draft-v1/complete-reference-execution-v1/report.json',
   'component-preflight-report.json':B/'gelu-component-preflight-v1/report.json',
   'qualification-v1-failure.json':B/'gelu-qualification-preflight-v1/failure.json',
   'qualification-v2-source-report.json':B/'gelu-qualification-preflight-v2/report.json',
   'qualification-v2-source-controls.json':B/'gelu-qualification-preflight-v2/source-controls.json',
   'archive-manifest.json':manifest_path,
   'roundtrip-report.json':OUT/'roundtrip-report.json',
   'restore.py':restorer,
   'restorer-derivation.json':derivation_path,
   'packager.py':Path(__file__)}
  for name,path in sorted(small.items()):
   raw,mode=read(path);publish(EVIDENCE+'/'+name,raw,mode)
  for path in sorted((B/'gelu-evidence-authoritative-records-v1').iterdir()):
   if path.suffix=='.json':
    raw,mode=read(path);publish(EVIDENCE+'/authoritative/'+path.name,raw,mode)
  pieces=[]
  width=9000000
  for index,offset in enumerate(range(0,len(archive_raw),width)):
   raw=archive_raw[offset:offset+width]
   name=EVIDENCE+'/complete-evidence.tar.xz.part-%04d'%index
   publish(name,raw,0o644,True)
   pieces.append(dict(path=name,offset=offset,bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitsha(raw)))
  index=dict(schema='heptatorch.gelu-complete-evidence.parts.v1',
   container_format='xz-compressed deterministic USTAR with manifest and complete content objects',
   archive_bytes=len(archive_raw),archive_sha256=archive_sha,manifest_sha256=sha(manifest_raw),
   original_files=len(rows),original_bytes=manifest['original_bytes'],unique_objects=len(objects),
   unique_bytes=manifest['unique_bytes'],parts=pieces,all_member_roundtrip_passed=True,
   original_archive_bytes_reused=False,new_container_identity_explicit=True,
   github_binary_upload_complete=False,native_qualification_transferred=False)
  publish(EVIDENCE+'/archive-index.json',data(index))
  readme=(
   '# Complete GELU source, model, reference and qualification-source evidence\\n\\n'
   'This package preserves the original failed v1 mathematical model, the complete successful v2 model, '
   'all original 5442 strict reference observations, the independently frozen complete reference, '
   'all 36 sealed component source roles plus the README/NOTICE, both qualification source attempts, '
   'the independent review and every original authoritative terminal record. No native GELU qualification is claimed.\\n\\n'
   'The archive contains %d complete original regular files (%d bytes), stored as %d complete content objects '
   '(%d bytes) in a new %d-byte XZ container. Every original path, size, SHA256 and mode is in archive-manifest.json. '
   'A full restoration and byte comparison passed for every member; equal-content paths are distinct regular '
   'single-link files with different inodes. The new container SHA256 is %s.\\n\\n'
   'The original model v1 reports 24516 core GELU word mismatches, plus 2518 auxiliary primitive mismatches. '
   'V2 rechecks all 5430 successful rows, 97004 core raw F32 words and 10860 layouts with zero core differences. '
   'Its 19032 standalone MKL VML primitive diagnostics remain intact. The original shape-only counter of 71 '
   'oneDNN-eligible cases remains in the original report; backend-label-correction.json records that the strict '
   'initializer actually sets MKLDNN false. This correction is source evidence, not a new dispatch trace.\\n\\n'
   'The complete reference re-observes all original successful fields, 5430 first and 5430 repeat backwards, '
   '86 lifecycle cases and four resource reference cases; 12 original invalid-approximation cases and 22 '
   'explicit non-F32 boundary specifications are retained. Both reference executions preserve all 11 '
   'provenance checks and all 12567 installed members before/after.\\n\\n'
   'Qualification v1 failed its complete source inverse because a fetched template omitted one final LF. '
   'V2 changes only the declared framework derivation and its input contract; all runtime gate, producer, '
   'reader and reference bytes remain unchanged. V2 passed 357 source negative controls, 16 full framework '
   'inverses with 48 actual tamper refusals, and complete 1106-to-800 source admission. Native execution, '
   'two cold builds and complete producer/pure qualification remain pending.\\n\\n'
   'Reassemble the numbered archive parts in exact index order into complete-evidence.tar.xz. '
   'Check every part and the entire container against archive-index.json. Then run the included restore.py '
   'with --archive, --manifest archive-manifest.json, --expected-archive-sha256, '
   '--expected-manifest-sha256, --output (a new directory under an existing parent), and --report. '
   'The restorer refuses paths outside that directory, links, undeclared/duplicate members, incorrect '
   'hashes or modes, and an existing output. The restored original paths are relative to the captured '
   'execution BASE; source evidence may refer to the original absolute runtime paths.\\n\\n'
   'Complete upstream original copyrights and license notices remain in the component source files; '
   'the CORE-MATH notices, LGPL-2.1-or-later expf/table notices and full COPYING.LIB, and SLEEF/PyTorch '
   'sources are preserved. The component NOTICE.md describes their provenance. No source, mathematical '
   'model or reference-only result is transferred to a native executable or presented as a full PyTorch rewrite.\\n'
  )%(len(rows),manifest['original_bytes'],len(objects),manifest['unique_bytes'],len(archive_raw),archive_sha)
  # Use actual newlines, not literal display escapes.
  readme=readme.replace('\\n','\n')
  publish(EVIDENCE+'/README.md',readme.encode())
  entries.sort(key=lambda row:row['path']);files.sort(key=lambda row:row['path'])
  publication=dict(schema='heptatorch.gelu-complete-source-publication.v1',files=files,file_count=len(files),
   bytes=sum(row['bytes'] for row in files),binary_files=binary,
   source_sha256=SOURCE if 'SOURCE' in globals() else '5cd5f4b31514b786a8ad1ef92bb0c2eab5eeede167741fb47e375dfe4809b7e0',
   complete_original_members=len(rows),complete_original_bytes=manifest['original_bytes'],
   archive_sha256=archive_sha,archive_bytes=len(archive_raw),root_counts=root_counts,
   component_sealed_roles=36,component_documentation_files=2,reference_draft_source_files=8,
   qualification_v1_source_files=21,qualification_v2_source_files=22,
   all_complete_roundtrip_checks_passed=True,native_executed=False,Torch_executed_by_packager=False,
   github_tree_created=False,github_ref_changed=False,binary_blob_uploads_pending=True)
  dump(OUT/'manifest.json',publication);dump(OUT/'tree-entries.json',entries)
  dump(OUT/'report.json',dict(status='PASS_COMPLETE_GELU_EVIDENCE_CAS_AND_ALL_MEMBER_ROUNDTRIP_ONLY',
   manifest_sha256=sha((OUT/'manifest.json').read_bytes()),entries_sha256=sha((OUT/'tree-entries.json').read_bytes()),
   entries=len(entries),binary_parts=len(binary),archive_bytes=len(archive_raw),archive_sha256=archive_sha,
   complete_original_members=len(rows),complete_original_bytes=manifest['original_bytes'],
   roundtrip_sha256=sha((OUT/'roundtrip-report.json').read_bytes()),native_executed=False,publication_pending=True))
  print((OUT/'report.json').read_text(),flush=True)
 except BaseException:
  dump(OUT/'failure.json',dict(status='FAIL_PACKAGING',traceback=traceback.format_exc(),native_executed=False))
  raise
if __name__=='__main__':main()
