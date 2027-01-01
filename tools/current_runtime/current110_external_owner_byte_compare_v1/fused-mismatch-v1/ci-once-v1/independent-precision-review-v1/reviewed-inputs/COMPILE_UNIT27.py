#!/usr/bin/env python3
"""One isolated unit27 compilation using the fixed original compiler and inspector."""
import argparse,hashlib,json,os,resource,runpy,signal,struct,subprocess,time,zipfile
from pathlib import Path
TARGET='native_f32_graph_external_owner_r46_v1'
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def read(p,want=None):
 need(p.is_file()and not p.is_symlink(),'regular input');a=p.stat();b=p.read_bytes();c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),'stable input')
 if want is not None:need(pin(b)==want,'whole fixed input '+str(p))
 return b
def sections(raw):
 need(raw[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',raw,16)==(1,62),'full x86_64 relocatable ELF');offset=struct.unpack_from('<Q',raw,40)[0];width,count,strings=struct.unpack_from('<HHH',raw,58);need(width==64 and offset+width*count<=len(raw)and strings<count,'complete section table')
 values=[struct.unpack_from('<IIQQQQIIQQ',raw,offset+width*i)for i in range(count)];ns=values[strings];names=raw[ns[4]:ns[4]+ns[5]];result=[]
 for i,s in enumerate(values):
  end=names.find(b'\0',s[0]);need(end>=s[0],'complete section name')
  if s[1]!=8:need(s[4]+s[5]<=len(raw),'complete section body')
  result.append(dict(index=i,name=names[s[0]:end].decode(),type=s[1],flags=s[2],offset=s[4],bytes=s[5],alignment=s[8],sha256=hashlib.sha256(raw[s[4]:s[4]+s[5]]).hexdigest()if s[1]!=8 else None))
 return result
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out=a.output.resolve();need(not out.exists(),'fresh diagnostic output');out.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));os.nice(19);signal.alarm(150);start=time.monotonic()
 def save(n,b):(out/n).write_bytes(b)
 report=dict(schema='heptatorch.external-owner-fused-mismatch.actual-unit27.v1',status='CHECKING_INPUTS',native_compiler_invocations=0,linker_executed=False,application_executed=False,fresh65_qualification=False,full64_stack_qualification=False,aggregate_cgroup_qualification=False,supervised_gate_not_replaced=True,runtime_qualified=False,native_speedup_measured=False)
 save('REPORT.json',enc(report))
 try:
  builder=read(a.inputs/'build.py',dict(bytes=18797,sha256='e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c'));M=runpy.run_path(str(a.inputs/'build.py'),run_name='_original_builder')
  before=read(a.inputs/'scan3920v1_27.before.hepta',dict(bytes=702919,sha256='064773d97a2415f0600df6c39980b082f0fa59bae531db2c1a415dd0a7ce1781'))
  after=read(a.candidate,dict(bytes=707149,sha256='ca52b4e8543e19203431a6063fc81d96938a37d1da650fe5f671fdcb9b747df7'))
  oldobj=read(a.inputs/'scan3920v1_27.before.o',dict(bytes=995848,sha256='0c919e2e02ffa9faf80fdf7f43d2dd07406d3b3565fccab89e7c581b491c05df'))
  compiler=read(a.inputs/'stack-module-compiler',dict(bytes=729088,sha256=M['COMPILER']))
  inspector=read(a.inputs/'inspect_stack.py',dict(bytes=4962,sha256=M['INSPECTOR']))
  old=M['parse_source'](before,unit=True);new=M['parse_source'](after,unit=True);need(old['signatures']==new['signatures']and old['imports']==new['imports']and old['exports']==new['exports'],'all physical declarations unchanged')
  need([n for n in old['definitions']if old['definitions'][n]!=new['definitions'][n]]==[TARGET],'single changed definition')
  oldbuildraw=read(a.inputs/'ORIGINAL_COLD_BUILD.json',dict(bytes=106826,sha256='f3a93971437ee6715be800a00ed3aa8c27e0614eb2c4fb79f4de1d2b9ba0525f'))
  oldbuild=json.loads(oldbuildraw);row=next(x for x in oldbuild['units']if x['name']=='scan3920v1_27')
  need(row['source_sha256']==pin(before)['sha256']and row['object_sha256']==pin(oldobj)['sha256']and row['object_bytes']==len(oldobj),'original complete compiled source/object binding')
  save('ORIGINAL_COLD_BUILD.json',oldbuildraw);save('SOURCE.before.hepta',before);save('SOURCE.after.hepta',after);save('OBJECT.before.o',oldobj);save('COMPILER',compiler);(out/'COMPILER').chmod(0o500)
  I={};exec(compile(inspector,'<original-fixed-stack-inspector>','exec'),I);oldsections=sections(oldobj);oldview=I['inspect'](before,oldobj);save('MACHINE.before.json',enc(oldview))
  observed=dict(cpu_seconds=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_bytes=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.getpriority(os.PRIO_PROCESS,0),wall_alarm_seconds=150,per_call_timeout_seconds=120,aggregate_cgroup_enforced_by_this_controller=False,proc_self_cgroup=Path('/proc/self/cgroup').read_text()if Path('/proc/self/cgroup').exists()else None,sys_cgroup_exists=Path('/sys/fs/cgroup').exists(),original14_limits=M['LIMITS'])
  save('OBSERVED_LIMITS.json',enc(observed));report.update(status='COMPILING',compiler=pin(compiler),inspector=pin(inspector),builder=pin(builder),source_before=pin(before),source_after=pin(after),old_object=pin(oldobj),old_build=pin(oldbuildraw),original14_limits=M['LIMITS'],observed_limits=observed,native_compiler_invocations=1);save('REPORT.json',enc(report))
  started=time.monotonic();usage_before=resource.getrusage(resource.RUSAGE_CHILDREN);process=subprocess.Popen([str(out/'COMPILER')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=out,env={'PATH':''},start_new_session=True);timed_out=False
  try:stdout,stderr=process.communicate(after,timeout=120)
  except subprocess.TimeoutExpired:
   timed_out=True
   try:os.killpg(process.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   stdout,stderr=process.communicate(timeout=10)
  elapsed=time.monotonic()-started;usage_after=resource.getrusage(resource.RUSAGE_CHILDREN)
  save('OBJECT.after.o',stdout);save('compiler.stderr',stderr)
  proc=dict(pid=process.pid,elapsed_seconds=elapsed,returncode=process.returncode,timed_out=timed_out,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,waited_and_reaped=process.returncode is not None,poll_returncode=process.poll(),source=pin(after),original_timeout_seconds=120,child_user_cpu_seconds=usage_after.ru_utime-usage_before.ru_utime,child_system_cpu_seconds=usage_after.ru_stime-usage_before.ru_stime)
  save('PROCESS.json',enc(proc));report['process']=proc;save('REPORT.json',enc(report))
  need(not timed_out and process.returncode==0 and not stderr and len(stdout)<=M['LIMITS']['object_bytes'],'native original bounded unit accepted')
  newsections=sections(stdout);newview=I['inspect'](after,stdout);save('MACHINE.after.json',enc(newview))
  need(oldview['function_count']==newview['function_count']==254 and oldview['exports']==newview['exports']and oldview['imports']==newview['imports'],'complete 254 machine declarations')
  diffs=[]
  for x,y in zip(oldview['records'],newview['records']):
   need(x['name']==y['name']and x['imported']==y['imported'],'complete ordered records')
   ob=oldobj[oldview['text_at']+x['offset']:oldview['text_at']+x['offset']+x['size']];nb=stdout[newview['text_at']+y['offset']:newview['text_at']+y['offset']+y['size']]
   if ob!=nb or x['decoded_frame']!=y['decoded_frame']or x['calls_from_source']!=y['calls_from_source']:diffs.append(dict(name=x['name'],before=pin(ob),after=pin(nb),frame_before=x['decoded_frame'],frame_after=y['decoded_frame'],calls_before=x['calls_from_source'],calls_after=y['calls_from_source']))
  x=sum(r['bytes']for r in oldsections if r['flags']&6==6);y=sum(r['bytes']for r in newsections if r['flags']&6==6)
  for path,b in [(a.inputs/'build.py',builder),(a.inputs/'stack-module-compiler',compiler),(a.inputs/'inspect_stack.py',inspector),(a.inputs/'scan3920v1_27.before.hepta',before),(a.inputs/'scan3920v1_27.before.o',oldobj),(a.candidate,after),(out/'COMPILER',compiler)]:need(read(path)==b,'all original and candidate inputs unchanged')
  report.update(status='PASS_ONE_UNIT_AND_ALL254_MACHINE_RECORDS',elapsed_seconds=time.monotonic()-start,new_object=pin(stdout),before_sections=oldsections,after_sections=newsections,text_before=x,text_after=y,text_delta=y-x,all_machine_function_differences=diffs,target_before=next(r for r in oldview['records']if r['name']==TARGET),target_after=next(r for r in newview['records']if r['name']==TARGET),all_inputs_unchanged=True,whole254_source_calls_match_machine=True,local_stack_frames_decoded_from_machine=True)
  save('REPORT.json',enc(report));signal.alarm(0);print(json.dumps({k:v for k,v in report.items()if k not in ('before_sections','after_sections','all_machine_function_differences','target_before','target_after')},sort_keys=True));return 0
 except Exception as error:
  report.update(status='FAIL',elapsed_seconds=time.monotonic()-start,error_type=type(error).__name__,error=str(error));save('REPORT.json',enc(report));raise
if __name__=='__main__':raise SystemExit(main())
