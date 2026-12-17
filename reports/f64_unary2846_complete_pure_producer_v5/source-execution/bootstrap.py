import hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def simple(v):return {k:v[k] for k in ('bytes','sha256')}
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary entire bootstrap input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete bootstrap input');return b
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated bootstrap')
raw=sys.stdin.buffer.read();p=json.loads(raw);R=Path(p['output']);R.mkdir(parents=True,exist_ok=False);S=R/'source';S.mkdir()
try:
 actual_code=sys.orig_argv[-1].encode();need(pin(actual_code)==p['bootstrap'],'entire actual bootstrap identity')
 (R/'bootstrap.py').write_bytes(actual_code);(R/'request-inputs.json').write_bytes(raw)
 material=[]
 for row in p['files']:
  rel=Path(row['relative_path']);need(not rel.is_absolute() and '..' not in rel.parts,'contained exact source')
  body=row['content'].encode();need(pin(body)=={k:row[k] for k in ('bytes','sha256','blob')},'complete immutable source pin')
  target=S/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body);target.chmod(int(row['mode'],8)&0o777)
  need(read(target)==body and stat.S_IMODE(target.stat().st_mode)==0o644,'whole source bytes and original mode')
  material.append({k:row[k] for k in ('relative_path','bytes','sha256','blob','mode')})
 need(len(material)==67 and pin(read(S/'source-index.json'))==p['source_index'],'complete source67 and index')
 save(R/'materialization.json',dict(status='PASS_ALL67_COMPLETE_PURE_PRODUCER_SOURCES',files=material,source_index=p['source_index'],native_or_Torch_executed=False))
 native_raw=read(Path(p['native_directory'])/'report.json');need(simple(pin(native_raw))==p['native_report'],'external complete new durable native report');del native_raw
 process=S/'process.py';need(simple(pin(read(process)))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original9586 process supervisor')
 sp=importlib.util.spec_from_file_location('actual_pure2846_original_supervisor',process);P=importlib.util.module_from_spec(sp);sys.modules[sp.name]=P;sp.loader.exec_module(P)
 argv=[sys.executable,'-I','-S','-B',str(S/'run.py'),'--variant',p['variant'],'--source-index-sha256',p['source_index']['sha256'],'--native-report-sha256',p['native_report']['sha256'],'--native-directory',p['native_directory'],'--observer-directory',p['observer_directory'],'--build-directory',p['build_directory'],'--output',str(R/'execution')]
 authority=R/'authority';authority.mkdir();save(authority/'request-intent.json',dict(argv=argv,cwd=str(S),timeout_seconds=7200))
 inspect.signature(P.execute).bind(argv,authority,7200,cwd=S,mirror_stderr=True)
 receipt=P.execute(argv,authority,7200,cwd=S,mirror_stderr=True)
 need(receipt==json.loads(read(authority/'runner.json')) and receipt['argv']==argv and receipt['started'] is True and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True and receipt['forced_cleanup'] is False and not receipt.get('execution_error') and not receipt.get('cleanup_errors') and not receipt.get('terminated_process_groups') and not receipt.get('running_descendants_after_cleanup') and not receipt.get('timed_out'),'entire authoritative supervised terminal')
 for c in ('stdout','stderr'):need(simple(pin(read(authority/('runner.'+c))))==dict(bytes=receipt[c+'_bytes'],sha256=receipt[c+'_sha256']),'complete actual stream')
 need(receipt['exit_code']==0,'actual pure controller failed')
 run_raw=read(R/'execution/report.json');run=json.loads(run_raw)
 need(run['status']=='PASS_SUPERVISED_EXACT2846_COMPLETE_PURE' and run['variant']==p['variant'] and run['original_native_report']==p['native_report'] and run['native_reexecuted'] is False and run['Torch_reexecuted'] is False,'complete actual fixed-source pure run')
 result=dict(status='PASS_NEW_DURABLE_EXACT2846_COMPLETE_PURE_SUPERVISION',variant=p['variant'],original_native_report=p['native_report'],actual_process=receipt,complete_run_report=pin(run_raw),source_index=p['source_index'],cases=run['cases'],frames=run['frames'],Owner_endpoints=run['Owner_endpoints'],physical_files=run['physical_files'],logical_Owner_bytes=run['logical_Owner_bytes'],native_reexecuted=False,Torch_reexecuted=False,old_failed_or_unknown_jobs_restarted=False,fixed_Torch_strict_join_completed=False,full_pytorch_rewrite_complete=False)
 save(R/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 result=dict(status='FAIL_PRESERVED_NEW_DURABLE_COMPLETE_PURE_SUPERVISION',error=traceback.format_exc(),native_reexecuted=False,Torch_reexecuted=False,old_failed_or_unknown_jobs_restarted=False)
 save(R/'failure.json',result);print(json.dumps(result,sort_keys=True),flush=True);raise
