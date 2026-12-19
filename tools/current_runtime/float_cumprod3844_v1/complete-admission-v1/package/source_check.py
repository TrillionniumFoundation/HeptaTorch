"""Closed complete parent/current sources and exact original native-reader blocks."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def validate():
 lock_raw=(HERE/'source-lock.json').read_bytes();lock=json.loads(lock_raw);rows=lock['files']
 names={r['path']for r in rows}|{'source-lock.json'}
 need(lock['schema']=='heptatorch.cumprod3844.complete-admission-source.v1'and len(names)==len(rows)+1==115
      and not any(p.is_symlink()for p in HERE.rglob('*'))
      and{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==names,'entire closed115 source files')
 data={};pins={}
 for name in sorted(names):
  p=HERE/name;s=p.lstat();raw=p.read_bytes();t=p.lstat()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
       and all(getattr(s,k)==getattr(t,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),
       'complete stable ordinary source')
  data[name]=raw;pins[name]=pin(raw)
  if p.suffix=='.py':ast.parse(raw)
 for row in rows:need(pins[row['path']]=={k:row[k]for k in('bytes','sha256')}and row['mode']==0o644,'every complete frozen source')
 previous=load(HERE/'basis3840/source_check.py','cumprod3844_whole_original78_source_gate').validate()
 need(previous['source_files']==78,'complete original78 source gate unchanged')
 need(data['run_admission.py']==data['basis3840/run_admission.py'],'whole original no-process/no-Torch CLI')
 old=data['basis3840/admission.py'].decode();new=data['source_evidence.py'].decode();record=json.loads(data['reader-block-inverses.json'])
 def block(source,start,stop):return source[source.index(start):source.index(stop,source.index(start))]
 before=block(old,' P=module(frozen/"linker_input32_v1/portable.py"',' phases=[]')
 after=block(new,' P=module(frozen/"linker_input32_v1/portable.py"',' return dict(sides=sides,')
 need(before.count('==3636')==after.count('==3640')==1 and after.replace('==3640','==3636',1)==before,
      'entire original native product/object/ABI/link-frame/stack and64 process reader preserved')
 need(record['native']==dict(before=pin(before.encode()),after=pin(after.encode()),edits=[dict(before='==3636',after='==3640',count=1)]),
      'complete native reader inverse record')
 before=block(old,' adapter_lock=json.loads(',' expected_pair_inputs=')
 after=block(new,' adapter_lock=json.loads(',' return dict(original_projection=projection,')
 recovered=after.replace('source_root/"aggregate.hepta"','source_root/"grafted/aggregate.hepta"').replace('==3640','==3636')
 need(after.count('source_root/"aggregate.hepta"')==2 and after.count('==3640')==1 and recovered==before,
      'entire original reachability, retained800, full inverse and refusal reader preserved')
 need(record['projection']==dict(before=pin(before.encode()),after=pin(after.encode()),
      edits=[dict(before='source_root/"grafted/aggregate.hepta"',after='source_root/"aggregate.hepta"',count=2),
             dict(before='==3636',after='==3640',count=1)]),'complete projection reader inverse record')
 L=load(HERE/'basis3840/admission.py','cumprod3844_parent_constants');E=load(HERE/'source_evidence.py','cumprod3844_new_constants')
 J=load(HERE/'admission.py','cumprod3844_current_constants')
 need(L.LIMITS==E.LIMITS and L.BAD==E.BAD and L.LINKER_DERIVATION==E.LINKER_DERIVATION
      and L.BASIS_LOCK==E.BASIS_LOCK and J.SOURCE==E.SOURCE and J.NATIVE==E.NATIVE and J.PARENT==L.SOURCE,
      'all fourteen original limits, process failures and current whole identities')
 for filename in('build-inverse.json','repair-build-inverse.json'):
  inverse=json.loads(data['runtime/native-package/'+filename])
  source='basis-build.py'if filename=='build-inverse.json'else'basis-before-repair-build.py'
  target='basis-before-repair-build.py'if filename=='build-inverse.json'else'build.py'
  before=data['runtime/native-package/'+source];after=data['runtime/native-package/'+target]
  need(pin(before)==inverse['before']and pin(after)==inverse['after'],'entire paired builder inverse pins')
  current=before.decode()
  for edit in inverse['edits']:
   need(current.count(edit['before'])==edit.get('count',1),'entire paired forward occurrence');current=current.replace(edit['before'],edit['after'],edit.get('count',1))
  need(current.encode()==after,'whole paired builder forward')
  for edit in reversed(inverse['edits']):
   need(current.count(edit['after'])==edit.get('count',1),'entire paired inverse occurrence');current=current.replace(edit['after'],edit['before'],edit.get('count',1))
  need(current.encode()==before,'whole original paired builder recovered')
 for name,raw in data.items():need((HERE/name).read_bytes()==raw,'every complete original/current source reread')
 return dict(status='PASS_COMPLETE115_SOURCES_AND_WHOLE_ORIGINAL_READERS_ONLY',source_files=115,files=pins,
     original78_source_gate=previous,all_original14_limits_preserved=True,whole_original_CLI_unchanged=True,
     native_reader_inverse=record['native'],projection_reader_inverse=record['projection'],
     native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
