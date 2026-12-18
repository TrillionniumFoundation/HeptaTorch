from pathlib import Path,PurePosixPath
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
C=json.loads(Path(sys.argv[1]).read_bytes())
proof=C.pop('controller_inverse');basis=C.pop('basis_controller');current=C['controller_code']
identity=lambda text:dict(bytes=len(text.encode()),sha256=hashlib.sha256(text.encode()).hexdigest())
assert identity(basis)==proof['original'] and identity(current)==proof['derived']
for edit in reversed(proof['edits']):
 at=edit['offset'];assert current[at:at+len(edit['after'])]==edit['after']
 current=current[:at]+edit['before']+current[at+len(edit['after']):]
assert current==basis
os.umask(0o022);R=Path(C['root']);R.mkdir(exist_ok=False)
(R/'basis-controller.py').write_text(basis)
(R/'controller-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat()
 assert all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return raw
def save(p,q):
 with p.open('x') as f:f.write(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+'\n')
(R/'controller.py').write_text(C.pop('controller_code'));files=C.pop('package');save(R/'request.json',C)
S=R/'source';S.mkdir()
for row in files:
 rel=PurePosixPath(row['name']);assert str(rel)==row['name'] and not rel.is_absolute() and '..' not in rel.parts and row['name'] not in ('','.')
 dest=S.joinpath(*rel.parts);dest.parent.mkdir(parents=True,exist_ok=True)
 raw=row['text'].encode();assert pin(raw)==row['pin'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob']
 with dest.open('xb') as f:f.write(raw)
 dest.chmod(0o644)
 if row['name'].endswith('.py'):ast.parse(raw)
B=Path(C['builder']);parent=Path(C['parent']);sup=Path(C['supervisor'])
assert pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
sp=importlib.util.spec_from_file_location('unchanged_gradassign_process',sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
inputs={str(sup):pin(read(sup)),str(parent):pin(read(parent))}
for key in ('base','legacy','owner_source'):inputs[C[key]]=pin(read(C[key]))
for rel,want in C['builder_pins'].items():assert pin(read(B/rel))==want;inputs[str(B/rel)]=want
for key in ('compiler','linker'):
 assert pin(read(C[key]))==C['tool_pins'][key];inputs[C[key]]=C['tool_pins'][key]
inputs.update({str(S/r['name']):r['pin'] for r in files});save(R/'inputs.json',inputs)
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
result=dict(schema='heptatorch.combined-f32-owner3353.paired-cold.r146.v1',status='FAIL',error=None,actual_native_application_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
try:
 phase('compose',S/'compose.py',['--parent',parent,'--base',C['base'],'--legacy',C['legacy'],'--output',R/'composed'])
 admission=json.loads(read(R/'composed/report.json'));source=pin(read(R/'composed/aggregate.hepta'))
 assert admission['status']=='PASS_COMPLETE_SOURCE_ONLY' and admission['whole_parent_inverse'] and admission['functions']==3353 and admission['source']==source
 parent_admission_raw=read(C['parent_admission_path']);assert pin(parent_admission_raw)==C['parent_admission_pin']
 inherited=json.loads(parent_admission_raw);assert inherited['status']=='PASS_COMPLETE_SOURCE_ONLY' and inherited['source']==pin(read(C['owner_source'])) and inherited['functions']==3340
 assert inherited['whole_owner_inverse'] and inherited['readonly_closure_complete'] and inherited['all_other_builder_bytes_unchanged'] and inherited['builder_derived']==C['builder_pins']
 inputs[C['parent_admission_path']]=C['parent_admission_pin']
 assert admission['all3348_native_functions_unchanged'] and admission['all3353_function_SSA_checked'] and admission['factor_and_outer_multiply_have_separate_rounding']
 partition=B/'tools/current_runtime/integrated_is_set_to1317_v1'
 phase('partition',partition/'partition_portable.py',['--runtime',R/'composed/aggregate.hepta','--rng',partition/'rng03.hepta','--owners',partition/'owners.hepta','--name','combined-f32-owner3353-r146-v1','--prefix','r146combined','--output',R/'partition'])
 assert json.loads(read(R/'partition/partition.json'))['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN'
 builds={}
 for name in ('native-first','native-second'):
  d=R/name
  phase(name,B/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',R/'partition/manifest.json','--source-root',R/'partition','--compiler',C['compiler'],'--linker',C['linker'],'--output',d])
  n=json.loads(read(d/'build.json'));binary=pin(read(d/'heptatorch'))
  assert n['status']=='PASS_NATIVE_BUILD_ONLY' and n['functions']==3353 and n['source_sha256']==source['sha256'] and n['native_sha256']==binary['sha256'] and not n['objects_reused'] and n['all_inputs_unchanged']
  assert n['compiler_sha256']==C['tool_pins']['compiler']['sha256'] and n['linker_sha256']==C['tool_pins']['linker']['sha256'] and len(n['processes'])==n['units_planned']+1
  assert n['limits']['image_bytes']==16777216 and n['linker_image16_derivation']['complete_original_source_inverse']
  assert n['units'][-1]['source_sha256']=='deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67'
  assert n['linker_image16_derivation']['original_sha256']=='897156a42208e6de7c749c7153d2f363e0b7eab2747892b330be55d8aa734091'
  products=inventory(d);required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}
  for unit in n['units']:required.update(unit['name']+suffix for suffix in ('.hepta','.o','.stderr'))
  assert set(products)==required
  builds[name]=dict(native=binary,build=pin(read(d/'build.json')),units=n['units_planned'],products=products)
 assert builds['native-first']['products']==builds['native-second']['products']
 assert all(pin(read(p))==want for p,want in inputs.items())
 result.update(status='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY',source=source,native=builds['native-first']['native'],functions=3353,source_admission=pin(read(R/'composed/report.json')),builds=builds,complete_products_identical=True,all_inputs_unchanged=True)
except BaseException:result['error']=traceback.format_exc()
result['processes']=phases;save(R/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','source','native','functions','error')}),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY'))
