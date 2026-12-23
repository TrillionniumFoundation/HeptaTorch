from pathlib import Path
import json,hashlib
r=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");n=r/'build/native-v26-mul-layout-r4';b=json.loads((n/'build.json').read_bytes());m=json.loads((n/'manifest.json').read_bytes());files={}
def pin(p,e=None):
 raw=p.read_bytes();v={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
 if e:
  for k in ('bytes','sha256'):
   if k in e:assert v[k]==e[k],(str(p),k)
 files[str(p.relative_to(r))]=v;return v
assert b['functions']==3965;assert b['status']=='PASS_NATIVE_BUILD_ONLY' and b['objects_reused'] is False and b['all_inputs_unchanged'];assert len(b['units'])==len(m['units'])==42 and len(b['processes'])==43
assert b['native_sha256']=='5aabb9f0d8e0de8f52a8182ccd7f6be27bb8f978110583082e75f3c7bf697a74' and b['source_sha256']=='3e894e6ec6ddafe4cd5892ba0d4047309c282b240331d362c26a9b94f7d58c26';assert b['manifest_sha256']=='2f764f395bde99f04db2f97696a13bf832ce14b63329c7653c195d6e49589a0a'
pin(n/'build.json');pin(n/'manifest.json',{'sha256':b['manifest_sha256']});pin(n/'heptatorch',{'bytes':b['native_bytes'],'sha256':b['native_sha256']});pin(n/'runtime.hepta',{'sha256':b['source_sha256']});units={u['name']:u for u in m['units']};assert len(units)==42
for u in b['units']:
 assert u['compiler_exit']==0 and u['source_sha256']==units[u['name']]['sha256'];pin(n/(u['name']+'.hepta'),{'sha256':u['source_sha256']});pin(n/(u['name']+'.o'),{'bytes':u['object_bytes'],'sha256':u['object_sha256']})
for p in b['processes']:
 assert p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and not p.get('timed_out',False)
 a,z=('link.request.bin','heptatorch') if p['name']=='link' else (p['name']+'.hepta',p['name']+'.o')
 pin(n/a,{'bytes':p['input_bytes'],'sha256':p['input_sha256']});pin(n/z,{'bytes':p['stdout_bytes'],'sha256':p['stdout_sha256']});pin(n/(p['name']+'.stderr'),{'bytes':p['stderr_bytes'],'sha256':p['stderr_sha256']})
report={'status':'PASS_COMPLETE_V26_R4_COLD_PRODUCTS','self_multiply_forward_layout_extension':True,'runtime_qualified':False,'source_external_calls':32086,'source_remaining_slots':682,'image':files['build/native-v26-mul-layout-r4/heptatorch'],'manifest':files['build/native-v26-mul-layout-r4/manifest.json'],'runtime':files['build/native-v26-mul-layout-r4/runtime.hepta'],'units':42,'processes':43,'all_objects_sources_and_actual_streams_bound':True,'stack':b['stack'],'functions':b['functions'],'files':files}
p=r/'build/v26-mul-layout-r4-cold-products.json'
with p.open('x') as f:json.dump(report,f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps({k:v for k,v in report.items() if k!='files'}),flush=True)
