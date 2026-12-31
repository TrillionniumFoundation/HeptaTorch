#!/usr/bin/env python3
"""Run the actual complete materializer and its exact physical input refusal boundaries."""
import argparse,ast,hashlib,importlib.util,json,os,shutil,signal,subprocess,sys,time,traceback
from pathlib import Path
PIN={'bytes':31135,'sha256':'98b9269ce54f854512232117942dca7419cc7ff36c098a4088e07786e18d8dd3'}
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(p,j):
 raw=(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,'whole preflight report inverse')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in('controller','basis','workflow','output'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'fresh preflight output');a.output.mkdir(parents=True);out=a.output
 raw=a.controller.read_bytes();need(pin(raw)==PIN,'exact complete actual runtime controller');ast.parse(raw)
 spec=importlib.util.spec_from_file_location('_actual_scalar_runtime_preflight',a.controller);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
 cases=[];started=time.monotonic();failure=None
 def launch(label,basis,expected):
  root=out/label;root.mkdir();argv=[sys.executable,'-I','-S','-B',str(a.controller),'prepare','--basis',str(basis),'--output',str(root/'prepared')]
  begin=time.monotonic();proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'},start_new_session=True)
  timed_out=False
  try:so,se=proc.communicate(timeout=60)
  except subprocess.TimeoutExpired:timed_out=True;os.killpg(proc.pid,signal.SIGKILL);so,se=proc.communicate()
  (root/'stdout.bin').write_bytes(so);(root/'stderr.bin').write_bytes(se)
  row={'label':label,'argv':argv,'pid':proc.pid,'returncode':proc.returncode,'elapsed_seconds':time.monotonic()-begin,'timed_out':timed_out,'reaped':proc.poll()is not None,'stdout':pin(so),'stderr':pin(se),'stdout_EOF':True,'stderr_EOF':True,'native_executed':False,'Torch_executed':False}
  dump(root/'TERMINAL.json',row);cases.append(row)
  need(not timed_out and proc.returncode==expected,'actual preflight process terminal')
  if expected:need(b'complete fixed input'in se,'real frozen input refusal before any observer')
  else:need(not se and json.loads(so)['status']=='PASS_COMPLETE_RUNTIME_INPUT_MATERIALIZATION_ONLY','whole positive materialization')
  return root/'prepared'
 try:
  good=launch('positive',a.basis,0);manifest,record=M.prepared_inputs(good);need(len(manifest['files'])==53 and len(manifest['complete_original75_assets'])==75,'complete real physical input joins')
  R=M.resource_module(good);need(R.duration_seconds('25min')==1500 and R.duration_seconds('30min')==1800,'actual original Decimal resource parser imports')
  for name in M.INPUTS:
   root=out/('mutant-'+name.replace('.','-'));root.mkdir();basis=root/'basis';shutil.copytree(a.basis,basis)
   path=basis/name;before=path.read_bytes();after=before[:-1]+(b' 'if before[-1:]!=b' 'else b'\n');need(len(before)==len(after)and before!=after,'one complete same-length final-byte mutation')
   path.write_bytes(after);dump(root/'EDIT.json',{'file':name,'before':pin(before),'after':pin(after),'offset':len(before)-1,'before_byte':before[-1],'after_byte':after[-1],'entire_mutant_input_preserved':True})
   launch('refusal-'+name.replace('.','-'),basis,1)
  extra=good/'UNDECLARED_INPUT';extra.write_bytes(b'complete closure negative\n')
  try:M.prepared_inputs(good)
  except ValueError as e:need(str(e)=='complete prepared input closure and no extras','actual complete closure refusal');cases.append({'label':'undeclared-complete-input','refused':True,'error':str(e)})
  else:raise ValueError('undeclared input accepted')
  extra.unlink();M.prepared_inputs(good)
  try:R.observe_limits('heptatorch-invalid-stage-1-1',19,memory_max=4294967296,wall_seconds=1800)
  except ValueError as e:need(str(e)=='explicit CI stage service name required','original actual service-name refusal');cases.append({'label':'unknown-resource-service','refused':True,'error':str(e)})
  else:raise ValueError('unknown resource service accepted')
  workflow=json.loads(a.workflow.read_bytes());steps=workflow['jobs']['scalar-result-runtime']['steps'];shell=[]
  for i,step in enumerate(steps):
   if 'run'in step:
    r=subprocess.run(['/bin/bash','-n'],input=step['run'].encode(),capture_output=True,timeout=10)
    need(r.returncode==0 and not r.stdout and not r.stderr,'complete actual bash syntax');shell.append(i)
  dump(out/'SHELL_CHECKS.json',{'workflow':pin(a.workflow.read_bytes()),'all_run_steps':shell,'whole_stdout_and_stderr_empty':True})
  need(pin(a.controller.read_bytes())==PIN,'actual controller unchanged after all refusals')
 except BaseException:failure=traceback.format_exc()
 report={'schema':'heptatorch.scalar-result.actual-complete-runtime-preflight.v1','status':'PASS_COMPLETE_DEPENDENCY_AND_REAL_INPUT_REFUSALS'if failure is None else'FAIL_COMPLETE_RUNTIME_PREFLIGHT','controller':PIN,'elapsed_seconds':time.monotonic()-started,'cases':cases,'error':failure,'native_executed':False,'Torch_executed':False,'actual_formal_resource_group_executed':False,'runtime_qualified':False,'production_registry_changed':False}
 dump(out/'REPORT.json',report);print(json.dumps({'status':report['status'],'cases':len(cases),'elapsed_seconds':report['elapsed_seconds'],'error':failure}),flush=True);return int(failure is not None)
if __name__=='__main__':raise SystemExit(main())
