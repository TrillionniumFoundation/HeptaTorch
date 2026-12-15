import ast,hashlib,json,pathlib,stat,sys
payload=json.loads(sys.stdin.read())
old=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v1')
root=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v2')
def identity(p):
 raw=p.read_bytes();s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and len(raw)==s.st_size
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(s.st_mode))
lock_raw=(old/'source-lock.json').read_bytes()
assert hashlib.sha256(lock_raw).hexdigest()=='d0d367f90fd2fd0456ed4d7376dc7f3af8df868f01b0113bec0c2b413979a621'
before=json.loads(lock_raw)['files']
assert len(before)==390 and {str(p.relative_to(old)):identity(p) for p in old.rglob('*') if p.is_file() and p.name!='source-lock.json'}==before
assert not root.exists()
root.mkdir()
for name,row in before.items():
 if name.startswith('qualifier2019-v1/'):continue
 source=old/name;target=root/name;target.parent.mkdir(parents=True,exist_ok=True)
 target.write_bytes(source.read_bytes());target.chmod(row['mode'])
 assert identity(target)==row
for name,text in payload.items():
 target=root/'repository/tests/common2019_generator131_v1'/name
 assert name in ('binding.py','derive.py')
 ast.parse(text);target.write_text(text);target.chmod(0o644)
sys.path.insert(0,str(root/'repository/tests'))
from common2019_generator131_v1 import derive
proof=derive.restore(old/'qualifier2019-v1/parent800',root/'qualifier2019-v1')
actual={str(p.relative_to(root)):identity(p) for p in root.rglob('*') if p.is_file()}
assert set(actual)==set(before)
changed=sorted(p for p in actual if actual[p]!=before[p])
assert changed==['qualifier2019-v1/admission.py','qualifier2019-v1/current2019-profile-inverse.json','qualifier2019-v1/package-manifest.json','repository/tests/common2019_generator131_v1/binding.py','repository/tests/common2019_generator131_v1/derive.py'],changed
for p in root.rglob('*.py'):ast.parse(p.read_bytes())
assert {str(p.relative_to(old)):identity(p) for p in old.rglob('*') if p.is_file() and p.name!='source-lock.json'}==before
manifest=dict(schema='heptatorch.common2019.generator131.executed-source-stage.v1',files=actual,parent_source_lock_sha256=hashlib.sha256(lock_raw).hexdigest(),changed_files=changed)
(root/'source-lock.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
report=dict(status='PASS_CORRECT_SOURCE_DIRECTORY_AND_ALL_ORIGINAL_INVERSES',files=len(actual),changed_files=changed,source_lock=identity(root/'source-lock.json'),qualifier_manifest_sha256=proof['manifest_sha256'],old_source_unchanged=True,native_executed=False,Torch_executed=False)
receipt=root.parent/'heptatorch-1b03-generator131-source-v2-stage.json'
receipt.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
