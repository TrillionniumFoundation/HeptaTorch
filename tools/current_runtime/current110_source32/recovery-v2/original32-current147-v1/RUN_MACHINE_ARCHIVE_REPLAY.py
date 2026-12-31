"""Read-only, actual full-machine adapter regression on a fixed original CI ZIP.

This checks the machine component only.  No full SOURCE success or original32
qualification is manufactured, and no native/compiler/model process is started.
"""
import ast,hashlib,json,os,resource,signal,sys,time,traceback,types,zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ZIP=Path('/workspace/heptatorch-precision-capacity-repaired-run-52901716347/durable-recovery/complete.zip')
ZIP_PIN={'bytes':73749709,'sha256':'aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd'}
OUT=ROOT/'machine-archive-replay-v1'

def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(path,raw):return dict(path=str(path),**pin(raw))
def module(name,path):
 raw=path.read_bytes();ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path)
 sys.modules[name]=m;exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m,raw
def stable_zip_pin():
 h=hashlib.sha256();total=0
 with ZIP.open('rb')as f:
  a=os.fstat(f.fileno())
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);total+=len(b)
  b=os.fstat(f.fileno())
 names=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
 need(all(getattr(a,k)==getattr(b,k)==getattr(ZIP.stat(),k)for k in names),'entire fixed ZIP stable')
 result=dict(bytes=total,sha256=h.hexdigest());need(result==ZIP_PIN,'entire fixed original ZIP')
 return result

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'isolated pure replay')
 need(not OUT.exists(),'fresh local replay record');OUT.mkdir()
 resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 signal.signal(signal.SIGALRM,lambda *unused:(_ for _ in()).throw(TimeoutError('local complete machine replay 180s')))
 signal.alarm(180);started=time.monotonic();cpu=time.process_time()
 report=dict(schema='heptatorch.current110.source147.original32-ci-machine-actual-replay.v1',status='FAIL',
  archive=dict(path=str(ZIP),**ZIP_PIN),source147_status='unknown_unfenced',full_SOURCE_admission=None,
  original32_qualification=None,native_or_compiler_or_model_started=False,
  local_test_resource=dict(cpu_seconds=120,alarm_seconds=180,address_space_bytes=2147483648),
  original32_resource_unchanged=dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648))
 try:
  stable_zip_pin();z=zipfile.ZipFile(ZIP)
  names=z.namelist();need(len(names)==len(set(names))==12075,'entire fixed ZIP membership')
  for name in names:
   p=Path(name);need(not p.is_absolute()and '..'not in p.parts and str(p)==name,'ordinary ZIP member name')
  cq=json.loads(z.read('native/result/REQUEST.json'));mq=json.loads(z.read('machine/result/REQUEST.json'))
  cold=json.loads(z.read('native/result/REPORT.json'));machine=json.loads(z.read('machine/result/REPORT.json'))
  outer=json.loads(z.read('machine/REPORT.json'));profile=json.loads(z.read('restored/PROFILE.json'))
  ci_root=Path(cq['output']).parent.parent;package=Path(cq['package']);repo=package.parent.parent
  need(ci_root.name=='heptatorch-current110-capacity-52901716347-1'
       and outer['head']=='b6bbc25ef118ae630be1dc510a77444eba1cb8a6','exact original CI invocation')
  M,mraw=module('_actual_source147_machine_bridge',ROOT/'prepared-v2/CI_MACHINE_BINDING.py')
  X,xraw=module('_actual_source147_original32_executor',ROOT/'prepared-v2/EXECUTOR.source147.py')
  extra={};mapping={};observed={};calls=[];proof_events=[];fault_events=[];fault=None
  def add(path,raw,basis):
   path=str(path);entry=row(path,raw)
   need(path not in extra or extra[path][1]==entry,'one exact explicit local evidence identity')
   extra[path]=(raw,entry,basis)
  snapshot={cq['controller']['path']:'native/result/CONTROLLER.py',
            cq['entry']['path']:'native/result/current110.py',
            mq['controller']['path']:'machine/result/CONTROLLER.py',
            str(Path(cq['controller']['path']).with_name('CHECK_COMPLETE_ORIGINAL_HEADER.py')):
             'capacity-prepare/result/controls/CHECK_COMPLETE_ORIGINAL_HEADER.py'}
  driver=ROOT/'original/CI_DRIVER_B6BBC25.py';draw=driver.read_bytes()
  need(pin(draw)==dict(bytes=94549,sha256='a2f5975440cd3aee0353f402c3135cd8ecdd9dd0ec616d8a4b551e5e3645cf51'),'whole exact original CI driver from tested commit')
  add(repo/'tools/current_runtime/current110_capacity_ci.py',draw,'exact Git file at original CI head b6bbc25ef118ae630be1dc510a77444eba1cb8a6')
  admission_raw=(ROOT/'prepared-v2/CI_ADMISSION.py').read_bytes();admission_row=row(ROOT/'prepared-v2/CI_ADMISSION.py',admission_raw)
  add(admission_row['path'],admission_raw,'unchanged complete 34307-byte common admission')
  canonical_raw=(ROOT.parent/'heptatorch-source32-current147-integration-v1/query147/metadata/SOURCE_INDEX.json').read_bytes()
  canonical=json.loads(canonical_raw);canonical_row=row('/heptatorch/current110-source147-inputs-v1/SOURCE_INDEX.json',canonical_raw)
  add(canonical_row['path'],canonical_raw,'whole fixed SOURCE147 unqualified canonical input index')
  for g,prefix,count in [('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)]:
   need(len(canonical[g])==count,'all110 exact SOURCE input members')
   for n,r in canonical[g].items():
    member='restored/'+prefix+'/'+n;raw=z.read(member)
    need(pin(raw)=={k:r[k]for k in('bytes','sha256')},'whole current SOURCE/archived CI source identity')
    mapping[r['path']]=member
  def resolve(path):
   path=str(path)
   if path in extra:return extra[path][0],extra[path][2]
   if path in mapping:member=mapping[path]
   elif path in snapshot:member=snapshot[path]
   elif Path(path).is_relative_to(ci_root):member=Path(path).relative_to(ci_root).as_posix()
   elif Path(path).is_relative_to(package):member='restored/'+Path(path).relative_to(package).as_posix()
   else:raise FileNotFoundError('no exact original ZIP input mapping: '+path)
   need(member in names,'complete existing ZIP member '+member)
   return z.read(member),'exact ZIP member '+member
  def read(entry):
   nonlocal fault
   raw,basis=resolve(entry['path']);need(pin(raw)=={k:entry[k]for k in('bytes','sha256')},'whole archived actual input '+entry['path'])
   previous=observed.get(entry['path']);need(previous is None or previous['row']==entry,'one complete original identity')
   observed[entry['path']]=dict(row=dict(entry),basis=basis)
   frames,all64=X.frame_chain();functions=[f['function']for f in frames]
   calls.append(dict(path=entry['path'],**pin(raw)))
   if entry['path']==machine['complete_machine_proof']['compressed']['path']:
    proof_events.append(dict(functions=functions,all64_machine_recomputed=all64))
   if fault is not None and entry['path']==fault['path']:
    fault_events.append(dict(functions=functions,all64_machine_recomputed=all64))
    if fault['kind']=='missing':raise FileNotFoundError('controlled absence of actual frozen input: '+entry['path'])
    return raw[:-1]+bytes([raw[-1]^1])
   return raw
  def observe(path):
   raw,basis=resolve(path);r=row(path,raw);need(read(r)==raw,'whole metadata acquire and reread');return r,raw
  A=M.admission_module(read,admission_row)
  lock,actual=A.ci_locks(observe,package,Path(cq['output'])/'REPORT.json',Path(mq['output'])/'REPORT.json',outer['head'])
  declaration=dict(schema='heptatorch.current110.source147.original32-ci-machine-inputs.v1',build=actual['build'],native=actual['native'],
   original_request=actual['machine']['request'],controller=actual['machine']['controller'],source_index=actual['source_index'],actual_proof=actual['machine_proof'])
  dr=enc(declaration);drow=row(ROOT/'machine-archive-replay-v1/CI_MACHINE_INPUTS.json',dr);add(drow['path'],dr,'new explicit input-role declaration; original actual records unchanged')
  request=dict(schema='heptatorch.current110.source147.original32-ci-machine.v1',ready=True,admission=admission_row,
   controller=actual['machine']['controller'],machine_request=drow,source_index=canonical_row,source_lock=lock,actual_lock=actual,
   native=actual['native'],actual_proof=actual['machine_proof'],full_SOURCE_admission=None)
  report['machine_request']=request;report['controls']=[]
  guard=X.NoEffects()
  with guard:
   index,fact=M.verify_machine_only(read,request)
  need(index==canonical and not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue(),'whole successful read-only machine replay')
  need(proof_events and all(e['all64_machine_recomputed']for e in proof_events),'every archived proof read follows actual all64 recomputation')
  report['controls'].append(dict(name='whole_actual_64_machine_replay',status='PASS',archived_proof_read_events=list(proof_events)))
  factraw=enc(fact);(OUT/'COMPLETE_MACHINE_FACT.json').write_bytes(factraw)
  report['complete_machine_fact']=row(OUT/'COMPLETE_MACHINE_FACT.json',factraw)
  report['positive_read_count']=len(calls);report['positive_complete_input_count']=len(observed)
  proof_events.clear();fault_events.clear()
  build=json.loads(z.read('native/result/cold/build.json'));u=build['units'][0]
  fault=dict(kind='missing',path=str(Path(actual['build']['path']).parent/(u['name']+'.o')))
  try:
   with guard:M.verify_machine_only(read,request)
  except FileNotFoundError as error:
   need('controlled absence' in str(error) and fault_events and all('replay_complete_machine'in e['functions']for e in fault_events),'actual original29 phase')
   report['controls'].append(dict(name='original29_actual_missing_object',status='PASS_EXPECTED_REFUSAL',events=list(fault_events),error=str(error)))
  else:raise AssertionError('missing object was accepted')
  need(not guard.events and not proof_events,'missing object cannot read the archived machine proof first')
  fault_events.clear();fault=dict(kind='flip',path=actual['machine_proof']['compressed']['path'])
  try:
   with guard:M.verify_machine_only(read,request)
  except AssertionError as error:
   need('whole current read' in str(error) and fault_events and all(e['all64_machine_recomputed']and 'verify_machine_only'in e['functions']for e in fault_events),'actual original30 late proof phase')
   report['controls'].append(dict(name='original30_actual_late_proof_fault',status='PASS_EXPECTED_REFUSAL',events=list(fault_events),error=str(error)))
  else:raise AssertionError('late proof corruption was accepted')
  need(not guard.events,'no negative effect attempt');fault=None
  stable_zip_pin();z.close();report['status']='PASS_COMPLETE_RECORDED_CI_MACHINE_AND_LATE_FAULT_REGRESSIONS_ONLY'
  report['all_actual_input_rows']=[observed[k]for k in sorted(observed)]
  report['complete_read_calls']=len(calls);report['all_original_archive_bytes_unchanged']=True
 except BaseException as error:
  report['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  raw=enc(report);(OUT/'REPORT.json').write_bytes(raw)
  print(json.dumps(dict(status=report['status'],report=row(OUT/'REPORT.json',raw),error=report.get('error'),elapsed_seconds=report['elapsed_seconds']),sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1

if __name__=='__main__':raise SystemExit(main())
