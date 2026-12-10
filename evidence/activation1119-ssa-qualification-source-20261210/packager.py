#!/usr/bin/env python3
"""Freeze the completed SSA1119 PReLU/nan source bindings without touching active native dependencies."""
import hashlib,importlib.util,io,json,lzma,stat,sys,tarfile,traceback
from pathlib import Path
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');R=B/'HeptaTorch'
D=B/'activation1119-ssa-qualification';O=B/'publication-ssa1119-qualification-source-v1'
E='evidence/activation1119-ssa-qualification-source-20261210'
SCHEMA='heptatorch.ssa1119-qualification-source.cas.v1'
PINS={'prelu':('prelu_f32_qualification_final1119_ssa','6106f4ca9d422a95c6800add71145d1b09eaed1b2608d9718b64f66b8c9d6095','a24ec8d1b31086bdeae3c77114fe4c8fa3ea146144d759dd828f0fc21e111526'),
      'nan_to_num':('nan_to_num_f32_qualification_final1119_ssa','8c50be971e5627beeee2b35a1e5c298af8301e1c76eb9f2fc5bd1ec9fbe82bec','1ce746ac4b9aa1ea644f201aa11466256ff4f6d108fbebb3f1928015df9584a0')}
def sha(x):return hashlib.sha256(x).hexdigest()
def gitsha(x):return hashlib.sha1(b'blob '+str(len(x)).encode()+b'\0'+x).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path,pin=None):
 path=Path(path);s=path.lstat();assert path.resolve()==path and stat.S_ISREG(s.st_mode) and s.st_nlink==1
 raw=path.read_bytes();t=path.lstat()
 key=lambda a:(a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)
 assert key(s)==key(t) and (pin is None or sha(raw)==pin)
 return raw,stat.S_IMODE(s.st_mode)
def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(raw)
 path.chmod(mode)
def dump(path,value):save(path,data(value))
def main():
 assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert not sys.flags.optimize and 'torch' not in sys.modules and Path.cwd()==R
 O.mkdir(exist_ok=False)
 try:
  paths=set();source_paths=[];contracts={}
  for op,(folder,pin,report_pin) in PINS.items():
   root=R/'tools/current_runtime'/folder
   raw,_=read(root/'source-contract.json',pin);c=json.loads(raw);contracts[op]=c
   assert c['candidate_source_sha256']=='10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71'
   assert c['candidate_project_sha256']=='94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53'
   assert c['candidate_contract_sha256']=='1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a'
   assert c['candidate_functions']==1119 and c['native_executed'] is c['native_qualification_transferred'] is False
   assert c['whole_actual_source_inverse_verified'] is c['complete_cold_pair_still_required'] is True
   for name,digest in c['local_inputs'].items():read(root/name,digest);paths.add(root/name);source_paths.append(root/name)
   paths.add(root/'source-contract.json');source_paths.append(root/'source-contract.json')
   read(D/(op+'-source-binding-v1')/'report.json',report_pin)
  assert len(source_paths)==45
  for root in [D/'source-rebinding-v1',D/'prelu-source-binding-v1',D/'nan_to_num-source-binding-v1']:
   for path in root.rglob('*'):
    if path.is_dir():assert not path.is_symlink();continue
    read(path);paths.add(path)
  extra=[
   B/'prepare-byte-identical-1119-ssa-qualification-v1.py',
   B/'prepare-final1119-ssa-qualification-v1.py',B/'qualification-after-native1119-ssa-v1.py',
   B/'activation1119-qualification/failed-cold-dependencies-authoritative-v1.json',
   B/'restore-celu-source-evidence-v1.py',Path(__file__)]
  for path in extra:read(path);paths.add(path)
  copy_raw,_=read(D/'source-rebinding-v1/report.json','260d37efc2ed894cb6a9144b0b70677cff161d648803d94f5d0b18174f3a7926')
  copy_report=json.loads(copy_raw)
  for op,row in copy_report['packages'].items():
   assert row['changed_qualification_source_files']==[]
   for item in row['complete_local_inputs']:
    old=R/row['original_directory']/item['name'];new=R/row['derived_directory']/item['name']
    a,am=read(old,item['sha256']);b,bm=read(new,item['sha256'])
    assert a==b and am==bm==item['mode'] and len(a)==item['bytes']
  for name,proof in copy_report['controllers'].items():
   new,_=read(Path(proof['derived_path']),proof['derived_sha256']);original,_=read(Path(proof['original_path']),proof['original_sha256'])
   restored=new
   for edit in reversed(proof['edits']):
    before=edit['before'].encode();after=edit['after'].encode()
    for offset in reversed(edit['after_byte_offsets']):
     assert restored[offset:offset+len(after)]==after
     restored=restored[:offset]+before+restored[offset+len(after):]
   assert restored==original
  parent_raw,_=read(B/'restore-celu-source-evidence-v1.py','248232dbef8b9f4c33286b81e430e2c1a5a5dd981288e649419d2a4cec7b0b45')
  new=parent_raw;edits=[]
  for before,after in [
   (b'Restore a fully pinned CELU source/reference/model archive',b'Restore a fully pinned SSA1119 qualification source archive'),
   (b'heptatorch.celu-source-reference-model.cas.v1',SCHEMA.encode())]:
   assert new.count(before)==1;at=new.index(before);new=new[:at]+after+new[at+len(before):]
   edits.append(dict(before=before.decode(),after=after.decode(),after_byte_offset=at))
  inverse=new
  for edit in reversed(edits):
   before=edit['before'].encode();after=edit['after'].encode();at=edit['after_byte_offset']
   assert inverse[at:at+len(after)]==after
   inverse=inverse[:at]+before+inverse[at+len(after):]
  assert inverse==parent_raw
  restorer=B/'restore-ssa1119-qualification-source-v1.py';save(restorer,new)
  derivation_path=B/'restore-ssa1119-qualification-source-v1.derivation.json'
  dump(derivation_path,dict(original_sha256=sha(parent_raw),derived_sha256=sha(new),edits=edits,whole_original_bytes_recovered=True))
  paths.update([restorer,derivation_path])
  rows=[];objects={};original={}
  for path in sorted(paths):
   raw,mode=read(path);digest=sha(raw);name=str(path.relative_to(B))
   assert name not in original and (digest not in objects or objects[digest]==raw)
   original[name]=(path,raw,mode);objects[digest]=raw
   rows.append(dict(path=name,bytes=len(raw),mode=mode,sha256=digest))
  manifest=dict(schema=SCHEMA,files=rows,file_count=len(rows),original_bytes=sum(x['bytes'] for x in rows),
                unique_objects=len(objects),unique_bytes=sum(map(len,objects.values())),
                native_qualification_transferred=False)
  manifest_path=O/'complete-members.json';dump(manifest_path,manifest)
  manifest_raw=manifest_path.read_bytes()
  archive=O/'complete-source-bindings.tar.xz'
  with lzma.open(archive,'xb',preset=6,check=lzma.CHECK_CRC64) as stream:
   with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT) as tar:
    for name,raw in [('manifest.json',manifest_raw)]+[('objects/'+d,objects[d]) for d in sorted(objects)]:
     item=tarfile.TarInfo(name);item.size=len(raw);item.mode=0o400;item.uid=item.gid=item.mtime=0;item.uname=item.gname=''
     tar.addfile(item,io.BytesIO(raw))
  archive_raw=archive.read_bytes()
  spec=importlib.util.spec_from_file_location('ssa_qualification_transport_restorer',restorer)
  module=importlib.util.module_from_spec(spec);exec(compile(new,str(restorer),'exec',dont_inherit=True,optimize=0),module.__dict__)
  roundtrip=module.restore(archive,manifest_path,sha(archive_raw),sha(manifest_raw),O/'complete-roundtrip')
  for name,(path,raw,mode) in original.items():
   a,am=read(path,sha(raw));b,bm=read(O/'complete-roundtrip'/name,sha(raw));assert a==b==raw and am==bm==mode
  dump(O/'roundtrip-report.json',roundtrip)
  entries=[];files=[]
  def publish(path,raw,mode=0o644,binary=False):
   assert path not in {x['path'] for x in files}
   dest=O/'files'/path;save(dest,raw,mode)
   item=dict(path=path,mode='100755' if mode&0o111 else '100644',type='blob')
   if binary:item['sha']=gitsha(raw)
   else:item['content']=raw.decode()
   entries.append(item);files.append(dict(path=path,source_path=str(dest),bytes=len(raw),mode=item['mode'],
    physical_mode=mode,sha256=sha(raw),git_blob_sha1=gitsha(raw),binary=binary))
  for path in sorted(source_paths):
   raw,mode=read(path);publish(str(path.relative_to(R)),raw,mode)
  for root,scope in [(D/'source-rebinding-v1','copy-and-controller-inverses'),
                     (D/'prelu-source-binding-v1','prelu-source-binding'),
                     (D/'nan_to_num-source-binding-v1','nan-source-binding')]:
   for path in sorted(root.rglob('*')):
    if path.is_file() and path.stat().st_size<=100000:
     raw,mode=read(path);publish(E+'/'+scope+'/'+str(path.relative_to(root)),raw,mode)
  for path in extra[:4]:
   raw,mode=read(path);publish(E+'/controllers-and-old-failure/'+path.name,raw,mode)
  for name,path in [('complete-members.json',manifest_path),('restore.py',restorer),
                   ('restorer-derivation.json',derivation_path),('roundtrip-report.json',O/'roundtrip-report.json'),('packager.py',Path(__file__))]:
   raw,mode=read(path);publish(E+'/'+name,raw,mode)
  assert len(archive_raw)<9000000
  publish(E+'/complete-source-bindings.tar.xz',archive_raw,binary=True)
  summary=dict(status='PASS_BOTH_COMPLETE_SOURCE_BINDINGS_ONLY_NATIVE_PENDING',
   source_sha256=contracts['prelu']['candidate_source_sha256'],candidate_project_sha256=contracts['prelu']['candidate_project_sha256'],
   candidate_contract_sha256=contracts['prelu']['candidate_contract_sha256'],functions=1119,
   unique_cold_job='1a2615b1f54-10ced-552c',native_jobs=dict(prelu='1a261796c1b-10ced-5606',nan_to_num='1a261798025-10ced-5607'),
   all43_qualification_input_files_byte_identical=True,qualification_source_contracts={op:PINS[op][1] for op in PINS},
   prelu=dict(cases=11152,first_backwards=9767,refusals=57,lifecycles=103,real_resource_cases=2),
   nan_to_num=dict(cases=9872,first_backwards=4936,refusals=204,lifecycles=43,real_resource_cases=2),
   native_executed_by_packager=False,native_qualification_transferred=False,original_failures_preserved=True,
   archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),archive_manifest_sha256=sha(manifest_raw),
   complete_original_members=len(rows),complete_original_bytes=manifest['original_bytes'],whole_roundtrip_passed=True)
  publish(E+'/source-binding-summary.json',data(summary))
  readme="""# PReLU and nan_to_num source bindings for the SSA1119 candidate

Both complete source bindings passed with the original cases, numerical predicates, physical Owner checks, lifecycle/refusal/resource gates and pure readers unchanged. All 43 local input files are copied byte for byte; only the two generated source contracts bind the new candidate. The external controllers have complete byte-inverse proofs for their explicit candidate paths and hashes.

The new candidate has source 10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71, project 94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53, contract 1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a, and 1119 functions. The previously failed candidate and its failed native dependencies remain preserved. No result is transferred between candidate images.

PReLU retains all 11152 rows, 9767 first backwards, 57 refusals, 103 lifecycle cases and two real resource cases. nan_to_num retains all 9872 rows, 4936 first backwards, 204 refusals, 43 lifecycle cases and two real resource cases. Each complete producer and pure reader must still run after the unique new cold pair is authoritatively successful. A source binding is not native qualification.

The unique cold job is 1a2615b1f54-10ced-552c. The unique PReLU and nan_to_num dependencies are 1a261796c1b-10ced-5606 and 1a261798025-10ced-5607. They check the exact candidate, both physical cold-build identities, shared actual ELF, complete source inverse and authoritative terminal receipt. They hold no oracle lock while waiting; actual qualification uses the existing private35 Python and its matching strict-oracle.lock. These are snapshots of already started controllers, not a request to launch duplicates.

The immutable source directories retain their original README bytes. This evidence README and the new source contracts supply the new candidate identity. The original copy-stage report correctly says source binding was still required at that earlier stage; the two later binding reports and original authoritative terminal records prove its completion.

The complete-source-bindings.tar.xz is a new deterministic object container. complete-members.json preserves every original path, byte size, SHA256 and file mode. restore.py restores each path into a separate regular single-link file and refuses existing outputs, links, path escapes and mismatched content. Full member restoration, distinct inode, exact byte and mode checks passed. The complete large actual-source-inverse and recursive-input records are inside this archive; they are not reduced to short summaries.

All original error records remain intact. Native execution and pure qualification results remain pending; no full PyTorch rewrite is claimed.
"""
  publish(E+'/README.md',readme.encode())
  entries.sort(key=lambda x:x['path']);files.sort(key=lambda x:x['path'])
  dump(O/'manifest.json',dict(schema='heptatorch.ssa1119-qualification-publication.v1',files=files,file_count=len(files),
   bytes=sum(x['bytes'] for x in files),binary_files=[x for x in files if x['binary']],summary=summary))
  dump(O/'tree-entries.json',entries)
  dump(O/'report.json',dict(status='PASS_COMPLETE_SOURCE_ONLY_PUBLICATION_AND_FULL_MEMBER_ROUNDTRIP',
   files=len(files),manifest_sha256=sha((O/'manifest.json').read_bytes()),tree_entries_sha256=sha((O/'tree-entries.json').read_bytes()),
   archive_sha256=sha(archive_raw),archive_bytes=len(archive_raw),complete_original_members=len(rows),
   complete_original_bytes=manifest['original_bytes'],native_qualification_granted=False,github_tree_created=False))
  print((O/'report.json').read_text(),flush=True)
 except BaseException:
  dump(O/'failure.json',dict(status='FAIL_PACKAGE',traceback=traceback.format_exc(),native_execution=False))
  raise
if __name__=='__main__':main()
