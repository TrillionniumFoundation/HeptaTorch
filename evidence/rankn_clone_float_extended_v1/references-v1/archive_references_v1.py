#!/usr/bin/env python3
"""Stream and read back every complete original reference attempt without restoring or rerunning it."""
import hashlib, json, os, stat, tarfile
from pathlib import Path
ROOT=Path('/workspace/scratch/7806b6816f33'); HERE=Path('/tmp/heptatorch-float-extended1888')
REPO=ROOT/'HeptaTorch'; OUT=HERE/'reference-archive-v1'; OUT.mkdir(exist_ok=False)
def save(path,value):
 with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2)+'\n')
def state(s):
 return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mode=stat.S_IMODE(s.st_mode),links=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def record(path):
 before=path.lstat();assert stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink==1,str(path)
 digest=hashlib.sha256();git=hashlib.sha1(b'blob '+str(before.st_size).encode()+b'\0');count=0
 with path.open('rb') as f:
  while True:
   chunk=f.read(1<<20)
   if not chunk:break
   digest.update(chunk);git.update(chunk);count+=len(chunk)
 assert state(before)==state(path.lstat()) and count==before.st_size,str(path)
 return dict(path=str(path),bytes=count,sha256=digest.hexdigest(),git_blob_sha=git.hexdigest(),identity=state(before))
selected={}
for version in ('v1','v2','v3'):
 directory=ROOT/'builds'/('clone1888-float-extended-reference-'+version)
 for parent,dirs,names in os.walk(directory,followlinks=False):
  assert all(not (Path(parent)/name).is_symlink() for name in dirs)
  for name in names:
   path=Path(parent)/name;selected['attempts/'+version+'/'+str(path.relative_to(directory))]=path
for attempt in ('pin1','pin2'):
 directory=HERE/attempt
 for path in directory.rglob('*'):
  if path.is_file():selected['pin-attempts/'+attempt+'/'+str(path.relative_to(directory))]=path
for name in ('pin_reference.py','reference-pins.json','reports/reference-qualification.json'):
 selected['selected/'+name]=REPO/'tests/rankn_clone_float_extended_v1'/name
selected['selected/selection.json']=ROOT/'builds/clone1888-float-extended-reference-selected-v1/selection.json'
selected['archive_references_v1.py']=Path(__file__)
originals={name:record(path) for name,path in sorted(selected.items())}
manifest=dict(schema='heptatorch.clone-float-extended.reference-originals.v1',files=originals,file_count=len(originals),
 original_bytes=sum(row['bytes'] for row in originals.values()),all_attempts_preserved=True,v2_classification_outer_exit_unknown=True,
 native_qualification_included=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
manifest_path=OUT/'originals.json';save(manifest_path,manifest)
archive=OUT/'references.tar.xz'
with tarfile.open(archive,'x:xz',preset=3,dereference=True) as tar:
 for name,path in sorted(selected.items()):tar.add(path,arcname=name,recursive=False)
 tar.add(manifest_path,arcname='originals.json',recursive=False)
assert {name:record(path) for name,path in sorted(selected.items())}==originals,'all original files unchanged'
expected=dict(originals);expected['originals.json']=record(manifest_path);seen=set()
with tarfile.open(archive,'r|xz') as tar:
 for member in tar:
  assert member.isfile() and member.name in expected and member.name not in seen
  row=expected[member.name];assert member.size==row['bytes'] and member.mode==row['identity']['mode']
  digest=hashlib.sha256();count=0
  with tar.extractfile(member) as f:
   while True:
    chunk=f.read(1<<20)
    if not chunk:break
    digest.update(chunk);count+=len(chunk)
  assert count==row['bytes'] and digest.hexdigest()==row['sha256'],member.name
  seen.add(member.name)
assert seen==set(expected)
archive_record=record(archive);parts=[]
with archive.open('rb') as f:
 while True:
  chunk=f.read(8<<20)
  if not chunk:break
  path=OUT/('references.tar.xz.part%03d'%len(parts));path.open('xb').write(chunk);parts.append(record(path))
digest=hashlib.sha256();count=0
for row in parts:
 with Path(row['path']).open('rb') as f:
  while True:
   chunk=f.read(1<<20)
   if not chunk:break
   digest.update(chunk);count+=len(chunk)
assert count==archive_record['bytes'] and digest.hexdigest()==archive_record['sha256']
receipt=dict(schema='heptatorch.clone-float-extended.reference-archive.v1',status='PASS_COMPLETE_REFERENCE_ORIGINALS_ARCHIVE_READBACK',
 originals=record(manifest_path),archive=archive_record,parts=parts,original_file_count=len(originals),original_bytes=manifest['original_bytes'],
 tar_members_checked=len(seen),every_original_unchanged=True,every_archive_member_full_sha256_checked=True,
 complete_local_part_reconstruction=True,remote_download_readback_performed=False,native_executed_here=False,torch_executed_here=False,
 native_qualification_included=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
save(OUT/'receipt.json',receipt)
print(json.dumps({key:receipt[key] for key in ('status','original_file_count','original_bytes','tar_members_checked')}|
 dict(archive_bytes=archive_record['bytes'],archive_sha256=archive_record['sha256'],parts=len(parts)),sort_keys=True),flush=True)
