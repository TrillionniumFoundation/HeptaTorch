from pathlib import Path,PurePosixPath
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
raw_request=sys.stdin.buffer.read();C=json.loads(raw_request);os.umask(0o022)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'));return raw
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
assert sys.argv==['-c'] and isinstance(C['driver_code'],str)
ast.parse(C['driver_code'])
R=Path(C['root']);R.mkdir(exist_ok=False)
(R/'driver.py').write_text(C['driver_code']);(R/'request.json').write_bytes(raw_request)
sup=Path(C['cold']['supervisor']);assert pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
sp=importlib.util.spec_from_file_location('whole_original_tensor_supervisor',sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
inputs={str(sup):pin(read(sup)),str(R/'driver.py'):pin(read(R/'driver.py')),str(R/'request.json'):pin(raw_request)}
for label,package in C['packages'].items():
 d=R/'sources'/label;d.mkdir(parents=True,exist_ok=False)
 for f in package:
  rel=PurePosixPath(f['name']);assert str(rel)==f['name'] and not rel.is_absolute() and '..' not in rel.parts
  p=d.joinpath(*rel.parts);p.parent.mkdir(parents=True,exist_ok=True);raw=f['text'].encode()
  assert pin(raw)==f['pin'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==f['blob']
  with p.open('xb') as out:out.write(raw)
  p.chmod(0o644);inputs[str(p)]=f['pin']
  if p.suffix=='.py':ast.parse(raw)
coldraw=(json.dumps(C['cold'],sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
(R/'cold-config.json').write_bytes(coldraw);(R/'cold-controller.py').write_text(C['cold']['controller_code'])
inputs[str(R/'cold-config.json')]=pin(coldraw);inputs[str(R/'cold-controller.py')]=pin(read(R/'cold-controller.py'))
phases=[]
def phase(name,script,args):
 logs=R/'processes'/name;logs.mkdir(parents=True,exist_ok=False);argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
 save(logs/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=3000))
 t=P.execute(argv,logs,3000,cwd=R,mirror_stderr=True);save(logs/'terminal.json',t);phases.append(dict(phase=name,terminal=t))
 for ch in ('stdout','stderr'):assert pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
 assert t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0
 assert not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 print(json.dumps(dict(phase=name,status='PASS')),flush=True)
result=dict(schema='heptatorch.combined3353.independent-source-reconstruction.r146.v1',status='FAIL',error=None,local_session78706_outcome_transferred=False,prior_local_job_replayed=False,full_pytorch_rewrite_complete=False)
try:
 base=Path(C['cold']['base']);owner=Path(C['cold']['owner_source'])
 assert pin(read(base))==dict(bytes=10930800,sha256='07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad')
 assert pin(read(owner))==dict(bytes=10949847,sha256='ab8333252fd6d084bddee9cd047e86ac74041ceaabb32ab897beca39524b1052')
 inputs[str(base)]=pin(read(base));inputs[str(owner)]=pin(read(owner))
 stages=[('graph3348',base,R/'graph3348',10960271,'d5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a'),
 ('tanh3351',R/'graph3348/aggregate.hepta',R/'tanh3351',10970693,'8677fb3bd0043aabaa9f3aff6a8ce15f374ff91166ac1cedaefa7d3c884f2053'),
 ('nativefma3351',R/'tanh3351/aggregate.hepta',R/'native3351',10970697,'2cc0ba052eac24f2438af023d54e08897d3cf2134efdbd2b56c4a8bba8ed3cef'),
 ('legacyfma3340',owner,R/'legacy3340',10949847,'c73697f62e5353eabbcce6ca222cab97d7463a4c719c8af42c7a63ba72772693')]
 for label,parent,out,size,digest in stages:
  phase(label,R/'sources'/label/'compose.py',['--parent',parent,'--output',out])
  assert pin(read(out/'aggregate.hepta'))==dict(bytes=size,sha256=digest)
 phase('combined3353-paired-cold',R/'cold-controller.py',[R/'cold-config.json'])
 report=json.loads(read(R/'cold/report.json'))
 assert report['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY' and report['functions']==3353 and report['complete_products_identical'] and report['all_inputs_unchanged']
 assert report['source']==dict(bytes=10979346,sha256='910e3cf5ac6e1791cbdf193447a8b0038bec43ac831b037bd7de3f1abc7e118f')
 assert report['native']['sha256']=='ad64f8f7855b0ba23e00bea3b8a6174d740180c8e9c75db39edf94e4a65a32e0'
 assert all(pin(read(p))==want for p,want in inputs.items())
 result.update(status='PASS_INDEPENDENT_COMPLETE_SOURCE_CHAIN_AND_PAIRED_COLD',source=report['source'],native=report['native'],cold_report=pin(read(R/'cold/report.json')),all_inputs_unchanged=True)
except BaseException:result['error']=traceback.format_exc()
result['processes']=phases;result['inputs']=inputs;save(R/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','source','native','error')}),flush=True)
raise SystemExit(int(result['status']!='PASS_INDEPENDENT_COMPLETE_SOURCE_CHAIN_AND_PAIRED_COLD'))
