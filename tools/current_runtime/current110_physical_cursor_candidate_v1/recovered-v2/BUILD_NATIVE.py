"""Build the guarded physical-cursor composition with the original 14 caps.
One provider is compiled and 63 complete original objects from actual fresh65
run52956927656 are reused. This is a diagnostic, not a new fresh65 qualification.
"""
from pathlib import Path
import hashlib,json,os,resource,signal,struct,subprocess,sys,time,traceback,types,zipfile
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/dev/shm/heptatorch-root-capacity-souget-physical-cache-recovery-v2/source')
PACKAGE=SOURCE/'package'
CAND=PACKAGE/'source82/tools/current_runtime/source'
OUT=Path('/dev/shm/heptatorch-root-capacity-souget-physical-cache-recovery-v2/native-build')
ARCHIVE=Path('/dev/shm/heptatorch-root-zero52956927656/complete.zip')
ARCHIVE_PIN={'bytes':25165920,'sha256':'bbab42962635cf6416726ac2cad61e5409a52a4147563a45480515e9198b1f37'}
PROVIDERS={'scan3920v1_25':'VIEW_COMPLETE_FUNCTION_INVERSE.json'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b,mode=None):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete own actual output '+name)
 if mode is not None:p.chmod(mode)
 return p
def alarm(a,b):raise TimeoutError('original600second build wall limit')
def main():
 need(not OUT.exists(),'fresh actual native attempt');OUT.mkdir(parents=True);start=time.monotonic()
 resource.setrlimit(resource.RLIMIT_CPU,(600,600));resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19)
 signal.signal(signal.SIGALRM,alarm);signal.alarm(600)
 report={'schema':'heptatorch.capacity-souget-physical-cursor.actual-two-process-build.v1','status':'RUNNING','fresh65_qualification':None,'SOURCE_qualification':None,'original3043_qualification':None,'reused_original_objects':63,'full_pytorch_rewrite_complete':False,
 'limits':{'CPU_seconds':600,'wall_seconds':600,'address_space_bytes':4<<30,'maximum_children':2,'per_child_seconds':120,'nice':os.getpriority(os.PRIO_PROCESS,0)},'processes':[]}
 watched=[];zipreads=[]
 def read(p):
  b=p.read_bytes();watched.append((p,pin(b)));return b
 try:
  need(pin(ARCHIVE.read_bytes())==ARCHIVE_PIN,'complete original capacity archive')
  prep=read(SOURCE/'REPORT.json');need(pin(prep)=={'bytes': 48964, 'sha256': 'd7574236b9d040b8d3100920a0bdd987fb9b2caecabcbbfbca86f854e097c4da'},'exact actual source preparation')
  prepared=json.loads(prep);need(prepared['status']=='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY','source composition passed')
  profile=json.loads(read(PACKAGE/'PROFILE.json'))
  for path,p in prepared['all113_prepared_files'].items():need(pin(read(PACKAGE/path))==p,'complete all113 prepared physical files '+path)
  with zipfile.ZipFile(ARCHIVE)as z:
   def zr(name):
    b=z.read(name);zipreads.append({'member':name,**pin(b)});return b
   buildraw=zr('native/result/cold/build.json');need(pin(buildraw)=={'bytes':106391,'sha256':'89061d8725f95df399cf58ec8c519f5c8363820ca3dbd370c8e0b007fe408c7d'},'complete original65 build report')
   baseline=json.loads(buildraw);need(baseline['status']=='PASS_NATIVE_BUILD_ONLY'and len(baseline['units'])==64 and len(baseline['processes'])==65,'actual complete original65 build')
   image=zr('native/result/cold/heptatorch');need(pin(image)=={'bytes':baseline['native_bytes'],'sha256':baseline['native_sha256']},'complete actual capacity image')
   original_units=[];objects=[];object_sources=[]
   for i,row in enumerate(baseline['units']):
    name=row['name'];source=zr('native/result/cold/'+name+'.hepta');obj=zr('native/result/cold/'+name+'.o');stderr=zr('native/result/cold/'+name+'.stderr');proc=baseline['processes'][i]
    need(pin(source)['sha256']==row['source_sha256']and pin(obj)=={'bytes':row['object_bytes'],'sha256':row['object_sha256']},'all64 original sources and objects '+name)
    need(proc['name']==name and proc['started']and proc['exit_code']==0 and proc['stdout_EOF']and proc['stderr_EOF'],'all64 actual clean process records')
    need(pin(source)=={'bytes':proc['input_bytes'],'sha256':proc['input_sha256']}and pin(obj)=={'bytes':proc['stdout_bytes'],'sha256':proc['stdout_sha256']}and pin(stderr)=={'bytes':proc['stderr_bytes'],'sha256':proc['stderr_sha256']}and not stderr,'all original full process streams '+name)
    objects.append(obj);object_sources.append(source);original_units.append({'name':name,'source':pin(source),'object':pin(obj),'process':proc})
   link=zr('native/result/cold/link.request.bin')
   reconstructed=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
   need(link==reconstructed,'entire original link envelope all64objects and EOF')
   proc=baseline['processes'][-1];stderr=zr('native/result/cold/link.stderr')
   need(proc['name']=='link'and proc['started']and proc['exit_code']==0 and proc['stdout_EOF']and proc['stderr_EOF'],'actual original link complete exit')
   need(pin(link)=={'bytes':proc['input_bytes'],'sha256':proc['input_sha256']}and pin(image)=={'bytes':proc['stdout_bytes'],'sha256':proc['stdout_sha256']}and pin(stderr)=={'bytes':proc['stderr_bytes'],'sha256':proc['stderr_sha256']}and not stderr,'whole original link input/output/stderr')
   for short,original in [('compiler','stack-module-compiler'),('linker','stack-linker-session')]:
    tool=zr('native/result/cold/toolchain/'+original);need(pin(tool)==profile['toolchain'][short],'whole actual original native tool '+short);put(short,tool,0o500)
  builder=read(PACKAGE/profile['builder']['path']);need(pin(builder)=={k:profile['builder'][k]for k in('bytes','sha256')},'unchanged original exact source checker')
  B={'__name__':'capacity_combination_builder','__file__':str(PACKAGE/profile['builder']['path'])};exec(compile(builder,B['__file__'],'exec'),B)
  m=json.loads(read(CAND/'manifest.json'));reads=[]
  def bind(p,sha):
   b=read(p);need(pin(b)['sha256']==sha,'whole candidate source '+str(p));reads.append({'logical':p.relative_to(CAND).as_posix(),**pin(b)});return b
  _,units,summary=B['check_sources'](m,CAND,bind)
  need(len(units)==64 and summary['complete_core_bodies_matched']==4470,'all64 units and4470 core bodies')
  need(B['LIMITS']==baseline['limits']==profile['original14_limits'],'all14 unchanged original caps')
  inspector_raw=read(PACKAGE/profile['stack_inspector']['path']);need(pin(inspector_raw)['sha256']==B['INSPECTOR'],'unchanged original stack inspector')
  inspector=types.ModuleType('original_capacity_combination_stack_inspector');exec(compile(inspector_raw,'<original-inspector>','exec'),inspector.__dict__)
  launched=[]
  def audit(event,args):
   if event=='subprocess.Popen':
    exe,argv,cwd,env=args;expected=OUT/('compiler'if len(launched)==0 else'linker')
    need(len(launched)<2 and str(exe)==str(expected)and argv==[str(expected)]and cwd==OUT and env=={'PATH':''},'two exact own original native tools')
    launched.append({'argv':argv,'cwd':str(cwd),'env':env})
   elif event in('os.system','os.exec','os.posix_spawn')or event.startswith('socket.'):raise RuntimeError('no extra native children or network')
  sys.addaudithook(audit)
  def run(name,body,tool):
   put(name+'.input',body);before=time.monotonic();p=subprocess.run([str(OUT/tool)],input=body,capture_output=True,cwd=OUT,env={'PATH':''},timeout=120)
   put(name+'.stdout',p.stdout);put(name+'.stderr',p.stderr)
   report['processes'].append({'name':name,**launched[-1],'elapsed_seconds':time.monotonic()-before,'exit_code':p.returncode,'input':pin(body),'stdout':pin(p.stdout),'stderr':pin(p.stderr),'stdout_EOF':True,'stderr_EOF':True})
   need(p.returncode==0 and not p.stderr,'actual native tool clean success '+name);return p.stdout
  actuals=[];views=[]
  for i,((row,source,parsed),prior)in enumerate(zip(units,original_units)):
   name=row['name'];need(name==prior['name'],'original ordered64')
   if name in PROVIDERS:
    relation=json.loads(read(ROOT/PROVIDERS[name]));old=relation['before']['whole_utf8'].encode();new=relation['after']['whole_utf8'].encode()
    need(object_sources[i].count(old)==1 and object_sources[i].replace(old,new)==source,'whole one-body provider replacement '+name)
    objects[i]=run('compiler_'+name,source,'compiler')
   else:need(pin(source)==prior['source'],'every other full source remains exact actual capacity '+name)
   need(len(objects[i])<=B['LIMITS']['object_bytes'],'unchanged original object cap')
   views.append(inspector.inspect(source,objects[i]));put('objects/'+name+'.o',objects[i])
   actuals.append({'name':name,'source':pin(source),'object':pin(objects[i]),'fresh_compilation':name in PROVIDERS})
  longest=inspector.longest(views);need(longest['maximum_path_bytes']<=B['LIMITS']['stack_path_bytes'],'original complete stack path cap')
  request=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
  need(len(request)<=B['LIMITS']['link_bytes'],'unchanged whole link byte cap');new_image=run('linker',request,'linker')
  need(len(new_image)<=B['LIMITS']['image_bytes']and new_image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',new_image,16)[0]==2,'unchanged original16MiB image cap and executable type')
  need(len(launched)==2 and len(report['processes'])==2,'exact one compiler and one linker execution')
  put('heptatorch',new_image,0o500)
  for p,expected in watched:need(pin(p.read_bytes())==expected,'whole original input remains unchanged '+str(p))
  need(pin(ARCHIVE.read_bytes())==ARCHIVE_PIN,'whole original archive unchanged')
  report.update(status='PASS_DIAGNOSTIC_BUILD_ONLY',native={'path':str(OUT/'heptatorch'),**pin(new_image)},baseline_native=pin(image),baseline_report=pin(buildraw),original_complete_link_input=pin(link),original_archive=ARCHIVE_PIN,
   source_preparation=pin(prep),source_summary=summary,all14_original_limits=B['LIMITS'],complete64_objects=actuals,complete64_stack=longest,complete_source_reads=reads,original65_processes=baseline['processes'],original64_objects=original_units,
   complete_original_ZIP_member_reads=zipreads,watched_inputs=[{'path':str(p),**expected}for p,expected in watched],all_inputs_unchanged=True,image_headroom_bytes=B['LIMITS']['image_bytes']-len(new_image))
 except BaseException as e:report.update(status='FAIL',error=repr(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report['elapsed_seconds']=time.monotonic()-start;raw=enc(report);put('REPORT.json',raw)
  with(ROOT/'NATIVE_BUILD_REPORT.json').open('xb')as f:f.write(raw)
  print(json.dumps({'status':report['status'],'report':pin(raw),'native':report.get('native'),'headroom':report.get('image_headroom_bytes'),'error':report.get('error')},sort_keys=True))
 return int(report['status']!='PASS_DIAGNOSTIC_BUILD_ONLY')
if __name__=='__main__':raise SystemExit(main())
