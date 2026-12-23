import sys,json,pathlib,hashlib,subprocess,traceback
q=json.load(sys.stdin);O=pathlib.Path(q['output']);O.mkdir(parents=True,exist_ok=False);watch={}
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def read(p,expected=None):
 p=pathlib.Path(p);s=p.stat();b=p.read_bytes();a=p.stat();ph={k:str(getattr(s,k)) for k in F};assert ph=={k:str(getattr(a,k)) for k in F};v={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'physical':ph}
 if expected is not None:assert {k:v[k] for k in ('bytes','sha256')}=={k:expected[k] for k in ('bytes','sha256')},str(p)
 assert str(p) not in watch or watch[str(p)]==v;watch[str(p)]=v;return b
def put(name,data):
 p=O/name;p.write_bytes(data);return {'path':str(p),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
put('controller.py',q['controller'].encode());put('REQUEST.json',enc(q));put('native_probe.py',q['program'].encode());put('PROBE_DERIVATION.json',enc(q['derivation']))
report={'schema':'heptatorch.f64-copy-initial-extended14-qualification.r43.v1','status':'RUNNING','full_copy_contract_complete':False}
try:
 producer=json.loads(read(q['producer']['path'],q['producer']));assert producer['status']=='PASS_SOURCE_ONLY' and producer['complete60_inverse'] and producer['whole_function_inverse'];expected=producer['after'];B=pathlib.Path(q['basis']);assert sorted(str(p.relative_to(B)) for p in B.rglob('*') if p.is_file())==sorted(expected)
 cold=json.loads(read(q['cold']['path'],q['cold']));assert cold['status']=='PASS_F64_COPY_INITIAL_NATIVE_COLD_BUILD' and cold['native_processes']==43 and {k:cold['native'][k]for k in ('bytes','sha256')}==q['image_pin']
 C=pathlib.Path(q['client'])/'heptatorch';assert sorted(p.name for p in C.iterdir()if p.is_file())==sorted(q['client_pins'])
 for name,want in q['client_pins'].items():read(C/name,want)
 for n,p in expected.items():read(B/n,p)
 read(q['image'],q['image_pin']);reference=json.loads(read(q['reference']['path'],q['reference']));assert len(reference['cases'])==len(q['cases']) and reference['torch_version'].split('+')[0]=='2.15.0'
 old=json.loads(read(q['original_request']));assert old['cases']==q['cases']
 for x in q['helpers']:read(x['path'],x)
 req={'backend':'native','entry':'public','output':str(O/'actual'),'client':q['client'],'image':q['image'],'image_sha256':q['image_pin']['sha256'],'cases':q['cases'],'owner_path':q['helpers'][0]['path'],'replay_path':q['helpers'][2]['path']};put('probe-request.json',enc(req))
 p=subprocess.run(['/usr/bin/python3','-I','-S','-B',str(O/'native_probe.py')],input=enc(req),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=900,check=False);report['process']={'exit':p.returncode,'stdout':put('native.stdout',p.stdout),'stderr':put('native.stderr',p.stderr)};assert p.returncode==0,p.stderr.decode(errors='replace')
 raw=read(O/'actual/REPORT.json');actual=json.loads(raw);assert len(actual['cases'])==len(q['cases']) and [r['id'] for r in actual['cases']]==[r['id'] for r in reference['cases']]
 comparisons=[]
 for r,t in zip(actual['cases'],reference['cases']):
  errors=[]
  if 'setup_or_observer_error' in r:errors.append({'observer':r['setup_or_observer_error']})
  if r.get('before')!=t['before']:errors.append({'field':'before'})
  if r.get('after')!=t['after']:errors.append({'field':'after'})
  for field in ('before_grad','after_grad','posts','post_grad'):
   if r.get(field)!=t.get(field):errors.append({'field':field,'native':r.get(field),'torch':t.get(field)})
  a,b=r.get('operation',{}),t['operation']
  if a.get('ok')!=b['ok']:errors.append({'field':'operation','native':a,'torch':b})
  elif b['ok']:
   if a.get('identity') is not True:errors.append({'field':'return_identity'})
  elif any(a.get(k)!=b[k] for k in ('type','message')):errors.append({'field':'error_identity','native':a,'torch':b})
  life=r.get('audit_before_release') is True and r.get('audit_after_release') is True and r.get('cleanup_errors')==[] and r.get('ownership',{}).get('only_descriptor_pages_remain') is True
  wire=r.get('wire_replay',{}).get('equal') is True and r.get('wire_replay',{}).get('full_owner_equal') is True
  if not life:errors.append({'field':'lifetime'})
  if not wire:errors.append({'field':'full_wire_owner_replay'})
  comparisons.append({'id':r['id'],'pass':not errors,'differences':errors,'lifetime':life,'wire_owner_replay':wire,'physical_effect':r.get('ownership_effect')})
 failed=[r['id'] for r in comparisons if not r['pass']];status='PASS14' if not failed else 'FAILURES_PRESERVED'
 for path in list(watch):read(path)
 report.update(status=status,cases=len(q['cases']),passed=sum(r['pass'] for r in comparisons),failed=failed,comparisons=comparisons,source_and_reference_unchanged=True,inputs=watch,actual_report={'path':str(O/'actual/REPORT.json'),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},source=producer)
except BaseException as e:report.update(status='FAIL',error={'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()})
p=put('REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':p,'passed':report.get('passed'),'failed':report.get('failed')}));sys.exit(report['status'] in ('FAIL','FAILURES_PRESERVED'))
