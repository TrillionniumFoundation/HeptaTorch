import sys,json,pathlib,hashlib,subprocess,traceback
q=json.load(sys.stdin);o=pathlib.Path(q['output']);o.mkdir(parents=True,exist_ok=False)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 p=o/n;p.write_bytes(b);assert p.read_bytes()==b;return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
put('controller.py',q['controller'].encode());put('REQUEST.json',enc(q));put('probe.py',q['program'].encode());request={'backend':'torch','entry':'public','output':str(o/'actual'),'cases':q['cases']};put('oracle-request.json',enc(request));report={'schema':'heptatorch.copy-backward.actual-torch.r43.v1'}
try:
 cmd=[q['torch_python'],'-I','-B',str(o/'probe.py')];p=subprocess.run(cmd,input=enc(request),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False,timeout=600);report['process']={'argv':cmd,'exit':p.returncode,'stdout':put('stdout',p.stdout),'stderr':put('stderr',p.stderr)};assert p.returncode==0,p.stderr.decode(errors='replace')
 raw=(o/'actual/REPORT.json').read_bytes();r=json.loads(raw);assert len(r['cases'])==len(q['cases']) and all('setup_or_observer_error' not in x and x['operation']['ok'] for x in r['cases']);report.update(status='PASS_ACTUAL_TORCH_COPY_BACKWARD_REFERENCE',torch_version=r['torch_version'],reference={'path':str(o/'actual/REPORT.json'),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},post=[{'id':x['id'],'operation':x['operation'],'post':x.get('post')} for x in r['cases']])
except BaseException as e:report.update(status='FAIL',error={'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()})
pin=put('REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin,'reference':report.get('reference')}));sys.exit(report['status']=='FAIL')
