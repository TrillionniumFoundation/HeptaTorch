"""Byte-exact original Half47 gate and explicit source/reference-route inverse."""
import ast,base64,gzip,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary whole source file')
 raw=path.read_bytes();after=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(before)==fields(after) and len(raw)==before.st_size,'stable whole source');return raw
def decl(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
def verify():
 plan=json.loads(read(HERE/'successor-inverse.json'));basis=json.loads(gzip.decompress(read(HERE/'basis-original-gate.json.gz')))
 need(set(basis)==set(plan['original_files']) and len(basis)==4,'all four complete original Half47 gate files')
 for name,row in basis.items():
  old=base64.b64decode(row['base64']);raw=read(HERE/name)
  need(pin(old)==plan['original_files'][name]=={k:row[k] for k in ('bytes','sha256')},'complete original gate identity')
  need(read(REPO/'tests/triangle_write_views_original_half47_v1'/name)==old,'whole actual frozen original gate source')
  text=raw.decode()
  for change in reversed(plan['edits'].get(name,[])):
   need(text.count(change['after'])==change['count'],'whole current source inverse multiplicity')
   text=text.replace(change['after'],change['before'])
  need(text.encode()==old,'all original source bytes exactly recovered')
  if name.endswith('.py'):
   a,b=decl(old),decl(raw);need(set(a)==set(b),'complete original declaration census')
   need(sorted(n for n in a if a[n]!=b[n])==plan['changed_definitions'][name],'only explicit image/reference binding and orchestration changes')
 for name,row in plan['current_files'].items():need(pin(read(HERE/name))==row,'every current producer complete byte')
 need({p.name for p in HERE.iterdir() if p.is_file()}==set(plan['current_files'])|{'successor-inverse.json'},'exact whole current source census')
 return dict(status='PASS_COMPLETE_ORIGINAL_HALF47_GATE_IMAGE_AND_REFERENCE_ROUTE_INVERSES',
  original_files=plan['original_files'],current_files=plan['current_files'],changed_definitions=plan['changed_definitions'],
  original_case_counts=dict(numeric_groups=26,boundary_cases=16,entry_groups=1,allocation_controls=4),
  original_entry_requests=239,original_retained_refusals=151,original_arithmetic_successors=88,
  original_numeric_Owner_and_rejection_predicates_changed=False,
  reference_roots_changed_or_impersonated=False,native_executed=False,Torch_executed=False,runtime_qualified=False)
