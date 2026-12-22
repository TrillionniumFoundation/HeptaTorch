"""Read frozen activation histories and original request paths without executing their workers."""
import hashlib,json,os,stat
from pathlib import Path
P=Path("/var/tmp/HeptaTorch-activation-mode-joint-publication-v1")
specs=json.loads("[{\"bytes\":8392093,\"path\":\"/var/tmp/HeptaTorch-root-activation-scientific-handoff-v1/scientific-inputs.json\",\"sha256\":\"5ff164ab5d2fa1a27216d7317f4ac747c7802b7446fab13a5864e0cd66943594\"},{\"bytes\":1653179,\"path\":\"/var/tmp/HeptaTorch-session-mode-tanhshrink-handoff-v1/scientific-inputs.json\",\"sha256\":\"217d1623a054ef798e0fc95f0d5bdcd101100ca6a1f08731d93fc756584db2ba\"},{\"bytes\":5018790,\"path\":\"/var/tmp/HeptaTorch-tanhshrink-f32-handoff-v1/inventory.json\",\"sha256\":\"1d18b9e864e5f6f0bc5b0b3c553d7de412cc92bbd52fb567e0c356f82fb0f9f5\"},{\"bytes\":4091337,\"path\":\"/var/tmp/HeptaTorch-mode-tanh-regression471-handoff-v1/scientific-inputs.json\",\"sha256\":\"710ad63e3e4ff95e014d53c0bdb648005eba39ed8a14b528436d14d829eae0c6\"}]")
paths=set()
for spec in specs:
 b=Path(spec['path']).read_bytes();assert len(b)==spec['bytes']and hashlib.sha256(b).hexdigest()==spec['sha256']
 v=json.loads(b)
 paths.update(r.get('source',r.get('path'))for r in v['files'])
prefixes=('/var/tmp/HeptaTorch-root-softsign-f32-v1/','/var/tmp/HeptaTorch-root-softsign-f32-v2/','/var/tmp/HeptaTorch-root-activation-joint-v1/','/var/tmp/HeptaTorch-session-mode-v1/','/var/tmp/HeptaTorch-session-mode-tanhshrink-joint-v1/')
runs=[];controls=[];mode_sources=[]
for source in sorted(paths):
 if not source.startswith(prefixes):continue
 if source.endswith('/native/report.json'):
  p=Path(source);v=json.loads(p.read_bytes())
  if v.get('native_executed')is not True:continue
  root=p.parent.parent;comparison=root/'comparison/report.json';wire=root/'wire/report.json'
  item={'root':str(root),'native_report':v,'comparison':json.loads(comparison.read_bytes())if comparison.exists()else None,'wire_report':json.loads(wire.read_bytes())if wire.exists()else None,'requests':[]}
  for path in sorted(paths):
   if path.startswith(str(root)+'/')and path.endswith('/request.json'):
    q=Path(path);b=q.read_bytes();r=json.loads(b)
    if 'argv'in r or 'args'in r:item['requests'].append({'path':path,'request':r})
  (runs if 'cases'in v else controls).append(item)
 if source.startswith(prefixes[-2:])and source.endswith('.py'):mode_sources.append(source)
result={'schema':'heptatorch.activation-mode.original-history-probe.v1','runs':runs,'controls':controls,'mode_sources':mode_sources,'native_Torch_compiler_executed':False}
b=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
with (P/'source/history-probe-v1.json').open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
print(json.dumps({'path':str(P/'source/history-probe-v1.json'),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'runs':[{'root':r['root'],'native':r['native_report'],'comparison':r['comparison'],'request_paths':[x['path']for x in r['requests']]}for r in runs],'controls':controls,'mode_sources':mode_sources},sort_keys=True))
