#!/usr/bin/env python3
"""Freeze the independently reviewed original RReLU word/RNG model and complete evidence."""
import base64,hashlib,importlib.util,io,json,lzma,stat,sys,tarfile,traceback
from pathlib import Path
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');R=B/'HeptaTorch'
D=B/'rrelu-native-draft-v1';V=B/'rrelu-independent-model-review-v1'
O=B/'publication-rrelu-math-reference-v2';E='evidence/rrelu-f32-math-and-rng-20261210'
SCHEMA='heptatorch.rrelu-math-reference.cas.v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def gitsha(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat();assert path.resolve()==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 assert key(a)==key(b)and(pin is None or sha(raw)==pin)
 return raw,stat.S_IMODE(a.st_mode)
def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(mode)
def dump(path,value):save(path,data(value))
def tree_paths(root):
 answer=[]
 for p in sorted(root.rglob('*')):
  assert not p.is_symlink()
  if p.is_dir():continue
  read(p);answer.append(p)
 return answer
def terminal_payload(wrapper):
 assert not wrapper.get('isError',False)
 return json.loads(wrapper['content'][0]['text'])
def main():
 assert sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert not sys.flags.optimize and 'torch'not in sys.modules and Path.cwd()==R
 O.mkdir(exist_ok=False)
 try:
  audit_raw,_=read(V/'results-v1/report.json','ff9fbed68b5efba1600585739f7f62828d9e0556a31415a5c59c202838fef12b')
  audit=json.loads(audit_raw);assert audit['blockers_found']==[]and audit['complete_inputs_unchanged']
  assert audit['status']=='PASS_INDEPENDENT_COMPLETE_FROZEN_RRELU_MODEL_EVIDENCE_READBACK_ONLY'
  assert audit['cases']==1826 and audit['functions']==1097 and audit['unchanged_parent_functions']==1083
  assert audit['new_math_rng_functions']==14 and audit['counts']==dict(backward_mismatches=0,backward_words=107766,
   complete_rng_states=1754,forward_layouts=1754,forward_mismatches=0,forward_words=107766,noise_mismatches=0,
   noise_words=54693,reference_refusals=72,rng_state_bytes=8868224,successful_cases=1754)
  assert audit['native_executed'] is audit['HIA_model_reexecuted'] is audit['Torch_executed'] is False
  read(D/'reference-execution-v1/report.json','add967018a16f2cfba990ee21c7264bab4a1c60c0aae9f193654aef890d9ba79')
  read(D/'math-model-v1/report.json','d0d51cafeb05bb81b625665ba7a424c1bf45fa8140f4669a43750b103180d93b')
  mfraw,_=read(V/'results-v1/complete-input-manifest.json','45cb95b81c287f3439e890e86c8fe623b12a98a5a02a6c14cd7c773d4cc26bae')
  source_manifest=json.loads(mfraw);assert len(source_manifest)==62
  paths=set();external=[]
  for name,row in source_manifest.items():
   raw,mode=read(name,row['sha256']);assert len(raw)==row['bytes']and mode==row['mode']
   if row['external_binary_not_archived']:
    assert name.endswith('/torch/lib/libtorch_cpu.so')and row['sha256']=='afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170'
    external.append(dict(path=name,bytes=len(raw),mode=mode,sha256=sha(raw),why='Exact externally installed locked oracle wheel; complete source and original observations are archived, no binary substitution.'))
   else:paths.add(Path(name))
  assert len(external)==1
  for root in [D/'reference-execution-v1',D/'math-model-v1',D/'math-source-v1',D/'rrelu-disassembly-v2',V]:
   paths.update(tree_paths(root))
  paths.update([Path(__file__),B/'restore-celu-source-evidence-v1.py',B/'package-rrelu-math-reference-v1.py',B/'publication-rrelu-math-reference-v1/failure.json',B/'publication-rrelu-math-reference-v1/complete-members.json',B/'publication-rrelu-math-reference-v1/failed-packager-authoritative-terminal.json',B/'package-rrelu-math-reference-v2.derivation.json'])
  assert all(p.is_relative_to(B)and 'complete-reference-execution-v1'not in p.parts for p in paths)
  receipts_raw,_=read(V/'original-authoritative-terminal-records.json');receipts=json.loads(receipts_raw)['records']
  for prefix,job,expected_size in [
   ('rrelu-original-reference','1a2618ce028-10ced-5698',4016),
   ('rrelu-original-cache-inspection','1a2618edf00-10ced-56aa',19207),
   ('rrelu-independent-audit','1a261b85753-10ced-57c8',1921)]:
   status=terminal_payload(receipts[prefix+'-status-latest'])
   assert status['job_id']==job and status['state']=='succeeded'and status['exit_code']==0 and status['output_complete']and status['output_durable']and not status['timed_out']
   keys=[prefix+'-read0',prefix+'-read1']if prefix.endswith('cache-inspection')else[prefix+'-read']
   chunks=[terminal_payload(receipts[k])for k in keys]
   stdout=b'';stderr=b''
   for c in chunks:
    assert c['job_id']==job and c['stdout']['offset']==len(stdout)
    chunk=bytes.fromhex(c['stdout']['bytes_hex']);assert chunk.decode()==c['stdout']['text']
    stdout+=chunk
    assert not c['stderr']['bytes_hex']and c['stderr']['size']==0 and c['stderr']['eof']
   assert chunks[-1]['stdout']['eof']and len(stdout)==expected_size==status['log_bytes']['stdout']['stored']
   for suffix,raw in [('stdout',stdout),('stderr',stderr),('status.json',data(status))]:
    out=O/'authoritative-logs'/(prefix+'.'+suffix);save(out,raw);paths.add(out)
  parent_raw,_=read(B/'restore-celu-source-evidence-v1.py','248232dbef8b9f4c33286b81e430e2c1a5a5dd981288e649419d2a4cec7b0b45')
  restored_code=parent_raw;edits=[]
  for before,after in [(b'Restore a fully pinned CELU source/reference/model archive',b'Restore a fully pinned RReLU math/reference archive'),
   (b'heptatorch.celu-source-reference-model.cas.v1',SCHEMA.encode())]:
   assert restored_code.count(before)==1
   at=restored_code.index(before);restored_code=restored_code[:at]+after+restored_code[at+len(before):]
   edits.append(dict(before=before.decode(),after=after.decode(),after_byte_offset=at))
  inverse=restored_code
  for edit in reversed(edits):
   before=edit['before'].encode();after=edit['after'].encode();at=edit['after_byte_offset']
   assert inverse[at:at+len(after)]==after;inverse=inverse[:at]+before+inverse[at+len(after):]
  assert inverse==parent_raw
  restorer=B/'restore-rrelu-math-reference-v1.py';assert read(restorer)[0]==restored_code
  derivation=B/'restore-rrelu-math-reference-v1.derivation.json'
  assert read(derivation)[0]==data(dict(original_sha256=sha(parent_raw),derived_sha256=sha(restored_code),edits=edits,whole_original_bytes_recovered=True))
  paths.update([restorer,derivation])
  rows=[];objects={};original={}
  for p in sorted(paths):
   raw,mode=read(p);name=str(p.relative_to(B));digest=sha(raw)
   assert name not in original and(digest not in objects or objects[digest]==raw)
   original[name]=(p,raw,mode);objects[digest]=raw;rows.append(dict(path=name,bytes=len(raw),mode=mode,sha256=digest))
  rows.sort(key=lambda row:row['path'])
  members=dict(schema=SCHEMA,files=rows,file_count=len(rows),original_bytes=sum(r['bytes']for r in rows),
   unique_objects=len(objects),unique_bytes=sum(map(len,objects.values())),external_locked_binary_dependencies=external,
   source_model_only=True,native_qualification_transferred=False)
  member_path=O/'complete-members.json';dump(member_path,members);member_raw=member_path.read_bytes()
  archive=O/'complete-math-reference.tar.xz'
  with lzma.open(archive,'xb',preset=6,check=lzma.CHECK_CRC64)as stream:
   with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT)as tar:
    for name,raw in [('manifest.json',member_raw)]+[('objects/'+h,objects[h])for h in sorted(objects)]:
     entry=tarfile.TarInfo(name);entry.size=len(raw);entry.mode=0o400;entry.uid=entry.gid=entry.mtime=0;entry.uname=entry.gname=''
     tar.addfile(entry,io.BytesIO(raw))
  archive_raw=archive.read_bytes()
  spec=importlib.util.spec_from_file_location('rrelu_original_evidence_restorer',restorer)
  module=importlib.util.module_from_spec(spec);exec(compile(restored_code,str(restorer),'exec',dont_inherit=True,optimize=0),module.__dict__)
  roundtrip=module.restore(archive,member_path,sha(archive_raw),sha(member_raw),O/'complete-roundtrip')
  for name,(p,raw,mode)in original.items():
   before,bmode=read(p,sha(raw));after,amode=read(O/'complete-roundtrip'/name,sha(raw));assert before==after==raw and bmode==amode==mode
  for row in external:read(row['path'],row['sha256'])
  dump(O/'roundtrip-report.json',roundtrip)
  entries=[];files=[]
  def publish(path,raw,mode=0o644,binary=False):
   assert path not in {f['path']for f in files}
   dest=O/'files'/path;save(dest,raw,mode)
   item=dict(path=path,type='blob',mode='100755'if mode&0o111 else'100644')
   if binary:item['sha']=gitsha(raw)
   else:item['content']=raw.decode('utf-8')
   entries.append(item);files.append(dict(path=path,source_path=str(dest),bytes=len(raw),mode=item['mode'],
    physical_mode=mode,sha256=sha(raw),git_blob_sha1=gitsha(raw),binary=binary))
  direct_names=['reference_cases.py','observe_reference.py','reference-input-contract.json','tensor_reference_helpers.py',
   'derive_math_rng.py','check_math_rng.py','rng03.hepta','DistributionsHelper.h','TransformationHelper.h',
   'pytorch-31a77fc-Activation-dispatch.cpp','pytorch-d0f2af8-Activation-dispatch.cpp',
   'target-DistributionsHelper.h','target-TransformationHelper.h','derivatives.yaml']
  for name in direct_names:
   raw,mode=read(D/name);publish(E+'/source/'+name,raw,mode)
  for root,subdir in [(D/'math-source-v1','source/math'),(D/'math-model-v1','original-model'),
   (D/'reference-execution-v1','original-reference'),(D/'rrelu-disassembly-v2','binary-source-audit'),
   (V/'results-v1','independent-review')]:
   for p in sorted(root.iterdir()):
    if p.is_file()and p.stat().st_size<=100000:
     raw,mode=read(p);publish(E+'/'+subdir+'/'+p.name,raw,mode)
  raw,mode=read(V/'review.py');publish(E+'/independent-review/review.py',raw,mode)
  raw,mode=read(V/'original-authoritative-terminal-records.json');publish(E+'/independent-review/original-authoritative-terminal-records.json',raw,mode)
  for p in sorted((O/'authoritative-logs').iterdir()):
   raw,mode=read(p);publish(E+'/authoritative-logs/'+p.name,raw,mode)
  raw,mode=read(B/'publication-github/ssa103-actual-github-receipts-and-rrelu-model-terminal.json',
   '775ac4e0e2cd6f2d080d2ec190fb264cc9f4706f662e569a9812c024bffc1281')
  publish(E+'/authoritative-logs/original-model-tool-terminal-and-source-publication.json',raw,mode)
  for name,p in [('complete-members.json',member_path),('restore.py',restorer),('restorer-derivation.json',derivation),
   ('roundtrip-report.json',O/'roundtrip-report.json'),('packager.py',Path(__file__))]:
   raw,mode=read(p);publish(E+'/'+name,raw,mode)
  part_rows=[]
  for index,start in enumerate(range(0,len(archive_raw),9000000)):
   chunk=archive_raw[start:start+9000000]
   path=E+'/complete-math-reference.tar.xz.part-'+str(index).zfill(4)
   publish(path,chunk,binary=True)
   part_rows.append(dict(index=index,path=path,offset=start,bytes=len(chunk),sha256=sha(chunk),git_blob_sha1=gitsha(chunk)))
   trans=O/'binary-transport-v1'/('part-'+str(index).zfill(4));trans.mkdir(parents=True,exist_ok=False)
   transport=[]
   for ci,at in enumerate(range(0,len(chunk),45000)):
    rawpart=chunk[at:at+45000];encoded=base64.b64encode(rawpart)
    filename='chunk-'+str(ci).zfill(4)+'.txt';save(trans/filename,encoded)
    transport.append(dict(index=ci,path=str(trans/filename),offset=at,bytes=len(rawpart),
     sha256=sha(rawpart),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
   index_data=dict(source_path=str(O/'files'/path),raw_bytes=len(chunk),sha256=sha(chunk),git_blob_sha1=gitsha(chunk),
    chunk_count=len(transport),chunks=transport)
   dump(trans/'index.json',index_data)
   part_rows[-1]['transport_index']=str(trans/'index.json')
   part_rows[-1]['transport_index_sha256']=sha((trans/'index.json').read_bytes())
  archive_index=dict(schema='heptatorch.rrelu-math-reference.parts.v1',archive_bytes=len(archive_raw),
   archive_sha256=sha(archive_raw),member_manifest_sha256=sha(member_raw),parts=part_rows,
   reconstruction='Concatenate the parts in index order. This is a new CAS container; original members are preserved by their exact path, size, mode and SHA256.')
  publish(E+'/archive-index.json',data(archive_index));dump(O/'archive-index.json',archive_index)
  scope=dict(status='PASS_ORIGINAL_RRELU_MATH_RNG_MODEL_AND_INDEPENDENT_FULL_EVIDENCE_REVIEW_ONLY',
   source_sha256='08171761f3281cb3027c222adc539430e624116c337d4832639bcdd4678937a8',
   model_functions=1097,unchanged_parent_functions=1083,new_math_rng_functions=14,
   original_reference_cases=1826,successful_cases=1754,reference_refusals=72,
   forward_words=107766,backward_words=107766,training_noise_words=54693,
   complete_model_rng_states=1754,rng_bytes_per_state=5056,complete_model_rng_state_bytes=8868224,
   original_reference_job='1a2618ce028-10ced-5698',original_model_job='1a261a276fe-10ced-572f',
   independent_review_job='1a261b85753-10ced-57c8',source_model_only=True,
   original_newer_complete_reference_577e_not_included=True,native_executed=False,
   full_owner_saved_lifecycle_qualified=False,actual_tensor_layout_qualified=False,
   exact_layout_and_refusal_scope=audit['qualification_scope'],
   actual_reference_oracle_commit='d0f2af8',target_source_commit='31a77fc',
   target_oracle_equality_scope='Only the six complete recorded RReLU and CPU distribution source files',
   global_target_oracle_equivalence_claimed=False,full_pytorch_rewrite_complete=False,
   complete_original_files=len(rows),complete_original_bytes=members['original_bytes'],
   unique_cas_objects=len(objects),unique_cas_bytes=members['unique_bytes'],
   archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),archive_parts=len(part_rows),
   member_manifest_sha256=sha(member_raw),complete_original_member_roundtrip_passed=True,
   external_locked_binary_dependencies=external)
  publish(E+'/scope-and-results.json',data(scope))
  readme="""# RReLU arithmetic and RNG: complete original model evidence

The original 1,826-case reference and integer HIA word/RNG model completed successfully. An independent read-only audit consumed every stored case, checked the exact interpreter and source bodies, recovered the four original RNG functions byte for byte, and matched all 3,733 machine-code bytes of the recorded CPU function against the pinned oracle library.

The model contains 1,097 HIA functions: the exact unchanged 1,083-function parent plus 14 arithmetic/RNG helpers. This is a source-model result. It is not a count of completed PyTorch APIs and does not qualify a native RReLU Tensor implementation.

## Exact results and limits

The original population is 1,754 successful cases and 72 refused parameter cases. All 107,766 forward words, 107,766 backward words and 54,693 generated training-noise words match the fixed reference. The full 5,056-byte RNG state matches for every successful case: 1,754 states and 8,868,224 state bytes, including the complete normal-cache tail. The original checker also verifies unchanged model RNG state on refusals; those 72 saved model rows contain only errors and differences, so the later independent reader does not claim to reconstruct omitted refusal-state bytes.

The original model runs actual HIA iteration-phase helpers and word arithmetic using the frozen interpreter. It does not replace arithmetic or RNG calls with host floating-point or library math. The 1,754 layout checks compare recorded forward C strides against their formula. Tensor allocation, physical output descriptors, direct-gradient metadata, leaf accumulation, repeated backward, SavedTensor lifecycle, full Owner rollback and actual memory exhaustion are not qualified by this word model. Reference observations of those fields remain preserved as data; they are not promoted to model or native coverage.

The reference uses the existing strict pinned oracle configuration, including AVX2, one CPU thread and MKLDNN disabled. All original provenance and complete before/after custody records are included. The six recorded full RReLU/distribution source files are identical between the oracle and requested target commits. This does not assert global equivalence between those commits.

The CPU source audit retains the complete symbol table, original disassembly and exact machine-code comparison. The training slope path uses separate binary64 subtraction, multiplication and addition, followed by one narrowing to F32. No fused multiply-add appears in the complete recorded function. The externally installed locked libtorch_cpu.so remains an explicitly declared dependency, with complete hash and size; the 440,280,512-byte library is not duplicated in this source archive.

## Complete original files and recovery

complete-members.json enumerates every original relative path, size, exact mode and SHA256. All reference observations, all model comparisons, original source captures, complete RNG states, full symbol table, full interpreter and parent aggregate, and authoritative process logs are inside the new deterministic CAS archive. Identical file bytes are stored once inside the container, while restoration creates a separate regular single-link file for every original path.

Concatenate the complete-math-reference.tar.xz.part-NNNN files in their declared order and verify the archive and manifest hashes in archive-index.json. Run restore.py with --archive, --manifest, --expected-archive-sha256, --expected-manifest-sha256, --output and --report. The output directory must not exist. The restorer rejects links, existing outputs, path escapes, extra or omitted members and hash/mode/size mismatches. The complete member roundtrip passed with distinct restored inodes and all original bytes and modes unchanged.

This package preserves the original reference job 1a2618ce028-10ced-5698, original model job 1a261a276fe-10ced-572f and independent audit job 1a261b85753-10ced-57c8. The later expanded reference run is outside this package. No new reference, model or native numerical execution was performed by packaging, and no result is transferred to another candidate.
"""
  publish(E+'/README.md',readme.encode())
  entries.sort(key=lambda x:x['path']);files.sort(key=lambda x:x['path'])
  dump(O/'manifest.json',dict(schema='heptatorch.rrelu-math-reference-publication.v1',files=files,
   file_count=len(files),bytes=sum(x['bytes']for x in files),binary_files=[x for x in files if x['binary']],summary=scope))
  dump(O/'tree-entries.json',entries)
  report=dict(status='PASS_COMPLETE_ORIGINAL_RRELU_MATH_REFERENCE_ARCHIVE_AND_MEMBER_ROUNDTRIP',
   files=len(files),manifest_sha256=sha((O/'manifest.json').read_bytes()),
   tree_entries_sha256=sha((O/'tree-entries.json').read_bytes()),archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),
   archive_parts=len(part_rows),complete_original_files=len(rows),complete_original_bytes=members['original_bytes'],
   unique_cas_objects=len(objects),unique_cas_bytes=members['unique_bytes'],
   member_manifest_sha256=sha(member_raw),roundtrip_report_sha256=sha((O/'roundtrip-report.json').read_bytes()),
   independent_review_sha256=sha(audit_raw),native_qualification_granted=False,github_tree_created=False)
  dump(O/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  dump(O/'failure.json',dict(status='FAIL_PACKAGE',traceback=traceback.format_exc(),native_execution=False))
  raise
if __name__=='__main__':main()
