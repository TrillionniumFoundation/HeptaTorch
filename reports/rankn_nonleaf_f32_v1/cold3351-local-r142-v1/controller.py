from pathlib import Path
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
C=json.loads(sys.stdin.read());os.umask(0o022);R=Path(C['root']);R.mkdir(exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat()
 assert all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return raw
def save(p,q):
 with p.open('x') as f:f.write(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+'\n')
controller_code=C.pop('controller_code');assert read(Path(__file__))==controller_code.encode()
(R/'controller.py').write_text(controller_code);files=C.pop('package');graph_files=C.pop('graph_package');save(R/'request.json',C)
S=R/'source';S.mkdir()
for row in files:
 assert '/' not in row['name'] and row['name'] not in ('','..')
 raw=row['text'].encode();assert pin(raw)==row['pin'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob']
 with (S/row['name']).open('xb') as f:f.write(raw)
 (S/row['name']).chmod(0o644)
 if row['name'].endswith('.py'):ast.parse(raw)
G=R/'source3348';G.mkdir()
for row in graph_files:
 assert '/' not in row['name'] and row['name'] not in ('','..')
 raw=row['text'].encode();assert pin(raw)==row['pin'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob']
 with (G/row['name']).open('xb') as f:f.write(raw)
 (G/row['name']).chmod(0o644)
 if row['name'].endswith('.py'):ast.parse(raw)
B=Path(C['builder']);parent=Path(C['parent']);sup=Path(C['supervisor'])
assert pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
sp=importlib.util.spec_from_file_location('unchanged_gradassign_process',sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
inputs={str(sup):pin(read(sup)),str(parent):pin(read(parent))}
for rel,want in C['builder_pins'].items():assert pin(read(B/rel))==want;inputs[str(B/rel)]=want
for key in ('compiler','linker'):
 assert pin(read(C[key]))==C['tool_pins'][key];inputs[C[key]]=C['tool_pins'][key]
inputs.update({str(S/r['name']):r['pin'] for r in files});inputs.update({str(G/r['name']):r['pin'] for r in graph_files});inputs[str(Path(__file__).resolve())]=pin(read(Path(__file__)));save(R/'inputs.json',inputs)
phases=[]
def phase(name,script,args,timeout=2400):
 logs=R/'processes'/name;logs.mkdir(parents=True,exist_ok=False);argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
 save(logs/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=timeout))
 t=P.execute(argv,logs,timeout,cwd=R,mirror_stderr=True);save(logs/'terminal.json',t);phases.append(dict(phase=name,terminal=t))
 for ch in ('stdout','stderr'):assert pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
 assert t['exit_code']==0 and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 print(json.dumps(dict(phase=name,status='PASS',seconds=t['elapsed_seconds'])),flush=True)
def inventory(d):
 rows={}
 for p in sorted(d.rglob('*')):
  assert not p.is_symlink()
  if p.is_file() and p.name!='build.json':rows[p.relative_to(d).as_posix()]=dict(mode=stat.S_IMODE(p.stat().st_mode),**pin(read(p)))
 return rows
result=dict(schema='heptatorch.f32-tanh3351.paired-cold.local.r142.v1',status='FAIL',error=None,actual_native_application_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
try:
 phase('compose3348',G/'compose.py',['--parent',parent,'--output',R/'parent3348'])
 graph_admission=json.loads(read(R/'parent3348/source-admission.json'))
 assert graph_admission['status']=='PASS_COMPLETE_SOURCE_INVERSE' and graph_admission['functions']==3348 and graph_admission['source']==pin(read(R/'parent3348/aggregate.hepta'))==dict(bytes=10960271,sha256='d5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a')
 phase('compose',S/'compose.py',['--parent',R/'parent3348/aggregate.hepta','--output',R/'composed'])
 admission=json.loads(read(R/'composed/source-admission.json'));source=pin(read(R/'composed/aggregate.hepta'))
 assert admission['status']=='PASS_COMPLETE_SOURCE_INVERSE' and admission['complete_parent_inverse'] and admission['functions']==3351 and admission['source']==source and admission['parent']==dict(bytes=10960271,sha256='d5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a')
 partition=B/'tools/current_runtime/integrated_is_set_to1317_v1'
 phase('partition',partition/'partition_portable.py',['--runtime',R/'composed/aggregate.hepta','--rng',partition/'rng03.hepta','--owners',partition/'owners.hepta','--name','f32-tanh3351-local-r142-v1','--prefix','r142tanh','--output',R/'partition'])
 assert json.loads(read(R/'partition/partition.json'))['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN'
 builds={}
 for name in ('native-first','native-second'):
  d=R/name
  phase(name,B/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',R/'partition/manifest.json','--source-root',R/'partition','--compiler',C['compiler'],'--linker',C['linker'],'--output',d])
  n=json.loads(read(d/'build.json'));binary=pin(read(d/'heptatorch'))
  assert n['status']=='PASS_NATIVE_BUILD_ONLY' and n['functions']==3351 and n['source_sha256']==source['sha256'] and n['native_sha256']==binary['sha256'] and not n['objects_reused'] and n['all_inputs_unchanged']
  assert n['compiler_sha256']==C['tool_pins']['compiler']['sha256'] and n['linker_sha256']==C['tool_pins']['linker']['sha256'] and len(n['processes'])==n['units_planned']+1
  assert n['limits']['image_bytes']==16777216 and n['linker_image16_derivation']['complete_original_source_inverse']
  assert n['units'][-1]['source_sha256']=='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'
  assert n['linker_image16_derivation']['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e'
  products=inventory(d);required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}
  for unit in n['units']:required.update(unit['name']+suffix for suffix in ('.hepta','.o','.stderr'))
  assert set(products)==required
  builds[name]=dict(native=binary,build=pin(read(d/'build.json')),units=n['units_planned'],products=products)
 assert builds['native-first']['products']==builds['native-second']['products']
 assert all(pin(read(p))==want for p,want in inputs.items())
 result.update(status='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY',source=source,native=builds['native-first']['native'],functions=3351,source_admission=pin(read(R/'composed/source-admission.json')),builds=builds,complete_products_identical=True,all_inputs_unchanged=True)
except BaseException:result['error']=traceback.format_exc()
result['processes']=phases;save(R/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','source','native','functions','error')}),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY'))
