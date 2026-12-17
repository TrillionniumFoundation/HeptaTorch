"""Run original complete native54 on exact3033; no new build or PyTorch."""
import argparse,hashlib,importlib.util,inspect,json,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
BUILD=Path('/data/heptatorch-root-typed3033-cold-v1/paired/native-first')
PINS={
 'runtime.hepta':dict(bytes=9933377,sha256='4d8699975dbb49f11f90109bdba7b9e36b031b49e179dad7809e2dfab36113e7'),
 'heptatorch':dict(bytes=11415552,sha256='bfcbbd35a2c7c6a399b0557d6475035dbc236ab260af74ae1a65749e49810143'),
 'build.json':dict(bytes=90357,sha256='8c6471c30af4dfbd5ed22703f04b761a0391e92fc0c5de7006f6d68156e9e5c0')}
PAIRED=dict(bytes=90301,sha256='0dc1c3bfb1b6545c51ae0b07f3f75d4141c1eb5a90c0eabb840cfb2380ee355e')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,'ordinary complete native/controller input')
 b=p.read_bytes();t=p.lstat();need(all(getattr(s,k)==getattr(t,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')) and len(b)==s.st_size,'whole original input stable across complete read');return b
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def physical(path):
 p=Path(path);s=p.lstat();return dict(path=str(p),**pin(read(p)),mode=stat.S_IMODE(s.st_mode),identity=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns])
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated -I -S -B controller')
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--source-index-sha256',required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=False)
 try:
  g=load('exact3033_clone54_source_gate',HERE/'source_gate.py');gate=g.verify(args.source_index_sha256);save(out/'source-preflight.json',gate)
  before={}
  for name,w in PINS.items():
   path=BUILD/name;need(pin(read(path))==w,'whole externally pinned existing3033 build input '+name);before[str(path)]=physical(path)
  pp=BUILD.parent/'report.json';need(pin(read(pp))==PAIRED,'whole original paired cold report');before[str(pp)]=physical(pp)
  build=json.loads(read(BUILD/'build.json'))
  need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['functions']==3033 and build['units_planned']==57 and build['source_sha256']==PINS['runtime.hepta']['sha256'] and build['native_sha256']==PINS['heptatorch']['sha256'] and build['objects_reused'] is False and build['all_inputs_unchanged'] is True,'entire existing exact3033 cold predicates')
  observer=HERE/'observer';source_before={p.name:physical(p) for p in sorted(observer.iterdir())};need(len(source_before)==19 and all(row['mode']==0o644 for row in source_before.values()),'exact19 native observer and explicit0644')
  save(out/'actual-inputs-before.json',dict(build=before,observer=source_before))
  process=HERE/'process.py';need(pin(read(process))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'original9586 full supervisor')
  P=load('exact3033_original9586_supervisor',process)
  command=[sys.executable,'-I','-S','-B',str(observer/'native48.py'),'--build',str(BUILD),'--out',str(out/'native54'),'--limit','54']
  authority=out/'authority';authority.mkdir();save(authority/'request-intent.json',dict(argv=command,cwd=str(observer),timeout_seconds=7200))
  inspect.signature(P.execute).bind(command,authority,7200,cwd=observer,mirror_stderr=True)
  receipt=P.execute(command,authority,7200,cwd=observer,mirror_stderr=True)
  need(receipt==json.loads(read(authority/'runner.json')) and receipt['argv']==command and receipt['started'] is True and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True and receipt['forced_cleanup'] is False and not receipt.get('execution_error') and not receipt.get('cleanup_errors') and not receipt.get('terminated_process_groups') and not receipt.get('running_descendants_after_cleanup') and not receipt.get('timed_out'),'entire actual native process terminal')
  for channel in ('stdout','stderr'):need(pin(read(authority/('runner.'+channel)))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),'whole actual native process stream')
  source_after={p.name:physical(p) for p in sorted(observer.iterdir())};after={path:physical(path) for path in before}
  need(before==after and source_before==source_after,'all original build and all19 physical source identities unchanged')
  save(out/'actual-inputs-after.json',dict(build=after,observer=source_after));g.verify(args.source_index_sha256)
  report_raw=read(out/'native54/report.json');report=json.loads(report_raw)
  need(report['source']==PINS['runtime.hepta'] and report['native']==PINS['heptatorch'] and report['build']==PINS['build.json'] and report['sources']=={str(observer/name):{k:row[k] for k in ('bytes','sha256')} for name,row in source_after.items()},'whole result exact image and original source bindings')
  successful=receipt['exit_code']==0 and report['status']=='PASS_FINITE_F64_MATMUL_LEAF_AD' and report['cases']==report['full_scope_cases']==len(report['rows'])==54 and report['frames']==7994 and report['complete_Owner_endpoints']==15988 and report['failed']==[] and report['diagnostic_prefix'] is False and report['input_clone_DAGs'] is True
  result=dict(status='PASS_EXACT3033_ORIGINAL_NATIVE54' if successful else 'FAIL_EXACT3033_ORIGINAL_NATIVE54',source_gate=gate,source=report['source'],native=report['native'],build=report['build'],paired=PAIRED,report=pin(report_raw),cases=report['cases'],frames=report['frames'],complete_Owner_endpoints=report['complete_Owner_endpoints'],failed=report['failed'],actual_process=receipt,observer_files=19,all_original_numeric_and_Owner_predicates_unchanged=True,actual_PyTorch_reference_executed=False,version_semantics_qualified=False,signed_zero_qualified=False,independent_pure_complete=False,fixed_reference_strict_complete=False,old_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True);return int(not successful)
 except BaseException:
  failure=dict(status='FAIL_PRESERVED_EXACT3033_NATIVE54_CONTROLLER',error=traceback.format_exc(),old_qualification_transferred=False)
  save(out/'failure.json',failure);print(json.dumps(failure,sort_keys=True),flush=True);raise
if __name__=='__main__':raise SystemExit(main())
