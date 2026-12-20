"""Run only the real public192 source-reader callback; never run original35/native."""
import ast,copy,contextlib,hashlib,importlib.util,io,json,os,pathlib,stat,sys,time,traceback
R=pathlib.Path(__file__).resolve().parents[1]
REPO=pathlib.Path('/var/tmp/HeptaTorch-compatibility776-original35-ng-adapters-v1/ng-source33-candidate-v2/candidate')
MANAGED=('cases','common','native','derive736','run736','_current_public_f64_qualification')
def sha(b):return hashlib.sha256(b).hexdigest()
def physical(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def write(p,v):
 with p.open('x') as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def extract(raw,path,ns):
 t=ast.parse(raw);main=next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='main')
 fs=[copy.deepcopy(n) for n in main.body if isinstance(n,ast.FunctionDef) and n.name in ('stage','public192')]
 assert len(fs)==2
 exec(compile(ast.fix_missing_locations(ast.Module(body=fs,type_ignores=[])),str(path),'exec'),ns)
def main():
 out=R/'actual-v1';out.mkdir(exist_ok=False);(out/'cas').mkdir()
 begun=time.monotonic();ledger={};bind_events=[];profile_events=[];derivations=[];imports=[];blocked=[];attempts=[]
 def capture(p,raw=None):
  p=pathlib.Path(p).absolute();before=physical(p);b=p.read_bytes() if raw is None else raw
  assert stat.S_ISREG(before[2]) and before[-1]==1 and before==physical(p)
  h=sha(b)
  if str(p) in ledger:assert ledger[str(p)]['sha256']==h and ledger[str(p)]['physical']==before
  q=out/'cas'/h
  if not q.exists():
   with q.open('xb') as f:f.write(b)
  assert q.read_bytes()==b
  ledger[str(p)]={'bytes':len(b),'sha256':h,'mode':stat.S_IMODE(before[2]),'physical':before,'cas':str(q.relative_to(out))}
  return b
 def encode(v):
  if isinstance(v,bytes):
   h=sha(v);q=out/'cas'/h
   if not q.exists():q.write_bytes(v)
   assert q.read_bytes()==v
   return {'serialized_type':'bytes','bytes':len(v),'sha256':h,'cas':str(q.relative_to(out))}
  if isinstance(v,dict):return {str(k):encode(x) for k,x in v.items()}
  if isinstance(v,(tuple,list)):return [encode(x) for x in v]
  if isinstance(v,pathlib.Path):return str(v)
  if v is None or isinstance(v,(str,int,float,bool)):return v
  raise TypeError('unsupported actual derivation observation '+type(v).__name__)
 def audit(event,args):
  if event in ('subprocess.Popen','os.system','os.posix_spawn','os.posix_spawnp','pty.spawn'):
   blocked.append({'event':event,'arguments':repr(args)});raise RuntimeError('source-only callback must not launch child processes')
  if event=='import' and isinstance(args[0],str) and (args[0]=='torch' or args[0].startswith('torch.')):
   blocked.append({'event':event,'module':args[0]});raise RuntimeError('source-only callback must not import Torch')
  if event=='exec':
   p=getattr(args[0],'co_filename','')
   if isinstance(p,str) and p.startswith(str(REPO)+'/') and pathlib.Path(p).is_file():
    capture(pathlib.Path(p));imports.append(p)
 sys.addaudithook(audit)
 for p in [pathlib.Path(__file__),R/'source/before.py',R/'source/after.py',R/'source/apply.py',REPO/'tools/current_runtime/successor_admission/preflight_original.py',REPO/'tests/current_runtime_public_f64_logical192.py']:
  capture(p)
 executable=pathlib.Path(sys.executable).resolve()
 capture(executable)
 assert ledger[str(executable)]['sha256']=='56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574'
 sys.path.insert(0,str(REPO/'tests'))
 inp=load(REPO/'tests/numeric_predicates/run.py','source33_public192_real_inputs')
 inputs=inp.Inputs();original_bind=inputs.bind
 def bind(p,*a,**kw):
  try:b=original_bind(p,*a,**kw)
  except BaseException as e:
   bind_events.append({'path':str(p),'status':'REJECTED','error_type':type(e).__name__,'error':str(e)});raise
  capture(pathlib.Path(p),b);bind_events.append({'path':str(p),'bytes':len(b),'sha256':sha(b),'status':'BOUND'})
  return b
 inputs.bind=bind
 def profile(frame,event,arg):
  p=frame.f_code.co_filename;n=frame.f_code.co_name
  if p==str(REPO/'tests/current_runtime_public_f64_logical192.py') and n=='frozen_reader' and event in ('call','return'):
   profile_events.append({'event':event,'function':n,'filename':p,'result_type':type(arg).__name__ if event=='return' else None})
  if p==str(REPO/'tests/public_f64_logical/derive736.py') and n=='derive' and event=='return' and arg is not None:
   derivations.append(encode(arg))
 sys.setprofile(profile)
 try:
  for version in ['before','after']:
   case=out/version;case.mkdir();result={'stages':[],'failures':[]};raw=capture(R/'source'/(version+'.py'))
   ns={'ROOT':REPO,'inputs':inputs,'result':result,'output':case,'load':load,'time':time,'traceback':traceback,'json':json,'hashlib':hashlib,'save':lambda p,v:p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')}
   extract(raw,R/'source'/(version+'.py'),ns)
   prior_path=sys.path[:];prior_bytecode=sys.dont_write_bytecode;absent=object();prior_modules={k:sys.modules.get(k,absent) for k in MANAGED}
   start_bound=len(bind_events);start_events=len(profile_events);start_derive=len(derivations);buf=io.StringIO();start=time.monotonic()
   with contextlib.redirect_stdout(buf):ns['stage']('public192-complete-reader-source',ns['public192'])
   (case/'stdout.txt').write_text(buf.getvalue());(case/'stderr.txt').write_text('')
   restored=sys.path==prior_path and sys.dont_write_bytecode==prior_bytecode and all(sys.modules.get(k,absent) is v for k,v in prior_modules.items())
   assert restored,'actual frozen_reader must restore managed interpreter state'
   observation={'version':version,'stage':result['stages'][-1],'elapsed_seconds':time.monotonic()-start,'bind_events':bind_events[start_bound:],'reader_events':profile_events[start_events:],'derivation_returns':derivations[start_derive:],'managed_state_restored':restored,'legacy_lazy_result_is_not_gate_admission':version=='before','native_executed':False}
   write(case/'observation.json',observation);attempts.append(observation)
  if attempts[1]['stage']['status']=='PASS_SOURCE_ADMISSION_ONLY':
   observer=load(REPO/'tests/current_runtime_public_f64_logical192.py','source33_public192_actual_finally_probe')
   prior_path=sys.path[:];prior_bytecode=sys.dont_write_bytecode;absent=object();prior_modules={k:sys.modules.get(k,absent) for k in MANAGED}
   class ActualBodyProbeError(Exception):pass
   try:
    with observer.frozen_reader(REPO,inputs):raise ActualBodyProbeError('actual full source-reader body exception')
   except ActualBodyProbeError:
    final_probe={'status':'EXPECTED_EXCEPTION_PROPAGATED','traceback':traceback.format_exc(),'managed_state_restored':sys.path==prior_path and sys.dont_write_bytecode==prior_bytecode and all(sys.modules.get(k,absent) is v for k,v in prior_modules.items())}
   else:raise AssertionError('actual context manager suppressed body error')
   assert final_probe['managed_state_restored']
   write(out/'actual-finally-exception.json',final_probe)
  recheck=inputs.recheck();assert recheck is None,recheck
 finally:sys.setprofile(None)
 for p,row in ledger.items():
  assert physical(pathlib.Path(p))==row['physical'] and sha(pathlib.Path(p).read_bytes())==row['sha256']
 write(out/'complete-inputs.json',ledger);write(out/'registered-inputs.json',inputs.records);write(out/'all-bind-events.json',bind_events);write(out/'all-reader-events.json',profile_events);write(out/'all-derivation-returns.json',derivations);write(out/'complete-imports.json',sorted(set(imports)))
 passed=attempts[1]['stage']['status']=='PASS_SOURCE_ADMISSION_ONLY'
 assert attempts[0]['stage']['result_type']=='_GeneratorContextManager' and attempts[0]['reader_events']==[]
 report={'status':'PASS_REAL_PUBLIC192_SOURCE_CONTEXT_ONLY' if passed else 'BLOCKED_REAL_PUBLIC192_SOURCE_CONTEXT','repository':str(REPO),'interpreter':{'path':str(executable),'version':sys.version,**ledger[str(executable)]},'elapsed_seconds':time.monotonic()-begun,'attempts':[{k:v for k,v in a.items() if k not in ('bind_events','reader_events','derivation_returns')} for a in attempts],'complete_input_count':len(ledger),'registered_input_count':len(inputs.records),'all_inputs_physically_unchanged':True,'blocked_child_or_torch_events':blocked,'actual_derivation_return_count':len(derivations),'public192_numeric_executed':False,'native_executed':False,'Torch_executed':False,'full33_executed':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False}
 write(out/'report.json',report);print(json.dumps({'status':report['status'],'inputs':len(ledger),'registered_inputs':len(inputs.records),'derivation_returns':len(derivations),'old_lazy_result_not_admission':True,'new_stage_status':attempts[1]['stage']['status'],'native_executed':False},sort_keys=True));return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
