#!/usr/bin/env python3
"""Exercise real whole-source derivation and binding before the formal service."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback,types
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'complete preflight output inverse')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for key in('package','reader','workflow','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'fresh complete source preflight');a.output.mkdir(parents=True);start=time.monotonic();error=None;result={};processes=[]
 try:
  raw=(a.package/'READBACK_PIPELINE.py').read_bytes();P=types.ModuleType('_complete_fixed_readback_control');P.__file__=str(a.package/'READBACK_PIPELINE.py');exec(compile(raw,P.__file__,'exec'),P.__dict__);manifest,source_rows=P.package_inputs(a.package);need((P.INNER,P.OUTER,P.MEMORY)==(1500,1800,4294967296),'original child/outer/aggregate limits retained')
  for name in source_rows:
   if name.endswith('.py'):compile((a.package/name).read_bytes(),name,'exec')
  reader_rows=P.fixed_reader(a.reader,a.package/'LIVE_READER_PINS.json',a.output/'fixed-live-reader');R=P.resource_module(a.package,a.output);need(R.duration_seconds('25min')==1500 and R.duration_seconds('30min')==1800 and R.duration_seconds('1500s')==1500 and R.duration_seconds('1800s')==1800,'whole original Decimal duration parser used at actual budgets')
  try:R.observe_limits('heptatorch-current110-unregistered-readback-0-1',19,memory_max=4294967296,wall_seconds=1800)
  except ValueError as e:need(str(e)=='explicit CI stage service name required','exact original unknown-service refusal')
  else:raise ValueError('unknown service unexpectedly admitted')
  workflow=a.workflow.read_bytes();need(workflow==(a.package/'scalar-result-runtime-readback.yml').read_bytes(),'complete reviewed workflow byte identity');j=json.loads(workflow);job=j['jobs']['scalar-runtime-readback'];need(j['permissions']=={'contents':'read','actions':'read'}and job['runs-on']=='ubuntu-24.04'and job['timeout-minutes']==45,'exact read-only official Actions permissions and worker')
  for index,step in enumerate(job['steps']):
   if 'run'not in step:continue
   body=step['run'].encode();target=a.output/('complete-shell-%d.sh'%index);target.write_bytes(body);argv=['/bin/bash','-n',str(target)];t=time.monotonic();r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'},timeout=10);row={'label':step['name'],'argv':argv,'script':pin(body),'returncode':r.returncode,'elapsed_seconds':time.monotonic()-t,'stdout':pin(r.stdout),'stderr':pin(r.stderr),'stdout_EOF':True,'stderr_EOF':True};(a.output/('shell-%d.stdout'%index)).write_bytes(r.stdout);(a.output/('shell-%d.stderr'%index)).write_bytes(r.stderr);processes.append(row);need(r.returncode==0 and not r.stdout and not r.stderr,'every actual complete workflow shell parses without execution')
  script=a.package/'DERIVE_COMPLETE_FORMAL_READER.py';derived=a.output/'derived';body=script.read_bytes();argv=[sys.executable,'-I','-S','-B',str(a.package/'NO_NATIVE_PROCESS_BOOTSTRAP.py'),'--script',str(script),'--bytes',str(len(body)),'--sha256',pin(body)['sha256'],'--','--basis',str(a.package/'basis'),'--output',str(derived)];t=time.monotonic();r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'},timeout=30);(a.output/'derive.stdout').write_bytes(r.stdout);(a.output/'derive.stderr').write_bytes(r.stderr);processes.append({'label':'actual complete eight-edit derivation','argv':argv,'returncode':r.returncode,'elapsed_seconds':time.monotonic()-t,'stdout':pin(r.stdout),'stderr':pin(r.stderr),'stdout_EOF':True,'stderr_EOF':True});need(r.returncode==0 and not r.stderr,'actual complete original algorithm derivation succeeded');relation=json.loads((derived/'COMPLETE_FORMAL_READER_INVERSE.json').read_bytes());need(relation['whole_original_inverse_equal']and relation['all_nonmain_function_ASTs_equal']and relation['entire_source110_toolchain4_native65_machine64_algorithm_region_byte_equal']and len(relation['edits'])==8,'entire original machine/source/65 algorithms unchanged');P.read(derived/'COMPLETE_FORMAL_READER.py',{'bytes':19634,'sha256':'fefa8ddf0f0d4bfb5e20c58137767d1d7c6b43cce7b21a8e352313860764240a'})
  need(P.package_inputs(a.package)==(manifest,source_rows),'all original source inputs physically unchanged after real preflight');need(time.monotonic()-start<120,'actual complete preflight120 budget');result={'complete_package_inputs':len(source_rows),'complete_live_reader_inputs':len(reader_rows),'workflow':pin(workflow),'all_source_syntax_compiled':True,'all_actual_shell_syntax_processes_completed':True,'one_resource_selector_edit_whole_inverse':True,'full_original_eight_edit_machine_reader_derived':True,'unknown_service_refused_before_cgroup_access':True,'formal_systemd_gate_executed_here':False}
 except BaseException:error=traceback.format_exc()
 report={'schema':'heptatorch.scalar-result.complete-readback-real-preflight.v1','status':'FAIL_COMPLETE_READBACK_SOURCE_PREFLIGHT'if error else'PASS_COMPLETE_READBACK_SOURCE_PREFLIGHT_ONLY','error':error,'result':result,'processes':processes,'elapsed_seconds':time.monotonic()-start,'HIA_native_executed':False,'Torch_executed':False,'runtime_qualified':False,'production_registry_changed':False};save(a.output/'REPORT.json',report);print(json.dumps(report,sort_keys=True),flush=True);return int(error is not None)
if __name__=='__main__':raise SystemExit(main())
