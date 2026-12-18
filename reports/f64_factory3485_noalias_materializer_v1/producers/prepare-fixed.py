from pathlib import Path
import hashlib,json,os,stat
ROOT=Path(__file__).resolve().parent
REPO=ROOT/'repository'
P=REPO/'tools/current_runtime/f64_factory3485_noalias_materializer_v1'
S=Path('/workspace/scratch/c10d27f434b9/heptatorch-final3485-source-recovery-c10d-v2/fixed/fe')
LOCK=Path('/tmp/heptatorch-noalias-original35-components-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_noalias_source_v1/fixed-inputs.json')
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
encode=lambda v:(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
pins=json.loads(LOCK.read_bytes())['groups']['fe']
assert len(pins)==33
proofs=[]
for name,row in sorted(pins.items()):
 p=S/name;before=p.stat();b=p.read_bytes()
 assert len(b)==row['bytes'] and sha(b)==row['sha256'] and git(b)==row['git_blob']
 after=b;edits=[]
 if name=='fe_domain.py':
  for old,new in [('d21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787','e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d'),('11581825','11598882')]:
   assert after.count(old.encode())==1
   at=after.index(old.encode());edits.append(dict(offset=at,before=old,after=new))
   after=after[:at]+new.encode()+after[at+len(old):]
  restored=after
  for e in reversed(edits):
   at=e['offset'];assert restored[at:at+len(e['after'])]==e['after'].encode()
   restored=restored[:at]+e['before'].encode()+restored[at+len(e['after']):]
  assert restored==b
 for role,raw in [('original',b),('current',after)]:
  d=P/'basis/fe'/role/name;d.parent.mkdir(parents=True,exist_ok=True)
  with d.open('xb') as f:f.write(raw)
  d.chmod(0o644);assert d.read_bytes()==raw and d.stat().st_ino!=before.st_ino
 assert p.stat()==before and p.read_bytes()==b
 proofs.append(dict(name=name,original=row,derived=dict(bytes=len(after),sha256=sha(after)),edits=edits))
f=P/'basis/fe/whole-inverse.json';f.write_bytes(encode(dict(files=proofs,all33_files_preserved=True,only_two_source_identity_literals_changed=True,whole_inverse_exact=True,source_only=True,native_executed=False)))
rows=[]
for p in sorted(REPO.rglob('*')):
 if p.is_file():
  s=p.stat();b=p.read_bytes();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
  rows.append(dict(path=p.relative_to(REPO).as_posix(),bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),mode=stat.S_IMODE(s.st_mode)))
lock=dict(schema='heptatorch.E48.original35.materializer-fixed-inputs.v1',files=rows,count=len(rows),source=dict(bytes=11598882,sha256='e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d'),original_c755_commit='c755a6ea7d5f03a416818c1829160eb9c94c0cfa',resource_commit='d99dca4c1a8693955f8ca9b7374b68bc77d2e6b4',profile_commit='36bf801f518816fa6b51d6f10f27717ae7a65dfa',FE_original_commit='7ab567b95e28d60c6d4c4423cb1bba8342e3eb17',FE_actual_source_consumer_commit='212b5a800f6b9f08c507ffd6a4505c8ca605c643',policy_commit='29861fbb9ad60219256440901b8009d1d70601d8',source_only=True,native_executed=False)
raw=encode(lock);(P/'fixed-inputs.json').write_bytes(raw)
print(json.dumps(dict(files=len(rows),bytes=sum(r['bytes'] for r in rows),lock_bytes=len(raw),lock_sha256=sha(raw))))
