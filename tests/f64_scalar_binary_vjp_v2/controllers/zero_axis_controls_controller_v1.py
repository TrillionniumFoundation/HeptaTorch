import base64,concurrent.futures,gzip,hashlib,json,pathlib,subprocess,sys,time
TASK=pathlib.Path('/var/tmp/HeptaTorch-e822-f64-binary-v2')
SOURCE=TASK/'tests/f64_scalar_binary_vjp_v2/zero_axis_controls_v1'
OUTPUT=TASK/'zero-axis-controls-v1-results'
ORACLE='/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12'
IMAGES={
 'baseline-c6eb':('/var/tmp/HeptaTorch-e82208-f64-binary-native-v2-attempt3b/cold/heptatorch','c6eb0ac62e54dc7f567e466f77fd1b525439c528efb0951962ef97d2e2546b10'),
 'candidate-5cda':('/var/tmp/HeptaTorch-e82208-f64-zero-axis-native-v1/cold/heptatorch','5cdabf946314f756aa43edcbb4b9ce24511f0e98f41ca86b15d1520a206441c0'),
}
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
assert not SOURCE.exists() and not OUTPUT.exists()
bundle=base64.b64decode(sys.stdin.read())
assert hashlib.sha256(bundle).hexdigest()=='72244a1c5f373444ed53e5e3fa8bba3cddb551fc8e46a65a2763216506609a23'
files=json.loads(gzip.decompress(bundle))
assert set(files)=={'generate.py','run.py','cases.json','freeze.json'}
SOURCE.mkdir()
for name,text in files.items():(SOURCE/name).write_text(text)
assert pin(SOURCE/'cases.json')['sha256']=='0f2c444293e2eff699ce257aa696e46ae632694010895be4271455f0b35218bf'
assert pin(SOURCE/'freeze.json')['sha256']=='b5168eeae514ddaf1f060c7be56e50d92f9ca8aaf5f9ad2935e11733105331cc'
OUTPUT.mkdir()
for name,(path,digest) in IMAGES.items():assert pin(pathlib.Path(path))['sha256']==digest
write(OUTPUT/'inputs.json',{'source':{name:pin(SOURCE/name) for name in files},'images':IMAGES,'oracle':ORACLE,'original_976_modified':False,'distinct_additional_cases':16})
def run(label,args):
 control=OUTPUT/'control'/label;control.mkdir(parents=True)
 write(control/'request.json',{'argv':args,'timeout_seconds':600})
 start=time.monotonic()
 with (control/'stdout').open('wb') as out,(control/'stderr').open('wb') as err:
  try:result=subprocess.run(args,stdout=out,stderr=err,timeout=600);status=result.returncode
  except subprocess.TimeoutExpired:status=124
 record={'exit_code':status,'seconds':time.monotonic()-start,'stdout':pin(control/'stdout'),'stderr':pin(control/'stderr')}
 write(control/'terminal.json',record);print(json.dumps({'label':label,**record}),flush=True)
 return record
def capture(label):
 if label=='reference':
  args=[ORACLE,'-I','-B',str(SOURCE/'run.py'),'--backend','torch','--output',str(OUTPUT/label)]
 else:
  binary,digest=IMAGES[label]
  args=['/usr/bin/python3','-I','-S','-B',str(SOURCE/'run.py'),'--backend','native','--binary',binary,'--expected-binary-sha256',digest,'--bindings',str(TASK/'bindings/python'),'--output',str(OUTPUT/label)]
 return run('capture-'+label,args)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 captures=dict(zip(['reference',*IMAGES],pool.map(capture,['reference',*IMAGES])))
results={}
for label in IMAGES:
 if captures[label]['exit_code']!=0 or captures['reference']['exit_code']!=0:
  results[label]={'capture_failure':True};continue
 args=['/usr/bin/python3','-I','-S','-B',str(SOURCE/'run.py'),'--reference',str(OUTPUT/'reference/results.json'),'--native-results',str(OUTPUT/label/'results.json'),'--output',str(OUTPUT/('compare-'+label))]
 status=run('compare-'+label,args)
 report=json.loads((OUTPUT/('compare-'+label)/'report.json').read_text())
 results[label]={'cases':report['cases'],'passed':report['passed'],'comparison_status':status,'remaining':[r for r in report['rows'] if not r['passed']]}
report={'schema':'heptatorch.f64-zero-axis-controls.result.v1','distinct_additional_cases':16,'captures':captures,'results':results}
write(OUTPUT/'report.json',report)
print(json.dumps({'results':{k:{f:v.get(f) for f in ['cases','passed','capture_failure']} for k,v in results.items()}}),flush=True)
raise SystemExit(0 if results['candidate-5cda'].get('passed')==16 else 1)
