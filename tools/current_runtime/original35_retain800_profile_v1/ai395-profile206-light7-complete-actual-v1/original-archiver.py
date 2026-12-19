import hashlib
import json
from pathlib import Path
import stat
import tarfile
import sys

OUT=Path('/tmp/HeptaTorch-original35-ai395-current-source-and-records-v1')
A=Path('/tmp/HeptaTorch-original35-retain800-ai395-profile-admission-v1')
E=Path('/tmp/HeptaTorch-original35-retain800-ai395-original206-v4')
L=Path('/tmp/HeptaTorch-original35-retain800-ai395-light7-v1')
C=E/'actual-v1/prepared/candidate'
F=Path('/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first/runtime.hepta')

def info(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()
 h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(s.st_size).encode()+b'\0')
 with p.open('rb')as f:
  while b:=f.read(1048576):h.update(b);g.update(b)
 t=p.lstat();assert(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 return dict(bytes=s.st_size,sha256=h.hexdigest(),git_blob=g.hexdigest(),mode=stat.S_IMODE(s.st_mode),source_identity=[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns])

def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 OUT.mkdir(exist_ok=False);selected={};omitted=[]
 for label,root,skip in [('profile',A,['repository']),('original206',E,['actual-v1/prepared/candidate']),('light7',L,[])]:
  for p in sorted(root.rglob('*')):
   if p.is_dir():continue
   rel=p.relative_to(root).as_posix()
   if any(rel==prefix or rel.startswith(prefix+'/')for prefix in skip):continue
   assert '.git'not in p.relative_to(root).parts
   selected[label+'/'+rel]=p
  omitted.extend(dict(group=label,path=str(root/prefix),scope='separate complete source tree; generated source domain selected below')for prefix in skip)
 cfg=json.loads((C/'tools/current_runtime/successor_admission/run-config.json').read_bytes())
 inv=json.loads((C/'tools/current_runtime/successor_admission/original-inputs.json').read_bytes())
 names=set(inv['original_files'])|set(cfg['additional_original_inputs'])|set(cfg['helper_inputs'])
 for p in(C/'tools/current_runtime/successor_admission').iterdir():
  if p.is_file():names.add(p.relative_to(C).as_posix())
 assert len(inv['original_files'])==205 and len(cfg['additional_original_inputs'])==1
 for rel in sorted(names):selected['candidate-generated-original-domain/'+rel]=C/rel
 assert F.exists();selected['actual-retained-source/runtime.hepta']=F
 records=[dict(path=rel,original_path=str(p),**info(p))for rel,p in sorted(selected.items())]
 for size,digest in [(2036689,'4c9d86f77b5fcd15ca445ff023852cf505e58e20c672f3816367cc172f0afcf6'),(2140010,'455d664fccda90867e8910354158755b05c74b08d28ab8db8169ab6392dbfd89'),(11423800,'8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2')]:
  assert any((r['bytes'],r['sha256'])==(size,digest)for r in records),digest
 archive=OUT/'complete-records.tar.xz'
 with tarfile.open(archive,'x:xz',preset=6)as tar:
  for r in records:
   p=selected[r['path']];t=tarfile.TarInfo(r['path']);t.size=r['bytes'];t.mode=r['mode'];t.mtime=0
   with p.open('rb')as f:tar.addfile(t,f)
   assert info(p)=={k:v for k,v in r.items()if k not in('path','original_path')}
 archive.chmod(0o644);byname={r['path']:r for r in records}
 with tarfile.open(archive,'r:xz')as tar:
  members=tar.getmembers();assert len(members)==len(records)
  for m in members:
   assert m.isfile()and m.name in byname;r=byname.pop(m.name);assert m.size==r['bytes']and m.mode==r['mode']
   h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(m.size).encode()+b'\0')
   with tar.extractfile(m)as f:
    while b:=f.read(1048576):h.update(b);g.update(b)
   assert h.hexdigest()==r['sha256']and g.hexdigest()==r['git_blob']
 assert not byname
 index=dict(schema='heptatorch.original35.ai395.profile206-light7-complete-records.v1',status='PASS_ALL_SELECTED_ORIGINAL_BYTES_ARCHIVED_AND_INDEPENDENTLY_REREAD',archive={k:v for k,v in info(archive).items()if k!='source_identity'},member_count=len(records),member_bytes=sum(r['bytes']for r in records),files=records,original_source_domain=206,original_group_count=35,original_case_count=16365,original_F64_view_cases=1124,original_F64_view_sessions=1175,omitted_fixed_source_trees=omitted,changed_original_receipt_bytes=False,profile_admission='PASS_COMPLETE_SOURCE_ONLY',original206_preparation='PASS_SOURCE_ONLY',original_light7='FAIL_SIX_SOURCE_BLOCKED_ONE_PASS',native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,complete_PyTorch_rewrite=False)
 with(OUT/'index.json').open('x')as f:f.write(json.dumps(index,sort_keys=True,indent=2)+'\n')
 (OUT/'index.json').chmod(0o644)
 print(json.dumps(dict(status=index['status'],member_count=len(records),member_bytes=index['member_bytes'],archive=info(archive),index=info(OUT/'index.json')),sort_keys=True),flush=True)

if __name__=='__main__':main()
