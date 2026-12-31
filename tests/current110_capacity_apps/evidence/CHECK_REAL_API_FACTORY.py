import hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-precision-capacity-applications-v2')
prefix=(ROOT/'CHECK_GENUINE_ENDPOINT.v2.py').read_text().split('resource.setrlimit(resource.RLIMIT_AS',1)[0]
exec(compile(prefix,'complete_actual_reader.py','exec',dont_inherit=True,optimize=0),globals())
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(90,90));signal.alarm(120)
start=time.monotonic();cpu=time.process_time();result=dict(schema='heptatorch.capacity-applications.actual-api-factory-local.v2',status='FAIL',native_execution=False,CI_application_executed=False,original_genuine_CI='52890534942',historical_documents_rewritten=False)
code=1
def load(name,path):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path);m.__dict__.update(need=need,pin=pin,enc=enc,parse=parse,Path=Path)
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
try:
 A=load('_candidate_api_gate',ROOT/'prepared/CI_ADMISSION.py')
 F=load('_candidate_api_factory',ROOT/'prepared/FACTORY.py')
 E=load('_candidate_api_entry',ROOT/'prepared/current110_capacity_api112.py')
 lock,actual=A.ci_locks(observe,RUN/'capacity-prepare/result/package',RUN/'capacity-native/result/REPORT.json',RUN/'capacity-machine/result/REPORT.json',HEAD)
 assets={n:(ROOT/'prepared/CI_ADMISSION.py').read_bytes()if n=='CI_ADMISSION.py'else(REPO/'tools/current_runtime/current110_api112'/n).read_bytes()for n in F.INPUT_PINS}
 files,fact=F.derive(assets,lock,actual,read,str(RUN/'capacity-api112/result/probe'),'/usr/bin/python3')
 q=parse(files['REQUEST.ready.json']);bound=parse(files['SOURCE_LOCK.json'])
 refusals=E.refusal_checks(A,q,bound,actual)
 need(len(refusals)==14 and all(r['status']=='PASS_EXPECTED_REFUSAL'for r in refusals),'all14 unchanged original admission refusals')
 need(q['cases']==parse(assets['ORIGINAL_PLAN.json'])and len(q['cases'])==112,'entire original112 plan unchanged')
 need(len(files['RUN_PUBLIC_API.ready.py'])+1<=131072,'actual complete generated controller fits original exec argument')
 out=ROOT/'real-api-factory';out.mkdir()
 rows={}
 for n,raw in files.items():
  with(out/n).open('xb')as f:f.write(raw)
  need((out/n).read_bytes()==raw,'complete local factory output');rows[n]=pin(raw)
 result.update(status='PASS_FULL_API_FACTORY_AND_ALL14_ORIGINAL_REFUSALS_LOCAL_ONLY',files=rows,preparation=fact,refusals=refusals,original_case_count=112,original_complex_case_count=18,complete_generated_controller_bytes=len(files['RUN_PUBLIC_API.ready.py']),full_original_worker_unchanged=True)
 code=0
except BaseException as e:result.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:
 signal.alarm(0);result.update(elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,whole_reads=READS,local_resource_limits=dict(rlimit_as_bytes=536870912,cpu_seconds=90,alarm_seconds=120,not_a_cgroup_MemoryMax_measurement=True))
 with(ROOT/'LOCAL_API_FACTORY_ACTUAL.json').open('xb')as f:f.write(enc(result))
 print(json.dumps({k:result.get(k)for k in('status','error_type','error','elapsed_seconds','cpu_seconds','maxrss_kib','whole_reads','complete_generated_controller_bytes')},sort_keys=True))
raise SystemExit(code)
