"""Compile the changed HIA provider and relink all64 fixed parent objects.
All original14 caps,600second/4GiB budget and120second child bounds remain.
This is a diagnostic build; it does not claim a new cold65 or original3043 pass.
"""
from pathlib import Path
import hashlib,json,os,resource,signal,struct,subprocess,sys,time,traceback,types
ROOT=Path(__file__).resolve().parent
BASE=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1')
SOURCE=BASE/'source-v5';PACKAGE=SOURCE/'package';CAND=PACKAGE/'source82/tools/current_runtime/source'
PARENT=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1');OLD=PARENT/'native-build';OUT=BASE/'native-build-v2'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b,mode=None):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete own native output')
 if mode is not None:p.chmod(mode)
 return p
def alarm(a,b):raise TimeoutError('original600second diagnostic build wall bound')
def main():
 need(not OUT.exists(),'fresh independent diagnostic build');OUT.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(600,600));resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19)
 signal.signal(signal.SIGALRM,alarm);signal.alarm(600);start=time.monotonic()
 report=dict(schema='heptatorch.physical-cursor.u8-bulk-io.actual-two-process-build.v2',status='RUNNING',fresh65_qualification=None,SOURCE_qualification=None,original3043_qualification=None,reused_original_objects=63,full_pytorch_rewrite_complete=False,limits=dict(CPU_seconds=600,wall_seconds=600,address_space_bytes=4<<30,maximum_children=2,per_child_seconds=120,nice=os.getpriority(os.PRIO_PROCESS,0)),processes=[])
 watched=[]
 def read(p):
  b=p.read_bytes();watched.append((p,pin(b)));return b
 try:
  prep=read(SOURCE/'REPORT.json')
  need(pin(prep)==dict(bytes=48994,sha256='61a199fb6f261c365d649d4bd8ccd61b2ad6046b8018009a4721ff85f850217f'),'whole actual candidate source preparation')
  prepared=json.loads(prep);need(prepared['status']=='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY','all source110 checks passed')
  profile=json.loads(read(PACKAGE/'PROFILE.json'))
  need(len(prepared['all113_prepared_files'])==113 and len(profile['files'])==110,'entire prepared file population')
  for path,p in prepared['all113_prepared_files'].items():need(pin(read(PACKAGE/path))==p,'complete prepared source file '+path)
  model_raw=read(ROOT/'MODEL_REPORT.json')
  need(pin(model_raw)==dict(bytes=7502,sha256='d859ecbfe908b3b1f5bd6dae6c568d506dbc4d58932afea7bf187ea0445f3ce6'),'complete actual current bulk IO source model report')
  model=json.loads(model_raw);need(model['status']=='PASS_COMPLETE_CURRENT_U8_BULK_IO_SOURCE_AND_CUT_MODELS'and model['actual_mutants_rejected']==2 and model['entry_cases']==52 and model['truncated_prefixes']==96 and model['io_boundary_cases']==13 and model['maximum']['descriptor_words']==65535,'full semantic model qualified')
  parent_report_raw=read(OLD/'REPORT.json')
  need(pin(parent_report_raw)==dict(bytes=389986,sha256='8c1dff815ba035ea949a33462c44ba12ff2edbd74aa1d884a8cc775f605b4c08'),'whole fixed actual parent build report')
  prior=json.loads(parent_report_raw)
  need(prior['status']=='PASS_DIAGNOSTIC_BUILD_ONLY'and len(prior['complete64_objects'])==64 and len(prior['processes'])==2,'actual parent64 objects and complete two-process build')
  old_prep=read(PARENT/'source/REPORT.json');need(pin(old_prep)==prior['source_preparation'],'parent complete source-build binding')
  old_prepared=json.loads(old_prep);old_profile_raw=read(PARENT/'source/package/PROFILE.json');old_profile=json.loads(old_profile_raw)
  need(pin(old_profile_raw)==old_prepared['profile'],'whole parent profile identity')
  for path,p in old_prepared['all113_prepared_files'].items():need(pin(read(PARENT/'source/package'/path))==p,'all complete parent113 source files')
  need(profile['original14_limits']==old_profile['original14_limits']==prior['all14_original_limits']==prepared['all14_original_limits'],'all14 caps unchanged across parent and candidate')
  old_image=read(OLD/'heptatorch');need(pin(old_image)=={k:prior['native'][k]for k in('bytes','sha256')}==dict(bytes=16777216,sha256='2c635b544f7ff86483b6e11435abf0b0d7eac0021550ad10f013cff535e19211'),'entire fixed parent image')
  objects=[];original_units=[];old_sources=[]
  for row in prior['complete64_objects']:
   name=row['name'];source=read(PARENT/'source/package/source82/tools/current_runtime/source/units'/(name+'.hepta'));obj=read(OLD/'objects'/(name+'.o'))
   need(pin(source)==row['source']and pin(obj)==row['object'],'every complete parent source/object pairing '+name)
   objects.append(obj);old_sources.append(source);original_units.append(row)
  old_link=read(OLD/'linker.input')
  need(old_link==b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects),'whole original64-object link envelope and EOF')
  for proc in prior['processes']:
   need(proc['exit_code']==0 and proc['stdout_EOF']and proc['stderr_EOF'],'every original diagnostic process cleanly ended')
   for suffix,key in(('input','input'),('stdout','stdout'),('stderr','stderr')):
    b=read(OLD/(proc['name']+'.'+suffix));need(pin(b)==proc[key],'all original actual complete process streams')
    if suffix=='stderr':need(not b,'empty original diagnostic stderr')
   if proc['name']=='linker':need(read(OLD/'linker.stdout')==old_image,'complete original link output image')
   else:need(proc['name']=='compiler_scan3920v1_25'and read(OLD/(proc['name']+'.input'))==old_sources[[r['name']for r in original_units].index('scan3920v1_25')],'complete original compiled provider')
  for tool in('compiler','linker'):
   raw=read(OLD/tool);need(pin(raw)==profile['toolchain'][tool]==old_profile['toolchain'][tool],'whole original native tool identity')
   put(tool,raw,0o500)
  builder=read(PACKAGE/profile['builder']['path']);need(pin(builder)=={k:profile['builder'][k]for k in('bytes','sha256')},'whole original builder')
  B=dict(__name__='arithmetic_candidate_native_builder',__file__=str(PACKAGE/profile['builder']['path']));exec(compile(builder,B['__file__'],'exec'),B)
  m=json.loads(read(CAND/'manifest.json'));source_reads=[]
  def bind(p,sha):
   b=read(p);need(pin(b)['sha256']==sha,'whole current source')
   source_reads.append(dict(logical=p.relative_to(CAND).as_posix(),**pin(b)));return b
  _,units,summary=B['check_sources'](m,CAND,bind)
  need(len(units)==64 and summary['complete_core_bodies_matched']==4470 and B['LIMITS']==profile['original14_limits'],'all original64 graph and machine limits')
  ir=read(PACKAGE/profile['stack_inspector']['path']);need(pin(ir)['sha256']==B['INSPECTOR'],'whole unchanged original stack inspector')
  inspector=types.ModuleType('arithmetic_candidate_original_stack_inspector');exec(compile(ir,'<original-stack-inspector>','exec'),inspector.__dict__)
  relation=json.loads(read(ROOT/'COMPLETE_OWNER_MODULE_INVERSE.json'));before=relation['before']['whole_utf8'].encode();after=relation['after']['whole_utf8'].encode()
  launched=[]
  def audit(event,args):
   if event=='subprocess.Popen':
    exe,argv,cwd,env=args;expected=OUT/('compiler'if len(launched)==0 else'linker')
    need(len(launched)<2 and str(exe)==str(expected)and argv==[str(expected)]and cwd==OUT and env=={'PATH':''},'exactly two original native tool children')
    launched.append(dict(argv=argv,cwd=str(cwd),env=env))
   elif event in('os.system','os.exec','os.posix_spawn')or event.startswith('socket.'):raise RuntimeError('extra native children or network refused')
  sys.addaudithook(audit)
  def run(name,body,tool):
   put(name+'.input',body);before_time=time.monotonic();usage_before=resource.getrusage(resource.RUSAGE_CHILDREN)
   p=subprocess.Popen([str(OUT/tool)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=OUT,env={'PATH':''},start_new_session=True);timed_out=False
   try:stdout,stderr=p.communicate(body,timeout=120)
   except subprocess.TimeoutExpired:
    timed_out=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
   usage_after=resource.getrusage(resource.RUSAGE_CHILDREN);put(name+'.stdout',stdout);put(name+'.stderr',stderr)
   report['processes'].append(dict(name=name,**launched[-1],elapsed_seconds=time.monotonic()-before_time,child_user_cpu_seconds=usage_after.ru_utime-usage_before.ru_utime,child_system_cpu_seconds=usage_after.ru_stime-usage_before.ru_stime,exit_code=p.returncode,timed_out=timed_out,input=pin(body),stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,child_reaped=p.poll()is not None))
   need(p.returncode==0 and not timed_out and not stderr,'actual native tool complete clean exit '+name);return stdout
  actual=[];views=[]
  for i,((row,source,parsed),oldrow)in enumerate(zip(units,original_units)):
   name=row['name'];need(name==oldrow['name'],'exact original64 provider order')
   if name=='owners':
    need(old_sources[i]==before and source==after,'whole exact Owner module replacement with complete inverse')
    objects[i]=run('compiler_'+name,source,'compiler')
    need(pin(objects[i])==dict(bytes=57656,sha256='231a8d87731b513a6591626cfb2e908dfd104e4a2262eb7035ca42c27a67f277'),'actual newly compiled Owner object equals full historical bulk object under identical compiler')
   else:need(source==old_sources[i],'every other complete parent source byte identical')
   need(len(objects[i])<=B['LIMITS']['object_bytes'],'original object byte limit');views.append(inspector.inspect(source,objects[i]));put('objects/'+name+'.o',objects[i])
   actual.append(dict(name=name,source=pin(source),object=pin(objects[i]),fresh_compilation=name=='owners'))
  longest=inspector.longest(views);need(longest['maximum_path_bytes']<=B['LIMITS']['stack_path_bytes'],'complete original64 stack path limit')
  request=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
  need(len(request)<=B['LIMITS']['link_bytes'],'complete original link input bound');image=run('linker',request,'linker')
  need(len(image)<=B['LIMITS']['image_bytes']and image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',image,16)[0]==2,'unchanged original16MiB executable image cap')
  need(len(launched)==len(report['processes'])==2,'exact one actual compilation and one link')
  put('heptatorch',image,0o500)
  for p,expected in watched:need(pin(p.read_bytes())==expected,'all complete fixed inputs unchanged')
  report.update(status='PASS_DIAGNOSTIC_BUILD_ONLY',native=dict(path=str(OUT/'heptatorch'),**pin(image)),parent_native=pin(old_image),parent_native_report=pin(parent_report_raw),parent_source_report=pin(old_prep),parent_complete_link_input=pin(old_link),source_preparation=pin(prep),complete_model=pin(model_raw),source_summary=summary,all14_original_limits=B['LIMITS'],complete64_objects=actual,complete64_stack=longest,complete_source_reads=source_reads,parent64_objects=original_units,parent2_actual_processes=prior['processes'],watched_inputs=[dict(path=str(p),**expected)for p,expected in watched],all_inputs_unchanged=True,image_headroom_bytes=B['LIMITS']['image_bytes']-len(image))
 except BaseException as e:report.update(status='FAIL',error=repr(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report['elapsed_seconds']=time.monotonic()-start;raw=enc(report);put('REPORT.json',raw)
  with(ROOT/'NATIVE_BUILD_REPORT_V2.json').open('xb')as f:f.write(raw)
  print(json.dumps(dict(status=report['status'],report=pin(raw),native=report.get('native'),headroom=report.get('image_headroom_bytes'),error=report.get('error')),sort_keys=True))
 return int(report['status']!='PASS_DIAGNOSTIC_BUILD_ONLY')
if __name__=='__main__':raise SystemExit(main())
