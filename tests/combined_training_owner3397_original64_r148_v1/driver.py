from pathlib import Path
import ast,gzip,hashlib,importlib.util,json,os,stat,sys,traceback
raw=sys.stdin.buffer.read();C=json.loads(raw);os.umask(0o022)
proof=C.pop("driver_inverse");basis=C.pop("basis_driver");current=C["driver_code"]
whole_pin=lambda text:dict(bytes=len(text.encode()),sha256=hashlib.sha256(text.encode()).hexdigest())
assert sys.orig_argv[-1]==current and whole_pin(basis)==proof["original"] and whole_pin(current)==proof["derived"]
for edit in reversed(proof["edits"]):
 at=edit["offset"];assert current[at:at+len(edit["after"])]==edit["after"]
 current=current[:at]+edit["before"]+current[at+len(edit["after"]):]
assert current==basis and proof["whole_original_inverse"]

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'));return b
def save(p,x):
 with p.open('x') as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
assert sys.argv==['-c'];R=Path(C['root']);R.mkdir(exist_ok=False)
(R/'request.json').write_bytes(raw);(R/'driver.py').write_text(C['driver_code'])
sup=Path(C['supervisor']);assert pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
sp=importlib.util.spec_from_file_location('original_frozen48_supervisor',sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
inputs={str(sup):pin(read(sup)),str(R/'request.json'):pin(raw),str(R/'driver.py'):pin(read(R/'driver.py'))}
phases=[];rows={};error=None
try:
 for label,config in C['populations'].items():
  path=R/(label+'-controller.py');path.write_text(config['controller_code']);ast.parse(read(path))
  cfg=R/(label+'-config.json');save(cfg,config);inputs[str(path)]=pin(read(path));inputs[str(cfg)]=pin(read(cfg))
  logs=R/'processes'/label;logs.mkdir(parents=True,exist_ok=False);argv=[sys.executable,'-I','-S','-B',str(path),str(cfg)]
  save(logs/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=1800))
  t=P.execute(argv,logs,1800,cwd=R,mirror_stderr=True);save(logs/'terminal.json',t);phases.append(dict(label=label,terminal=t))
  for ch in ('stdout','stderr'):assert pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
  assert t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0
  assert not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
  report=json.loads(read(R/label/'report.json'))
  assert report['status']=='PASS_COMPLETE_OBSERVATION_ONLY' and report['cases']==16 and not report['observation_failed'] and not report['functionality_incomplete']
  assert report['identity']==C['identity'] and report['all_inputs_unchanged']
  rows[label]=dict(report=pin(read(R/label/'report.json')),native_report=report['actual_report'],source_index=report['source_index'],frames=report['frames'],complete_Owner_endpoints=report['complete_Owner_endpoints'])
  bundle=[]
  for rel in ('report.json','actual/report.json','source-index.json','process/terminal.json','process/runner.stdout','process/runner.stderr'):
   data=read(R/label/rel);bundle.append(dict(name=label+'/'+rel,path=str(R/label/rel),pin=pin(data),text=data.decode()))
  payload=(json.dumps(bundle,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();packed=gzip.compress(payload,mtime=0)
  assert gzip.decompress(packed)==payload;(R/(label+'-complete-readback.json.gz')).write_bytes(packed)
  rows[label]['complete_readback']=dict(path=str(R/(label+'-complete-readback.json.gz')),gzip=pin(packed),payload=pin(payload))
  print(json.dumps(dict(label=label,status=report['status'],frames=report['frames'],complete_Owner_endpoints=report['complete_Owner_endpoints'])),flush=True)
 assert all(pin(read(p))==v for p,v in inputs.items())
except BaseException:error=traceback.format_exc()
result=dict(schema='heptatorch.combined3397-original-frozen64-observation.r148.v1',status='FAIL' if error else 'PASS_ORIGINAL_FROZEN64_OBSERVATION_ONLY',error=error,identity=C['identity'],rows=rows,processes=phases,inputs=inputs,cases=sum(16 for _ in rows),frames=sum(r['frames'] for r in rows.values()),complete_Owner_endpoints=sum(r['complete_Owner_endpoints'] for r in rows.values()),numerical_reference_compared=False,full_pytorch_rewrite_complete=False)
save(R/'report.json',result);print(json.dumps({k:result[k] for k in ('status','cases','frames','complete_Owner_endpoints','error')}),flush=True)
raise SystemExit(int(error is not None))
