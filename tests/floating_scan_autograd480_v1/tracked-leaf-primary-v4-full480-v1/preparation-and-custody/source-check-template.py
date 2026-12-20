"""Closed26 v4 controller, complete original20 gate and unchanged v3 source predicates."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inverse(before,after,proof):
 need(pin(before)==proof['basis']and pin(after)==proof['derived'],'whole explicit inverse identities');text=before.decode()
 for r in proof['edits']:
  need(text.count(r['before'])==1,'one forward edit');text=text.replace(r['before'],r['after'],1)
 need(text.encode()==after,'whole forward equality')
 for r in reversed(proof['edits']):
  need(text.count(r['after'])==1,'one reverse edit');text=text.replace(r['after'],r['before'],1)
 need(text.encode()==before,'whole original reverse equality')
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def fn(t,name):return next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name)
def check(root):
 root=Path(root);lock=json.loads((root/'source-lock.json').read_bytes());names={r['path']for r in lock['files']}|{'source-lock.json'}
 need(len(names)==26 and len(lock['files'])==25 and not any(p.is_symlink()for p in root.rglob('*'))
      and {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'closed complete26 v4 sources')
 for row in lock['files']:
  p=root/row['path'];s=p.lstat();b=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(b)=={k:row[k]for k in('bytes','sha256')},'whole v4 source bytes/modes')
  if p.suffix=='.py':compile(b,str(p),'exec')
 old=module(root/'basis/source_check.py','v4_full480_original20_gate').check(root/'basis')
 need(old['status']=='PASS_SOURCE_ONLY'and old['source_files']==20 and old['current_full_six_report_physical_admission_required']and old['original14_limits_unchanged']and old['original480_observer_unchanged'],'entire original20 and all older source gates')
 d=json.loads((root/'derivation.json').read_bytes())
 for name in('run','admission'):inverse((root/'basis'/(name+'.py')).read_bytes(),(root/(name+'.py')).read_bytes(),d[name])
 trees=[ast.parse((root/x).read_bytes())for x in('basis/run.py','run.py')]
 for name in('need','pin','encode','identity','read','module','recorded_input','admit_paired'):
  need(ast.dump(fn(trees[0],name),include_attributes=False)==ast.dump(fn(trees[1],name),include_attributes=False),'unchanged whole original helper '+name)
 limits=lambda t:[ast.dump(n,include_attributes=False)for n in t.body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=='LIMITS'for x in n.targets)]
 need(limits(trees[0])==limits(trees[1]),'entire original14 limits')
 observations=lambda t:[ast.dump(n,include_attributes=False)for n in ast.walk(fn(t,'main'))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='observe_all']
 need(observations(trees[0])==observations(trees[1])and len(observations(trees[1]))==1,'entire unchanged original480 observation')
 texts=[(root/x).read_text()for x in('basis/admission.py','admission.py')];at=[ast.parse(x)for x in texts]
 for name in('validate_layout','recorded','validate_inherited_sources'):
  need(ast.dump(fn(at[0],name),include_attributes=False)==ast.dump(fn(at[1],name),include_attributes=False),'whole original report helper '+name)
 marker="    need(pair['complete_source_gate']==R.PROOF"
 start=texts[0].index(marker);end=texts[0].index('\ndef validate_inherited_sources(',start)
 oldblock=texts[0][start:end]
 derived=fn(at[1],'validate_v3_source_gate').body[1:]
 expected=ast.parse('def validate_v3_source_gate(R,binding,pair,proof,parent,grandparent):\n'+oldblock).body[0].body
 need([ast.dump(x,include_attributes=False)for x in derived]==[ast.dump(x,include_attributes=False)for x in expected],
      'every original v3 source predicate preserved as an unchanged complete AST block')
 a=texts[0].index('def validate_reports(');b=texts[1].index('def validate_reports(');c=texts[1].index(marker,b)
 inverse(texts[0][a:start].encode(),texts[1][b:c].encode(),d['pair_prefix'])
 need(len(d['pair_prefix']['edits'])==4 and d['actual_reports']==7 and d['original480_25_source_unchanged'],'complete native prefix and seven actual report chain')
 binding=json.loads((root/'binding.json').read_bytes());need(binding['scope']=='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE'and binding['desktop9e83_status']=='UNKNOWN','explicit new v4 physical scope')
 return dict(schema='scan3924.tracked-leaf.complete480-controller-source.v4',status='PASS_SOURCE_ONLY',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',source_files=26,inherited_source_gate=old,
  original14_limits_unchanged=True,deadline_seconds=1200,original480_observer_unchanged=True,original25_controls_unchanged=True,original_fixed_reference_unchanged=True,current_full_seven_report_physical_admission_required=True,
  original_v3_source_predicate_AST_unchanged=True,numerical_qualification_granted=False,native_executed=False,reference_reexecuted=False,desktop9e83_status='UNKNOWN',old_physical_qualification_transferred=False)
