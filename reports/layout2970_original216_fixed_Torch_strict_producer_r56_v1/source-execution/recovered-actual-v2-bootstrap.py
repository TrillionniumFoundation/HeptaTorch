import hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def simple(v):return {k:v[k] for k in ('bytes','sha256')}
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary complete strict input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable strict input');return b
def save(path,value):
 with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated strict controller')
transport_raw=sys.stdin.buffer.read();need(len(transport_raw)<=1048576,'actual bounded transport input')
import base64,gzip
transport=json.loads(transport_raw);compressed=base64.b64decode(transport['gzip_base64'],validate=True)
need(pin(compressed)==transport['compressed'],'whole fixed compressed request bytes')
raw=gzip.decompress(compressed);need(pin(raw)==transport['original'],'whole original request recovered exactly')
cfg=json.loads(raw);R=Path(cfg['output']);R.mkdir(parents=True,exist_ok=False);S=R/'source';S.mkdir();stages=[]
(R/'transport-request-inputs.json').write_bytes(transport_raw)
save(R/'transport-proof.json',dict(status='PASS_EXACT_COMPRESSED_TRANSPORT_WHOLE_ORIGINAL_REQUEST',compressed=pin(compressed),original=pin(raw),bytes_equal_original_request=True,source_predicates_changed=False,argv_rewritten=False))

try:
 own=sys.orig_argv[-1].encode();need(pin(own)==cfg['bootstrap'],'entire controller source pin')
 (R/'bootstrap.py').write_bytes(own);(R/'request-inputs.json').write_bytes(raw)
 for row in cfg['files']:
  relative=Path(row['relative_path']);need(not relative.is_absolute() and '..' not in relative.parts,'contained fixed source')
  body=row['content'].encode();need(pin(body)=={k:row[k] for k in ('bytes','sha256','blob')},'complete immutable source')
  p=S/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);p.chmod(0o644);need(read(p)==body and stat.S_IMODE(p.stat().st_mode)==0o644,'complete current source bytes and mode')
  if str(p).endswith('.py'):compile(body,str(p),'exec',dont_inherit=True)
 need(len(cfg['files'])==177 and pin(read(S/'source-index.json'))==cfg['source_index'],'all177 fixed strict producer sources')
 for key in ('native_report','pure_report','reference_suite'):
  row=cfg[key];need(simple(pin(read(row['path'])))==simple(row),'external entire actual report '+key)
 original_suite=json.loads(read(cfg['reference_suite']['path']))
 required=set(original_suite['inputs'])|set(original_suite['fixed_sources'])|{original_suite['before']['path'],original_suite['after']['path']}
 relocation={path:path for path in sorted(required)};save(R/'reference-relocations.json',relocation)
 need(simple(pin(read(S/'process.py')))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire unchanged original9586 supervisor')
 spec=importlib.util.spec_from_file_location('layout2970_strict_original9586',S/'process.py');P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 A=R/'actual';A.mkdir()
 def execute(name,args,timeout,required_zero=True):
  folder=A/(name+'-authority');folder.mkdir();argv=[sys.executable,'-I','-S','-B',*map(str,args)];save(folder/'request-intent.json',dict(argv=argv,cwd=str(S),timeout_seconds=timeout))
  inspect.signature(P.execute).bind(argv,folder,timeout,cwd=S,mirror_stderr=True);r=P.execute(argv,folder,timeout,cwd=S,mirror_stderr=True)
  need(r==json.loads(read(folder/'runner.json')) and r['argv']==argv and r['started'] is True and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['forced_cleanup'] is False and not r.get('execution_error') and not r.get('cleanup_errors') and not r.get('terminated_process_groups') and not r.get('running_descendants_after_cleanup') and not r.get('timed_out'),'entire strict stage process and clean terminal')
  for channel in ('stdout','stderr'):need(simple(pin(read(folder/('runner.'+channel))))==dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']),'entire actual strict stage streams')
  stages.append(dict(name=name,receipt=pin(read(folder/'runner.json')),actual_process=r))
  if required_zero:need(r['exit_code']==0,'strict source or derivation stage failed: '+name)
  return r
 execute('package',[S/'verify-package.py','--source-index-sha256',cfg['source_index']['sha256'],'--output',A/'package.json'],300)
 execute('scope',[S/'preflight.py',A/'scope.json'],300)
 execute('derive',[S/'derive.py','--native-report',cfg['native_report']['path'],'--native-report-sha256',cfg['native_report']['sha256'],'--pure-report',cfg['pure_report']['path'],'--pure-report-sha256',cfg['pure_report']['sha256'],'--reference-suite',cfg['reference_suite']['path'],'--reference-suite-sha256',cfg['reference_suite']['sha256'],'--output',R/'derived'],600)
 receipt=execute('strict',[R/'derived/compare.py','--variant','unaryinput2846','--native-report',cfg['native_report']['path'],'--pure-report',cfg['pure_report']['path'],'--build-directory',cfg['build_directory'],'--native-sources',cfg['observer_directory'],'--reference',cfg['reference_directory'],'--reference-relocations',R/'reference-relocations.json','--output',R/'strict'],1800,False)
 strict_raw=read(R/'strict/report.json');strict=json.loads(strict_raw)
 execute('final-package',[S/'verify-package.py','--source-index-sha256',cfg['source_index']['sha256'],'--output',A/'final-package.json'],300)
 need(read(A/'package.json')==read(A/'final-package.json'),'whole frozen strict source unchanged')
 for key in ('native_report','pure_report','reference_suite'):
  row=cfg[key];need(simple(pin(read(row['path'])))==simple(row),'all entire original actual inputs unchanged')
 good=receipt['exit_code']==0 and strict['status']=='PASS_ALL216_F64_UNARY_INPUT78120_EXACT_FIELDS_FULL_OWNER_REPLAY_AND_ORIGINAL_FIXED_TORCH'
 if good:need(strict['cases']==216 and strict['compared_fields']==78120 and strict['tensor_snapshots']==5580 and strict['backward_cycles']==648 and strict['forward_values']==1116 and strict['failures']==[] and strict['audit']==dict(process_attempts=0,torch_import_attempts=0) and strict['all11_original_predicates_independently_recomputed'] is True and strict['complete_original_private_records']==17467 and strict['complete_original_official_records']==12567,'complete finite strict success denominator and original provenance')
 result=dict(status='PASS_EXACT2970_ORIGINAL216_COMPLETE_FIXED_TORCH_STRICT' if good else 'FAIL_PRESERVED_EXACT2970_ORIGINAL216_COMPLETE_FIXED_TORCH_STRICT',strict_report=pin(strict_raw),cases=strict.get('cases'),compared_fields=strict.get('compared_fields'),tensor_snapshots=strict.get('tensor_snapshots'),backward_cycles=strict.get('backward_cycles'),forward_values=strict.get('forward_values'),failure_count=len(strict['failures']),failures=strict['failures'],error=strict['error'],source=strict.get('source'),native=strict.get('native'),stages=stages,native_reexecuted=False,Torch_reexecuted=False,old_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(R/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
 if not good:raise SystemExit(1)
except BaseException:
 failure=dict(status='FAIL_PRESERVED_EXACT2970_STRICT216_CONTROLLER',error=traceback.format_exc(),stages=stages,native_reexecuted=False,Torch_reexecuted=False,old_qualification_transferred=False)
 save(R/'failure.json',failure);print(json.dumps(failure,sort_keys=True),flush=True);raise
