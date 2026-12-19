"""Whole original consumer recovery and narrowly derived current source binding."""
from pathlib import Path
import ast,hashlib,json,stat
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def function(b,name):
 t=ast.parse(b);n=next(n for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name);return ast.get_source_segment(b.decode(),n).encode()
def inverse(before,after,d):
 need(pin(before)==d['original']and pin(after)==d['derived'],'whole consumer source inverse pins');value=before
 for e in d['changes']:
  a,b=e['before'].encode(),e['after'].encode();need(value.count(a)==e['count'],'exact consumer forward occurrence');value=value.replace(a,b)
 need(value==after,'entire consumer forward equality')
 for e in reversed(d['changes']):
  a,b=e['before'].encode(),e['after'].encode();need(value.count(b)==e['count'],'exact consumer reverse occurrence');value=value.replace(b,a)
 need(value==before,'entire original consumer recovered')
def validate(root):
 root=Path(root);kind=json.loads((root/'successor-kind.json').read_bytes());lock=json.loads((root/'source-lock.json').read_bytes());rows=lock['files'];names={r['path']for r in rows}|{'source-lock.json'}
 need(len(names)==len(rows)+1 and not any(p.is_symlink()for p in root.rglob('*'))and{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'complete successor source closure')
 data={}
 for name in names:
  p=root/name;s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary0644 successor source');data[name]=p.read_bytes()
  if name.endswith('.py'):ast.parse(data[name])
 for row in rows:need(pin(data[row['path']])=={k:row[k]for k in('bytes','sha256')},'complete declared successor source')
 old_lock_raw=data['basis-source-lock3838.json'];need(pin(old_lock_raw)==kind['original_lock'],'entire original source lock');old_lock=json.loads(old_lock_raw)
 replacements={'run.py':'basis-run3838.py','source_binding.py':'basis-source-binding3838.py'}
 if kind['kind']=='ad84':replacements['runtime-admission-inputs.json']='basis-runtime-admission-inputs3838.json'
 for row in old_lock['files']:
  need(pin(data[replacements.get(row['path'],row['path'])])=={k:row[k]for k in('bytes','sha256')}and row.get('mode',0o644)==0o644,'every complete original consumer member recovered '+row['path'])
 need(len(old_lock['files'])+1==kind['original_files'],'complete original consumer population')
 before,after=data['basis-run3838.py'],data['basis-run3840.py'];record=json.loads(data['saved3840-run-inverse.json']);inverse(before,after,record)
 for name in kind['unchanged_functions']:need(function(before,name)==function(after,name),'whole original public function unchanged '+name)
 if kind['kind']=='ad84':inverse(data['basis-runtime-admission-inputs3838.json'],data['basis-runtime-admission-inputs3840.json'],json.loads(data['saved3840-binding-inverse.json']))
 need(pin(data['basis-source-binding3838.py'])==dict(bytes=5681,sha256='c6470e7b1d373023eead20d9445f035328fc15ae5108aa5803612dc3d296e28a'),'entire previous source projection reader')
 current_kind=json.loads(data['cumprod3844-kind.json'])
 need(current_kind['kind']==kind['kind'],'same complete original observer kind')
 previous_lock=data['basis-source-lock3840.json'];need(pin(previous_lock)==current_kind['original_lock'],'whole actual3840 source lock')
 previous_rows=json.loads(previous_lock)['files']
 mapping={'run.py':'basis-run3840.py','source_binding.py':'basis-source-binding3840.py','successor_source_check.py':'basis-successor-source-check3840.py'}
 if kind['kind']=='ad84':mapping['runtime-admission-inputs.json']='basis-runtime-admission-inputs3840.json'
 need(len(previous_rows)+1==current_kind['original_files'],'complete actual3840 source population')
 for row in previous_rows:
  need(pin(data[mapping.get(row['path'],row['path'])])=={k:row[k]for k in('bytes','sha256')}and row.get('mode',0o644)==0o644,'whole original3840 source member '+row['path'])
 current_before,current_after=data['basis-run3840.py'],data['basis-run3844-v1.py'];current_inverse=json.loads(data['cumprod3844-run-inverse.json']);inverse(current_before,current_after,current_inverse)
 for name in current_kind['unchanged_functions']:need(function(current_before,name)==function(current_after,name),'entire original3840 public function '+name)
 inverse(data['basis-successor-source-check3840.py'],data['basis-successor-source-check3844-v1.py'],json.loads(data['cumprod3844-source-check-inverse.json']))
 if kind['kind']=='ad84':inverse(data['basis-runtime-admission-inputs3840.json'],data['runtime-admission-inputs.json'],json.loads(data['cumprod3844-binding-inverse.json']))
 need(pin(data['basis-source-binding3840.py'])==dict(bytes=5947,sha256='1c0258a7c9c410a69206177f63bde74c7d5a1efb851a11fd00e885a5a0c30703'),'entire original3840 source projection reader')
 previous_current=json.loads(data['basis-source-lock3844-v1.json'])
 current_map={'run.py':'basis-run3844-v1.py','successor_source_check.py':'basis-successor-source-check3844-v1.py'}
 need(len(previous_current['files'])+1==34,'complete frozen3844 original observer34')
 for row in previous_current['files']:
  need(pin(data[current_map.get(row['path'],row['path'])])=={k:row[k]for k in('bytes','sha256')},'complete frozen3844 observer source '+row['path'])
 inverse(data['basis-run3844-v1.py'],data['run.py'],json.loads(data['elapsed-run-inverse.json']))
 inverse(data['basis-successor-source-check3844-v1.py'],data['successor_source_check.py'],json.loads(data['elapsed-source-check-inverse.json']))
 for node in ast.parse(data['basis-run3844-v1.py']).body:
  if isinstance(node,(ast.FunctionDef,ast.ClassDef))and node.name!='main':
   need(function(data['basis-run3844-v1.py'],node.name)==function(data['run.py'],node.name),'unchanged complete ordinary observer function '+node.name)
 need(pin(data['parent_reproduction.py'])=={'bytes': 3555, 'sha256': '41da748d402883f83dc7645f4d86ede3e2167e06a16e952cf8faa72e3182b1b1'} and pin(data['trace_controls.py'])=={'bytes': 2848, 'sha256': '8af018051d746c0cccd9b4e405526fc051c98d8aa1482e2e3543d73be5b293cd'},'whole fixed explicit report inverse and18 controls')
 import importlib.util
 def load(name):
  s=importlib.util.spec_from_file_location('reshape36_'+name,root/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
 controls=load('trace_controls').run(load('parent_reproduction'));need(len(controls['rejected'])==18,'complete explicit report contract18 rejection controls')
 negative=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,KeyError,TypeError):negative.append(name)
  else:raise ValueError('corrupt successor accepted '+name)
 reject('current-consumer-byte',lambda:inverse(before,after+b'\n',record));reject('original-consumer-byte',lambda:inverse(before+b'\n',after,record))
 for key in('count','after'):
  bad=json.loads(data['saved3840-run-inverse.json']);bad['changes'][0][key]+=1 if key=='count'else' ';reject('consumer-inverse-'+key,lambda bad=bad:inverse(before,after,bad))
 reject('current3844-consumer-byte',lambda:inverse(current_before,current_after+b'\n',current_inverse))
 reject('original3840-consumer-byte',lambda:inverse(current_before+b'\n',current_after,current_inverse))
 if kind['kind']=='ad84':
  for key in('count','after'):
   bad=json.loads(data['cumprod3844-run-inverse.json']);bad['changes'][0][key]+=1 if key=='count'else' ';reject('current3844-inverse-'+key,lambda bad=bad:inverse(current_before,current_after,bad))
 return dict(status='PASS_WHOLE_ORIGINAL3840_AND_CURRENT3844_CONSUMER_SOURCE_ONLY',kind=kind['kind'],original_files=kind['original_files'],files=len(names),whole_run_edits=len(record['changes']),complete_original_functions=kind['unchanged_functions'],negative_controls=negative,original_cases_and_comparison_unchanged=True,explicit_trace_controls=controls,complete_run_edits=3,whole_old3844_source_preserved=True,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
