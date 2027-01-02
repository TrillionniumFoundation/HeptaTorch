#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
import selectors,traceback
PROPERTIES=("Id","LoadState","ActiveState","SubState","Description","InvocationID","MainPID","ControlGroup","Type","User","Group","WorkingDirectory","MemoryAccounting","MemoryMax","RuntimeMaxUSec","TimeoutStopUSec","KillMode","LimitCPU","LimitCPUSoft","Nice","Result")
def duration_us(value):
 if value.isdigit():return int(value)
 total=0;position=0
 for m in re.finditer(r"([0-9]+)(us|ms|s|min|h|d)",value):
  need(not value[position:m.start()].strip(),"canonical systemd duration separator")
  total+=int(m.group(1))*{"us":1,"ms":1000,"s":1000000,"min":60000000,"h":3600000000,"d":86400000000}[m.group(2)];position=m.end()
 need(position and not value[position:].strip(),"whole finite systemd duration");return total
def parse_properties(raw):
 d={}
 for line in raw.decode("utf-8").splitlines():
  if not line:continue
  need("="in line,"actual whole systemctl property line");k,v=line.split("=",1)
  need(k not in d and k in PROPERTIES,"unique requested actual property");d[k]=v
 need({"Id","LoadState"}<=set(d),"actual unit identity and load state");return d
def unit_name(a):return "heptatorch-rel8v2-D7-"+a.stage+"-"+a.run_id+"-"+a.attempt
def description(a):return "HeptaTorch rel8-v2 exact D7 "+a.stage+" "+a.run_id+"/"+a.attempt+" "+a.head
def command(a):
 nice=0 if a.stage=="native"else 19;unit=unit_name(a)
 return ["sudo","-n","systemd-run","--unit="+unit,"--description="+description(a),"--service-type=exec","--wait","--pipe","--collect","--quiet",
 "--property=MemoryMax=4294967296","--property=MemoryAccounting=yes","--property=RuntimeMaxSec=600s","--property=TimeoutStopSec=5s","--property=KillMode=control-group","--property=LimitCPU=infinity","--property=Nice="+str(nice),"--property=User="+str(os.getuid()),"--property=Group="+str(os.getgid()),"--property=WorkingDirectory="+str(a.repo),
 "/usr/bin/python3","-I","-S","-B",str(a.repo/PREFIX/"RUN_STAGE.py"),"--repo",str(a.repo),"--root",str(a.root),"--manifest-bytes",str(a.manifest_bytes),"--manifest-sha256",a.manifest_sha256,"--head",a.head,"--stage",a.stage,"--unit",unit,"--run-id",a.run_id,"--attempt",a.attempt]
def observe(a):
 argv=["sudo","-n","systemctl","show","--no-pager","--all","--property="+",".join(PROPERTIES),unit_name(a)+".service"]
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,check=False)
 need(len(p.stdout)<=131072 and len(p.stderr)<=131072,"bounded complete manager response")
 return {"argv":argv,"returncode":p.returncode,"stdout":p.stdout.decode("utf-8"),"stderr":p.stderr.decode("utf-8"),"properties":parse_properties(p.stdout)}
def validate_live(a,s):
 p=s["properties"];need(set(p)==set(PROPERTIES),"all actual live service properties");need(s["returncode"]==0 and not s["stderr"],"whole live manager success")
 need(p["Id"]==unit_name(a)+".service"and p["LoadState"]=="loaded"and p["ActiveState"]in("activating","active")and p["Description"]==description(a),"exact owned new live unit")
 need(re.fullmatch("[0-9a-f]{32}",p["InvocationID"])and int(p["MainPID"])>0,"actual live invocation and PID")
 need(p["ControlGroup"].endswith("/"+unit_name(a)+".service")and ".."not in PurePosixPath(p["ControlGroup"]).parts,"actual owned cgroup")
 need(p["Type"]=="exec"and p["User"]==str(os.getuid())and p["Group"]==str(os.getgid())and p["WorkingDirectory"]==str(a.repo),"same actual service user and control")
 need(p["MemoryAccounting"]=="yes"and p["MemoryMax"]=="4294967296"and duration_us(p["RuntimeMaxUSec"])==600000000 and duration_us(p["TimeoutStopUSec"])==5000000 and p["KillMode"]=="control-group","all original real aggregate and wall properties")
 need(p["LimitCPU"]==p["LimitCPUSoft"]=="infinity"and p["Nice"]==str(0 if a.stage=="native"else 19),"actual original CPU and nice policy")
 return p
def validate_dead(a,s,live):
 p=s["properties"];need(p["Id"]==unit_name(a)+".service","same exact final unit name")
 if p["LoadState"]=="not-found":
  need(p.get("ActiveState","inactive")=="inactive"and p.get("MainPID","0")=="0","actual collected unit has no main process")
  return "observed-not-found-after-wait"
 need(s["returncode"]==0 and p["Description"]==description(a)and p["InvocationID"]==live["properties"]["InvocationID"],"same original final invocation")
 need(p["ActiveState"]in("inactive","failed")and p["MainPID"]=="0"and p["Result"]=="success","no remaining service after successful wait")
 return "same-invocation-inactive"
def main():
 a=args(("stage","run-id","attempt"))
 need(a.stage in("bootstrap","native","machine","paired")and a.attempt=="1"and re.fullmatch("[0-9]+",a.run_id),"only the new first attempt")
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"fixed isolated launch interpreter")
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 begin=time.monotonic();out=a.root/("launch-"+a.stage);out.mkdir(parents=True,exist_ok=False)
 result={"schema":"heptatorch.rel8-exact-D7.formal-ci.service-launch-terminal.v1","status":"FAIL","stage":a.stage,"unit":unit_name(a),"run_id":a.run_id,"attempt":1,"head":a.head,"wait_returned":False,"stdout_EOF":False,"stderr_EOF":False,"timed_out":False}
 p=None;sel=None;live=None;streams={};sizes={"stdout":0,"stderr":0};deadline=begin+660
 try:
  _,mh=checkout(a);before=observe(a);put(out/"MANAGER_BEFORE.json",before)
  q=before["properties"];need(q["Id"]==unit_name(a)+".service"and q["LoadState"]=="not-found"and q.get("ActiveState","inactive")=="inactive"and q.get("MainPID","0")=="0","new exact unit not found before single launch")
  argv=command(a);request={"schema":"heptatorch.rel8-exact-D7.formal-ci.service-launch-request.v1","stage":a.stage,"head":a.head,"run_id":a.run_id,"attempt":1,"unit":unit_name(a),"argv":argv,"manifest":mh,"uid":os.getuid(),"gid":os.getgid(),"stage_RuntimeMax_seconds":600,"launcher_wait_seconds":660,"stage_MemoryMax_bytes":4294967296,"stage_nice":0 if a.stage=="native"else 19,"stage_CPU_limit":"infinity","native_per_tool_seconds":60 if a.stage=="bootstrap"else 120}
  qr=put(out/"REQUEST.json",request);result["request"]=short(qr)
  p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  result["systemd_run_pid"]=p.pid;sel=selectors.DefaultSelector()
  for label,pipe in (("stdout",p.stdout),("stderr",p.stderr)):
   os.set_blocking(pipe.fileno(),False);sel.register(pipe,selectors.EVENT_READ,label);streams[label]=(out/label).open("xb")
  next_observe=begin
  while sel.get_map()or p.poll()is None:
   now=time.monotonic();need(now<=deadline,"bounded launch wait660; service budget remains600")
   if live is None and p.poll()is None and now>=next_observe:
    seen=observe(a);next_observe=time.monotonic()+0.2
    if seen["properties"]["LoadState"]=="loaded"and seen["properties"]["ActiveState"]in("active","activating")and seen["properties"]["MainPID"]!="0":
     validate_live(a,seen);live=seen;put(out/"MANAGER_LIVE.json",live)
   for key,_ in sel.select(0.1):
    chunk=os.read(key.fileobj.fileno(),65536);label=key.data
    if chunk:
     sizes[label]+=len(chunk);need(sizes[label]<=33554432,"bounded entire service stream")
     need(streams[label].write(chunk)==len(chunk),"whole actual pipe bytes")
    else:sel.unregister(key.fileobj);key.fileobj.close();result[label+"_EOF"]=True
  result["systemd_run_exit_code"]=p.wait(timeout=1);result["wait_returned"]=True
  need(live is not None,"actual live service was independently observed")
  after=observe(a);put(out/"MANAGER_AFTER.json",after);result["final_unit_state"]=validate_dead(a,after,live)
  need(result["systemd_run_exit_code"]==0 and result["stdout_EOF"]and result["stderr_EOF"],"successful exact service and complete double EOF")
  result.update(status="PASS_EXACT_SERVICE_WAIT_AND_BOTH_STREAMS",actual_live_properties_verified=True,live_invocation=live["properties"]["InvocationID"],live_PID=int(live["properties"]["MainPID"]))
 except BaseException as ex:
  result.update(error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc(),timed_out=time.monotonic()>deadline)
 finally:
  if p is not None and p.poll()is None:
   # Only the locally created systemd-run client is terminated; never signal an unidentified service.
   try:p.terminate();p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)
   result["terminated_owned_launcher_client"]=True
  if sel is not None:sel.close()
  for stream in streams.values():stream.flush();os.fsync(stream.fileno());stream.close()
  for label in("stdout","stderr"):
   if (out/label).exists():result[label]=short(pin(read(out/label,watch=False)[0]))
  result["elapsed_seconds"]=time.monotonic()-begin;put(out/"TERMINAL.json",result)
  print(json.dumps({"stage":a.stage,"status":result["status"],"terminal":pin(enc(result))},sort_keys=True),flush=True)
 return 0 if result["status"]=="PASS_EXACT_SERVICE_WAIT_AND_BOTH_STREAMS"else 1
if __name__=="__main__":raise SystemExit(main())
