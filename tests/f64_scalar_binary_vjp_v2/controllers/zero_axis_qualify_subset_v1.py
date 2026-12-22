import hashlib,json,pathlib,subprocess,sys,time
TASK_BASE=pathlib.Path('/var/tmp/HeptaTorch-e822-f64-binary-v2')
SOURCE=TASK_BASE/'tests/f64_scalar_binary_vjp_v2'
MATRIX=SOURCE/'frozen-cases.json'
request=json.load(sys.stdin)
assert set(request)=={'binary','sha256','label'},request
BINARY=pathlib.Path(request['binary'])
assert request['label'].replace('-','').replace('_','').isalnum()
ROOT=TASK_BASE/request['label']
assert not ROOT.exists()
ROOT.mkdir()
def pin(path):
 raw=path.read_bytes();return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
def run(label,args):
 base=ROOT/'control'/label;base.mkdir(parents=True)
 write(base/'request.json',{'argv':args,'timeout_seconds':600})
 begin=time.monotonic()
 with (base/'stdout').open('wb') as out,(base/'stderr').open('wb') as err:
  try:result=subprocess.run(args,stdout=out,stderr=err,timeout=600);exit_code=result.returncode
  except subprocess.TimeoutExpired:exit_code=124
 record={'exit_code':exit_code,'seconds':time.monotonic()-begin,'stdout':pin(base/'stdout'),'stderr':pin(base/'stderr')}
 write(base/'terminal.json',record);print(json.dumps({'label':label,**record}),flush=True)
 return record
assert pin(BINARY)['sha256']==request['sha256']
assert pin(MATRIX)['sha256']=='478b57835e4c639b48adc144ce57226538f70cf5ba9c8d3d0f39d74c631bcf51'
manifest=json.loads(MATRIX.read_text())
selected=[r['id'] for r in manifest['cases'] if '/zero_stride/' in r['id']]
assert len(selected)==96
reference_path=TASK_BASE/'reference-v1/results.json'
reference=json.loads(reference_path.read_text())
reference['results']=[r for r in reference['results'] if r['id'] in selected]
reference['cases']=len(reference['results'])
assert [r['id'] for r in reference['results']]==selected
write(ROOT/'reference-subset.json',reference)
basis=json.loads((TASK_BASE/'comparison-math-v3-v1/report.json').read_text())
basis_rows=[r for r in basis['rows'] if r['id'] in selected]
assert len(basis_rows)==96
pins={'request':request,'native':pin(BINARY),'source':{n:pin(SOURCE/n) for n in ['run.py','cases.py','freeze.json']},'matrix':pin(MATRIX),'full_reference':pin(reference_path),'reference_subset':pin(ROOT/'reference-subset.json'),'selection_substring':'/zero_stride/','selected_ids':selected,'basis_cases':96,'basis_passed':sum(r['passed'] for r in basis_rows),'new_distinct_cases':0}
write(ROOT/'inputs.json',pins)
args=['/usr/bin/python3','-I','-S','-B',str(SOURCE/'run.py'),'--backend','native','--binary',str(BINARY),'--expected-binary-sha256',request['sha256'],'--bindings',str(TASK_BASE/'bindings/python'),'--cases-manifest',str(MATRIX),'--filter','/zero_stride/','--output',str(ROOT/'capture')]
captured=run('capture',args)
assert captured['exit_code']==0,captured
args=['/usr/bin/python3','-I','-S','-B',str(SOURCE/'run.py'),'--reference',str(ROOT/'reference-subset.json'),'--native-results',str(ROOT/'capture/results.json'),'--cases-manifest',str(MATRIX),'--output',str(ROOT/'comparison')]
compared=run('compare',args)
report=json.loads((ROOT/'comparison/report.json').read_text())
assert report['cases']==96
summary={'schema':'heptatorch.f64-zero-axis-original-subset.v1','cases':96,'passed':report['passed'],'basis_passed':pins['basis_passed'],'new_distinct_cases':0,'inputs':pins,'capture_control':captured,'comparison_control':compared,'remaining':[r for r in report['rows'] if not r['passed']]}
write(ROOT/'report.json',summary)
print(json.dumps({'cases':96,'passed':report['passed'],'basis_passed':pins['basis_passed']}),flush=True)
raise SystemExit(0 if report['passed']==96 else 1)
