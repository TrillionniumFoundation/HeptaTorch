import hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(5,5))
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728))
signal.alarm(15)
started=time.time_ns();cpu=time.process_time_ns()
q=json.loads(sys.argv[1])
assert q["schema"]=="r47.fp8-query8106.original3043.canonical-running-observation.v1"
assert q["host"]=="desktop" and q["driver_pid"]==3231015
root=Path(q["root"]);assert str(root)=="/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/query8106-original3043-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def bounded(p,limit=65536):
 with open(p,"rb")as f:
  b=f.read(limit+1)
 assert len(b)<=limit
 return b.decode("utf-8")
assert bounded("/proc/sys/kernel/random/boot_id").strip()==q["boot_id"]
inputs=[]
for e in q["inputs"]:
 p=Path(e["path"]);assert str(p).startswith(str(root)+"/") and not p.is_symlink()
 b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 inputs.append({"pin":e,"raw_utf8":b.decode("utf-8")})
observed=json.loads(inputs[0]["raw_utf8"]);assert observed["pid"]==q["driver_pid"] and observed["cgroup_path"]==q["cgroup_path"]
assert len(q["task_pids"])==6
for row,inp in zip(q["task_pids"],inputs[1:]):
 t=json.loads(inp["raw_utf8"]);assert t["pid"]==row["pid"] and t["ordinal"]==row["ordinal"] and t["parent_pid"]==q["driver_pid"]
cg=Path("/sys/fs/cgroup"+q["cgroup_path"])
assert cg.name=="heptatorch-r47-fp8-query8106-original3043-canonical-execute-v1.service"
def read_observation(p):
 try:return {"raw_utf8":bounded(p)}
 except (FileNotFoundError,PermissionError)as e:return {"observation_error":type(e).__name__,"message":str(e)}
def stat_fields(raw):
 rest=raw[raw.rfind(")")+2:].split()
 return {"state":rest[0],"ppid":int(rest[1]),"utime_ticks":int(rest[11]),"stime_ticks":int(rest[12]),"starttime_ticks":int(rest[19]),"rss_pages":int(rest[21])}
def proc(pid,required_parent):
 base=Path("/proc")/str(pid);res={"pid":pid,"required_parent":required_parent}
 try:
  first=bounded(base/"stat");fields=stat_fields(first)
  assert fields["ppid"]==required_parent
  membership=bounded(base/"cgroup");assert "0::"+q["cgroup_path"] in membership.splitlines()
  res.update(stat_before=first,parsed=fields,cgroup=membership)
  for name in("status","io","wchan"):
   res[name]=read_observation(base/name)
  last=bounded(base/"stat");assert stat_fields(last)["starttime_ticks"]==fields["starttime_ticks"]
  res["stat_after"]=last
 except FileNotFoundError as e:res["observation_error"]="process_gone_during_nonatomic_read";res["message"]=str(e)
 return res
cgroup={name:read_observation(cg/name)for name in("memory.current","memory.peak","memory.max","memory.events","memory.stat","cpu.stat","cpu.max","cpu.pressure","io.stat","io.pressure","memory.pressure","cgroup.procs")}
tasks=[]
for row in q["task_pids"]:
 pid=row["pid"];tr=root/"native-v1"/"canonical"/"parallel-tasks"/("%04d"%row["ordinal"])
 task={"ordinal":row["ordinal"],"process":proc(pid,q["driver_pid"]),"files":[],"native_children":[]}
 try:
  children=bounded(Path("/proc")/str(pid)/"task"/str(pid)/"children").split()
  assert len(children)<=2
  task["direct_child_ids"]=list(map(int,children))
  for child in task["direct_child_ids"]:task["native_children"].append(proc(child,pid))
 except FileNotFoundError:task["children_observation"]="process_gone"
 for name in("stdout.log","stderr.log","REPORT.json","batches/0000/native/requests.frames.bin","batches/0000/native/responses.frames.bin","batches/0000/native/frames.jsonl","batches/0000/native/transport.json","batches/0000/replay/requests.frames.bin","batches/0000/replay/responses.frames.bin","batches/0000/replay/frames.jsonl","batches/0000/replay/transport.json"):
  p=tr/name;fr={"relative_path":name}
  try:
   st=p.lstat();assert stat.S_ISREG(st.st_mode)and st.st_nlink==1
   fr.update(bytes=st.st_size,mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns,inode=st.st_ino,device=st.st_dev)
  except FileNotFoundError:fr["exists"]=False
  task["files"].append(fr)
 tasks.append(task)
r={"status":"OBSERVATION_ONLY_RUNNING_ORIGINAL3043","qualification":None,"atomic_snapshot":False,"input_bytes_verified":inputs,"cgroup_path":q["cgroup_path"],"cgroup":cgroup,"tasks":tasks,"clock_ticks_per_second":os.sysconf("SC_CLK_TCK"),"page_size":os.sysconf("SC_PAGE_SIZE"),"started_ns":started,"finished_ns":time.time_ns(),"observer_cpu_ns":time.process_time_ns()-cpu,"observer_limits":{"cpu_seconds":5,"address_space_bytes":134217728,"alarm_seconds":15},"native_executed_by_observer":False,"test_state_modified":False,"resource_limits_modified_for_test":False}
print(json.dumps(r,sort_keys=True,indent=2,allow_nan=False),flush=True)
