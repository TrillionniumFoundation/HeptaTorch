#!/usr/bin/env python3
"""Run the exact combined2806 complete160 producer with unchanged bounded original-path relocation."""
import builtins,hashlib,importlib.util,json,os,pathlib,stat,sys,traceback,types
from pathlib import Path
R=Path('/data/heptatorch-native-combined2806-retained160-normal-v1')
RESTORED=Path('/data/heptatorch-root26f138-r33-native2743/normal4-basis-restored')
TREE=RESTORED/'tree'
NEW=R/'retainedview160-current2806-v1'
SOURCE=NEW/'source'
INDEX=Path('/data/heptatorch-native2743-normal144-execution-v2/repository/reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json')
BINARY=Path('/data/heptatorch-native-combined2806-retained160-candidate-v1/paired/native-first/heptatorch')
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
for new_path in (R,RESTORED,TREE,NEW,SOURCE,INDEX,BINARY):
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
scopes=(str(TREE)+os.sep,str(SOURCE)+os.sep)
def imported(name,globals=None,locals=None,fromlist=(),level=0):
 if name=='pathlib' and str((globals or {}).get('__file__','')).startswith(scopes):return facade
 return original_import(name,globals,locals,fromlist,level)
violations=[];native_calls=[]
def audit(event,args):
 if event=='subprocess.Popen':
  executable=os.fsdecode(args[0]);argv=[os.fsdecode(x) for x in args[1]]
  if executable!=str(BINARY) or argv!=[str(BINARY)]:
   violations.append(dict(event=event,executable=executable,argv=argv));raise RuntimeError('only the exact new native application may start')
  native_calls.append(dict(executable=executable,argv=argv))
 if event=='os.fork':
  frame=sys._getframe(1)
  owner_file=str(TREE/(index['frozen_root'].lstrip('/')+'/data/heptatorch-26f138-recovery/native_gap/retained2478-gates-draft-v1/source/tests/differentiable_view_native_review/owner_client.py'))
  instance=frame.f_locals.get('self')
  need(frame.f_code.co_filename==owner_file and frame.f_code.co_name=='__init__'
       and instance is not None and str(instance.executable)==str(BINARY)
       and instance.binary_sha256=='94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac'
       and len(native_calls)<160,'only the complete original OwnerSession constructor may fork the exact new ELF')
  native_calls.append(dict(executable=str(BINARY),argv=[str(BINARY)],method='original OwnerSession fork/exec'))
 if event=='os.exec':
  need(os.fsdecode(args[0])==str(BINARY) and [os.fsdecode(x) for x in args[1]]==[str(BINARY)]
       and args[2]=={'PATH':''},'exact original OwnerSession exec contract')
 if event=='os.system' or event.startswith(('os.spawn','os.posix_spawn')):
  violations.append(event);raise RuntimeError('no other process creation')
 if event=='import' and str(args[0]).split('.')[0]=='torch':
  violations.append(event);raise RuntimeError('this producer compares the complete fixed actual reference; it does not import Torch')
 if event=='open' and isinstance(args[0],(str,bytes)):
  p=os.path.abspath(os.fsdecode(args[0]))
  if old_host_path(p):
   violations.append(p);raise RuntimeError('unrestored original-host path access forbidden')
sys.addaudithook(audit)
builtins.__import__=imported
status='FAIL_BEFORE_OR_DURING_NEW_NATIVE'
error=None
try:
 common=FrozenPath('/data/heptatorch-26f138-clone720-common2662-v1/source/tests/rankn_clone_retain_grad_common_v1/profile.py')
 need(pin(common.read_bytes())['sha256']=='04923aa5199eacab9afb4cf0f8a6ab87404a6451f341eacf89091a6d99be640a','whole unchanged original plain transport profile')
 load(common,'profile')
 sys.path.insert(0,str(SOURCE))
 producer=load(SOURCE/'run.py','current2748_normal_retainedview160_producer')
 producer.main()
 need(len(native_calls)==160 and not violations,'exactly 160 normal new-native child processes')
 status='PASS_NEW_COMBINED2806_RETAINED_VIEW160_NATIVE'
except BaseException as caught:
 error=dict(type=type(caught).__name__,message=str(caught),traceback=traceback.format_exc())
 raise
finally:
 builtins.__import__=original_import
 unchanged=snapshot()==before
 result=dict(schema='heptatorch.combined2806.normal160-bootstrap.v1',status=status,error=error,
  permitted_native_processes=native_calls,audit_violations=violations,
  whole_original_file_count=len(before),whole_original_byte_count=sum(r['bytes'] for r in before.values()),
  frozen_input_census_unchanged=unchanged,normal_API_only=True,new_memory_tampering_tests=False,
  complete_original_logical_roots_denied=sorted(original_prefixes),new_physical_data_roots_not_impersonating_old_roots=True,
  original_numerical_and_Owner_predicates_unchanged=True,original_index=pin(index_raw),
  new_source='5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e',
  new_native='94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac',
  prior_numerical_PASS_transferred=False)
 with (NEW/'bootstrap-outcome.json').open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
 need(unchanged,'all complete old source/reference/evidence bytes and modes unchanged')
