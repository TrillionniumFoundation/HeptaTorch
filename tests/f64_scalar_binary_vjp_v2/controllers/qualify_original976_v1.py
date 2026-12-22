import hashlib,json,pathlib,subprocess,sys,time
TASK=pathlib.Path('/var/tmp/HeptaTorch-e822-f64-binary-v2')
request=json.load(sys.stdin)
assert set(request)=={'binary','sha256','label'}
assert request['label'].replace('-','').replace('_','').isalnum()
ROOT=TASK/request['label'];ROOT.mkdir(exist_ok=False)
SOURCE=TASK/'tests/f64_scalar_binary_vjp_v2'
RUNNER=SOURCE/'run.py';MATRIX=SOURCE/'frozen-cases.json';BINARY=pathlib.Path(request['binary'])
def pin(path):
 raw=path.read_bytes();return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
def run(label,args,timeout):
 control=ROOT/'control'/label;control.mkdir(parents=True)
 write(control/'request.json',{'argv':args,'timeout_seconds':timeout})
 begin=time.monotonic()
 with (control/'stdout').open('wb') as out,(control/'stderr').open('wb') as err:
  try:result=subprocess.run(args,stdout=out,stderr=err,timeout=timeout);exit_code=result.returncode
  except subprocess.TimeoutExpired:exit_code=124
 terminal={'exit_code':exit_code,'seconds':time.monotonic()-begin,'stdout':pin(control/'stdout'),'stderr':pin(control/'stderr')}
 write(control/'terminal.json',terminal);print(json.dumps({'label':label,**terminal}),flush=True)
 return terminal
assert pin(BINARY)['sha256']==request['sha256']
assert pin(RUNNER)['sha256']=='198820008d36b71521289b43f9109e31a318f75fff0ed4d712645cd34dfab4b0'
assert pin(MATRIX)['sha256']=='478b57835e4c639b48adc144ce57226538f70cf5ba9c8d3d0f39d74c631bcf51'
assert len(json.loads(MATRIX.read_text())['cases'])==976
write(ROOT/'inputs.json',{'request':request,'native':pin(BINARY),'runner':pin(RUNNER),'matrix':pin(MATRIX),'original_reference':pin(TASK/'reference-v1/results.json'),'unchanged_original_cases':976})
args=['/usr/bin/python3','-I','-S','-B',str(RUNNER),'--backend','native','--binary',str(BINARY),'--expected-binary-sha256',request['sha256'],'--bindings',str(TASK/'bindings/python'),'--cases-manifest',str(MATRIX),'--output',str(ROOT/'capture')]
captured=run('capture',args,1800)
assert captured['exit_code']!=124,captured
assert (ROOT/'capture/results.json').is_file()
args=['/usr/bin/python3','-I','-S','-B',str(RUNNER),'--reference',str(TASK/'reference-v1/results.json'),'--native-results',str(ROOT/'capture/results.json'),'--cases-manifest',str(MATRIX),'--output',str(ROOT/'comparison')]
compared=run('compare',args,180)
report=json.loads((ROOT/'comparison/report.json').read_text())
assert report['cases']==976
basis=json.loads((TASK/'comparison-math-v3-v1/report.json').read_text())
before={row['id']:row for row in basis['rows']}
assert set(before)=={row['id'] for row in report['rows']}
counts={name:{'cases':0,'passed':0} for name in ['add','sub','mul','div']}
remaining=[];resolved=[];new=[]
for row in report['rows']:
 operation=row['id'].split('/')[1]
 counts[operation]['cases']+=1;counts[operation]['passed']+=row['passed']
 if not row['passed']:remaining.append(row)
 if row['passed'] and not before[row['id']]['passed']:resolved.append(row['id'])
 if not row['passed'] and before[row['id']]['passed']:new.append(row['id'])
assert all(r['cases']==244 for r in counts.values())
summary={'schema':'heptatorch.f64-original976-qualified-candidate.v2','cases':976,'passed':report['passed'],'capture_status':captured,'comparison_status':compared,'by_operation':counts,'remaining':remaining,'resolved_vs_math_c6eb':resolved,'new_failures_vs_math_c6eb':new,'original_reference':pin(TASK/'reference-v1/results.json'),'full_comparison':pin(ROOT/'comparison/report.json')}
write(ROOT/'report.json',summary)
print(json.dumps({'cases':976,'passed':report['passed'],'by_operation':counts,'remaining_ids':[r['id'] for r in remaining],'resolved_vs_c6eb':len(resolved),'new_failures_vs_c6eb':new}),flush=True)
raise SystemExit(0 if report['passed']==976 else 1)
