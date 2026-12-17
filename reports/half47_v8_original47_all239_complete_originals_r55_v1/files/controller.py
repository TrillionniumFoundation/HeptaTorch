import hashlib,importlib.util,inspect,json,stat,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def simple(v):return {k:v[k] for k in ('bytes','sha256')}
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary original evidence')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable whole original evidence');return b
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'true isolated capture controller')
raw=sys.stdin.buffer.read();plan=json.loads(raw);R=Path(plan['output']);R.mkdir(parents=True,exist_ok=False)
(R/'controller.py').write_text(sys.orig_argv[-1]);(R/'request-inputs.json').write_bytes(raw);S=R/'source';S.mkdir();stages=[]
try:
 need(pin(read(R/'controller.py'))==plan['controller'],'entire executed capture controller')
 for name,row in plan['sources'].items():
  b=row['content'].encode();need(pin(b)=={k:row[k] for k in ('bytes','sha256','blob')},'fixed complete archive source')
  (S/name).write_bytes(b);(S/name).chmod(0o644)
 outer_raw=read(Path(plan['roots']['original-execution'])/'report.json');need(pin(outer_raw)==plan['original_report'],'entire completed original outer report')
 outer=json.loads(outer_raw)
 need(outer['status']=='PASS_ORIGINAL47_AND_ALL239_EXPLICIT_ALIAS_VIEW_SUCCESSOR_COMPLETE_ACTUAL_SUPERVISION' and outer['original47_qualified'] is True and outer['original239_qualified'] is True and outer['original_complete_pure_passed'] is True and outer['original47_denominator']==47 and outer['original239_denominator']==239,'complete original finite actual result')
 inner_raw=read(Path(plan['roots']['original-execution'])/'execution/report.json');need(pin(inner_raw)==outer['complete_original_supervisor_report'],'whole original inner qualification report')
 inner=json.loads(inner_raw);need(inner['status']=='PASS_ALL_ORIGINAL_HALF47_AND_SQRT2_AND_ALIAS_VIEW8_NATIVE_AND_COMPLETE_PURE' and inner['full_original_population_attempted'] is True and inner['original_complete_pure_passed'] is True,'original full native and pure result')
 save(R/'original-report-bindings.json',dict(original_outer=pin(outer_raw),original_inner=pin(inner_raw),original_outer_path=str(Path(plan['roots']['original-execution'])/'report.json'),original_inner_path=str(Path(plan['roots']['original-execution'])/'execution/report.json'),original47=47,original239=239,original_status=outer['status'],original_inner_status=inner['status'],original_inner_keys=list(inner),new_numerical_execution=False))
 for name,item in plan['extra_originals'].items():
  b=read(item['path']);need(pin(b)==item['pin'],'complete original extra authority '+name)
  d=R/'extra-originals';d.mkdir(exist_ok=True);(d/name).write_bytes(b);(d/name).chmod(stat.S_IMODE(Path(item['path']).stat().st_mode))
  save(R/('extra-'+name.replace('.','-')+'-identity.json'),dict(original_path=item['path'],original=pin(b),original_mode=stat.S_IMODE(Path(item['path']).stat().st_mode)))
 sp=importlib.util.spec_from_file_location('original9586_capture_supervisor',S/'process.py');P=importlib.util.module_from_spec(sp);sys.modules[sp.name]=P;sp.loader.exec_module(P)
 def execute(label,args,timeout):
  d=R/(label+'-authority');d.mkdir();argv=[sys.executable,'-I','-S','-B',*map(str,args)]
  save(d/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=timeout))
  inspect.signature(P.execute).bind(argv,d,timeout,cwd=R,mirror_stderr=True)
  receipt=P.execute(argv,d,timeout,cwd=R,mirror_stderr=True)
  need(receipt==json.loads(read(d/'runner.json')) and receipt['argv']==argv and receipt['started'] is True and receipt['exit_code']==0 and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True and not receipt['forced_cleanup'] and not receipt.get('execution_error') and not receipt.get('timed_out') and not receipt.get('cleanup_errors') and not receipt.get('terminated_process_groups') and not receipt.get('running_descendants_after_cleanup'),'complete actual archive stage terminal '+label)
  for c in ('stdout','stderr'):need(simple(pin(read(d/('runner.'+c))))==dict(bytes=receipt[c+'_bytes'],sha256=receipt[c+'_sha256']),'whole original archive stream '+label)
  stages.append(dict(label=label,receipt=pin(read(d/'runner.json')),actual=receipt))
 packets={}
 for label,path in plan['roots'].items():
  package=R/(label+'-package');execute('capture-'+label,[S/'capture.py','--root',path,'--output',package],2400)
  packet_raw=read(package/'packet.json');packet=json.loads(packet_raw);restore=R/('restored-'+label)
  execute('restore-'+label,[S/'restore.py','--package',package,'--packet-sha256',pin(packet_raw)['sha256'],'--output',restore],2400)
  restored_raw=read(R/(restore.name+'-restore-report.json'));restored=json.loads(restored_raw)
  need(restored['status']=='PASS_ALL_SELECTED_ORIGINAL_BYTES_AND_MODES_RESTORED_WITHOUT_ORIGINAL_PATH' and restored['files']==packet['file_count'] and restored['logical_bytes']==packet['logical_bytes'] and restored['packet']==pin(packet_raw) and restored['audit']==dict(process_attempts=0,original_path_read_attempts=0),'entire original physical bytes and modes restored')
  packets[label]=dict(original_root=path,package=str(package),packet=pin(packet_raw),files=packet['file_count'],logical_bytes=packet['logical_bytes'],archive=packet['archive'],manifest=packet['files'],restore_report=pin(restored_raw),audit=restored['audit'])
 need(pin(read(Path(plan['roots']['original-execution'])/'report.json'))==plan['original_report'] and pin(read(Path(plan['roots']['original-execution'])/'execution/report.json'))==outer['complete_original_supervisor_report'],'original finite reports unchanged')
 result=dict(status='PASS_ALL_FOUR_ORIGINAL_HALF47_239_DIRECTORIES_CAPTURED_AND_PHYSICALLY_RESTORED',packets=packets,original_file_paths=sum(x['files'] for x in packets.values()),logical_bytes=sum(x['logical_bytes'] for x in packets.values()),original47=47,original239=239,stages=stages,new_native_executed=False,new_Torch_executed=False,original_qualification_reexecuted=False,qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(R/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(R/'failure.json',dict(status='FAIL_PRESERVED_PHYSICAL_CAPTURE_OR_RESTORE',error=traceback.format_exc(),stages=stages,new_native_or_Torch_executed=False));raise
