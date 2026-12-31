"""Execute materialization, complete source preflight and recorded native-byte binding."""
from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time
ROOT=Path(__file__).resolve().parent
WORK=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-formal-v1')
PACKAGE=WORK/'formal-combined/package'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def limits():
 os.setsid();resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
def run(name,script,args):
 out=ROOT/'actual-read-checks'/name;out.mkdir(parents=True);before=script.read_bytes();argv=[sys.executable,'-I','-S','-B',str(script),*args];start=time.monotonic();timeout=False;old=resource.getrusage(resource.RUSAGE_CHILDREN)
 with (out/'stdout.log').open('xb')as so,(out/'stderr.log').open('xb')as se,open('/dev/null','rb')as null:
  p=subprocess.Popen(argv,cwd=PACKAGE,stdin=null,stdout=so,stderr=se,preexec_fn=limits)
  try:p.wait(timeout=180)
  except subprocess.TimeoutExpired:timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait()
 usage=resource.getrusage(resource.RUSAGE_CHILDREN);stdout=(out/'stdout.log').read_bytes();stderr=(out/'stderr.log').read_bytes();assert script.read_bytes()==before
 report=dict(schema='heptatorch.physical-u8-bulk-io-formal.actual-local-read-stage.v1',stage=name,argv=argv,cwd=str(PACKAGE),script=pin(before),local_capture_limits=dict(cpu_seconds=120,wall_seconds=180,address_space_bytes=2*1024**3),elapsed_seconds=time.monotonic()-start,observed_child_user_seconds=usage.ru_utime-old.ru_utime,observed_child_system_seconds=usage.ru_stime-old.ru_stime,exit_code=p.returncode,timed_out=timeout,child_reaped=True,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,production_CI_resource_limits_modified=False,native_executed=False)
 with (out/'PROCESS.json').open('xb')as f:f.write(enc(report))
 assert p.returncode==0 and not timeout,(name,stderr.decode())
 return report
def main():
 stages=[]
 stages.append(run('materialization',PACKAGE/'tools/current_runtime/materialize_current110_capacity_souget_physical_u8_bulk_io.py',['--repository',str(PACKAGE),'--output',str(WORK/'actual-materialization'),'--install-missing']))
 b=(WORK/'actual-materialization/SOURCE_TRANSPLANT_REPORT.json').read_bytes();j=json.loads(b);assert j['whole_source_files']==110 and j['complete_forward_steps']==j['complete_reverse_steps']==67 and j['complete_reverse_equals_original110']and not j['native_tools_executed']
 with (ROOT/'ACTUAL_SOURCE_MATERIALIZATION.json').open('xb')as f:f.write(b)
 stages.append(run('preflight',PACKAGE/'tests/current110_capacity_souget_physical_u8_bulk_io/CHECK_FORMAL.py',['--repo',str(PACKAGE),'--output',str(ROOT/'ACTUAL_SOURCE_PREFLIGHT.json')]))
 stages.append(run('existing-native-binding',ROOT/'BIND_EXISTING_BULK_DIAGNOSTIC.py',[]))
 result=dict(schema='heptatorch.physical-u8-bulk-io-formal.complete-local-read-checks.v1',status='PASS_MATERIALIZATION_PREFLIGHT_AND_RECORDED_NATIVE_BINDING',stages=stages,materialization=pin(b),preflight=pin((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes()),binding=pin((ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json').read_bytes()),fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None,native_executed=False)
 with (ROOT/'ACTUAL_LOCAL_READ_CHECKS.json').open('xb')as f:f.write(enc(result))
 print(json.dumps(dict(status=result['status'],stages=[{k:x[k]for k in('stage','elapsed_seconds','exit_code')}for x in stages],report=pin(enc(result)),preflight=result['preflight'],binding=result['binding']),sort_keys=True))
if __name__=='__main__':main()
