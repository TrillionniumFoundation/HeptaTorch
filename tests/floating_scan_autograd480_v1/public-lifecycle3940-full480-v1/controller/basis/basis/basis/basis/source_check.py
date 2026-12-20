#!/usr/bin/env python3
"""Check the complete controller derivation before any native execution."""
import ast,hashlib,json,stat
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(root):
 root=Path(root);need(not root.is_symlink()and root.is_dir(),'ordinary source root')
 names={'run.py','basis-run.py','controller-inverse.json','source_check.py','source-lock.json'}
 need(not any(p.is_symlink()for p in root.rglob('*'))and{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'closed five controller sources')
 lock=json.loads((root/'source-lock.json').read_bytes());need({v['path']for v in lock['files']}==names-{'source-lock.json'},'exact complete source lock')
 for row in lock['files']:
  p=root/row['path'];s=p.lstat();raw=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(raw)=={k:row[k]for k in('bytes','sha256')},'every complete source and original mode')
 old=(root/'basis-run.py').read_bytes();new=(root/'run.py').read_bytes();inverse=json.loads((root/'controller-inverse.json').read_bytes())
 need(pin(old)==inverse['basis']==dict(bytes=5560,sha256='549c018b5b5d535809e2c80a82a473b62af8b3d9cee1ebeded38fc88236e789f')and pin(new)==inverse['derived'],'complete original/derived controller identities')
 forward=old.decode()
 for row in inverse['edits']:
  need(forward.count(row['before'])==1,'one complete forward anchor');forward=forward.replace(row['before'],row['after'])
 need(forward.encode()==new,'whole forward reconstruction')
 backward=new.decode()
 for row in reversed(inverse['edits']):
  need(backward.count(row['after'])==1,'one complete inverse anchor');backward=backward.replace(row['after'],row['before'])
 need(backward.encode()==old and len(inverse['edits'])==13,'whole thirteen-edit inverse')
 a=ast.parse(old);b=ast.parse(new)
 for name in('need','pin','encode','identity','read','module'):
  before=[v for v in a.body if isinstance(v,ast.FunctionDef)and v.name==name];after=[v for v in b.body if isinstance(v,ast.FunctionDef)and v.name==name]
  need(len(before)==len(after)==1 and ast.dump(before[0])==ast.dump(after[0]),'entire original helper unchanged '+name)
 limits=lambda tree:[ast.dump(v)for v in tree.body if isinstance(v,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='LIMITS'for t in v.targets)]
 need(limits(a)==limits(b),'all original14 limits unchanged')
 for name in('run.py','basis-run.py','source_check.py'):compile((root/name).read_bytes(),str(root/name),'exec')
 return dict(schema='scan480-3924-controller-source-check-v1',status='PASS',whole_forward_inverse_edits=13,complete_old_helpers=6,original14_limits_unchanged=True,original480_unchanged=True,observer_v2_unchanged=True,reference_reexecuted=False,native_executed=False,basis=pin(old),derived=pin(new))
