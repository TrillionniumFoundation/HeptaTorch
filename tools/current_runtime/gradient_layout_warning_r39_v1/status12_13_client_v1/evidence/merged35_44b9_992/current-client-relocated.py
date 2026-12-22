"""Same frozen observers and reference words; explicitly pinned client variant."""
import hashlib,importlib.util,json,pathlib,sys,time
from types import SimpleNamespace
TASK=pathlib.Path('/var/tmp/HeptaTorch-merged35-domain-qualification-r39-v1/binary-basis')
SOURCE=TASK/'tests/f64_scalar_binary_vjp_v2'
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n')
req=json.load(sys.stdin)
assert set(req)=={'binary','binary_sha256','bindings','client_pins','output'}
binary=pathlib.Path(req['binary']);bindings=pathlib.Path(req['bindings']);out=pathlib.Path(req['output'])
assert not out.exists()
def clients():return {p.name:pin(p) for p in sorted((bindings/'heptatorch').glob('*.py'))}
assert clients()==req['client_pins']
assert pin(binary)['sha256']==req['binary_sha256']
freeze=json.loads((SOURCE/'freeze.json').read_text())
assert pin(SOURCE/'freeze.json')['sha256']=='b0a0e87b6e65b1ab3868378ea8aad12db85d2b91b650b08539cd866eb58e7600'
for n in ('run.py','cases.py'):assert pin(SOURCE/n)==freeze['source'][n]
extra=SOURCE/'zero_axis_controls_v1'
assert pin(extra/'freeze.json')['sha256']=='b5168eeae514ddaf1f060c7be56e50d92f9ca8aaf5f9ad2935e11733105331cc'
xf=json.loads((extra/'freeze.json').read_text())
spec=importlib.util.spec_from_file_location('frozen_binary_observer',SOURCE/'run.py')
obs=importlib.util.module_from_spec(spec);spec.loader.exec_module(obs)
populations=[
 ('original976',SOURCE/'frozen-cases.json',freeze['matrix'],TASK/'reference-v1/results.json',TASK/'comparison-math-v3-v1/report.json',976),
 ('zero_axis16',extra/'cases.json',xf['matrix'],TASK/'zero-axis-controls-v1-results/reference/results.json',TASK/'zero-axis-controls-v1-results/compare-candidate-5cda/report.json',16)]
inputs={'schema':'heptatorch.f64-current-client-inputs.v1','request':req,'original_frozen12':freeze['bindings'],'observer_source':{n:pin(SOURCE/n) for n in ('run.py','cases.py','freeze.json')},'populations':[]}
checked=[]
for label,mp,expected,rp,cp,count in populations:
 assert pin(mp)==expected
 matrix=json.loads(mp.read_text());reference=json.loads(rp.read_text());old=json.loads(cp.read_text())
 assert pin(rp)==old['reference']
 assert len(matrix['cases'])==count
 assert matrix['upstream_commit']==obs.UPSTREAM
 assert matrix['comparison_policy']==xf['comparison_policy']
 assert reference['backend']=='torch' and reference['torch_version']==obs.ORACLE_VERSION
 assert reference['torch_git_version']==obs.ORACLE_COMMIT
 assert reference['case_sha256']==expected['sha256']
 assert [r['id'] for r in reference['results']]==[r['id'] for r in matrix['cases']]
 inputs['populations'].append({'label':label,'cases':count,'matrix':expected,'reference':pin(rp),'existing_comparison':pin(cp)})
 checked.append((label,matrix,reference,expected,count,pin(rp)))
out.mkdir(parents=True);write(out/'inputs.json',inputs)
summaries={}
for label,matrix,reference,expected,count,reference_pin in checked:
 root=out/label;root.mkdir()
 args=SimpleNamespace(backend='native',binary=binary,expected_binary_sha256=req['binary_sha256'],bindings=bindings,output=root/'capture')
 rows=[];comparisons=[];begin=time.monotonic()
 for i,(case,ref) in enumerate(zip(matrix['cases'],reference['results'])):
  actual=obs.capture_case(args,case,i)
  rows.append(actual);write(root/'capture/cases'/f'{i:04d}.json',actual)
  diff=obs.differences(ref,actual,case['dtype'])
  comparisons.append({'id':case['id'],'passed':not diff,'differences':diff})
  print(json.dumps({'population':label,'case':case['id'],'status':actual['status'],'passed':not diff,'cleanup_error':actual.get('cleanup_error')}),flush=True)
 capture={'schema':'heptatorch.f64-current-client-capture.v1','backend':'native','cases':count,'results':rows,'case_sha256':expected['sha256'],'upstream_commit':obs.UPSTREAM,'native_image':pin(binary),'bindings':req['client_pins'],'observer_source':inputs['observer_source'],'python':sys.version,'executable':sys.executable}
 write(root/'capture/results.json',capture)
 report={'schema':'heptatorch.f64-current-client-comparison.v1','cases':count,'passed':sum(r['passed'] for r in comparisons),'case_sha256':expected['sha256'],'policy':matrix['comparison_policy'],'rows':comparisons,'native':pin(root/'capture/results.json'),'reference':reference_pin}
 write(root/'comparison/report.json',report)
 summaries[label]={'cases':count,'passed':report['passed'],'seconds':time.monotonic()-begin,'capture':pin(root/'capture/results.json'),'comparison':pin(root/'comparison/report.json')}
 write(out/'progress.json',summaries)
assert clients()==req['client_pins'],'client changed during capture'
assert pin(binary)['sha256']==req['binary_sha256'],'native changed during capture'
for n in ('run.py','cases.py'):assert pin(SOURCE/n)==freeze['source'][n]
assert pin(SOURCE/'freeze.json')==inputs['observer_source']['freeze.json']
assert pin(extra/'freeze.json')['sha256']=='b5168eeae514ddaf1f060c7be56e50d92f9ca8aaf5f9ad2935e11733105331cc'
for (label,mp,expected,rp,cp,count),frozen in zip(populations,inputs['populations']):
 assert pin(mp)==expected and pin(rp)==frozen['reference'] and pin(cp)==frozen['existing_comparison']
report={'schema':'heptatorch.f64-current-client-qualification.v1','client_variant':req['client_pins'],'populations':summaries,'distinct_cases':992,'passed':all(v['passed']==v['cases'] for v in summaries.values()),'numeric_policy_changed':False,'observer_functions_changed':False,'original_frozen12_results_reassigned':False,'native':pin(binary)}
write(out/'report.json',report)
print(json.dumps({'final':report['passed'],'populations':summaries}),flush=True)
raise SystemExit(0 if report['passed'] else 1)
