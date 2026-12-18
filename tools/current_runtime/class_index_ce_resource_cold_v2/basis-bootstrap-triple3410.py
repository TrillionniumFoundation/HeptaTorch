"""Run two complete fresh native builds with the original cold resource limits."""
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
C=json.load(sys.stdin);R=Path(C['output']);os.umask(0o022);R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
 raw=p.read_bytes();z=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input');return raw
def save(p,o):
 with Path(p).open('x') as f:f.write(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
result=dict(schema='heptatorch.f32-triple3410.actual-paired-build.v1',status='FAIL_COMPLETE_PAIRED_NATIVE_BUILD',native_application_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original cold supervisor')
 save(R/'request-config.json',C);controller=R/'controller';controller.mkdir()
 need(len(C['files'])==8 and set(C['files'])==set(C['pins']),'whole8-file cold source')
 for name,text in C['files'].items():
  need(Path(name).name==name and pin(text.encode())==C['pins'][name],'all exact source paths and bytes')
  if name.endswith('.py'):ast.parse(text)
  with (controller/name).open('x') as f:f.write(text)
 lock=json.loads(read(controller/'inputs-lock.json'));need(set(lock['files'])|{'inputs-lock.json'}==set(C['files']),'all complete frozen cold files')
 for n,p in lock['files'].items():need(pin(read(controller/n))==p,'whole frozen controller '+n)
 inv=json.loads(read(controller/'controller-inverse.json'));restored=read(controller/'run.py').decode()
 need(pin(restored.encode())==inv['derived'] and len(inv['edits'])==8,'whole current cold controller')
 for e in reversed(inv['edits']):need(restored.count(e['after'])==e['count'],'complete cold inverse occurrence');restored=restored.replace(e['after'],e['before'])
 need(restored.encode()==read(controller/'basis-run-portable-double.py') and pin(restored.encode())==inv['original'] and inv['whole_original_inverse'],'whole original portable cold controller recovered')
 need(C['config']['output']==str(R/'build'),'fresh explicit paired output')
 save(R/'config.json',C['config']);sup=Path(C['config']['supervisor']);supraw=read(sup)
 need(pin(supraw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'complete original process helper')
 sp=importlib.util.spec_from_file_location('whole_original_triple_cold_process',sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 logs=R/'control';logs.mkdir();argv=[sys.executable,'-I','-S','-B',str(controller/'run.py'),'--config',str(R/'config.json')]
 save(logs/'request.json',dict(argv=argv,cwd=str(controller),timeout_seconds=3600))
 t=P.execute(argv,logs,3600,cwd=controller,mirror_stderr=True);save(logs/'terminal.json',t);result['actual_process']=t
 for ch in ('stdout','stderr'):need(pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256']),'complete controller stream '+ch)
 need(t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and not any(t.get(k) for k in ('timed_out','forced_cleanup','cleanup_errors','execution_error','terminated_process_groups','running_descendants_after_cleanup')),'whole original controller execution and cleanup gate')
 pairedraw=read(R/'build/report.json');paired=json.loads(pairedraw)
 need(paired['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and paired['functions']==3410 and paired['source']==C['config']['triple_source_pin'] and paired['complete_products_identical'] and paired['complete_products_and_reports_reread_after_both_builds'] and paired['all_inputs_unchanged'],'both complete new cold products')
 need(read(sup)==supraw and all(read(controller/n)==s.encode() for n,s in C['files'].items()),'all original cold source and supervisor unchanged')
 result.update(status='PASS_COMPLETE_PAIRED_NATIVE_BUILD',source=paired['source'],native=paired['native'],functions=3410,partition_units=paired['partition_units'],product_count=paired['product_count'],paired_report=pin(pairedraw),all_inputs_unchanged=True,whole_original_cold_controller_inverse=True,original_outer_timeout_seconds=3600,original_build_phase_timeout_seconds=2400)
except BaseException:result['error']=traceback.format_exc()
save(R/'report.json',result);print(json.dumps({k:result.get(k) for k in ('status','source','native','functions','partition_units','product_count','error')}),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_PAIRED_NATIVE_BUILD'))
