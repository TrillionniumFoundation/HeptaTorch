"""Run exact2970 complete original54 pure replay under unchanged9586 supervision."""
import argparse,hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
NATIVE=Path('/data/heptatorch-build-layout2970-clone54-native-r56-v1/execution/native54')
OBSERVER=Path('/data/heptatorch-build-layout2970-clone54-native-r56-v1/source/observer')
BUILD=Path('/data/heptatorch-root-layout2970-cold-v1/paired/native-first')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary complete supervision input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole unchanged supervision input');return b
def save(path,value):
 with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated pure controller')
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--source-index-sha256',required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args()
 out=args.output;out.mkdir(parents=True,exist_ok=False);save(out/'request-intent.json',dict(argv=list(sys.orig_argv),cwd=os.getcwd(),source_index_sha256=args.source_index_sha256,native_reexecuted=False,Torch_reexecuted=False))
 process=HERE/'process.py';need(pin(read(process))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original9586 supervisor')
 spec=importlib.util.spec_from_file_location('layout2970_original9586_pure_controller',process);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 stages=[]
 def execute(name,argv,timeout):
  folder=out/(name+'-authority');folder.mkdir();command=[sys.executable,'-I','-S','-B',*map(str,argv)]
  save(folder/'request.json',dict(argv=command,cwd=str(HERE),timeout_seconds=timeout));inspect.signature(P.execute).bind(command,folder,timeout,cwd=HERE,mirror_stderr=True)
  r=P.execute(command,folder,timeout,cwd=HERE,mirror_stderr=True)
  need(r==json.loads(read(folder/'runner.json')) and r['argv']==command and r['started'] is True and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['forced_cleanup'] is False and not r.get('execution_error') and not r.get('error') and not r.get('cleanup_errors') and not r.get('terminated_process_groups') and not r.get('running_descendants_after_cleanup') and not r.get('timed_out'),'complete real process and clean terminal')
  for channel in ('stdout','stderr'):need(pin(read(folder/('runner.'+channel)))==dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']),'full original process streams')
  stages.append(dict(name=name,receipt=pin(read(folder/'runner.json')),exit_code=r['exit_code'],stdout_bytes=r['stdout_bytes'],stderr_bytes=r['stderr_bytes']))
  need(r['exit_code']==0,'actual complete pure stage failed: '+name);return r
 try:
  execute('source-preflight',[HERE/'gate.py','--source-index-sha256',args.source_index_sha256,'--output',out/'source-preflight.json'],600)
  pure_pin=pin(read(HERE/'pure.py'))
  execute('pure',[HERE/'pure.py','--native-directory',NATIVE,'--observer-directory',OBSERVER,'--build-directory',BUILD,'--output',out/'pure'],6000)
  raw=read(out/'pure/report.json');j=json.loads(raw)
  need(j['status']=='PASS_ALL54_COMPLETE_F64_CLONE_INPUT_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY' and j['cases']==54 and j['frames']==7994 and j['Owner_endpoints']==15988 and j['error'] is None and j['audit']==dict(process_attempts=0,torch_import_attempts=0) and j['all_inputs_unchanged'] is True and j['complete_original_case_reports_equal'] is True and j['native_executed'] is False and j['Torch_executed'] is False,'all original54 complete raw bytes and Owners independently reproduced')
  need(j['original_report']==dict(bytes=17052585,sha256='c994abaaa3d67a6e105f9962cc613e7ebbaf91207ce9da7ac75deec41cc8c241') and pin(read(HERE/'pure.py'))==pure_pin,'exact original native and unchanged reader')
  execute('final-source-preflight',[HERE/'gate.py','--source-index-sha256',args.source_index_sha256,'--output',out/'final-source-preflight.json'],600)
  need(read(out/'source-preflight.json')==read(out/'final-source-preflight.json'),'whole source and input modes unchanged')
  result=dict(status='PASS_LAYOUT2970_COMPLETE_PURE54',cases=54,frames=7994,complete_Owner_endpoints=15988,physical_files=j['physical_files'],logical_Owner_bytes=j['logical_Owner_bytes'],source=j['source'],native=j['native'],original_native_report=j['original_report'],pure_report=pin(raw),pure_reader=pure_pin,stages=stages,audit=j['audit'],native_reexecuted=False,Torch_reexecuted=False,fixed_Torch_strict_complete=False,independent_pure_complete=True,old_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True);return 0
 except BaseException:
  failure=dict(status='FAIL_PRESERVED_EXACT2970_COMPLETE_PURE54',error=traceback.format_exc(),stages=stages,native_reexecuted=False,Torch_reexecuted=False,old_qualification_transferred=False)
  save(out/'failure.json',failure);print(json.dumps(failure,sort_keys=True),flush=True);return 1
if __name__=='__main__':raise SystemExit(main())
