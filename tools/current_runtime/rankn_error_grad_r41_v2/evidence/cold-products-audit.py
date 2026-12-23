from pathlib import Path
import json,hashlib
r=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");n=r/'build/native-v25-error-grad-r2';b=json.loads((n/'build.json').read_bytes());m=json.loads((n/'manifest.json').read_bytes());files={}
def pin(p,e=None):
 raw=p.read_bytes();v={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
 if e:
  for k in ('bytes','sha256'):
   if k in e:assert v[k]==e[k],(str(p),k)
 files[str(p.relative_to(r))]=v;return v
assert b['functions']==3965;assert b['status']=='PASS_NATIVE_BUILD_ONLY' and b['objects_reused'] is False and b['all_inputs_unchanged'];assert len(b['units'])==len(m['units'])==42 and len(b['processes'])==43
assert b['native_sha256']=='5d75eeff6dd88fabc25b2bf68b72024a59e852f9c170494721a95122543f2592' and b['source_sha256']=='243b65c551def304e8de563097a2d5dea13277b2bca1b0dcad0b8a878cd76d41';assert b['manifest_sha256']=='7222bb986820e8725852a586e9ca35d3d71536c2d6c4f83515b47d243df73721'
pin(n/'build.json');pin(n/'manifest.json',{'sha256':b['manifest_sha256']});pin(n/'heptatorch',{'bytes':b['native_bytes'],'sha256':b['native_sha256']});pin(n/'runtime.hepta',{'sha256':b['source_sha256']});units={u['name']:u for u in m['units']};assert len(units)==42
for u in b['units']:
 assert u['compiler_exit']==0 and u['source_sha256']==units[u['name']]['sha256'];pin(n/(u['name']+'.hepta'),{'sha256':u['source_sha256']});pin(n/(u['name']+'.o'),{'bytes':u['object_bytes'],'sha256':u['object_sha256']})
for p in b['processes']:
 assert p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and not p.get('timed_out',False)
 a,z=('link.request.bin','heptatorch') if p['name']=='link' else (p['name']+'.hepta',p['name']+'.o')
 pin(n/a,{'bytes':p['input_bytes'],'sha256':p['input_sha256']});pin(n/z,{'bytes':p['stdout_bytes'],'sha256':p['stdout_sha256']});pin(n/(p['name']+'.stderr'),{'bytes':p['stderr_bytes'],'sha256':p['stderr_sha256']})
report={'status':'PASS_COMPLETE_V25R2_ERROR_GRAD_COLD_PRODUCTS','error_retained_gradient_v2_extension':True,'runtime_qualified':False,'source_external_calls':32087,'source_remaining_slots':681,'image':files['build/native-v25-error-grad-r2/heptatorch'],'manifest':files['build/native-v25-error-grad-r2/manifest.json'],'runtime':files['build/native-v25-error-grad-r2/runtime.hepta'],'units':42,'processes':43,'all_objects_sources_and_actual_streams_bound':True,'stack':b['stack'],'functions':b['functions'],'files':files}
p=r/'build/v25-error-grad-r2-cold-products.json'
with p.open('x') as f:json.dump(report,f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps({k:v for k,v in report.items() if k!='files'}),flush=True)
