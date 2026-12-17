from pathlib import Path
import hashlib,importlib.util,json,os,sys
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
os.umask(0o022)
R=Path('/data/heptatorch-unified-r126-rankn132-verification-v1');R.mkdir()
P=Path('/data/heptatorch-root-shared-profiles-r126-v1/repository/tools/current_runtime/unified_profiles_r124_v1/build.py')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
b=P.read_bytes();assert pin(b)==dict(bytes=8420,sha256='14a2801a6e1831b605957568e10550fde44f7b0692fcfe55030fcb6b466ca670')
s=importlib.util.spec_from_file_location('whole_original_inventory',P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
profiles={}
for name,n,reportpin,sourcepin,nativepin,productcount in [
 ('baseline3222',3222,dict(bytes=174889,sha256='08d135b579ba47ceba4b91d181a0a5946d650a385cd9e9ae5a15de3740e57114'),dict(bytes=10497017,sha256='0b06bce4bcfb890d14ef893e47c86393d8ddc5a2cd1e8750db02fd12549c26fe'),dict(bytes=11976704,sha256='c2009ab2e954f87ccd40019e7dd180ce7f32285ff2493a4a80bce524d65728a4'),190),
 ('avx2_ha3227',3227,dict(bytes=174869,sha256='23d02385936b4ec423c1cd2bdb19bfa765242c8faf6715d3ac076c11de5d6292'),dict(bytes=10640117,sha256='629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39'),dict(bytes=12066816,sha256='2e27ad3afc9b72c7b845a9147ad743f310051fcd31ceee3367bc4cfbb0790636'),193)]:
 Q=Path('/data/heptatorch-r126-'+name+'-rankn132-v1');A=Q/'actual-v1';ar=m.read(A/'report.json')
 assert pin(ar)==reportpin
 a=json.loads(ar);assert a['status']=='PASS' and len(a['steps'])==7 and a['source']==sourcepin and a['native']==nativepin and a['native_executed'] and not a['previous_qualification_transferred'] and len(a['inputs'])==673
 suites={};total=0;frames=0
 for label,count in [('runtime6',4),('boundary12',12),('protocol10',10),('numeric90',90),('numericK1',16)]:
  p=A/label/'report.json';raw=m.read(p);v=json.loads(raw);assert v['status']=='PASS' and v['source']==sourcepin and v['native']==nativepin and len(v['rows'])==count
  assert all(row['status'].startswith('PASS_') and row.get('native_exit_code',row.get('native_exit'))==0 for row in v['rows'])
  fs=sum(row['frames'] for row in v['rows']);suites[label]=dict(path=str(p),report=pin(raw),cases=count,frames=fs,complete_Owner_endpoints=2*fs);total+=count;frames+=fs
 joins={}
 for label,count,fields in [('numeric90',90,9072),('numericK1',16,1584)]:
  p=A/(label+'-join.json');raw=m.read(p);v=json.loads(raw);assert v['status']=='PASS' and not v['differences'] and v['cases']==count and v['compared_fields']==fields and v['strict_all_twelve_fields'] and v['source']==sourcepin and v['native']==nativepin
  joins[label]=dict(path=str(p),report=pin(raw),cases=count,strict_compared_fields=fields,differences=0,complete_join=v)
 for step in a['steps']:
  r=step['terminal'];logs=A/(step['label']+'-process')
  assert step['status']=='PASS' and r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and not any(r.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
  for c in ('stdout','stderr'):assert pin(m.read(logs/('runner.'+c)))==dict(bytes=r[c+'_bytes'],sha256=r[c+'_sha256'])
 assert total==132 and frames==5088
 pair=Path('/data/heptatorch-root-shared-profiles-r126-v1/r126-'+name+'-paired-v1')
 pr=m.read(pair/'report.json');pj=json.loads(pr);assert pin(pr)==a['paired_report'] and pj['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and pj['functions']==n and pj['native']==nativepin and pj['source']==sourcepin and pj['complete_products_identical'] and len(pj['builds']['native-first']['products'])==productcount and pj['builds']['native-first']['products']==pj['builds']['native-second']['products']
 for side in ('native-first','native-second'):
  assert pin(m.read(pair/side/'heptatorch'))==nativepin and pin(m.read(pair/side/'runtime.hepta'))==sourcepin
 profiles[name]=dict(functions=n,status='PASS',source=sourcepin,native=nativepin,paired_report=pin(pr),paired_complete_product_count=productcount,controller_report=reportpin,controller_source=pin(m.read(Q/'run.py')),controller_stdout=pin(m.read(Q/'runner.stdout')),controller_stderr=pin(m.read(Q/'runner.stderr')),suites=suites,joins=joins,actual_native_cases=total,actual_native_frames=frames,complete_Owner_endpoints=2*frames,strict_fixed_Torch_fields=10656,strict_fixed_Torch_differences=0,all_actual_child_terminals_and_full_streams_verified=True,raw_root=str(Q),previous_qualification_transferred=False)
 print(json.dumps(dict(profile=name,status='PASS',cases=total,frames=frames,fields=10656,differences=0)),flush=True)
assert m.read(P)==b
out=dict(schema='heptatorch.unified-r126.two-images-fresh-rankn132-complete-verification.v1',status='PASS',profiles=profiles,original_inventory_controller=pin(b),actual_native_cases=264,actual_native_frames=10176,complete_Owner_endpoints=20352,strict_fixed_Torch_fields=21312,strict_fixed_Torch_differences=0,old_images_qualification_transferred=False,full_pytorch_rewrite_complete=False)
with (R/'report.json').open('x') as f:f.write(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(status='PASS',report=dict(path=str(R/'report.json'),**pin((R/'report.json').read_bytes())))),flush=True)
