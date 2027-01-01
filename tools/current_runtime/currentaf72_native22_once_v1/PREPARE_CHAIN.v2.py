#!/usr/bin/env python3
"""Run the explicit complete ZIP->9d0b->c9a->af72 source chain inside one original preparation envelope."""
import argparse,ast,ctypes,hashlib,json,os,resource,selectors,signal,subprocess,sys,time,traceback,types,re
from pathlib import Path
import argparse,ast,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib,re
from pathlib import Path
def boot(name,filename,expected):
 p=Path(__file__).with_name(filename);b=p.read_bytes()
 if (len(b),hashlib.sha256(b).hexdigest())!=expected:raise ValueError("complete fixed helper "+filename)
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
C=boot("_fixed_af72_common","AF72_CI_COMMON.py",(11433,"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"))
F=boot("_fixed_af72_formal","DERIVE_FORMAL_CONTROLS.v2.py",(8960,"523ba2e1cbe58c0dffcb6e858351307557ed1e5fd6c73a7908f7e72fdb4b4768"))

STATUSES={"restore9d":"PASS_COMPLETE_ORIGINAL_ZIP_AND_EXACT_9D0B_113_SOURCE","construct_c9a":"PASS_PORTABLE_EXACT9D_TO_C9A_COMPLETE113_FROZEN85_CACHE","construct_af72":"PASS_PORTABLE_EXACT_C9A_TO_AF72_SOURCE_CONSTRUCTION_ONLY"}
ARCHIVE={"bytes":53866778,"sha256":"344070d0ce3ae5eef946a8dbe82b979fc4f8ae78d4704818948244dfb38954bf"}
def phase(argv,root,output,before,deadline,N,phase_name):
 root.mkdir(parents=True,exist_ok=False);C.need(not output.exists(),"new source phase output")
 group=Path(before["path"]);baseline={os.getpid()};pid=None;entered=False;error=None;actions=[];samples=[];p=None
 selector=selectors.DefaultSelector();streams={};handles={};start=time.monotonic()
 C.dump(root/"REQUEST.json",{"phase":phase_name,"argv":argv,"cwd":"/","aggregate_absolute180_deadline":deadline,"original_controller_bytes_unchanged":True,"new_native_execution":False})
 def snapshot():
  st=group.stat();C.need((st.st_dev,st.st_ino)==(before["dev"],before["ino"]),"same preparation cgroup inode")
  d={k:(group/k).read_text()for k in("memory.max","memory.current","memory.peak","memory.events","cpu.max","cpu.stat","cgroup.procs","cgroup.events")}
  C.need(d["memory.max"]==before["memory.max"]and d["cpu.max"]==before["cpu.max"]and not any(x.is_dir()for x in group.iterdir()),"original actual aggregate preparation controllers")
  C.need(C.events(d["memory.events"])==C.events(before["memory.events"]),"all preparation memory events unchanged")
  used=C.events(d["cpu.stat"])["usage_usec"]-C.events(before["cpu.stat"])["usage_usec"];C.need(0<=used<=120000000,"actual aggregate CPU remains inside original120 seconds")
  d["aggregate_CPU_seconds"]=used/1000000;return d
 def consume(wait):
  for key,event in selector.select(wait):
   role=key.data
   try:b=os.read(key.fd,65536)
   except(BlockingIOError,InterruptedError):continue
   if not b:streams[role]["EOF"]=True;selector.unregister(key.fd);continue
   C.need(handles[role].write(b)==len(b),"complete actual preparation pipe byte");streams[role]["bytes"]+=len(b)
 for role in("stdout","stderr"):
  path=root/(role+".bin");handles[role]=path.open("xb",buffering=0);streams[role]={"path":str(path),"bytes":0,"EOF":False}
 try:
  C.need({int(x)for x in(group/"cgroup.procs").read_text().split()}==baseline and not Path("/proc/self/task").joinpath(str(os.getpid()),"children").read_text().split(),"sole preparation controller before phase")
  entered=True
  p=subprocess.Popen(argv,cwd="/",stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env={"PATH":"/usr/bin:/bin","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"})
  pid=p.pid;C.dump(root/"STARTED.json",{"pid":pid,"phase":phase_name})
  for role in("stdout","stderr"):
   fd=getattr(p,role).fileno();os.set_blocking(fd,False);selector.register(fd,selectors.EVENT_READ,role)
  last=-1
  while True:
   now=time.monotonic();C.need(now<deadline,"one original aggregate180-second source preparation deadline")
   if now-last>=1:samples.append(snapshot());last=now
   consume(min(.05,max(0,deadline-now)));code=p.poll()
   if code is not None:
    C.need({int(x)for x in(group/"cgroup.procs").read_text().split()}==baseline,"all original source descendants terminated")
    if all(v["EOF"]for v in streams.values()):break
  C.need(code==0 and streams["stderr"]["bytes"]==0,"original source program actual exit0 and empty stderr")
 except BaseException:error=traceback.format_exc()
 finally:
  until=min(time.monotonic()+5,deadline+5)
  try:
   if p is None or p.poll()is None or {int(x)for x in(group/"cgroup.procs").read_text().split()}!=baseline:
    N.cleanup_owned({"cgroup_path":str(group),"cgroup_dev":before["dev"],"cgroup_inode":before["ino"],"proc_cgroup":before["proc_cgroup"]},baseline,actions,until)
   if p is not None:
    waited=[x for x in actions if x.get("reaped_pid")==p.pid]
    if waited:p.returncode=waited[-1]["exit_code"]
    else:p.poll()
   while selector.get_map()and time.monotonic()<until:consume(min(.02,max(0,until-time.monotonic())))
   C.need(not selector.get_map()and all(v["EOF"]for v in streams.values()),"actual dual source pipe EOF")
   C.need(not Path("/proc/self/task").joinpath(str(os.getpid()),"children").read_text().split(),"all source descendants actually waited")
   after=snapshot();C.need({int(x)for x in after["cgroup.procs"].split()}==baseline,"sole actual parent after source stage");samples.append(after)
  except BaseException:error=error or traceback.format_exc()
  selector.close()
  for role,h in handles.items():
   h.flush();os.fsync(h.fileno());h.close();raw,physical=C.read(Path(streams[role]["path"]));C.need(len(raw)==streams[role]["bytes"],"all actual source output stored");streams[role]["physical"]=physical
   if p is not None:getattr(p,role).close()
 terminal={"phase":phase_name,"argv":argv,"constructor_entered":entered,"process_started":True if p is not None else None if entered else False,"pid":pid,"exit_code":p.returncode if p else None,"elapsed_seconds":time.monotonic()-start,"streams":streams,"stdout_EOF":streams["stdout"]["EOF"],"stderr_EOF":streams["stderr"]["EOF"],"cleanup_actions":actions,"actual_resource_samples":samples,"error":error}
 C.dump(root/"TERMINAL.json",terminal)
 C.need(error is None and not actions and p is not None and p.returncode==0,"original complete source phase terminal")
 printed=C.parse(C.read(root/"stdout.bin")[0]);raw,row=C.read(output/"REPORT.json",printed["report"]);result=C.parse(raw)
 C.need(printed["status"]==result["status"]==STATUSES[phase_name],"whole original source stdout/report binding")
 return result,row,terminal
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("repo","archive","output"):p.add_argument("--"+n,type=Path,required=True)
 for n in("head","suffix","unit","inputs-sha256"):p.add_argument("--"+n,required=True)
 p.add_argument("--inputs-bytes",type=int,required=True);a=p.parse_args()
 a.repo=C.clean(a.repo);a.archive=C.clean(a.archive);a.output=C.clean(a.output)
 C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source preparation")
 C.need(a.unit=="heptatorch-af72-source-prepare-"+a.suffix and re.fullmatch("[0-9]+-[0-9]+",a.suffix),"one explicit new CI source service")
 C.need(not a.output.exists()and not a.output.is_relative_to(a.repo),"new source output outside checkout");a.output.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 C.need(resource.getrlimit(resource.RLIMIT_CPU)==(120,120),"original inherited120CPU")
 start=time.monotonic();cpu=time.process_time();deadline=start+180
 def alarm(*_):raise TimeoutError("original aggregate180-second source preparation")
 signal.signal(signal.SIGALRM,alarm);signal.signal(signal.SIGTERM,alarm);signal.alarm(180)
 report={"schema":"heptatorch.af72.explicit-complete-source-chain.v1","status":"FAIL","head":a.head,"native_executed":False,"Torch_executed":False,"source_semantic_model_executed":False,"runtime_qualified":False,"Owner_qualified":False,"full_SOURCE_admission":None,"Core":False,"historical_H_identity_changed":False,"qualification_inherited":False,"original_total_preparation_policy":{"CPU":120,"wall":180,"memory_max":2147483648,"nice":19},"phases":[]}
 watched={};failure=None;libc=ctypes.CDLL(None,use_errno=True);old=ctypes.c_int();subreaper_changed=False;before=None
 try:
  before=C.observed_group(a.unit,2147483648,180,120,19);report["resource_before"]=before
  own,_=C.committed(a.repo,a.head,C.PREFIX+"/PREPARE_CHAIN.v2.py");C.need(own==Path(__file__).read_bytes(),"whole actual chain entry")
  raw,spec_row=C.committed(a.repo,a.head,C.PREFIX+"/CHAIN_INPUTS.json",{"bytes":a.inputs_bytes,"sha256":a.inputs_sha256});spec=C.parse(raw);watched[spec_row["path"]]=spec_row
  C.need(spec["schema"]=="heptatorch.af72.fixed-complete-source-chain-inputs.v1"and [x["name"]for x in spec["phases"]]==list(STATUSES)and spec["final_source"]==C.SOURCE and spec["original14_caps"]==C.CAPS,"exact three whole source phases and all14 caps")
  for x in spec["inputs"]:
   _,row=C.committed(a.repo,a.head,x["path"],x);C.need(row["path"]not in watched,"unique committed complete source input");watched[row["path"]]=row
  _,archive_row=C.read(a.archive,ARCHIVE);watched[str(a.archive)]=archive_row
  C.need(libc.prctl(37,ctypes.byref(old),0,0,0)==0 and old.value==0 and libc.prctl(36,1,0,0,0)==0,"original controlled source process ownership");subreaper_changed=True
  N,_=C.module("_fixed_original_cleanup_algorithm",Path(__file__).with_name("RUN_NATIVE22.template.py"),{"bytes":28726,"sha256":"cc7863996ef088abb7a693efe08f5f3a89c045335e8c40cf0f99fd5c9fac566b"})
  package=None;c9a=None
  for x in spec["phases"]:
   name=x["name"];entry=a.repo/x["entry"];frozen=a.repo/x["frozen"];output=a.output/name
   C.need(str(entry)in watched,"the whole actual entry was committed and fixed")
   argv=[sys.executable,"-I","-S","-B",str(entry),"--frozen",str(frozen),"--output",str(output)]
   if name=="restore9d":argv+=["--archive",str(a.archive)]
   else:argv+=["--package",str(package)]
   result,row,terminal=phase(argv,a.output/"phase-processes"/name,output,before,deadline,N,name)
   package=Path(result[{"restore9d":"final_package","construct_c9a":"candidate_package","construct_af72":"new_package"}[name]])
   C.need(package.is_relative_to(output),"actual same-phase complete113 output path")
   if name=="construct_c9a":c9a=package
   report["phases"].append({"name":name,"report":row,"actual_result":result,"terminal":terminal,"package":str(package)})
  C.need(c9a is not None,"explicit intermediate full c9a package")
  formal=F.materialize(a.repo,a.head,package,a.output/"formal",c9a)
  for row in watched.values():C.same(row)
  after=C.observed_group(a.unit,2147483648,180,120,19);aggregate=C.same_preparation(before,after)
  C.need(time.monotonic()<=deadline and time.process_time()-cpu<=120,"whole original source preparation budget including final control/input reads")
  report.update(status="PASS_EXPLICIT_9D_C9A_AF72_COMPLETE113_AND_FORMAL_CONTROLS",package=str(package),c9a_package=str(c9a),formal=formal,resource_after=after,observed_aggregate_CPU_seconds=aggregate/1000000,all_original_inputs_unchanged=True,all_original14_caps=C.CAPS)
 except BaseException:report["error"]=traceback.format_exc();failure=True
 finally:
  signal.alarm(0)
  if subreaper_changed:
   try:
    C.need(before is not None and {int(x)for x in(Path(before["path"])/"cgroup.procs").read_text().split()}=={os.getpid()}and not Path("/proc/self/task").joinpath(str(os.getpid()),"children").read_text().split(),"complete final source descendants absent and waited")
    C.need(libc.prctl(36,old.value,0,0,0)==0,"restore actual original subreaper")
   except BaseException:report["final_cleanup_error"]=traceback.format_exc();report["status"]="FAIL";failure=True
  report["elapsed_seconds"]=time.monotonic()-start;report["CPU_seconds"]=time.process_time()-cpu;report["complete_input_observations"]=watched
  row=C.dump(a.output/"REPORT.json",report);print(json.dumps({"status":report["status"],"report":C.ident(row),"package":report.get("package"),"error":report.get("error")},sort_keys=True),flush=True)
 return int(bool(failure))
if __name__=="__main__":raise SystemExit(main())
