import base64,hashlib,json,os,stat
from pathlib import Path
P=Path(__file__).resolve().parents[1]
U=P/'repository/tools/current_runtime/complex_components_dag_integration_v1'
U.mkdir(parents=True,exist_ok=False)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(name,b):
 q=U/name;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
r=json.loads((P/'sealed-v1/report.json').read_bytes());raw=(P/'sealed-v1/complete-originals.tar.xz').read_bytes();assert pin(raw)==r['archive'];parts=[]
for i,at in enumerate(range(0,len(raw),45000)):
 data=raw[at:at+45000];text=base64.b64encode(data)+b'\n';name='parts/part-%04d.b64'%i
 put(name,text);parts.append({'path':name,**pin(text),'decoded':pin(data),'decoded_offset':at})
archive={k:r[k]for k in ('archive','tar','index','original_files','original_bytes','unique_blobs','unique_bytes')};archive['parts']=parts;put('archive.json',enc(archive))
put('verify.py',(P/'source/verify.py').read_bytes());put('source/verify_integration.py',(P/'source/verify_integration.py').read_bytes())
F=Path('/workspace/HeptaTorch-components-dag-fusion-v1')
for n in ('materialize_fusion.py','materialize_fusion_v2.py','materialize_fusion_v3.py','seal_integration.py','run_component_dag_boundaries_v1.py'):put('source/'+n,(F/'source'/n).read_bytes())
put('source/prepare_publication.py',Path(__file__).read_bytes())
put('custody/seal-plan.json',(P/'seal-plan.json').read_bytes());put('custody/seal-report.json',(P/'sealed-v1/report.json').read_bytes())
for q in sorted((P/'seal-controller-v1').iterdir()):
 if q.is_file():put('custody/seal-controller/'+q.name,q.read_bytes())
for n in ('integration-regression-summary-v1.json','integration-scope-v2.json','final-profile-v1.json'):put('reports/'+n,(F/n).read_bytes())
put('reports/dag64-handoff.json',Path('/workspace/HeptaTorch-numeric-dag64-merged95136-v1/handoff.json').read_bytes())
put('README.md',(P/'source/README.md').read_bytes())
files={q.relative_to(U).as_posix():{**pin(q.read_bytes()),'mode':stat.S_IMODE(q.stat().st_mode)}for q in sorted(U.rglob('*'))if q.is_file()}
put('manifest.json',enc({'schema':'heptatorch.component-dag-integration.publication.v1','files':files,'scope':json.loads((F/'integration-scope-v2.json').read_bytes()),'archive':r['archive']}))
print(json.dumps({'root':str(U),'public_files':len(files)+1,'archive':r['archive'],'original_files':r['original_files'],'original_bytes':r['original_bytes']},sort_keys=True))
