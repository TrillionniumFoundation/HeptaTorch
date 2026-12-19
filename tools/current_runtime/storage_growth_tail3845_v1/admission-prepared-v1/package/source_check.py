"""Closed complete parent/current readers with whole-file inverse controls."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat,sys
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def validate():
 lock_raw=(HERE/'source-lock.json').read_bytes();lock=json.loads(lock_raw);rows=lock['files'];names={r['path']for r in rows}|{'source-lock.json'}
 need(lock['schema']=='heptatorch.storagegrowth3845.complete-admission-source.v1'and len(names)==len(rows)+1==175,
      'entire fixed175 source population')
 need(not any(p.is_symlink()for p in HERE.rglob('*'))and{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==names,
      'closed entire current and parent source tree')
 data={};pins={}
 for name in sorted(names):
  p=HERE/name;s=p.lstat();b=p.read_bytes();t=p.lstat()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
       and all(getattr(s,k)==getattr(t,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),
       'complete stable exact-mode source')
  data[name]=b;pins[name]=pin(b)
  if name.endswith('.py'):ast.parse(b)
 for r in rows:need(pins[r['path']]=={k:r[k]for k in('bytes','sha256')}and r['mode']==0o644,'each entire frozen source member')
 oldgate=load(HERE/'basis3844/source_check.py','storagegrowth3845_complete_original115_source').validate()
 need(oldgate['source_files']==115,'whole original115 source gate actually executed')
 def inverse(current,original,record):
  inv=json.loads(data[record]);raw=data[current];basis=data[original]
  need(pin(raw)==inv['current']and pin(basis)==inv['original'],'complete inverse identities')
  for row in reversed(inv['edits']):
   after=row['after'].encode();before=row['before'].encode();count=row['occurrences']
   need(raw.count(after)==count,'whole inverse exact occurrences');raw=raw.replace(after,before,count)
  need(raw==basis,'whole original file restored')
  for row in inv['edits']:
   after=row['after'].encode();before=row['before'].encode();count=row['occurrences']
   need(raw.count(before)==count,'whole forward exact occurrences');raw=raw.replace(before,after,count)
  need(raw==data[current],'whole current file reproduced')
  return dict(original=pin(basis),current=pin(raw),edits=len(inv['edits']),whole_inverse=True)
 recovered={}
 for current,original,record in [
  ('admission.py','basis3844/admission.py','admission-inverse.json'),
  ('source_evidence.py','basis3844/source_evidence.py','evidence-inverse.json'),
  ('runtime/native-package/build.py','inverses/native/basis-build.py','inverses/native/build.py-inverse.json'),
  ('runtime/native-package/check_repaired.py','inverses/native/basis-check_repaired.py','inverses/native/check_repaired.py-inverse.json'),
  ('runtime/repair-package/repair.py','inverses/native/basis-repair.py','inverses/native/repair.py-inverse.json'),
  ('runtime/guard.py','inverses/guard/basis-guard.py','inverses/guard/guard.py-inverse.json'),
  ('runtime/prepare_projection.py','inverses/guard/basis-prepare_projection.py','inverses/guard/prepare_projection.py-inverse.json'),
  ('runtime/repair-package/repack.py','inverses/repack/basis-repack3844.py','inverses/repack/successor-inverse.json')]:recovered[current]=inverse(current,original,record)
 need(data['run_admission.py']==data['basis3844/run_admission.py'],'complete original standalone no-process/no-Torch CLI')
 need(data['runtime/repair-package/refine_partition_v3.py']==data['basis3844/runtime/repair-package/refine_partition_v3.py'],
      'whole original complete refinement algorithm')
 old=json.loads(data['inverses/projection/original-policy.json']);new=json.loads(data['runtime/expected-projection-package/policy.json'])
 back=dict(new);back['source']=old['source'];back['original_projection']=old['original_projection']
 need(back==old and new['budgets']==old['budgets'],'only two policy values and no original budget changes')
 oldE=load(HERE/'basis3844/source_evidence.py','storagegrowth3845_old_constants');E=load(HERE/'source_evidence.py','storagegrowth3845_current_constants')
 J=load(HERE/'admission.py','storagegrowth3845_current_J');L=load(HERE/'basis3844/admission.py','storagegrowth3845_original_J')
 need(E.LIMITS==oldE.LIMITS and E.BAD==oldE.BAD and E.LINKER_DERIVATION==oldE.LINKER_DERIVATION
      and E.BASIS_LOCK==oldE.BASIS_LOCK and E.CANONICAL==oldE.CANONICAL and J.PARENT==L.SOURCE
      and J.SOURCE==E.SOURCE and J.NATIVE==E.NATIVE,'all original limits and identity joins')
 Q=load(HERE/'parent_reproduction.py','storagegrowth3845_timing_inverse_controls');T=load(HERE/'trace_controls.py','storagegrowth3845_timing_controls');controls=T.run(Q)
 for n,b in data.items():need((HERE/n).read_bytes()==b,'all complete source bytes unchanged at completion')
 return dict(status='PASS_COMPLETE175_SOURCES_AND_WHOLE_ORIGINAL_READERS_ONLY',source_files=175,files=pins,
  original115_source_gate=oldgate,whole_file_inverses=recovered,all_original14_limits_preserved=True,
  whole_original_CLI_unchanged=True,parent_trace_controls=controls,
  native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
