#!/usr/bin/env python3
"""Explicit new-host diagnostic controller: complete inverse, no custody transfer."""
import ast,hashlib,json,stat
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(root):
 root=Path(root);need(root.is_dir()and not root.is_symlink(),'ordinary source root')
 names={'run.py','basis-run.py','primary-inverse.json','source_check.py','process-supervisor.py','supervise.py','source-lock.json'}
 need(not any(p.is_symlink()for p in root.rglob('*'))and {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'closed seven source files')
 lock=json.loads((root/'source-lock.json').read_bytes());need({v['path']for v in lock['files']}==names-{'source-lock.json'},'exact six-member lock')
 for row in lock['files']:
  p=root/row['path'];s=p.lstat();b=p.read_bytes()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(b)=={k:row[k]for k in('bytes','sha256')},'full source and mode')
  if p.suffix=='.py':compile(b,str(p),'exec')
 old=(root/'basis-run.py').read_bytes();new=(root/'run.py').read_bytes();inv=json.loads((root/'primary-inverse.json').read_bytes())
 need(pin(old)==inv['basis']==dict(bytes=9588,sha256='c3ee5c3d6b383b9e93adcd4513948ee396788149f3427b1c23611f3af8e7073e')and pin(new)==inv['derived'],'complete basis and successor')
 f=old.decode()
 for e in inv['edits']:
  need(f.count(e['before'])==1,'one full forward anchor');f=f.replace(e['before'],e['after'])
 need(f.encode()==new,'whole forward')
 f=new.decode()
 for e in reversed(inv['edits']):
  need(f.count(e['after'])==1,'one full inverse anchor');f=f.replace(e['after'],e['before'])
 need(f.encode()==old and len(inv['edits'])==9,'whole nine-edit inverse')
 a=ast.parse(old);b=ast.parse(new)
 for name in('need','pin','encode','identity','read','module','recorded_input','admit_paired'):
  left=[v for v in a.body if isinstance(v,ast.FunctionDef)and v.name==name];right=[v for v in b.body if isinstance(v,ast.FunctionDef)and v.name==name]
  need(len(left)==len(right)==1 and ast.dump(left[0])==ast.dump(right[0]),'full original function '+name)
 limits=lambda tree:[ast.dump(v)for v in tree.body if isinstance(v,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='LIMITS'for t in v.targets)]
 need(limits(a)==limits(b),'all original14 limits preserved')
 main=next(v for v in b.body if isinstance(v,ast.FunctionDef)and v.name=='main')
 calls=[v.func.id for v in ast.walk(main)if isinstance(v,ast.Call)and isinstance(v.func,ast.Name)]
 need(calls.count('admit_primary_diagnostic')==1 and 'admit_paired'not in calls,'separate diagnostic entry does not assert old physical custody')
 text=new.decode()
 for literal in("diagnostic_only=True,public31_gate_passed=False","historical_desktop_physical_admission_reexecuted=False","desktop_job_status='UNKNOWN'","desktop_job_restarted=False","production_native_qualified=False","original35_qualified=False"):
  need(literal in text,'explicit limited scope '+literal)
 need(pin((root/'process-supervisor.py').read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'unchanged original complete supervisor')
 supervisor=ast.parse((root/'supervise.py').read_bytes())
 budgets=[v.args[2].value for v in ast.walk(supervisor)if isinstance(v,ast.Call)and isinstance(v.func,ast.Attribute)and v.func.attr=='execute'and len(v.args)>=3 and isinstance(v.args[2],ast.Constant)]
 need(budgets==[1200],'original1200 supervisor budget')
 return dict(schema='scan3924.primary-new-host-source.v1',status='PASS_SOURCE_ONLY',scope='PRIMARY_NEW_HOST_DIAGNOSTIC',source_files=7,whole_inverse_edits=9,whole_original_functions=8,original14_limits_unchanged=True,original_supervisor_unchanged=True,deadline_seconds=1200,desktop_physical_custody_transferred=False,desktop9e83_status='UNKNOWN',native_executed=False,reference_reexecuted=False,basis=pin(old),derived=pin(new))
