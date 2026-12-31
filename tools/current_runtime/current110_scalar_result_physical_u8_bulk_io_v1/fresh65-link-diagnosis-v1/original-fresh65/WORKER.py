"""Run the unchanged complete64+link builder once for the isolated composition."""
from pathlib import Path
import hashlib,json,os,resource,struct,sys,time,traceback,types
ROOT=Path('/workspace/heptatorch-scalar-bulk-fresh65-v1')
BASE=Path('/tmp/heptatorch-scalar-bulk-fresh65-v1')
OUT=BASE/'native';PACKAGE=BASE/'package'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole new diagnostic artifact');return {'path':str(p),**pin(b)}
def main():
 need(not OUT.exists(),'one fresh65 diagnostic output');OUT.mkdir(parents=True)
 start=time.monotonic();own_cpu=time.process_time();before_usage=resource.getrusage(resource.RUSAGE_CHILDREN)
 report={'schema':'heptatorch.scalar-bulk-composition.fresh65-diagnostic.v1','status':'RUNNING','source_counts':{'functions':4482,'blocks':44494,'instructions':210563,'units_planned':64},'fresh65_qualification':None,'machine64_qualification':None,'Scalar_runtime_qualification':None,'original3043_qualification':None,'full_SOURCE_admission':None,'full_pytorch_rewrite_complete':False,'candidate_application_executed':False,'native_objects_reused':False,'aggregate_cgroup_verified':False,'diagnostic_limits':{'wall_seconds':600,'address_space_bytes':4<<30,'per_child_seconds':120,'native_children':65,'nice':0},'children':[]}
 context=None;E=None;raw_prep=None;entry_raw=None
 try:
  need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'original isolated assertion-enabled Python')
  need(resource.getrlimit(resource.RLIMIT_AS)==(4<<30,4<<30),'original4GiB diagnostic address-space bound')
  need(os.getpriority(os.PRIO_PROCESS,0)==0,'original fresh65 nice0')
  raw_prep=(ROOT/'PREPARATION_REPORT.json').read_bytes()
  need(pin(raw_prep)=={'bytes':82893,'sha256':'6093c66898fc85899c49fd7ac5d0580ecc93bec8fc3ef76d82a4f0dbf3df83cb'},'whole exact new113 preparation')
  prepared=json.loads(raw_prep);need(prepared['package']==str(PACKAGE)and prepared['package_file_count']==113,'entire own new package')
  entry_raw=(ROOT/'ENTRY.py').read_bytes();need(pin(entry_raw)=={'bytes':11424,'sha256':'125b20bc1a951f268f07813c56009c05cbdf0fd3d091c38297f0c0ea36e5fc7f'},'exact one-binding entry')
  relation=json.loads((ROOT/'ENTRY_COMPLETE_INVERSE.json').read_bytes());old=relation['before']['whole_utf8'].encode();new=relation['after']['whole_utf8'].encode();edit=relation['edits'][0]
  a=edit['before_utf8'].encode();b=edit['after_utf8'].encode()
  need(pin(old)=={'bytes':11424,'sha256':'7bc1307f494267d7a8331b8d1cbfacb251fbd0da4311e769ba05827b8cd5e336'}and new==entry_raw and old.count(a)==new.count(b)==1 and old.replace(a,b,1)==new and new.replace(b,a,1)==old,'entire original entry preserved by full inverse')
  E=types.ModuleType('independent_scalar_bulk_original_entry');E.__file__=str(ROOT/'ENTRY.py')
  exec(compile(entry_raw,E.__file__,'exec',dont_inherit=True,optimize=0),E.__dict__)
  context=E.load(PACKAGE);p=context['profile']
  need(p['source_counts']==report['source_counts']and p['original_supervised_gate']=={'timeout_seconds':600,'memory_max_bytes':4<<30},'exact original source and600/4GiB gate reference')
  need(p['original_tool_calls']=={'compiler':64,'linker':1,'per_call_timeout_seconds':120},'original65 native calls')
  need(p['expected_native_sha256']is None and p['runtime_qualified']is False,'no inherited native or runtime qualification')
  need(len(p['original14_limits'])==14 and p['original14_limits']==prepared['original14_limits']==context['builder'].LIMITS,'all original14 exact caps')
  def audit(event,args):
   if event=='subprocess.Popen':
    i=len(report['children']);expected=str(OUT/'cold'/'toolchain'/('stack-module-compiler'if i<64 else'stack-linker-session'))
    need(i<65 and args[0]==expected and list(args[1])==[expected]and str(args[2])==str(OUT/'cold')and args[3]=={'PATH':''},'only the original64 compiler plus one linker')
    report['children'].append({'executable':expected,'argv':list(args[1]),'cwd':str(args[2]),'env':args[3]})
   if event in('os.system','os.fork','os.forkpty')or event.startswith(('socket.','os.exec','os.spawn')):raise AssertionError('unlisted build side effect')
  sys.addaudithook(audit)
  result=E.build(context,Path(prepared['tools']['compiler']['path']),Path(prepared['tools']['linker']['path']),OUT/'cold')
  build_raw=(OUT/'cold/build.json').read_bytes();build=json.loads(build_raw)
  need(build['status']=='PASS_NATIVE_BUILD_ONLY'and build['all_inputs_unchanged']is True and build['objects_reused']is False,'new original full cold build')
  need(len(build['units'])==64 and len(build['processes'])==len(report['children'])==65,'all65 actual native children')
  need(all(build[k]==v for k,v in report['source_counts'].items())and build['complete_core_bodies_matched']==4482,'all actual composed source counts')
  need(build['limits']==p['original14_limits'],'all actual14 machine caps')
  products=[];objects=[]
  for unit,process in zip(build['units'],build['processes'][:64]):
   name=unit['name'];need(name==process['name'],'same original provider order')
   source=context['data']['source82/tools/current_runtime/source/units/'+name+'.hepta']
   actual_source=(OUT/'cold'/(name+'.hepta')).read_bytes();obj=(OUT/'cold'/(name+'.o')).read_bytes();error=(OUT/'cold'/(name+'.stderr')).read_bytes()
   need(actual_source==source and pin(source)=={'bytes':process['input_bytes'],'sha256':process['input_sha256']},'complete source supplied to each actual compiler')
   need(pin(obj)=={'bytes':process['stdout_bytes'],'sha256':process['stdout_sha256']}=={'bytes':unit['object_bytes'],'sha256':unit['object_sha256']},'complete actual object stream')
   need(pin(error)=={'bytes':process['stderr_bytes'],'sha256':process['stderr_sha256']}and not error,'entire clean actual compiler stderr')
   need(process['started']and process['exit_code']==0 and process['stdout_EOF']and process['stderr_EOF']and not process.get('timed_out',False),'every original compiler clean terminal')
   need(obj[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',obj,16)==(1,62),'all64 actual relocatable ELF targets')
   products.append({'name':name,'source':pin(source),'object':pin(obj),'stderr':pin(error)});objects.append(obj)
  link=(OUT/'cold/link.request.bin').read_bytes()
  need(link==b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects),'entire actual64-object link input and EOF')
  last=build['processes'][-1];image=(OUT/'cold/heptatorch').read_bytes();error=(OUT/'cold/link.stderr').read_bytes()
  need(last['name']=='link'and last['started']and last['exit_code']==0 and last['stdout_EOF']and last['stderr_EOF']and not last.get('timed_out',False),'actual linker clean terminal')
  need(pin(link)=={'bytes':last['input_bytes'],'sha256':last['input_sha256']}and pin(image)=={'bytes':last['stdout_bytes'],'sha256':last['stdout_sha256']}=={'bytes':build['native_bytes'],'sha256':build['native_sha256']}and not error,'whole original actual link streams')
  need(len(image)<=p['original14_limits']['image_bytes']and struct.unpack_from('<HH',image,16)==(2,62),'original16MiB executable cap')
  E.recheck(context);need((ROOT/'PREPARATION_REPORT.json').read_bytes()==raw_prep and(ROOT/'ENTRY.py').read_bytes()==entry_raw,'full controls unchanged')
  product=put('ALL_65_COMPLETE_PRODUCTS.json',enc({'units':products,'link':pin(link),'native':pin(image),'original65_processes':build['processes'],'children':report['children']}))
  report.update(status='PASS_DIAGNOSTIC_FRESH65_BUILD_ONLY',native={'path':str(OUT/'cold/heptatorch'),**pin(image)},image_headroom_bytes=p['original14_limits']['image_bytes']-len(image),complete_build={'path':str(OUT/'cold/build.json'),**pin(build_raw)},product_readback=product,all14_original_limits=p['original14_limits'],all113_package_inputs_unchanged=True,all65_actual_child_streams_fully_verified=True,complete64_stack=build['stack'],entry_result=result)
 except BaseException as exc:
  report.update(status='FAIL_DIAGNOSTIC_FRESH65_BUILD',error={'type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()})
 finally:
  bp=OUT/'cold/build.json'
  if bp.is_file():
   b=bp.read_bytes();report['preserved_original_build']={'path':str(bp),**pin(b)};report['preserved_original_build_status']=json.loads(b).get('status')
  usage=resource.getrusage(resource.RUSAGE_CHILDREN)
  report.update(elapsed_seconds=time.monotonic()-start,controller_cpu_seconds=time.process_time()-own_cpu,actual_native_children_user_cpu_seconds=usage.ru_utime-before_usage.ru_utime,actual_native_children_system_cpu_seconds=usage.ru_stime-before_usage.ru_stime)
  raw=enc(report);put('REPORT.json',raw)
  with(ROOT/'DIAGNOSTIC_REPORT.json').open('xb')as f:f.write(raw)
  print(json.dumps({'status':report['status'],'report':pin(raw),'native':report.get('native'),'headroom':report.get('image_headroom_bytes'),'error':report.get('error'),'elapsed_seconds':report['elapsed_seconds']},sort_keys=True),flush=True)
 return int(report['status']!='PASS_DIAGNOSTIC_FRESH65_BUILD_ONLY')
if __name__=='__main__':raise SystemExit(main())
