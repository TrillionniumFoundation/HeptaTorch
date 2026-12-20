"""Closed33 explicit integration successor over the unchanged original26 gate."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def check(root):
 root=Path(root);lock=json.loads((root/'source-lock.json').read_bytes());names={r['path']for r in lock['files']}|{'source-lock.json'}
 need(len(names)==33 and not any(p.is_symlink()for p in root.rglob('*'))and{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'closed33 complete successor source')
 for row in lock['files']:
  p=root/row['path'];s=p.lstat();b=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420 and pin(b)=={k:row[k]for k in('bytes','sha256')},'whole closed source bytes and modes')
  if p.suffix=='.py':compile(b,str(p),'exec')
 need(pin((root/'basis/source-lock.json').read_bytes())==dict(bytes=4056,sha256='061690d9169fe853f7844d0a960a988cf7ed9acc8b78063b52db4cc525d37b3f'),'whole unchanged original26 package')
 old=module(root/'basis/source_check.py','public61ee_original26_source').check(root/'basis');need(old['status']=='PASS_SOURCE_ONLY'and old['source_files']==26 and old['original14_limits_unchanged']and old['original480_observer_unchanged']and old['original_v3_source_predicate_AST_unchanged'],'entire original26 source predicates preserved')
 before=(root/'basis/run.py').read_bytes();after=(root/'run.py').read_bytes();d=json.loads((root/'derivation.json').read_bytes());need(pin(before)==d['basis']and pin(after)==d['derived'],'whole runner identities');t=before.decode()
 for r in d['edits']:need(t.count(r['before'])==1,'exact original runner edit');t=t.replace(r['before'],r['after'],1)
 need(t.encode()==after,'whole successor forward')
 for r in reversed(d['edits']):need(t.count(r['after'])==1,'exact successor reverse');t=t.replace(r['after'],r['before'],1)
 need(t.encode()==before,'whole original runner inverse');trees=[ast.parse(x)for x in(before,after)];fn=lambda t,n:next(x for x in t.body if isinstance(x,ast.FunctionDef)and x.name==n)
 for n in('need','pin','encode','identity','read','module','recorded_input','admit_paired'):need(ast.dump(fn(trees[0],n),include_attributes=False)==ast.dump(fn(trees[1],n),include_attributes=False),'unchanged complete original helper '+n)
 limits=lambda t:[ast.dump(n,include_attributes=False)for n in t.body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=='LIMITS'for x in n.targets)]
 need(limits(trees[0])==limits(trees[1]),'original14 limit AST unchanged');calls=lambda t:[ast.dump(n,include_attributes=False)for n in ast.walk(fn(t,'main'))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='observe_all'];need(calls(trees[0])==calls(trees[1])and len(calls(trees[1]))==1,'whole unchanged original480 observation')
 need(pin((root/'current-pair-reader.py').read_bytes())==dict(bytes=4288,sha256='732d91216bffd84295c45ea1519d2c32bc8edb254d3881dc2a7f99d48527057d'),'whole unchanged actual public pair reader')
 binding=json.loads((root/'binding.json').read_bytes());need(binding['scope']=='PRIMARY_PUBLIC_LIFECYCLE3940_CURRENT_PAIRED_IMAGE'and binding['explicit_successor_admission']and not binding['legacy_c0_physical_qualification_transferred'],'explicit current successor scope')
 return dict(status='PASS_SOURCE_ONLY',scope=binding['scope'],source_files=33,inherited_source_gate=old,original26_source_unchanged=True,original14_limits_unchanged=True,original480_observer_unchanged=True,original25_controls_unchanged=True,original_fixed_reference_unchanged=True,current31_34_64_physical_admission_required=True,legacy_c0_seven_report_physical_admission_executed=False,old_physical_qualification_transferred=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
