"""Run the unchanged worker prepare-only path in a process that cannot execute native or Torch."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--build-directory',type=Path,required=True);p.add_argument('--expected-build-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'exact isolated original worker')
 worker=a.candidate/'tests/current_runtime_original35/worker.py';raw=worker.read_bytes()
 need(len(raw)==12760 and hashlib.sha256(raw).hexdigest()=='a38d8242111f89029d2bf84292860576f297a8153a14626dedb80f2fd1fb9518','complete unchanged original worker')
 a.output.mkdir(parents=True,exist_ok=False)
 audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event in('subprocess.Popen','os.system','os.posix_spawn','os.exec','os.spawn'):
   audit['process_attempts']+=1;raise ValueError('source-only loader cannot execute a child')
  if event=='import'and str(args[0]).split('.')[0]=='torch':
   audit['Torch_import_attempts']+=1;raise ValueError('source-only loader cannot import Torch')
 sys.addaudithook(hook);code=None;error=None
 try:
  sys.argv=[str(worker),'--phase','native','--build-directory',str(a.build_directory),'--expected-build-sha256',a.expected_build_sha256,'--output',str(a.output),'--prepare-only']
  try:exec(compile(raw,str(worker),'exec',dont_inherit=True,optimize=0),dict(__name__='__main__',__file__=str(worker)))
  except SystemExit as ended:code=ended.code
  need(code==0 and audit==dict(process_attempts=0,Torch_import_attempts=0),'unchanged original worker prepare-only exits cleanly')
  stage=json.loads((a.output/'native-stage.json').read_bytes());original=json.loads((a.output/'original-report.json').read_bytes())
  need(stage['status']=='PREPARED_NOT_RUN'and original['status']=='NOT_RUN'and original['cases']==0,'source-only does not grant numerical qualification')
 except BaseException:error=traceback.format_exc()
 a.output.mkdir(parents=True,exist_ok=True)
 result=dict(schema='heptatorch.current35.complete-source-loader.v1',status='PASS_COMPLETE_ORIGINAL_ORACLE_LOADER_ONLY'if error is None else'FAIL_COMPLETE_ORIGINAL_ORACLE_LOADER',audit=audit,worker_sha256=hashlib.sha256(raw).hexdigest(),worker_exit_code=code,expected_cases=35,error=error,native_executed=False,Torch_executed=False)
 target=a.output/'pure-loader-audit.json'
 with target.open('x')as out:json.dump(result,out,sort_keys=True,indent=2);out.write('\n')
 target.chmod(0o644);print(json.dumps(result,sort_keys=True),flush=True)
 return 0 if error is None else 1
if __name__=='__main__':raise SystemExit(main())
