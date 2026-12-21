"""Read complete source/ELF/object/terminal evidence and reproduce only offline checks."""
import argparse,hashlib,json,os,stat,struct,subprocess,sys,time,types
from pathlib import Path
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser();p.add_argument('--task',type=Path,required=True);p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--replay',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);W=a.task.resolve();L={};start=time.monotonic()
 def read(path,sha=None):
  path=path.resolve(strict=True);s=path.lstat();ph={k:getattr(s,k) for k in ATTRS};b=path.read_bytes();assert ph=={k:getattr(path.lstat(),k) for k in ATTRS}
  if sha is not None:assert pin(b)['sha256']==sha
  r={**pin(b),'mode':stat.S_IMODE(s.st_mode),'physical':ph};assert str(path) not in L or L[str(path)]==r;L[str(path)]=r;return b
 def j(path):return json.loads(read(path))
 def save(name,x):
  with (a.output/name).open('xb') as f:f.write(enc(x));f.flush();os.fsync(f.fileno())
 read(Path(__file__).resolve());M=W/'materialized-v2';C=M/'candidate';S=C/'tools/current_runtime/source';N=W/'cold-v2/native'
 B=types.ModuleType('frozen_builder');B.__file__=str(C/'tools/current_runtime/build.py');exec(compile(read(Path(B.__file__),'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'),B.__file__,'exec'),B.__dict__)
 manifest=j(S/'manifest.json');runtime,units,summary=B.check_sources(manifest,S,read);build=j(N/'build.json');assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['units_planned']==31 and build['functions']==3781
 assert build['limits']==B.LIMITS and build['all_inputs_unchanged'] and not build['objects_reused'] and not build['runtime_qualified']
 assert all(build[k]==v for k,v in summary.items());assert build['manifest_sha256']==pin(read(S/'manifest.json'))['sha256'];assert build['source_sha256']=='d979cf65fbb2d7fd0256beb864b3b3160f8d0c39ea71f86649ee126394c78ec7'
 I=types.ModuleType('fixed_inspector');I.__file__=str(C/'tools/stack_budget/inspect_stack.py');exec(compile(read(Path(I.__file__),B.INSPECTOR),I.__file__,'exec'),I.__dict__)
 objects=[];views=[];products=[]
 assert read(N/'runtime.hepta')==runtime and read(N/'manifest.json')==read(S/'manifest.json')
 for entry,source,parsed in units:
  name=entry['name'];assert read(N/(name+'.hepta'))==source;obj=read(N/(name+'.o'));assert len(obj)<=B.LIMITS['object_bytes']
  u=next(x for x in build['units'] if x['name']==name);assert u['compiler_exit']==0 and u['compiler_stderr_bytes']==0
  assert u['source_sha256']==pin(source)['sha256'] and u['object_sha256']==pin(obj)['sha256'] and u['object_bytes']==len(obj)
  view=I.inspect(source,obj);views.append(view);objects.append(obj)
 budget=I.longest(views);assert {k:v for k,v in budget.items() if k!='per_function_path_bytes'}==build['stack'];assert budget['maximum_path_bytes']<=B.LIMITS['stack_path_bytes']
 request=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(x))+x for x in objects)
 assert read(N/'link.request.bin')==request and len(request)<=B.LIMITS['link_bytes'];image=read(N/'heptatorch');assert pin(image)=={'bytes':build['native_bytes'],'sha256':build['native_sha256']};assert build['native_sha256']=='879d5643331256fc8d261455239616a7a29b7d5faf3ec803a5db3d0197d03258'
 assert len(build['processes'])==32
 for process in build['processes']:
  name=process['name'];source=request if name=='link' else read(N/(name+'.hepta'));out=image if name=='link' else read(N/(name+'.o'));err=read(N/(name+'.stderr'))
  assert process['started'] and process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF'] and not err
  assert pin(source)=={'bytes':process['input_bytes'],'sha256':process['input_sha256']};assert pin(out)=={'bytes':process['stdout_bytes'],'sha256':process['stdout_sha256']};assert pin(err)=={'bytes':process['stderr_bytes'],'sha256':process['stderr_sha256']}
 original_prefix='/workspace/scratch/d5c0a953b5f8/HeptaTorch-complex-same-dtype-view-v1/'
 assert len(build['inputs'])==37
 for path,expected in build['inputs'].items():
  assert path.startswith(original_prefix);actual=W/path[len(original_prefix):];assert pin(read(actual))==expected
 assert j(W/'cold-inputs-before-v2.json')==j(W/'cold-inputs-after-v2.json') and len(j(W/'cold-inputs-before-v2.json'))==39
 for label in ('generate-control-v2','materialize-control-v2','check-only-control-v2','cold-control-v2','capture64-control-v2','comparison64-control-v2','lifecycle-control-v2','lifecycle-replay-control-v2'):
  t=j(W/label/'terminal.json');assert t['exit_code']==0 and not t['timed_out'] and t['stdout_EOF'] and t['stderr_EOF'];assert pin(read(W/label/'stdout.bin'))==t['stdout'];assert pin(read(W/label/'stderr.bin'))==t['stderr'] and t['stderr']['bytes']==0
 failure=j(W/'cold-v1/native/build.json');assert failure['status']=='FAIL' and len(failure['processes'])==6 and failure['processes'][-1]['exit_code']==2 and failure['processes'][-1]['name']=='scan3920v1_04'
 for process in failure['processes']:
  name=process['name'];src=read(W/'cold-v1/native'/(name+'.hepta'));out=read(W/'cold-v1/native'/(name+'.o'));err=read(W/'cold-v1/native'/(name+'.stderr'))
  assert pin(src)=={'bytes':process['input_bytes'],'sha256':process['input_sha256']};assert pin(out)=={'bytes':process['stdout_bytes'],'sha256':process['stdout_sha256']};assert pin(err)=={'bytes':process['stderr_bytes'],'sha256':process['stderr_sha256']}
 diagnostics=[]
 for name in ('rankn_descriptor_valid','rankn_views_admit'):
  for variant,code in [('before',0),('candidate-v1',2),('header-bound',0)]:
   F=W/'entry-diagnostic-v1'/name/variant;t=j(F/'result.json');assert t['exit_code']==code and t['stdout_EOF'] and t['stderr_EOF'];read(F/'body.hepta');read(F/'input.hepta');read(F/'request.json');assert pin(read(F/'stdout.bin'))=={'bytes':t['stdout_bytes'],'sha256':t['stdout_sha256']};assert pin(read(F/'stderr.bin'))=={'bytes':t['stderr_bytes'],'sha256':t['stderr_sha256']};diagnostics.append(t)
 old=j(W/'frozen-tests-v1/old-comparison64/report.json');assert old['positive_passed']==46 and old['positive_cases']==64 and len(old['failed_ids'])==18
 now=j(W/'comparison64-v2/report.json');assert now['status']=='PASS' and (now['positive_passed'],now['controls_passed'],now['real_ad_passed'],now['native_frames'])==(64,12,2,2240)
 life=j(W/'lifecycle-native-v2/report.json');assert (life['passed'],life['cases'],life['checks'],life['frames'])==(14,14,716,510)
 assert j(W/'lifecycle-control-v1/terminal.json')['exit_code']==1 and not list((W/'lifecycle-native-v1').rglob('*'))
 child_records=[]
 def run(label,argv):
  q=a.output/label;q.mkdir();save(label+'/request.json',{'argv':argv,'stdin_bytes':0,'timeout':120});started=time.monotonic()
  with (q/'stdout.bin').open('xb') as so,(q/'stderr.bin').open('xb') as se:
   child=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=so,stderr=se,cwd='/tmp',timeout=120)
  result={'label':label,'exit_code':child.returncode,'elapsed_seconds':time.monotonic()-started,'stdout':pin((q/'stdout.bin').read_bytes()),'stderr':pin((q/'stderr.bin').read_bytes()),'stdout_EOF':True,'stderr_EOF':True};save(label+'/terminal.json',result);child_records.append(result);assert child.returncode==0,result
 if a.replay:
  py=[sys.executable,'-I','-S','-B'];new=a.output/'source-reconstruction'
  run('materialize',py+[str(W/'materialize_v2.py'),'--basis',str(a.basis/'candidate'),'--toolchain',str(a.basis/'toolchain'),'--generator',str(W/'generate_v2.py'),'--delta',str(W/'delta-v2'),'--output',str(new)])
  target=new/'candidate/tools/current_runtime/source'
  for path in sorted(S.rglob('*')):
   if path.is_file():other=target/path.relative_to(S);assert read(path)==other.read_bytes() and stat.S_IMODE(path.stat().st_mode)==stat.S_IMODE(other.stat().st_mode)
  F=W/'frozen-tests-v1';run('fixed64-reader',py+[str(F/'source/verify_torch_v3.py'),'--frozen',str(F/'fixed64'),'--capture',str(W/'capture64-v2'),'--torch-report',str(F/'torch64-originals/actual-v1/report.json'),'--policy',str(W/'tests-v2/torch-policy64.json'),'--output',str(a.output/'fixed64-replay')])
  run('lifecycle-reader',py+[str(W/'run_lifecycle_v2.py'),'--bindings',str(F/'bindings/python/heptatorch'),'--image',str(N/'heptatorch'),'--source',str(S/'runtime.hepta'),'--build',str(N/'build.json'),'--matrix',str(W/'lifecycle-frozen-v1/matrix.json'),'--output',str(a.output/'lifecycle-replay'),'--replay',str(W/'lifecycle-native-v2')])
  compare=j(a.output/'fixed64-replay/report.json');assert {k:v for k,v in compare.items() if k!='elapsed_seconds'}=={k:v for k,v in now.items() if k!='elapsed_seconds'}
 for path,value in list(L.items()):assert read(Path(path)) is not None and L[path]==value
 report={'schema':'heptatorch.complex-same-dtype-view.evidence-verification.v1','status':'PASS','source':pin(runtime),'image':pin(image),'old_failure_preserved':True,'diagnostic_compiles':6,'cold_tools':32,'complete_cold_products':66,'all31_objects_inspected':True,'link_request_reconstructed':True,'stack':build['stack'],'core_build_inputs':37,'cold_outer_inputs':39,'original14_limits_unchanged':True,'original_fixed_population':{'positive':64,'controls':12,'real_ad':2,'frames':2240},'lifecycle':{'cases':14,'checks':716,'frames':510},'offline_replay_requested':a.replay,'children':child_records,'original_inputs_unchanged':True,'read_inputs':len(L),'elapsed_seconds':time.monotonic()-start,'new_compiler_execution':False,'new_native_execution':False,'new_torch_capture':False,'source33_qualified':False,'original35_qualified':False,'default_changed':False}
 save('report.json',report);save('inputs.json',L);print(json.dumps(report))
if __name__=='__main__':main()
