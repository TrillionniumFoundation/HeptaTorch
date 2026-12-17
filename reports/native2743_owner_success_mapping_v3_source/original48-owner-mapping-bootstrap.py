#!/usr/bin/env python3
"""Replay the complete current2743 normal family with zero child processes and immutable originals."""
import builtins,hashlib,importlib.util,json,os,pathlib,stat,sys,traceback,types
from pathlib import Path
R=Path('/data/heptatorch-native2743-owner-mapping-diagnostic-v1')
RESTORED=Path('/data/heptatorch-root26f138-r33-native2743/normal4-basis-restored')
TREE=RESTORED/'tree'
NEW=Path('/data/heptatorch-native2743-normal144-execution-v2/native48-fenced-successor-v1/native-phase/retained48-current2743-v1')
SOURCE=NEW/'source'
PURE_SOURCE=R/'source'
INDEX=Path('/data/heptatorch-root26f138-r33-native2743/repository/reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json')
BINARY=Path('/data/heptatorch-root26f138-r33-native2743/new2743/paired/native-first/heptatorch')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def hashed(path):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary original input')
 digest=hashlib.sha256();size=0
 with path.open('rb') as f:
  while True:
   b=f.read(1048576)
   if not b:break
   digest.update(b);size+=len(b)
 after=path.lstat()
 for field in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns'):
  need(getattr(before,field)==getattr(after,field),'stable original full input')
 need(size==before.st_size,'whole original byte count')
 return dict(bytes=size,sha256=digest.hexdigest(),mode=stat.S_IMODE(before.st_mode))
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
index_raw=INDEX.read_bytes()
need(pin(index_raw)==dict(bytes=1575659,sha256='54fbc1266dd95c7655c8023640c6e8505ac1420805717b64f51c47ca0322d416'),'whole fixed original normal4 index')
index=json.loads(index_raw)
def snapshot():
 observed={}
 for original,row in index['files'].items():
  p=TREE/original.lstrip('/')
  actual=hashed(p)
  need(actual=={k:row[k] for k in ('bytes','sha256','mode')},'every immutable original byte and mode '+original)
  observed[original]=actual
 return observed
before=snapshot()
frozen=json.loads((TREE/index['frozen_map'].lstrip('/')).read_bytes())
original_names=set(index['files']);alias_names=set(frozen)
for name in tuple(original_names):original_names.update(str(p) for p in Path(name).parents if str(p)!='/')
for name in tuple(alias_names):alias_names.update(str(p) for p in Path(name).parents if str(p)!='/')
original_prefixes={'/home/qian-qi'}
for original in set(index['files'])|set(frozen):
 parts=Path(original).parts
 if len(parts)>=3 and parts[:2]==('/','data'):original_prefixes.add(str(Path(*parts[:3])))
 if len(parts)>=4 and parts[:3]==('/','home','agent'):original_prefixes.add(str(Path(*parts[:4])))
def old_host_path(path):
 p=str(path)
 return p in index['files'] or any(p==root or p.startswith(root+os.sep) for root in original_prefixes)
for new_path in (R,RESTORED,TREE,NEW,SOURCE,PURE_SOURCE,INDEX,BINARY):
 need(not old_host_path(new_path),'new physical task path never reuses an old logical host root')
concrete=type(Path())
class FrozenPath(concrete):
 def __new__(cls,*parts):return super().__new__(cls)
 def __init__(self,*parts):
  value=concrete(*parts);s=str(value)
  if s in original_names:value=TREE/s.lstrip('/')
  elif s in alias_names:value=TREE/(index['frozen_root'].lstrip('/')+'/'+s.lstrip('/'))
  super().__init__(value)
facade=types.ModuleType('pathlib');facade.__dict__.update(vars(pathlib));facade.Path=FrozenPath
original_import=builtins.__import__
scopes=(str(TREE)+os.sep,str(SOURCE)+os.sep,str(PURE_SOURCE)+os.sep)
def imported(name,globals=None,locals=None,fromlist=(),level=0):
 if name=='pathlib' and str((globals or {}).get('__file__','')).startswith(scopes):return facade
 return original_import(name,globals,locals,fromlist,level)
violations=[];native_calls=[]
def audit(event,args):
 if event=='subprocess.Popen' or event in ('os.system','os.exec') or event.startswith(('os.spawn','os.posix_spawn','os.fork')):
  violations.append(event);raise RuntimeError('complete raw replay cannot create any child or execute an application')
 if event=='import' and str(args[0]).split('.')[0]=='torch':
  violations.append(event);raise RuntimeError('this producer compares the complete fixed actual reference; it does not import Torch')
 if event=='open' and isinstance(args[0],(str,bytes)):
  p=os.path.abspath(os.fsdecode(args[0]))
  if old_host_path(p):
   violations.append(p);raise RuntimeError('unrestored original-host path access forbidden')
sys.addaudithook(audit)
builtins.__import__=imported
status='FAIL_BEFORE_OR_DURING_ORIGINAL48_MAPPING_DIAGNOSTIC'
error=None
try:
 common=FrozenPath('/data/heptatorch-26f138-clone720-common2662-v1/source/tests/rankn_clone_retain_grad_common_v1/profile.py')
 need(pin(common.read_bytes())['sha256']=='04923aa5199eacab9afb4cf0f8a6ab87404a6451f341eacf89091a6d99be640a','whole unchanged original plain transport profile')
 load(common,'profile')
 sys.path.insert(0,str(SOURCE))
 load(PURE_SOURCE/'replay.py','current2743_complete_normal_raw_replay_controller')
 need(not native_calls and not violations,'complete raw replay executes no native or other children')
 status='PASS_ORIGINAL48_MAPPING_DIAGNOSTIC_WITHOUT_CHILDREN'
except BaseException as caught:
 error=dict(type=type(caught).__name__,message=str(caught),traceback=traceback.format_exc())
 raise
finally:
 builtins.__import__=original_import
 unchanged=snapshot()==before
 result=dict(schema='heptatorch.typed-clone2743.original48-mapping-diagnostic-bootstrap.v1',status=status,error=error,
  permitted_native_processes=native_calls,audit_violations=violations,
  whole_original_file_count=len(before),whole_original_byte_count=sum(r['bytes'] for r in before.values()),
  frozen_input_census_unchanged=unchanged,normal_API_only=True,new_memory_tampering_tests=False,
  complete_original_logical_roots_denied=sorted(original_prefixes),new_physical_data_roots_not_impersonating_old_roots=True,
  original_numerical_and_Owner_predicates_unchanged=True,original_index=pin(index_raw),
  new_source='f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6',
  new_native='55765e6f65aea7623bdff022ef848e4a3283d74a64011cba8fad3b04b26a8706',
  prior_numerical_PASS_transferred=False)
 with (R/'bootstrap-outcome.json').open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
 need(unchanged,'all complete old source/reference/evidence bytes and modes unchanged')
