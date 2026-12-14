import hashlib,json,os,tarfile
from pathlib import Path
root=Path('/tmp/heptatorch-fill-recovery');mr=root/'members';payload=(root/'clone-originals-manifest.json').read_bytes();assert hashlib.sha256(payload).hexdigest()=='d96bebdfa4ffba5104bbb301a7584d13256773d95e51fc6b4d7954e99db87ebf';cm=json.loads(payload);fm=json.loads((mr/'MANIFEST.json').read_bytes());archive=root/'clone1888-boolfix-native-cold.tar.xz'
with archive.open('xb')as out:
 for name in ['cold-part-0000.bin','cold-part-0001.bin']:
  with (root/name).open('rb')as f:
   for b in iter(lambda:f.read(1048576),b''):out.write(b)
assert archive.stat().st_size==15214964 and hashlib.sha256(archive.read_bytes()).hexdigest()=='ccf75c8b62393152337ae4736d84e920e54f1ccc46eeb6e6ddc1c588e6918394'
prefix='builds/clone1888-boolfix-cold2/';seen=set();recovered=[]
with tarfile.open(archive,'r|xz')as tar:
 for member in tar:
  assert member.isfile() and member.name not in seen and not Path(member.name).is_absolute() and '..'not in Path(member.name).parts;seen.add(member.name);f=tar.extractfile(member)
  if member.name=='artifact-manifest.json':assert f.read()==payload;continue
  e=cm['files'][member.name];assert member.mode==e['mode'] and member.size==e['bytes'];h=hashlib.sha256();count=0;dst=None;target=None
  if member.name.startswith(prefix):
   name='selected-build/'+member.name.removeprefix(prefix);assert fm['files'][name]=={k:e[k]for k in ('bytes','sha256','mode')};target=mr/name;target.parent.mkdir(parents=True,exist_ok=True);dst=target.open('wb')
  try:
   for b in iter(lambda:f.read(1048576),b''):
    h.update(b);count+=len(b)
    if dst:dst.write(b)
  finally:
   if dst:dst.close()
  assert count==e['bytes'] and h.hexdigest()==e['sha256']
  if target:os.chmod(target,e['mode']);recovered.append(dict(destination=name,source=member.name,**{k:e[k]for k in ('bytes','sha256','mode')}))
assert seen==set(cm['files'])|{'artifact-manifest.json'} and len(recovered)==153
for name,e in fm['files'].items():
 p=mr/name;h=hashlib.sha256();count=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);count+=len(b)
 assert count==e['bytes'] and h.hexdigest()==e['sha256'] and (p.stat().st_mode&0o7777)==e['mode'],name
report=dict(schema='heptatorch.clone-fill.exact-member-recovery.v1',status='PASS_ALL_1705_ORIGINAL_FILES_RESTORED_BYTE_IDENTICALLY',original_files=len(fm['files']),original_bytes=fm['original_bytes'],cold_archive_files_verified=len(cm['files']),cold_archive_sha256='ccf75c8b62393152337ae4736d84e920e54f1ccc46eeb6e6ddc1c588e6918394',cold_archive_manifest_sha256=hashlib.sha256(payload).hexdigest(),cold_archive_git_commit='7e9f15c11e841ec1a77900a787fc9a27ec1eefce',cold_recovered_files=recovered,all_full_bytes_sha256_and_modes_verified=True,original_execution_evidence_taken_from_retained_original_prefix=True,new_native_or_torch_executed=False,new_cold_build=False,full_original_archive_reproduced_yet=False)
(root/'member-recovery.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='cold_recovered_files'}),flush=True)
