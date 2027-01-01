#!/usr/bin/env python3
"""Prepare one native lowp20 request only after exact new64+link readback; never executes it."""
import argparse,hashlib,importlib.util,json,os,resource,signal,stat,struct,sys,time,traceback
from pathlib import Path
WORKER=(43508,'4358c0b3b8afbdf7c72d10c7b7b0da2187ff4d7c49348802935c85e2c3672d9a')
OUTER=(15402,'803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739')
TOOLS=dict(compiler=(716800,'fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d'),linker=(450560,'9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322'))
RUNTIME_RELATIVE='source82/tools/current_runtime/source/runtime.hepta'
EXPECTED_RUNTIME=(15866790,'38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac')
EXPECTED_PROFILE=(118015,'9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3')
EXPECTED_BUILD=(106816,'4ebf72ca78469505060a342732b0ede4cb1a731a762955e79f9d13a36df8ed7d')
EXPECTED_NATIVE_REPORT=(214467,'471acd6563618060c6c603e8819f2ba9ad14ef1abeafab74e36c71c7a0f8e4c5')
EXPECTED_IMAGE=(16441344,'0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def brief(v):return {k:v[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary input role')
 return{k:getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def read(p,wanted=None,bindings=None):
 need(p.is_absolute(),'absolute input');before=physical(p);b=p.read_bytes();need(before==physical(p)and len(b)==before['st_size'],'whole stable input')
 if wanted is not None:need((len(b),pin(b)['sha256'])==tuple(wanted),'fixed input '+str(p))
 if bindings is not None:bindings[str(p)]=dict(path=str(p),content=pin(b),physical=before)
 return b
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'full create-only write');f.flush()
 need(p.read_bytes()==b,'full output readback')
def member(root,name):
 need(type(name)is str and not name.startswith('/')and all(x not in('','.','..')for x in name.split('/')),'safe relative role')
 p=root/name;need(p.resolve(strict=True).is_relative_to(root),'complete role within original root');return p
def import_worker(path):
 s=importlib.util.spec_from_file_location('fixed_native20_worker',path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def verify_native(package,native_root,expected_runtime,W,bindings):
 pr=read(package/'PROFILE.json',EXPECTED_PROFILE,bindings);P=json.loads(pr)
 need(W.strict_equal(P['original14_limits'],W.ORIGINAL14),'exact original14 typed caps')
 need(P['expected_native_sha256']is None and P['runtime_qualified']is False and P['full_pytorch_rewrite_complete']is False,'no inherited application qualification')
 roles=dict(P['files']);need(len(roles)==110,'original110 roles')
 for k in('builder','stack_inspector'):
  v=P[k];need(v['path']not in roles,'separate original builder/inspector role');roles[v['path']]=v
 need(len(roles)==112 and{str(p.relative_to(package))for p in package.rglob('*')if p.is_file()}==set(roles)|{'PROFILE.json'},'complete exact113 package')
 for name,v in sorted(roles.items()):read(member(package,name),(v['bytes'],v['sha256']),bindings)
 runtime=read(package/RUNTIME_RELATIVE,bindings=bindings)
 need((len(runtime),pin(runtime)['sha256'])==EXPECTED_RUNTIME and expected_runtime==EXPECTED_RUNTIME[1],'explicit exact38b5 new runtime')
 need(b'\nfn r57_sgd_lowp_node_valid_v5('in runtime,'actual lowp version5 provider')
 cold=native_root/'cold';nr=read(native_root/'REPORT.json',EXPECTED_NATIVE_REPORT,bindings);N=json.loads(nr);br=read(cold/'build.json',EXPECTED_BUILD,bindings);B=json.loads(br)
 need(N['status']=='PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY'and N['exit_code']==0 and N['stdout_EOF']is True and N['stderr_EOF']is True and N['whole_inputs_after_equal']is True and N['cleanup_actions']==[],'completed actual new65 terminal')
 need(N['original_wall_seconds']==600 and N['original_per_tool_wall_seconds']==120 and N['requested_memory_bytes']==4294967296 and W.strict_equal(N['original14_limits'],W.ORIGINAL14)and N['elapsed_seconds']<=600,'native600/120/4GiB and original14')
 need(B['status']=='PASS_NATIVE_BUILD_ONLY'and B['objects_reused']is False and B['all_inputs_unchanged']is True and B['link_exit']==0 and W.strict_equal(B['limits'],W.ORIGINAL14),'actual fresh64 and link')
 need(B['source_sha256']==pin(runtime)['sha256']and N['source']==brief(pin(runtime)),'whole source/native join')
 counts=P['source_counts'];need(set(counts)=={'functions','blocks','instructions','units_planned'}and all(type(v)is int for v in counts.values())and counts['units_planned']==64 and all(B[k]==v for k,v in counts.items())and B['complete_core_bodies_matched']==counts['functions'],'candidate population, never old counts')
 units,processes=B['units'],B['processes'];need(len(units)==64 and len(processes)==65 and len({u['name']for u in units})==64,'64 unique units/65 actual processes')
 for p in processes:need(p['started']is True and p['exit_code']==0 and p['stdout_EOF']is True and p['stderr_EOF']is True and p['stderr_bytes']==0 and not p.get('timed_out',False)and 0<=p['elapsed_seconds']<=120,'all actual tool terminals')
 mp=member(package,P['source_manifest']);mr=read(mp,bindings=bindings);M=json.loads(mr)
 need(B['manifest_sha256']==pin(mr)['sha256']and len(M['units'])==64,'whole original manifest')
 names=[u['name']for u in M['units']];need(names==[u['name']for u in units]==[p['name']for p in processes[:-1]],'full original compiler order')
 need(read(cold/'runtime.hepta',bindings=bindings)==runtime and read(cold/'manifest.json',bindings=bindings)==mr,'actual complete copied source and manifest')
 request=read(cold/'link.request.bin',bindings=bindings);need(len(request)<=33554432 and request[:36]==b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step','whole original64 request header')
 offset=36;joined=[]
 for index,(m,u,p)in enumerate(zip(M['units'],units,processes[:-1])):
  name=m['name'];need(type(name)is str and '/'not in name and '\\'not in name and name not in('','.','..'),'safe unique unit')
  sp=mp.parent/m['path'];need(sp.resolve(strict=True).is_relative_to(package),'source in new113');src=read(sp,bindings=bindings)
  need(read(cold/(name+'.hepta'),bindings=bindings)==src and pin(src)['sha256']==m['sha256']==u['source_sha256']and len(src)==p['input_bytes']and pin(src)['sha256']==p['input_sha256'],'actual complete compiler source joins candidate')
  body=read(cold/(name+'.o'),(u['object_bytes'],u['object_sha256']),bindings);err=read(cold/(name+'.stderr'),bindings=bindings)
  need(body.startswith(b'\x7fELF')and 64<=len(body)<=1048576 and not err and u['compiler_exit']==u['compiler_stderr_bytes']==0 and p['stdout_bytes']==len(body)and p['stdout_sha256']==pin(body)['sha256']and p['stderr_sha256']==pin(err)['sha256'],'full original successful object and stderr')
  need(offset+8<=len(request),'full object length');n=struct.unpack_from('<Q',request,offset)[0];offset+=8
  need(n==len(body)and request[offset:offset+n]==body,'complete ordered object in actual link request')
  joined.append(dict(index=index,name=name,source=pin(src),object=pin(body),link_body_offset=offset,process=p));offset+=n
 need(offset==len(request),'whole link request EOF')
 last=processes[-1];image_path=cold/'heptatorch';image=read(image_path,(B['native_bytes'],B['native_sha256']),bindings)
 need(image.startswith(b'\x7fELF')and 0<len(image)<=16777216 and pin(image)['sha256']not in W.FORBIDDEN_IMAGES and (len(image),pin(image)['sha256'])==EXPECTED_IMAGE,'exact new lowp image under original16MiB; no old fixture donor')
 need(last['name']=='link'and last['input_bytes']==len(request)and last['input_sha256']==pin(request)['sha256']and last['stdout_bytes']==len(image)and last['stdout_sha256']==pin(image)['sha256'],'whole original linker input/output')
 need(read(cold/'link.stderr',bindings=bindings)==b'','whole empty linker stderr')
 for role,basename in(('compiler','stack-module-compiler'),('linker','stack-linker-session')):
  tool=read(cold/'toolchain'/basename,TOOLS[role],bindings)
  need(B[role+'_sha256']==pin(tool)['sha256']and tuple(P['toolchain'][role][k]for k in('bytes','sha256'))==TOOLS[role],'whole fixed original tools')
 stack=B['stack'];need(stack['maximum_path_bytes']<=8384512 and stack['required_stack_bytes']==stack['maximum_path_bytes']+4096<=8388608,'original stack and reserve bound')
 return dict(schema='heptatorch.native-lowprecision-public20.image-binding.v1',status='PASS_READONLY_NEW_NATIVE65_SOURCE_IMAGE_BINDING',image=dict(path=str(image_path),content=pin(image)),runtime=dict(path=str(package/RUNTIME_RELATIVE),content=pin(runtime)),profile=dict(path=str(package/'PROFILE.json'),content=pin(pr)),source_counts=counts,native_report=dict(path=str(native_root/'REPORT.json'),content=pin(nr)),build=dict(path=str(cold/'build.json'),content=pin(br)),source_units=64,completed_native_processes=65,objects_reused=False,original14_limits=W.ORIGINAL14,runtime_has_lowp_v5_provider=True,all64_source_object_request_joins=joined,original_stack=stack,native_application_execution_inherited=False,aggregate_cgroup_qualification_inherited=False,compiler_linker_executed_by_preparation=False,native_application_executed_by_preparation=False,checked_inputs=list(bindings.values()))
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in('client','cases','reference','package','native-root','worker','outer','image','output'):ap.add_argument('--'+name,type=Path,required=True)
 ap.add_argument('--expected-runtime-sha256',required=True);a=ap.parse_args()
 for name in('client','cases','reference','package','native_root','worker','outer','image','output'):
  p=getattr(a,name);need(p.is_absolute()and not p.is_symlink(),'explicit ordinary '+name)
 need(len(a.expected_runtime_sha256)==64 and all(c in'0123456789abcdef'for c in a.expected_runtime_sha256),'complete explicit new runtime digest')
 a.output.mkdir(parents=True,exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60);start,cpu=time.monotonic(),time.process_time();bindings={}
 report=dict(status='FAIL',native_executed=False,compiler_executed=False,linker_executed=False,VM_executed=False,Torch_executed=False,application_request_created=False,inputs=[])
 try:
  read(a.worker,WORKER,bindings);read(a.outer,OUTER,bindings);W=import_worker(a.worker)
  for name,w in W.CLIENT_PINS.items():read(a.client/'heptatorch'/name,w,bindings)
  need({p.name for p in(a.client/'heptatorch').glob('*.py')}==set(W.CLIENT_PINS),'all exact current14 client')
  cases=read(a.cases,W.CASES,bindings);reference=read(a.reference,W.REFERENCE,bindings);W.check_reference(json.loads(cases),json.loads(reference))
  proof=verify_native(a.package,a.native_root,a.expected_runtime_sha256,W,bindings)
  installed=read(a.image,EXPECTED_IMAGE,bindings);linked=read(Path(proof['image']['path']),EXPECTED_IMAGE,bindings)
  need(installed==linked,'whole installed image equals actual complete native linker output')
  proof['native_link_image']=proof['image'];proof['image']=dict(path=str(a.image),content=pin(installed))
  proof['installed_image_equal_native_link_image']=True;proof['checked_inputs']=list(bindings.values())
  ib=enc(proof);ip=a.output/'NATIVE_IMAGE_BINDING.json';put(ip,ib)
  result_path=a.output/'actual-v1/result';args=[]
  for k,v in(('client',a.client),('image',proof['image']['path']),('image-binding',ip),('image-binding-sha256',pin(ib)['sha256']),('cases',a.cases),('reference',a.reference),('output',result_path)):args+=['--'+k,str(v)]
  request=dict(schema='heptatorch.native-lowprecision-public20.request.v1',worker=dict(path=str(a.worker),content=pin(a.worker.read_bytes())),outer=dict(path=str(a.outer),content=pin(a.outer.read_bytes())),image_binding=dict(path=str(ip),content=pin(ib)),arguments=args,worker_report_path=str(result_path/'REPORT.json'),native_execution_requested=True,Torch_execution_requested=False,source_VM_execution_requested=False,cohort=dict(cases=20,states_per_case=7,states=140,fresh_groups_per_case=4),limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False))
  after={}
  for path,before in bindings.items():
   read(Path(path),(before['content']['bytes'],before['content']['sha256']),after);need(after[path]==before,'full final input body and physical identity')
  raw=enc(request);put(a.output/'REQUEST.json',raw);launch=dict(argv=[sys.executable,'-I','-S','-B',str(a.outer),'--request',str(a.output/'REQUEST.json'),'--request-sha256',pin(raw)['sha256'],'--directory',str(a.output/'actual-v1/executor')],executed=False,retry_count=0);put(a.output/'LAUNCH.json',enc(launch))
  report.update(status='PASS_PREPARED_NEW_NATIVE20_REQUEST_ONLY',application_request_created=True,request=pin(raw),image_binding=pin(ib),inputs=list(bindings.values()),input_final_same=True,launch=launch)
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,preparation_limits=dict(CPU_seconds=30,wall_seconds=60,AS_bytes=1073741824));put(a.output/'PREPARATION_REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in('status','application_request_created','request','image_binding','failure','CPU_seconds','wall_seconds')},sort_keys=True),flush=True)
 return int(report['status']!='PASS_PREPARED_NEW_NATIVE20_REQUEST_ONLY')
if __name__=='__main__':raise SystemExit(main())
