"""Whole closed original14 source gate plus counted v3 six-report adaptation."""
import ast,hashlib,importlib.util,json,stat
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inverse(before,after,proof,count):
 need(pin(before)==proof['basis']and pin(after)==proof['derived'],'complete derivation pins')
 current=before.decode()
 for row in proof['edits']:
  need(current.count(row['before'])==1,'exact unique forward');current=current.replace(row['before'],row['after'],1)
 need(current.encode()==after,'whole forward equality')
 for row in reversed(proof['edits']):
  need(current.count(row['after'])==1,'exact unique reverse');current=current.replace(row['after'],row['before'],1)
 need(current.encode()==before and len(proof['edits'])==count,'whole reverse equality and explicit edit population')
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def fn(tree,name):return next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name)
def check(root):
 root=Path(root);need(root.is_dir()and not root.is_symlink(),'ordinary controller directory')
 lock=json.loads((root/'source-lock.json').read_bytes());names={r['path']for r in lock['files']}|{'source-lock.json'}
 need(len(names)==20 and len(lock['files'])==19,'closed20 current source population')
 need(not any(p.is_symlink()for p in root.rglob('*'))and {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'closed physical20 source')
 for row in lock['files']:
  p=root/row['path'];s=p.lstat();b=p.read_bytes()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(b)=={k:row[k]for k in('bytes','sha256')},'whole source bytes and original0644 modes')
  if p.suffix=='.py':compile(b,str(p),'exec')
 inherited=module(root/'basis/source_check.py','scan480_entire_original14_source').check(root/'basis')
 need(inherited['status']=='PASS_SOURCE_ONLY'and inherited['source_files']==14 and inherited['whole_controller_inverse_edits']==14
      and inherited['whole_report_adapter_inverse_edits']==8 and inherited['complete_fixed31_single_function_layout_required']
      and inherited['original14_limits_unchanged']and inherited['original480_observer_unchanged']and inherited['original_fixed_reference_unchanged'],
      'entire inherited14 source gate and complete older source gates')
 d=json.loads((root/'derivation.json').read_bytes())
 for name,count in(('run',11),('admission',11)):
  inverse((root/'basis'/(name+'.py')).read_bytes(),(root/(name+'.py')).read_bytes(),d[name],count)
 before=(root/'basis/admission.py').read_text();after=(root/'admission.py').read_text()
 a=before.index('def validate_reports(');b=before.index("    need(pair['complete_source_gate']",a);c=before.index('\ndef recorded(',b)
 current_prefix=after[after.index('def validate_reports('):after.index("    need(pair['complete_source_gate']")]
 inverse(before[a:b].encode(),current_prefix.encode(),d['unchanged_pair_conditions'],4)
 marker='def validate_inherited_sources(R,binding,proof,parent):\n    need=R.need\n'
 current_inherited=after[after.index(marker)+len(marker):after.index('\ndef recorded(')]
 inverse(before[b:c].encode(),current_inherited.encode(),d['inherited_source_conditions'],6)
 trees=[ast.parse((root/x).read_bytes())for x in('basis/run.py','run.py')]
 for name in('need','pin','encode','identity','read','module','recorded_input','admit_paired'):
  need(ast.dump(fn(trees[0],name),include_attributes=False)==ast.dump(fn(trees[1],name),include_attributes=False),'unchanged original helper '+name)
 limits=lambda t:[ast.dump(n,include_attributes=False)for n in t.body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=='LIMITS'for x in n.targets)]
 need(limits(trees[0])==limits(trees[1]),'original14 exact limits')
 observe=lambda t:[ast.dump(n,include_attributes=False)for n in ast.walk(fn(t,'main'))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='observe_all']
 need(observe(trees[0])==observe(trees[1])and len(observe(trees[1]))==1,'unchanged full480 observation call')
 atrees=[ast.parse(x)for x in(before,after)]
 for name in('validate_layout','recorded'):
  need(ast.dump(fn(atrees[0],name),include_attributes=False)==ast.dump(fn(atrees[1],name),include_attributes=False),'complete unchanged original report helper '+name)
 binding=json.loads((root/'binding.json').read_bytes())
 need(binding['scope']=='PRIMARY_CURRENT_PAIRED_IMAGE'and binding['desktop9e83_status']=='UNKNOWN','new explicit Primary identity and unchanged UNKNOWN historical job')
 need(d['closed_basis_files']==14 and d['closed_observer_files']==19 and d['closed_pure_files']==7 and d['actual_reports']==6 and d['original480_and_25_controls_unchanged'],'original complete populations')
 return dict(schema='scan3924.rank5.full480-controller-source.v3',status='PASS_SOURCE_ONLY',scope='PRIMARY_CURRENT_PAIRED_IMAGE',source_files=20,
  whole_controller_inverse_edits=11,whole_report_adapter_inverse_edits=11,whole_pair_prefix_inverse_edits=4,whole_inherited_source_inverse_edits=6,
  inherited_source_gate=inherited,complete_old_helpers=8,original14_limits_unchanged=True,deadline_seconds=1200,
  original480_observer_unchanged=True,original_fixed_reference_unchanged=True,current_full_six_report_physical_admission_required=True,
  desktop9e83_status='UNKNOWN',native_executed=False,reference_reexecuted=False,production_qualification_granted=False)
