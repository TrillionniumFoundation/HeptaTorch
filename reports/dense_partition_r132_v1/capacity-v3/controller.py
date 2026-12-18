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
(R/'controller.py').write_text(C.pop('controller_code'));files=C.pop('package');save(R/'request.json',C)
S=R/'source';S.mkdir()
for row in files:
 assert '/' not in row['name'] and row['name'] not in ('','..')
 raw=row['text'].encode();assert pin(raw)==row['pin'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob']
 with (S/row['name']).open('xb') as f:f.write(raw)
 (S/row['name']).chmod(0o644)
 if row['name'].endswith('.py'):ast.parse(raw)
old_composer=read(C['original_composer']);proof=json.loads(read(S/'capacity-fixture-inverse.json'));new_composer=read(S/'compose.py')
assert pin(old_composer)==proof['original'] and pin(new_composer)==proof['generated'] and proof['whole_original_inverse']
reverted=new_composer
for edit in reversed(proof['edits']):
 at=edit['offset'];before=edit['before'].encode();after=edit['after'].encode()
 assert reverted[at:at+len(after)]==after
 reverted=reverted[:at]+before+reverted[at+len(after):]
assert reverted==old_composer
B=Path(C['builder']);parent=Path(C['parent']);sup=Path(C['supervisor'])
assert pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
sp=importlib.util.spec_from_file_location('unchanged_dense_process',sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
inputs={str(sup):pin(read(sup)),str(parent):pin(read(parent)),C['original_composer']:pin(old_composer)}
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
result=dict(schema='heptatorch.dense-partition.paired-cold.r132.v3',status='FAIL',error=None,actual_native_application_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
try:
 phase('compose',S/'compose.py',['--parent',parent,'--builder-root',B,'--output',R/'composed'])
 admission=json.loads(read(R/'composed/report.json'))
 assert admission['status']=='PASS_COMPLETE_SOURCE_ONLY' and admission['whole_original_partition_inverse'] and admission['all3324_original_HIA_functions_unchanged']
 B=R/'composed/builder'
 for rel,want in admission['derived_builder'].items():assert pin(read(B/rel))==want;inputs[str(B/rel)]=want
 partition=B/'tools/current_runtime/integrated_is_set_to1317_v1';all_builds={};pairs={}
 for variant,source_name,prefix,build_names in (('base','aggregate.hepta','r132dense',('native-first','native-second')),('capacity','capacity.hepta','r132cap',('capacity-native',))):
  declared=admission['variants'][variant];source=pin(read(R/'composed'/source_name));assert source==declared['source']
  output=R/('partition-'+variant)
  phase('partition-'+variant,partition/'partition_portable.py',['--runtime',R/'composed'/source_name,'--rng',partition/'rng03.hepta','--owners',partition/'owners.hepta','--name','dense-'+variant+'-r132-v1','--prefix',prefix,'--output',output])
  pr=json.loads(read(output/'partition.json'))
  assert pr['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and pr['units_planned']==declared['dense_units'] and pr['source_sha256']==source['sha256']
  products_in_pair=[]
  for name in build_names:
   d=R/name
   if variant=='base':
    prior=Path(C['completed_base_pair']);d=prior/name
    assert pin(read(d/'build.json'))==C['completed_base_builds'][name]
    t=json.loads(read(prior/'processes'/name/'terminal.json'))
    for ch in ('stdout','stderr'):assert pin(read(prior/'processes'/name/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
    assert t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
    assert read(output/'manifest.json')==read(d/'manifest.json') and read(output/'runtime.hepta')==read(d/'runtime.hepta')
    for unit in json.loads(read(output/'manifest.json'))['units']:assert read(output/unit['path'])==read(d/(unit['name']+'.hepta'))
    for rel,want in admission['derived_builder'].items():assert pin(read(prior/'composed/builder'/rel))==want
    phases.append(dict(phase=name,terminal=t,execution_origin='completed original cold child',reexecuted_in_this_job=False))
   else:
    phase(name,B/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',output/'manifest.json','--source-root',output,'--compiler',C['compiler'],'--linker',C['linker'],'--output',d])
   n=json.loads(read(d/'build.json'));binary=pin(read(d/'heptatorch'))
   assert n['status']=='PASS_NATIVE_BUILD_ONLY' and n['functions']==declared['functions'] and n['source_sha256']==source['sha256'] and n['native_sha256']==binary['sha256'] and not n['objects_reused'] and n['all_inputs_unchanged']
   assert n['compiler_sha256']==C['tool_pins']['compiler']['sha256'] and n['linker_sha256']==C['tool_pins']['linker']['sha256'] and len(n['processes'])==n['units_planned']+1
   assert n['units_planned']==declared['dense_units'] and n['limits']['image_bytes']==16777216 and n['limits']['objects']==64 and n['limits']['instructions']==8192 and n['limits']['functions']==256
   assert n['linker_image16_derivation']['complete_original_source_inverse'] and n['linker_image16_derivation']['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e'
   assert n['units'][-1]['name']=='owners' and n['units'][-1]['source_sha256']==admission['owners']['sha256']
   products=inventory(d);required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}
   for unit in n['units']:required.update(unit['name']+suffix for suffix in ('.hepta','.o','.stderr'))
   assert set(products)==required
   save(R/(name+'-products.json'),products);products_in_pair.append(products)
   all_builds[name]=dict(variant=variant,actual_execution_root=str(d),reexecuted_in_this_job=(variant!='base'),native=binary,build=pin(read(d/'build.json')),units=n['units_planned'],products=pin(read(R/(name+'-products.json'))),product_count=len(products),source=source,stack=n['stack'])
  if variant=='base':
   assert len(products_in_pair)==2 and products_in_pair[0]==products_in_pair[1]
   pairs[variant]=dict(complete_products_identical=True,product_count=len(products_in_pair[0]))
 assert admission['variants']['capacity']['legacy_units']>64 and admission['variants']['capacity']['legacy_refusal']=='invalid unit count'
 assert all(pin(read(p))==want for p,want in inputs.items())
 result.update(status='PASS_DENSE_ORIGINAL_PAIR_AND_NEW_CAPACITY_BUILD_ONLY',source_admission=pin(read(R/'composed/report.json')),builds=all_builds,pairs=pairs,all_inputs_unchanged=True,owners=admission['owners'],derived_builder=admission['derived_builder'],variants={k:{n:v[n] for n in ('source','functions','legacy_units','dense_units','legacy_refusal')} for k,v in admission['variants'].items()})
except BaseException:result['error']=traceback.format_exc()
result['processes']=phases;save(R/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','variants','error')}),flush=True)
raise SystemExit(int(result['status']!='PASS_DENSE_ORIGINAL_PAIR_AND_NEW_CAPACITY_BUILD_ONLY'))
