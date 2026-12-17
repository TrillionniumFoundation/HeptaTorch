from pathlib import Path
import hashlib,importlib.util,json,sys
R=Path('/data/heptatorch-rankn-partial3207-r125-v1')
P=Path('/data/heptatorch-root-shared-profiles-r126-v1/repository/tools/current_runtime/unified_profiles_r124_v1/build.py')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
b=P.read_bytes();assert pin(b)==dict(bytes=8420,sha256='14a2801a6e1831b605957568e10550fde44f7b0692fcfe55030fcb6b466ca670')
s=importlib.util.spec_from_file_location('whole_original_inventory',P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
sourcepin=dict(bytes=10458245,sha256='53ed0c26de0e474b261db27f979c82ec6cecf6dedb8a8963aa5889c9aedc14b0');nativepin=dict(bytes=11943936,sha256='ff9939fb21cb40eda4625be9b9502e13ce60a25a7a82b9c2f0ed9d7e2f07f251')
builds={};inventories={};terminals={}
for phase in ('first','second'):
 d=R/('native3207-'+phase);raw=m.read(d/'build.json');v=json.loads(raw);inv=m.inventory(d)
 assert v['status']=='PASS_NATIVE_BUILD_ONLY' and v['functions']==3207 and v['source_sha256']==sourcepin['sha256'] and v['native_sha256']==nativepin['sha256'] and not v['objects_reused'] and v['all_inputs_unchanged'] and len(v['processes'])==v['units_planned']+1 and v['units_planned']==60
 assert v['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f' and v['linker_sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
 assert v['limits']['image_bytes']==16777216 and v['linker_image16_derivation']['complete_original_source_inverse']
 required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}
 for u in v['units']:required.update(u['name']+suffix for suffix in ('.hepta','.o','.stderr'))
 assert len(inv)==187 and set(inv)==required and pin(m.read(d/'heptatorch'))==nativepin and pin(m.read(d/'runtime.hepta'))==sourcepin
 logs=R/('native3207-'+phase+'-process');r=json.loads(m.read(logs/'runner.json'))
 assert r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and not any(r.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 for c in ('stdout','stderr'):assert pin(m.read(logs/('runner.'+c)))==dict(bytes=r[c+'_bytes'],sha256=r[c+'_sha256'])
 builds[phase]=dict(build=pin(raw),native=nativepin,process=pin(m.read(logs/'runner.json')));inventories[phase]=inv;terminals[phase]=r
assert inventories['first']==inventories['second']
A=R/'desktop-actual3207-v1';ar=m.read(A/'report.json');a=json.loads(ar);assert a['status']=='PASS' and len(a['steps'])==7 and a['source']==sourcepin and a['native']==nativepin
suites={};total=0;frames=0
for label,count in [('runtime6',4),('boundary12',12),('protocol10',10),('numeric90',90),('numericK1',16)]:
 p=A/label/'report.json';raw=m.read(p);v=json.loads(raw);assert v['status']=='PASS' and v['source']==sourcepin and v['native']==nativepin and len(v['rows'])==count
 assert all(r['status'].startswith('PASS_') and r.get('native_exit_code',r.get('native_exit'))==0 for r in v['rows'])
 fs=sum(r['frames'] for r in v['rows']);suites[label]=dict(report=pin(raw),cases=count,frames=fs,complete_Owner_endpoints=2*fs);total+=count;frames+=fs
joins={}
for label,count,fields in [('numeric90',90,9072),('numericK1',16,1584)]:
 p=A/(label+'-join.json');raw=m.read(p);v=json.loads(raw);assert v['status']=='PASS' and not v['differences'] and v['cases']==count and v['compared_fields']==fields and v['strict_all_twelve_fields'] and v['source']==sourcepin and v['native']==nativepin;joins[label]=dict(report=pin(raw),cases=count,strict_compared_fields=fields,differences=0)
for step in a['steps']:
 r=step['terminal'];logs=A/(step['label']+'-process');assert step['status']=='PASS' and r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and not any(r.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 for c in ('stdout','stderr'):assert pin(m.read(logs/('runner.'+c)))==dict(bytes=r[c+'_bytes'],sha256=r[c+'_sha256'])
assert m.read(P)==b and total==132
report=dict(schema='heptatorch.rankn3207.desktop-cold187-and-native132.v1',status='PASS',source=sourcepin,native=nativepin,builds=builds,cold_terminals=terminals,complete_products=inventories['first'],complete_product_count=187,all187_products_and_modes_identical=True,actual_controller_report=pin(ar),actual_controller_stdout=pin(m.read(R/'desktop-actual.stdout')),actual_controller_stderr=pin(m.read(R/'desktop-actual.stderr')),suites=suites,joins=joins,actual_native_cases=total,actual_native_frames=frames,complete_Owner_endpoints=2*frames,strict_fixed_Torch_fields=10656,strict_fixed_Torch_differences=0,original_inventory_controller=pin(b),original_raw_records_retained=True,raw_root=str(R),full_pytorch_rewrite_complete=False)
out=R/'desktop-verification.json'
with out.open('x') as f:f.write(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(status='PASS',report=pin(out.read_bytes()),products=187,cases=total,frames=frames,fields=10656,differences=0)))
