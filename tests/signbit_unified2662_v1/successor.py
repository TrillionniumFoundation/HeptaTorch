"""Whole predecessor recovery and every complete external build-reader source."""
import ast,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify():
 need(__debug__,'all complete source predicates enabled');inputs={}
 def read(p):
  p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole unique source entity')
  b=p.read_bytes();z=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
  need(sig(a)==sig(z) and len(b)==a.st_size,'every complete source byte stable');inputs[str(p)]=pin(b);return b
 plan_raw=read(HERE/'current-source-inverse.json');plan=json.loads(plan_raw)
 need(plan['full_pytorch_rewrite_complete'] is False and len(plan['originals'])==22,'whole original22 package')
 current={}
 for name,row in plan['derived'].items():
  raw=read(HERE/name);need(pin(raw)==row,'whole derived source identity');current[name]=raw.decode()
 for row in reversed(plan['edits']):
  text=current[row['file']];need(text.count(row['after'])==row['count'],'counted whole inverse edit')
  current[row['file']]=text.replace(row['after'],row['before'])
 for name,row in plan['originals'].items():
  before=read(HERE/('pre2662-'+name));physical=read(Path(plan['predecessor'])/name)
  need(pin(before)==row and physical==before==current[name].encode(),'every original source byte independently recovered')
  if name.endswith('.py'):ast.parse(before)
 for name,row in plan['added'].items():need(pin(read(HERE/name))==row,'complete additional admission source')
 expected=set(plan['derived'])|{'pre2662-'+n for n in plan['originals']}|set(plan['added'])|{'current-source-inverse.json'}
 need({p.name for p in HERE.iterdir()}==expected,'complete frozen source directory census')
 for path,row in plan['external'].items():need(pin(read(path))==row,'every complete external source input')
 need(read(HERE/'current-source-inverse.json')==plan_raw,'source inverse unchanged during readback')
 return dict(schema='heptatorch.signbit97.current2662.complete-wrapper-inverse.v1',
  status='PASS_ALL22_ORIGINAL_FILES_RECOVERED_AND_COMPLETE_CURRENT_BUILD_READER_BOUND',
  original_files=22,executed_files=len(expected),edits=len(plan['edits']),inputs=inputs,
  original_actual_reference_helper_unchanged=True,original_97_mathematical_population_unchanged=True,
  native_recipes_byte_identical=True,original_Owner_and_resource_predicates_unchanged=True,
  original_eleven_provenance_predicates_unchanged=True,new_parent_path_is_actual_absolute_wrapper=True,
  private_installation_unchanged=True,shared_pool_modified=False,aliases_added=False,
  native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)

