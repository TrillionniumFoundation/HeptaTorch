import hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def simple(v):return {k:v[k] for k in ('bytes','sha256')}
def read(path):
 p=Path(path);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,'ordinary entire bootstrap input')
 b=p.read_bytes();t=p.lstat();need(all(getattr(s,k)==getattr(t,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')) and len(b)==s.st_size,'complete unchanged input');return b
def save(path,value):
 with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated materialization')
raw=sys.stdin.buffer.read();request=json.loads(raw);R=Path(request['output']);R.mkdir(parents=True,exist_ok=False);S=R/'source';S.mkdir()
try:
 original=sys.orig_argv[-1].encode();need(pin(original)==request['bootstrap'],'exact full bootstrap bytes')
 (R/'bootstrap.py').write_bytes(original);(R/'request-inputs.json').write_bytes(raw)
 material=[]
 for row in request['files']:
  rel=Path(row['relative_path']);need(not rel.is_absolute() and '..' not in rel.parts,'contained original source')
  body=row['content'].encode();need(pin(body)=={k:row[k] for k in ('bytes','sha256','blob')},'whole immutable source bytes')
  target=S/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body);target.chmod(0o644)
  need(read(target)==body and stat.S_IMODE(target.stat().st_mode)==0o644,'whole materialized source and explicit0644')
  if str(rel).endswith('.py'):compile(body,str(target),'exec',dont_inherit=True)
  material.append({k:row[k] for k in ('relative_path','bytes','sha256','blob')})
 need(len(material)==34 and pin(read(S/'source-index.json'))==request['source_index'],'complete34 source and external whole index')
 save(R/'source-materialization.json',dict(status='PASS_WHOLE2970_PURE216_SOURCE34_MATERIALIZED',files=material,source_index=request['source_index'],source_mode=420,native_executed=False))
 p=S/'process.py';need(simple(pin(read(p)))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'original whole9586 supervisor')
 spec=importlib.util.spec_from_file_location('layout2970_original9586_bootstrap',p);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 command=[sys.executable,'-I','-S','-B',str(S/'run.py'),'--source-index-sha256',request['source_index']['sha256'],'--output',str(R/'execution')]
 authority=R/'controller-authority';authority.mkdir();save(authority/'request-intent.json',dict(argv=command,cwd=str(S),timeout_seconds=7400))
 inspect.signature(P.execute).bind(command,authority,7400,cwd=S,mirror_stderr=True)
 receipt=P.execute(command,authority,7400,cwd=S,mirror_stderr=True)
 need(receipt==json.loads(read(authority/'runner.json')) and receipt['argv']==command and receipt['started'] is True and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True and receipt['forced_cleanup'] is False and not receipt.get('execution_error') and not receipt.get('cleanup_errors') and not receipt.get('terminated_process_groups') and not receipt.get('running_descendants_after_cleanup') and not receipt.get('timed_out'),'entire controller authority')
 for channel in ('stdout','stderr'):need(simple(pin(read(authority/('runner.'+channel))))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),'complete controller streams')
 need(receipt['exit_code']==0,'new original216 pure controller failed')
 result_raw=read(R/'execution/report.json');result=json.loads(result_raw);need(result['status']=='PASS_LAYOUT2970_COMPLETE_PURE216','complete original216 independent pure replay')
 final=dict(status='PASS_SUPERVISED_EXACT2970_PURE216',source_index=request['source_index'],actual_process=receipt,complete_report=pin(result_raw),source=result['source'],native=result['native'],cases=result['cases'],frames=result['frames'],complete_Owner_endpoints=result['complete_Owner_endpoints'],fixed_Torch_strict_complete=False,independent_pure_complete=True,old_qualification_transferred=False)
 save(R/'report.json',final);print(json.dumps(final,sort_keys=True),flush=True)
except BaseException:
 failure=dict(status='FAIL_PRESERVED_NEW2970_PURE216_SUPERVISION',error=traceback.format_exc(),old_qualification_transferred=False)
 save(R/'failure.json',failure);print(json.dumps(failure,sort_keys=True),flush=True);raise
