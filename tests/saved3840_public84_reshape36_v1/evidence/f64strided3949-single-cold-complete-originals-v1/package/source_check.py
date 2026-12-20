"""Closed297 successor retaining every original141 consumer and original150 basis."""
from pathlib import Path
import ast,hashlib,json,stat
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(root):
 root=Path(root);basis=root/'basis150';oldraw=(basis/'source-lock.json').read_bytes();need(pin(oldraw)==dict(bytes=29991,sha256='57e979ed000b37f649566f83a893554f7fd7004646f357fdcec3564d94c9faea'),'entire original150 index');old=json.loads(oldraw);names={r['path']for r in old['files']}|{'source-lock.json'}
 need(len(names)==150 and {p.relative_to(basis).as_posix()for p in basis.rglob('*')if p.is_file()}==names and not any(p.is_symlink()for p in basis.rglob('*')),'complete original150 closure')
 consumers=[]
 for row in old['files']:
  p=basis/row['path'];s=p.lstat();raw=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(raw)=={k:row[k]for k in('bytes','sha256')},'every whole original150 source')
  if row['path'].split('/')[0]in('legacy-admission','observer84','observer36','comparison84','comparison36'):
   target=root/row['path'];need(target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==0o644,'every unchanged original consumer');consumers.append(row['path'])
 need(len(consumers)==141,'all original141 consumers')
 before=(basis/'run.py').read_bytes();after=(root/'run.py').read_bytes();d=json.loads((root/'derivation.json').read_bytes());need(pin(before)==d['before']and pin(after)==d['after'],'whole original/current wrapper identities');text=before.decode()
 for e in d['edits']:need(text.count(e['before'])==1,'one exact wrapper edit');text=text.replace(e['before'],e['after'],1)
 need(text.encode()==after,'whole current wrapper derived')
 for e in reversed(d['edits']):need(text.count(e['after'])==1,'one exact inverse wrapper edit');text=text.replace(e['after'],e['before'],1)
 need(text.encode()==before,'whole original wrapper recovered')
 a,b=ast.parse(before),ast.parse(after);fn=lambda t,n:next(x for x in t.body if isinstance(x,ast.FunctionDef)and x.name==n)
 for name in('need','pin','enc','save','module'):need(ast.dump(fn(a,name),include_attributes=False)==ast.dump(fn(b,name),include_attributes=False),'unchanged whole wrapper helper '+name)
 calls=lambda t:[ast.dump(x,include_attributes=False)for x in ast.walk(fn(t,'main'))if isinstance(x,ast.Call)and isinstance(x.func,ast.Attribute)and x.func.attr in('observe','compare','negative_controls','recover','run')]
 need(calls(a)==calls(b),'all original observation/recovery/replay/comparison/control calls unchanged')
 binding=json.loads((root/'binding.json').read_bytes());prior=json.loads((basis/'binding.json').read_bytes());need(set(binding['references'])==set(prior['references'])=={'ad84','reshape36'},'complete frozen references')
 for name,row in binding['references'].items():need({k:row[k]for k in('bytes','sha256')}=={k:prior['references'][name][k]for k in('bytes','sha256')}and pin(Path(row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'entire original fixed reference bytes')
 need(binding['scope']=='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED'and not binding['paired_qualification_granted']and not binding['public_entry_qualification_granted']and not binding['old_physical_qualification_transferred'],'explicit C single-cold successor')
 return dict(status='PASS_ORIGINAL150_BASIS_AND141_UNCHANGED_CONSUMERS',basis_files=150,unchanged_consumer_files=141,whole_wrapper_inverse_edits=len(d['edits']),all_original_observation_replay_comparison_controls_unchanged=True,original_references_unchanged=True,native_executed=False,Torch_executed=False,paired_qualification_granted=False,public_entry_qualification_granted=False,old_physical_qualification_transferred=False)
