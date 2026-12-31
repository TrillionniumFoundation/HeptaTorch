"""One changed-unit compiler diagnostic with the complete original source.
No linker, image execution, full65 or formal aggregate qualification."""
from pathlib import Path
import copy,gzip,hashlib,importlib.util,json,os,resource,struct,subprocess,sys,time
sys.dont_write_bytecode=True
BASE=Path('/tmp/heptatorch-scalar-bulk-link-diagnosis-recovery-v1')
INPUT=BASE/'restored-combined-source/package'
FIXED=Path('/tmp/heptatorch-scalar-compact-source-v1')
OUT=Path('/tmp/heptatorch-scalar-compact-native-text-v1')
PROFILE_SHA='2912211b1212907b186c805b4b81752284fd0a810a56ed6751bbeb753007fe59'
COMPILER_SHA='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def read(path):
 before=path.stat();b=path.read_bytes();after=path.stat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(not path.is_symlink()and fields(before)==fields(after),'stable whole regular input')
 return b
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def text_section(obj):
 need(obj[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',obj,16)==(1,62),'relocatable x86-64 ELF')
 table=struct.unpack_from('<Q',obj,40)[0];width,count,names=struct.unpack_from('<HHH',obj,58)
 need(width==64 and count==9 and table+count*width<=len(obj),'complete original ELF section table')
 sections=[struct.unpack_from('<IIQQQQIIQQ',obj,table+i*width)for i in range(count)]
 pool=sections[names];strings=obj[pool[4]:pool[4]+pool[5]];result=[]
 for i,s in enumerate(sections):
  end=strings.find(b'\0',s[0]);need(end>=s[0],'section name terminator');name=strings[s[0]:end].decode()
  if name=='.text':need(s[4]+s[5]<=len(obj),'whole text');result.append(dict(index=i,offset=s[4],alignment=s[8],**pin(obj[s[4]:s[4]+s[5]])))
 need(len(result)==1 and result[0]['index']==1,'exact one original text section')
 return result[0]
def main():
 started=time.monotonic();OUT.mkdir(exist_ok=False);package=OUT/'package';package.mkdir()
 profile_raw=read(INPUT/'PROFILE.json');need(pin(profile_raw)['sha256']==PROFILE_SHA and len(profile_raw)==28507,'exact restored parent profile')
 profile=json.loads(profile_raw);need(profile['original14_limits']==LIMITS and len(profile['files'])==110,'entire original limits and file population')
 before={};source_rows=[]
 actual=sorted(p for p in INPUT.rglob('*')if p.is_file())
 for path in actual:
  name=path.relative_to(INPUT).as_posix();b=read(path)
  if name in profile['files']:need({k:pin(b)[k]for k in ('bytes','sha256')}==profile['files'][name],'whole parent file binding '+name)
  else:need(name in ('PROFILE.json','tools/current_runtime/build.py'),'declared complete wrapper-only input')
  before[name]=b;target=package/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);source_rows.append(dict(path=name,**pin(b)))
 need(set(profile['files'])<=set(before)and len(before)==112,'complete physical parent file set')
 edits_raw=read(FIXED/'COMPLETE_TWO_FUNCTION_INVERSE.json')
 need(pin(edits_raw)['git_blob_sha']=='798cc17668c45477887740f6d3eae05dab0dff2f','fixed full two-function inverse')
 edits=json.loads(edits_raw);B=module(package/'source82/tools/current_runtime/build.py','unchanged_native_builder')
 need(B.COMPILER==COMPILER_SHA and B.LIMITS==LIMITS,'original compiler and complete limits')
 source_rel='source82/tools/current_runtime/source'
 manifest_name=source_rel+'/manifest.json';runtime_name=source_rel+'/runtime.hepta'
 manifest=json.loads(before[manifest_name]);old_runtime=B.parse_source(before[runtime_name])
 need((old_runtime['functions'],old_runtime['blocks'],old_runtime['instructions'])==(4482,44494,210563),'actual full parent source counts')
 for e in edits['edits']:need(old_runtime['definitions'][e['function']].decode()==e['before'],'actual complete parent function')
 mutated={}
 for name,b in before.items():
  if name.endswith('.hepta'):
   changed=b
   for e in edits['edits']:
    old=e['before'].encode();new=e['after'].encode()
    need(changed.count(old)<=1,'unique full function per physical HIA file')
    if old in changed:changed=changed.replace(old,new)
   if changed!=b:mutated[name]=changed
 need(set(mutated)=={runtime_name,source_rel+'/units/scan3920v1_24.hepta'},'exact actual changed source ownership')
 for name,b in mutated.items():(package/name).write_bytes(b)
 new_runtime=B.parse_source(mutated[runtime_name]);manifest['runtime'].update(sha256=pin(mutated[runtime_name])['sha256'],**{k:new_runtime[k]for k in ('functions','blocks','instructions')})
 manifest['name']='current110-scalar-two-function-compact-diagnostic-v1'
 changed_units=[]
 for entry in manifest['units']:
  name=source_rel+'/'+entry['path']
  if name in mutated:
   need('expected_object_sha256'not in entry,'no silently replaced frozen object admission')
   entry['sha256']=pin(mutated[name])['sha256'];changed_units.append(entry['name'])
 need(changed_units==['scan3920v1_24'],'one actual changed compiler unit')
 (package/manifest_name).write_bytes(enc(manifest));mutated[manifest_name]=enc(manifest)
 new_profile=copy.deepcopy(profile);new_profile['name']=manifest['name'];new_profile['source_counts']={k:new_runtime[k]for k in ('functions','blocks','instructions')};new_profile['source_counts']['units_planned']=64
 new_profile['source_derivation']=dict(schema='heptatorch.scalar-two-function-compact.source.v1',parent_profile=pin(profile_raw),complete_parent_derivation=profile['source_derivation'],changed_complete_functions=[e['function']for e in edits['edits']],full_inverse=pin(edits_raw),native_qualification=None)
 for name in new_profile['files']:new_profile['files'][name]={k:pin(read(package/name))[k]for k in ('bytes','sha256')}
 new_profile['expected_native_sha256']=None;new_profile['runtime_qualified']=False;new_profile['full_pytorch_rewrite_complete']=False
 (package/'PROFILE.json').write_bytes(enc(new_profile));mutated['PROFILE.json']=enc(new_profile)
 bound={}
 def bind(path,expected=None):
  b=read(path)
  if expected is not None:need(pin(b)['sha256']==expected,'whole new source binding')
  bound[str(path.relative_to(package))]=pin(b);return b
 runtime,units,summary=B.check_sources(manifest,package/source_rel,bind)
 need(summary['complete_core_bodies_matched']==4482 and summary['units_planned']==64,'all complete core bodies and units')
 for number in ('00','25'):
  name=source_rel+'/units/scan3920v1_'+number+'.hepta';need(read(package/name)==before[name],'other candidate unit untouched '+number)
 inverses=[]
 for name,new in mutated.items():
  original=before[name]
  if name.endswith('.hepta'):
   restored=new
   for e in reversed(edits['edits']):
    a=e['after'].encode();b=e['before'].encode()
    if a in restored:restored=restored.replace(a,b)
   need(restored==original,'entire file inverse '+name)
  inverses.append(dict(path=name,before=pin(original),after=pin(new),before_whole_utf8=original.decode(),after_whole_utf8=new.decode()))
 inverse_raw=enc(dict(schema='heptatorch.scalar-compact.complete-package-inverses.v1',edits=edits['edits'],files=inverses,all_other_physical_files_equal=108,original_profile=pin(profile_raw),new_profile=pin(read(package/'PROFILE.json'))))
 with (OUT/'COMPLETE_PACKAGE_INVERSES.json.gz').open('xb')as stream:
  with gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0)as z:z.write(inverse_raw)
 with gzip.open(OUT/'COMPLETE_PACKAGE_INVERSES.json.gz','rb')as z:need(z.read()==inverse_raw,'whole inverse gzip EOF readback')
 (OUT/'ORIGINAL_PROFILE.json').write_bytes(profile_raw)
 (OUT/'SOURCE_BINDING.json').write_bytes(enc(dict(original_files=source_rows,new_bindings=bound,full_summary=summary,changed_units=changed_units,limits=LIMITS,complete_inverse=pin(inverse_raw))))
 compiler_raw=read(BASE/'tools/stack-module-compiler');need(pin(compiler_raw)['sha256']==COMPILER_SHA and len(compiler_raw)==729088,'entire original compiler')
 compiler=OUT/'stack-module-compiler';compiler.write_bytes(compiler_raw);compiler.chmod(0o500)
 inspector_name='source82/tools/stack_budget/inspect_stack.py';need(pin(before[inspector_name])['sha256']=='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92','original whole machine inspector')
 I=module(package/inspector_name,'unchanged_stack_inspector')
 old_build_raw=read(BASE/'recovered/ORIGINAL_FAILED_BUILD.json');need(pin(old_build_raw)['git_blob_sha']=='3cf2cb8b5137aa57256c696494d6a31f9cb40f5c','original actual failed build')
 old_build=json.loads(old_build_raw);reports=[]
 for entry,raw,parsed in units:
  name=entry['name']
  if name not in changed_units:continue
  old_record=next(r for r in old_build['units']if r['name']==name)
  old_object=read(BASE/'recovered/objects'/str(name+'.o'))
  need(pin(old_object)['sha256']==old_record['object_sha256']and len(old_object)==old_record['object_bytes'],'whole original observed object')
  old_source=before[source_rel+'/'+entry['path']]
  need(pin(old_source)['sha256']==old_record['source_sha256'],'old full source matches actual build')
  (OUT/(name+'.before.o')).write_bytes(old_object);(OUT/(name+'.request.bin')).write_bytes(raw)
  request=dict(schema='heptatorch.scalar-compact.compiler-diagnostic-request.v1',name=name,command=[str(compiler)],cwd=str(OUT),environment={'PATH':''},input=pin(raw),compiler=pin(compiler_raw),timeout_seconds=120,limits=LIMITS,formal_aggregate_gate=False)
  (OUT/(name+'.REQUEST.json')).write_bytes(enc(request))
  def child_setup():
   os.nice(19);resource.setrlimit(resource.RLIMIT_CPU,(120,125));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
   observed=dict(cpu_seconds=resource.getrlimit(resource.RLIMIT_CPU),address_space_bytes=resource.getrlimit(resource.RLIMIT_AS),core_bytes=resource.getrlimit(resource.RLIMIT_CORE),nice=os.getpriority(os.PRIO_PROCESS,0),aggregate_memory_max_claimed=False,pid=os.getpid())
   (OUT/(name+'.RESOURCE.json')).write_bytes(enc(observed))
  began=time.monotonic()
  try:
   p=subprocess.run([str(compiler)],input=raw,capture_output=True,cwd=OUT,env={'PATH':''},timeout=120,preexec_fn=child_setup)
   stdout,stderr=p.stdout,p.stderr
   terminal=dict(exit_code=p.returncode,elapsed_seconds=time.monotonic()-began,stdout_eof=True,stderr_eof=True,timed_out=False,stdout=pin(stdout),stderr=pin(stderr))
  except subprocess.TimeoutExpired as e:
   stdout,stderr=e.stdout or b'',e.stderr or b''
   (OUT/(name+'.o')).write_bytes(stdout);(OUT/(name+'.stderr')).write_bytes(stderr)
   (OUT/(name+'.TERMINAL.json')).write_bytes(enc(dict(timed_out=True,elapsed_seconds=time.monotonic()-began,stdout=pin(stdout),stderr=pin(stderr),stdout_eof=False,stderr_eof=False)));raise
  (OUT/(name+'.o')).write_bytes(stdout);(OUT/(name+'.stderr')).write_bytes(stderr);(OUT/(name+'.TERMINAL.json')).write_bytes(enc(terminal))
  need(p.returncode==0 and not stderr,'original compiler successful complete EOF')
  need(len(stdout)<=LIMITS['object_bytes'],'original object limit')
  old_view=I.inspect(old_source,old_object);new_view=I.inspect(raw,stdout)
  old_text=text_section(old_object);new_text=text_section(stdout)
  old_fn={r['name']:r for r in old_view['records']};new_fn={r['name']:r for r in new_view['records']}
  need(set(old_fn)==set(new_fn),'entire original local/import function set')
  per_function=[dict(name=n,before_bytes=old_fn[n]['size'],after_bytes=new_fn[n]['size'],saving_bytes=old_fn[n]['size']-new_fn[n]['size'],before_frame=old_fn[n]['decoded_frame'],after_frame=new_fn[n]['decoded_frame'])for n in old_fn]
  (OUT/(name+'.COMPLETE_INSPECTIONS.json')).write_bytes(enc(dict(before=old_view,after=new_view,per_function=per_function)))
  reports.append(dict(name=name,source_before=pin(old_source),source_after=pin(raw),object_before=pin(old_object),object_after=pin(stdout),text_before=old_text,text_after=new_text,text_saving_bytes=old_text['bytes']-new_text['bytes'],terminal=terminal,per_function=per_function))
 for name,old in before.items():
  need(read(INPUT/name)==old,'all original parent files unchanged')
  expected=mutated.get(name,old);need(read(package/name)==expected,'entire private candidate source unchanged')
 need(read(compiler)==compiler_raw,'whole fixed compiler snapshot unchanged')
 report=dict(schema='heptatorch.scalar-compact.actual-unit-text-diagnostic.v1',status='PASS_COMPILER_DIAGNOSTIC',elapsed_seconds=time.monotonic()-started,parent_profile=pin(profile_raw),new_profile=pin(read(package/'PROFILE.json')),source_summary=summary,physical_source_files=112,profile_source_files=110,changed_files=sorted(mutated),unchanged_physical_files=108,compiled_units=reports,actual_compiler_processes=len(reports),text_saving_bytes=sum(r['text_saving_bytes']for r in reports),all_original14_caps_unchanged=True,all_full_sources_and_tools_unchanged=True,linker_executed=False,image_executed=False,Torch_executed=False,fresh65_gate=False,machine64_gate=False,aggregate_memory_max_claimed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 (OUT/'REPORT.json').write_bytes(enc(report))
 print(json.dumps({k:report[k]for k in ('status','elapsed_seconds','actual_compiler_processes','text_saving_bytes','changed_files','runtime_qualified')},sort_keys=True))
if __name__=='__main__':
 try:main()
 except BaseException as e:
  OUT.mkdir(parents=True,exist_ok=True);(OUT/'FAILURE.json').write_bytes(enc(dict(type=type(e).__name__,error=str(e))));raise
