"""Exact source/cold-product checks and offline wire replay; never runs native/Torch."""
import argparse,copy,gc,hashlib,json,os,stat,struct,subprocess,sys,time,types
from pathlib import Path
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
SOURCE='d961b8f4dcb88a13a76b459f31d6d76778b3775cef5a1198812c10f5e7d21e7f'
IMAGE='95136d9784e97de5aa6873313c1126e4b26731537d60d7e08cb10eaad9e5c736'
MANIFEST='74b046da3d2c8f6175a27e49d2e2fbef7b55b211877f6693802cbcac422951e6'
MATRIX50='70ea705cbb2fd9fa28972443ff4092ec1cea2e2c80d62af42f9fab2a719bbc73'
MATRIX16='5983205999d6ff43f025569adc07f8d6f9aea653ba688c4abbd81b0327af3c23'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('originals','index','output'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--replay',action='store_true');a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);begin=time.monotonic();seen={};children=[];registrations=[]
 def read(q,expected=None):
  q=Path(q).resolve(strict=True);s=q.lstat();assert stat.S_ISREG(s.st_mode) and not q.is_symlink()
  ph={k:getattr(s,k)for k in ATTRS};raw=q.read_bytes();assert ph=={k:getattr(q.lstat(),k)for k in ATTRS}
  if expected is not None:assert pin(raw)=={k:expected[k]for k in ('bytes','sha256')},str(q)
  row={**pin(raw),'physical':ph};assert str(q)not in seen or seen[str(q)]==row;seen[str(q)]=row;return raw
 def save(name,value):
  q=a.output/name;q.parent.mkdir(parents=True,exist_ok=True);raw=enc(value)
  with q.open('xb')as f:assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
 def run(label,args):
  out=a.output/label;out.mkdir();argv=[sys.executable,'-I','-S','-B',*map(str,args)]
  save(label+'/request.json',{'argv':argv,'cwd':'/tmp','timeout_seconds':120,'stdin_bytes':0});t=time.monotonic();rc=None;error=None
  with (out/'stdout.bin').open('xb')as so,(out/'stderr.bin').open('xb')as se:
   try:
    child=subprocess.Popen(argv,cwd='/tmp',stdin=subprocess.DEVNULL,stdout=so,stderr=se);save(label+'/started.json',{'pid':child.pid})
    try:rc=child.wait(timeout=120)
    except subprocess.TimeoutExpired:child.kill();rc=child.wait();error='timeout'
   except Exception as ex:error=repr(ex)
   so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
  r={'exit_code':rc,'error':error,'elapsed_seconds':time.monotonic()-t,'stdout':pin(read(out/'stdout.bin')),'stderr':pin(read(out/'stderr.bin')),'stdout_EOF':True,'stderr_EOF':True}
  save(label+'/terminal.json',r);children.append({'label':label,**r});assert rc==0 and error is None,(label,r)
 index=json.loads(read(a.index));mapping={r['original']:r for r in index['files']};assert len(mapping)==index['count']
 def register(path,expected,label):
  if path in mapping:
   row=mapping[path];assert all(row[k]==expected[k]for k in ('bytes','sha256')),path
   if 'physical'in expected:
    ph=expected['physical'];ph=dict(zip(ATTRS,ph,strict=True))if isinstance(ph,list)else ph;assert row['physical']==ph,path
   binding='original_location_and_archived_physical_identity'
  else:
   assert label=='dag64',(label,path)
   choices=[r for r in index['files']if r['logical'].startswith('dag-regression/frozen-')and all(r[k]==expected[k]for k in ('bytes','sha256'))]
   assert choices,path;row=sorted(choices,key=lambda r:r['logical'])[0]
   ph=expected.get('physical')
   if ph:assert row['mode']==stat.S_IMODE(ph['st_mode']if isinstance(ph,dict)else ph[2])
   binding='complete_copy_original_physical_ledger_retained_not_recreated'
  read(a.originals/row['logical'],expected);registrations.append({'label':label,'original':path,'logical':row['logical'],'binding':binding,'bytes':expected['bytes'],'sha256':expected['sha256']})
 F=a.originals/'fusion';D=a.originals/'dag-input';L=a.originals/'linear-fusion';N=a.originals/'dag-regression'
 C=L/'materialized-v1/candidate';S=C/'tools/current_runtime/source';B=L/'cold-v1/native';I=F/'frozen-inputs-v1'
 profile=json.loads(read(F/'final-profile-v1.json'));assert profile['runtime']['sha256']==SOURCE and profile['image']['sha256']==IMAGE
 assert profile['modules']['_tensor.py']['sha256']=='ed62e4285e62f0e2bce2d6221d8d684b9c8cb6cf2cbca23391c6ec7facadc2c1'
 for name,e in profile['modules'].items():read(I/'integrated-client/heptatorch'/name,e)
 summary=json.loads(read(F/'integration-regression-summary-v1.json'));assert summary['native_sessions']==259 and summary['native_frames']==16161
 assert summary['native_image_sha256']==IMAGE and summary['runtime_sha256']==SOURCE
 scope=json.loads(read(F/'integration-scope-v2.json'));assert scope['linear42_fully_passed']is False and scope['root_reported_external_Linear42']['passed']==41
 assert not scope['component_as_AD_constant_supported']
 for item in summary['controllers']:
  q=a.originals/mapping[item['path']]['logical'];t=json.loads(read(q));assert t==item['terminal'] and t['exit_code']==0 and t['error']is None
  assert t['stdout_eof'] and t['stderr_eof'] and t['stderr']['bytes']==0
  read(q.parent/'stdout.bin',t['stdout']);read(q.parent/'stderr.bin',t['stderr'])
 for name in ('component-public50-v1','component-dag-boundary16-v1','fill44-v1','fill21-v1'):
  before=json.loads(read(F/name/'inputs-before.json'));assert json.loads(read(F/name/'inputs-after.json'))==before
  for path,e in before.items():register(path,e,name)
 before=json.loads(read(N/'candidate64-v1/inputs-before.json'));assert json.loads(read(N/'candidate64-v1/inputs-after.json'))==before
 rows=before if isinstance(before,list)else[{'path':k,**v}for k,v in before.items()];assert len(rows)==17
 for row in rows:register(row['path'],row,'dag64')
 for label,q in [('fusion-source',F/'materialized-v3/inputs.json'),('linear-source',L/'materialized-v1/inputs.json')]:
  d=json.loads(read(q));rows=d if isinstance(d,list)else[{'path':k,**v}for k,v in d.items()]
  for row in rows:register(row['path'],row,label)
 build=json.loads(read(B/'build.json',profile['build']))
 assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged'] and not build['objects_reused']
 assert build['source_sha256']==SOURCE and build['native_sha256']==IMAGE
 assert len(build['inputs'])==37 and len(build['processes'])==32 and len(build['units'])==31
 for path,e in build['inputs'].items():register(path,e,'cold37')
 bpath=C/'tools/current_runtime/build.py';raw=read(bpath);assert pin(raw)['sha256']=='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
 builder=types.ModuleType('original_builder');builder.__file__=str(bpath);exec(compile(raw,str(bpath),'exec'),builder.__dict__)
 mraw=read(S/'manifest.json');assert pin(mraw)['sha256']==MANIFEST;manifest=json.loads(mraw)
 def read_source(q,e=None):
  raw=read(q)
  if e is not None:assert pin(raw)['sha256']==e
  return raw
 runtime,units,source_summary=builder.check_sources(manifest,S,read_source)
 assert pin(runtime)['sha256']==SOURCE and build['limits']==builder.LIMITS and len(builder.LIMITS)==14
 iraw=read(C/'tools/stack_budget/inspect_stack.py');assert pin(iraw)['sha256']==builder.INSPECTOR
 inspector=types.ModuleType('original_stack_inspector');exec(compile(iraw,'<original_inspector>','exec'),inspector.__dict__)
 objects=[];views=[]
 for (entry,source,parsed),record,proc in zip(units,build['units'],build['processes'][:-1],strict=True):
  name=entry['name'];assert name==record['name']==proc['name'] and record['source_sha256']==pin(source)['sha256']
  obj=read(B/(name+'.o'),{'bytes':record['object_bytes'],'sha256':record['object_sha256']})
  assert {'bytes':proc['input_bytes'],'sha256':proc['input_sha256']}==pin(source)
  assert {'bytes':proc['stdout_bytes'],'sha256':proc['stdout_sha256']}==pin(obj)
  assert proc['started'] and proc['exit_code']==0 and proc['stdout_EOF'] and proc['stderr_EOF'] and proc['stderr_bytes']==0
  assert read(B/(name+'.stderr'))==b'';objects.append(obj);views.append(inspector.inspect(source,obj))
 stack=inspector.longest(views);assert {k:v for k,v in stack.items()if k!='per_function_path_bytes'}==build['stack']
 link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
 assert read(B/'link.request.bin')==link;image=read(B/'heptatorch',profile['image']);assert stat.S_IMODE((B/'heptatorch').stat().st_mode)==0o500
 proc=build['processes'][-1];assert proc['name']=='link' and proc['started'] and proc['exit_code']==0 and proc['stderr_bytes']==0 and proc['stdout_EOF'] and proc['stderr_EOF']
 assert {'bytes':proc['input_bytes'],'sha256':proc['input_sha256']}==pin(link)
 assert {'bytes':proc['stdout_bytes'],'sha256':proc['stdout_sha256']}==pin(image) and read(B/'link.stderr')==b''
 save('cold-product-review.json',{'status':'PASS','runtime':pin(runtime),'image':pin(image),'source_summary':source_summary,'stack':build['stack'],'limits':build['limits'],'inputs':37,'tools':32,'products':66,'new_cold':False})
 del objects,views,link,image,units;gc.collect()
 rebuilt=a.output/'fusion-source-rebuilt'
 run('fusion-source-controller',[F/'source/materialize_fusion_v3.py','--dag',D/'candidate','--component',a.originals/'component-input','--dag-delta',D/'delta','--dag-request',a.originals/'dag-request.json','--toolchain',D/'toolchain','--output',rebuilt])
 fs=F/'materialized-v3/candidate/tools/current_runtime/source';fm=json.loads(read(fs/'manifest.json'))
 for name in ['runtime.hepta','manifest.json']+[r['path']for r in fm['units']]:assert read(rebuilt/'candidate/tools/current_runtime/source'/name)==read(fs/name),name
 request_raw=read(a.originals/'linear-request.json');request=json.loads(request_raw);rebound=copy.deepcopy(request)
 assert set(request['modified'])=={'gradient_accumulate','history_accumulate_source','to_original_gradient_direct'}
 for name,row in rebound['modified'].items():
  body=a.originals/'linear-after'/(name+'.hepta');assert pin(read(body))['sha256']==row['sha256'];row['path']=str(body)
 inverse=copy.deepcopy(rebound)
 for name in inverse['modified']:inverse['modified'][name]['path']=request['modified'][name]['path']
 assert enc(inverse)==request_raw;save('linear-request-rebound.json',rebound)
 save('linear-request-path-inverse.json',{'before':pin(request_raw),'after':pin(enc(rebound)),'whole_inverse':True,'only_paths_changed':True})
 final=a.output/'final-source-rebuilt'
 run('linear-source-controller',[a.originals/'linear-materializer.py','--basis',rebuilt/'candidate','--toolchain',rebuilt/'toolchain','--request',a.output/'linear-request-rebound.json','--output',final])
 for name in ['runtime.hepta','manifest.json']+[r['path']for r in manifest['units']]:assert read(final/'candidate/tools/current_runtime/source'/name)==read(S/name),name
 fp=builder.parse_source(read(fs/'runtime.hepta'));lp=builder.parse_source(runtime)
 changed={n for n in lp['definitions']if lp['definitions'][n]!=fp['definitions'][n]}
 assert changed==set(request['modified']) and len(fp['definitions'])==len(lp['definitions'])==3804
 reverse=runtime
 for name in reversed(list(request['modified'])):
  assert reverse.count(lp['definitions'][name])==1;reverse=reverse.replace(lp['definitions'][name],fp['definitions'][name],1)
 assert reverse==read(fs/'runtime.hepta');del runtime,fp,lp,reverse;gc.collect()
 for v in (1,2):
  q=F/('materialization-controller-v%d'%v);t=json.loads(read(q/'terminal.json'));assert t['exit_code']==1
  read(q/'stdout.bin',t['stdout']);read(q/'stderr.bin',t['stderr'])
 populations=[('component-public50-v1',50,2678),('component-dag-boundary16-v1',16,1696),('real64-v1',64,1605),('fill44-v1',44,1338),('fill21-v1',21,481)]
 for name,cases,frames in populations:
  r=json.loads(read(F/name/'report.json'));assert r['frames']==frames
  if name=='real64-v1':assert r['case_count']==cases and r['construction_failures']==0
  elif name=='fill44-v1':assert r['cases']==r['captured']==cases
  else:assert r['cases']==r['passed']==cases
 assert pin(read(I/'component/matrix.json'))['sha256']==MATRIX50
 assert pin(read(F/'frozen-component-dag-boundaries-v1/cases.json'))['sha256']==MATRIX16
 nh=json.loads(read(N/'handoff.json'));assert nh['sessions']==64 and nh['frames']==8363
 if a.replay:
  common=['--image',B/'heptatorch','--source',S/'runtime.hepta','--build',B/'build.json'];client=I/'integrated-client/heptatorch'
  run('component50-reader',[I/'component/source/run_components_v1.py',*common,'--bindings',client,'--matrix',I/'component/matrix.json','--matrix-sha256',MATRIX50,'--replay',F/'component-public50-v1','--output',a.output/'component50-replay'])
  np=copy.deepcopy(profile);np['bindings']=str(client)
  for key,path in [('image',B/'heptatorch'),('runtime',S/'runtime.hepta'),('build',B/'build.json')]:np[key]['path']=str(path)
  inv=copy.deepcopy(np);inv['bindings']=profile['bindings']
  for key in ('image','runtime','build'):inv[key]['path']=profile[key]['path']
  assert enc(inv)==read(F/'final-profile-v1.json');save('rebound-profile.json',np)
  save('profile-inverse.json',{'before':pin(enc(profile)),'after':pin(enc(np)),'whole_inverse':True,'only_paths_changed':True})
  run('boundary16-reader',[F/'source/run_component_dag_boundaries_v1.py','--profile',a.output/'rebound-profile.json','--fixture',F/'frozen-component-dag-boundaries-v1/cases.json','--fixture-sha256',MATRIX16,'--replay',F/'component-dag-boundary16-v1','--output',a.output/'boundary16-replay'])
  run('real64-reader',[F/'real64-successor-source-v1/replay_real_fill_v1.py','--capture',F/'real64-v1','--bindings',client,'--image',B/'heptatorch','--plan',I/'real/plan.json','--output',a.output/'real64-replay'])
  run('real64-comparer',[I/'real/compare_real_v1.py','--reference',I/'real/torch64-report.json','--candidate',F/'real64-v1/report.json','--plan',I/'real/plan.json','--output',a.output/'real64-comparison'])
  fill=I/'fill';oldclient=fill/'client-v1/bindings/python/heptatorch'
  run('fill44-reader',[fill/'capture_native_fill_v1.py',*common,'--bindings',oldclient,'--plan',fill/'reference-plan-v1.json','--replay',F/'fill44-v1','--output',a.output/'fill44-replay'])
  run('fill44-comparer',[fill/'compare_fill_v2.py','--torch',fill/'torch44-recovered-v1/originals/actual-v1/report.json','--native',F/'fill44-v1/report.json','--plan',fill/'reference-plan-v1.json','--output',a.output/'fill44-comparison'])
  run('fill21-reader',[fill/'run_fill_controls_v1.py',*common,'--bindings',oldclient,'--matrix',fill/'native-boundaries-v1.json','--replay',F/'fill21-v1','--output',a.output/'fill21-replay'])
  run('dag64-reader',[N/'source/replay_cases_v1.py','--root',N,'--output',a.output/'dag64-replay'])
  assert json.loads(read(a.output/'component50-replay/report.json'))['all_wire_and_observations_consumed']
  assert json.loads(read(a.output/'boundary16-replay/report.json'))['complete_wire_replay']
  assert json.loads(read(a.output/'real64-replay/replay-proof.json'))['all_requests_and_responses_consumed']
  assert json.loads(read(a.output/'fill44-replay/report.json'))['all_recorded_requests_and_observations_replayed']
  assert json.loads(read(a.output/'fill21-replay/report.json'))['all_frames_and_observations_replayed']
 for q,e in list(seen.items()):assert pin(read(Path(q)))=={k:e[k]for k in ('bytes','sha256')}
 save('registered-input-bindings.json',registrations);save('read-inputs.json',seen)
 report={'schema':'heptatorch.component-dag-integration.evidence.v1','status':'PASS','source_products_rebuilt':66,'cold_products_checked':66,'cold_tools_checked':32,'source':SOURCE,'image':IMAGE,'offline_readers_replayed':a.replay,'fixed_sessions':259,'fixed_frames':16161,'component_ad_constant_atomic_refusals':16,'component_as_AD_constant_supported':False,'linear42_fully_passed':False,'linear42_scope':'41/42 reported by ROOT; empty weight.grad version open in a separate successor','original_registrations':len(registrations),'all_read_inputs_unchanged':True,'complete_fixed_reference_reports_preserved':True,'historical_Torch_installation_not_restored':True,'new_native_execution':False,'new_Torch_execution':False,'new_cold_compilation':False,'source33_qualified':False,'original35_qualified':False,'default_changed':False,'children':children,'elapsed_seconds':time.monotonic()-begin}
 save('report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
