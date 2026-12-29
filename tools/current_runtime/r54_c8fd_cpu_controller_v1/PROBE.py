import hashlib,json,os,pathlib,resource,signal,stat,subprocess,sys,time,traceback
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(90)
CHILD="import json,os,pathlib,signal,subprocess,sys\nsignal.alarm(12)\nunit=sys.argv[1]\nrows=[x.split(\":\",2) for x in pathlib.Path(\"/proc/self/cgroup\").read_text().splitlines()]\nassert len(rows)==1 and rows[0][:2]==[\"0\",\"\"]\nroot=pathlib.Path(\"/sys/fs/cgroup\")\nown=root/rows[0][2].lstrip(\"/\")\nassert own.name==unit\nchain=[]\nfor p in (own,*own.parents):\n if p!=root and root not in p.parents:break\n files={}\n for name in (\"cpu.max\",\"cpu.weight\",\"memory.max\",\"cgroup.controllers\",\"cgroup.subtree_control\"):\n  q=p/name\n  try:files[name]={\"exists\":True,\"text\":q.read_text()}\n  except FileNotFoundError:files[name]={\"exists\":False}\n chain.append({\"path\":str(p),\"files\":files})\n if p==root:break\nprops=[\"Id\",\"MemoryMax\",\"RuntimeMaxUSec\",\"Nice\",\"CPUQuotaPerSecUSec\",\"CPUWeight\",\"CPUAccounting\",\"ControlGroup\"]\nargv=[\"/usr/bin/systemctl\",\"--user\",\"show\",unit,\"--property=\"+\",\".join(props)]\nq=subprocess.run(argv,capture_output=True,text=True,timeout=5,check=False)\nassert q.returncode==0\nprint(json.dumps({\"schema\":\"r54.c8fd.actual-cpu-controller-observation.v1\",\"unit\":unit,\"cgroup\":rows[0][2],\"chain\":chain,\"nice\":os.getpriority(os.PRIO_PROCESS,0),\"systemctl\":{\"argv\":argv,\"exit_code\":q.returncode,\"stdout\":q.stdout,\"stderr\":q.stderr}},sort_keys=True),flush=True)\n"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ordinary(p):
 p=pathlib.Path(p);need(p.is_absolute() and not any(x.is_symlink() for x in(p,*p.parents)),"ordinary absolute path");return p
def put(p,v):
 b=v if isinstance(v,bytes) else (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 p=ordinary(p)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output")
 return dict(path=str(p),**pin(b))
def manager(unit,env):
 argv=["/usr/bin/systemctl","--user","show",unit,"--property=Id,LoadState,ActiveState,SubState,Result,ExecMainCode,ExecMainStatus,MemoryMax,RuntimeMaxUSec,CPUWeight,CPUAccounting,CPUQuotaPerSecUSec,ControlGroup"]
 x=subprocess.run(argv,capture_output=True,text=True,timeout=5,env=env,check=False)
 return dict(argv=argv,exit_code=x.returncode,stdout=x.stdout,stderr=x.stderr)
q=json.loads(sys.stdin.buffer.read())
need(q["schema"]=="r54.c8fd.cpu-controller-probe.v1","schema")
out=ordinary(q["output"]);need(not out.exists(),"new output");out.mkdir()
uid=os.getuid();runtime=pathlib.Path("/run/user")/str(uid)
need(runtime.is_dir() and runtime.stat().st_uid==uid and (runtime/"bus").exists(),"owned user bus")
env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","XDG_RUNTIME_DIR":str(runtime),"DBUS_SESSION_BUS_ADDRESS":"unix:path="+str(runtime/"bus")}
version=subprocess.run(["/usr/bin/systemctl","--version"],capture_output=True,text=True,timeout=5,env=env,check=False)
need(version.returncode==0,"systemd version")
report=dict(schema=q["schema"],status="PREPARING",child=pin(CHILD.encode()),version=dict(stdout=version.stdout,stderr=version.stderr,exit_code=version.returncode),environment=env,records=[],source_executed=False,models_executed=False,native_executed=False,global_slice_configuration_changed=False)
put(out/"REQUEST.json",q);put(out/"CHILD.py",CHILD.encode())
for mode,extra in (("plain",[]),("accounting",["--property=CPUAccounting=yes"]),("weight100",["--property=CPUWeight=100"])):
 unit="heptatorch-r54-c8fd-cpu-controller-probe-"+mode+"-v1.service"
 before=manager(unit,env)
 need(before["exit_code"] in(0,1,4) and "LoadState=not-found" in before["stdout"],"fresh owned probe unit")
 argv=["/usr/bin/systemd-run","--user","--quiet","--wait","--pipe","--collect","--service-type=exec","--unit="+unit,"--working-directory="+q["cwd"],"--property=MemoryAccounting=yes","--property=MemoryMax=2147483648","--property=RuntimeMaxSec=180","--property=Nice=0","--property=KillMode=control-group","--property=TimeoutStopSec=15s","--property=OOMPolicy=stop"]+extra+["--setenv=XDG_RUNTIME_DIR="+env["XDG_RUNTIME_DIR"],"--setenv=DBUS_SESSION_BUS_ADDRESS="+env["DBUS_SESSION_BUS_ADDRESS"],"/usr/bin/python3","-I","-S","-B","-c",CHILD,unit]
 record=dict(mode=mode,unit=unit,argv=argv,environment=env,unit_before=before,cleanup=[],timed_out=False)
 put(out/(mode+".LAUNCH.json"),record)
 start=time.monotonic()
 try:
  proc=subprocess.run(argv,capture_output=True,text=True,timeout=25,env=env,cwd=q["cwd"],check=False)
  record.update(exit_code=proc.returncode,stdout=proc.stdout,stderr=proc.stderr)
 except subprocess.TimeoutExpired as e:
  record["timed_out"]=True
  for args in (["stop",unit],["reset-failed",unit]):
   c=subprocess.run(["/usr/bin/systemctl","--user"]+args,capture_output=True,text=True,timeout=6,env=env,check=False)
   record["cleanup"].append(dict(args=args,exit_code=c.returncode,stdout=c.stdout,stderr=c.stderr))
  record.update(exit_code=None,stdout=e.stdout.decode() if isinstance(e.stdout,bytes) else(e.stdout or ""),stderr=e.stderr.decode() if isinstance(e.stderr,bytes) else(e.stderr or ""))
 record["elapsed_seconds"]=time.monotonic()-start
 record["unit_after"]=manager(unit,env)
 if record["exit_code"]==0:
  obs=json.loads(record["stdout"])
  need(obs["unit"]==unit and obs["nice"]==0,"actual unit and nice")
  record["observation"]=obs
 report["records"].append(record)
 put(out/(mode+".RESULT.json"),record)
 if mode=="weight100":
  need(record["exit_code"]==0 and not record["timed_out"],"weight probe terminated")
  obs=record["observation"];own=obs["chain"][0]["files"]
  need(own["cpu.max"]["exists"] and own["cpu.max"]["text"].strip().split()[0]=="max","actual own unbounded cpu.max")
  need(own["cpu.weight"]["exists"] and own["cpu.weight"]["text"].strip()=="100","actual default cpu weight")
  need(own["memory.max"]["exists"] and own["memory.max"]["text"].strip()=="2147483648","actual original memory cap")
  props=dict(x.split("=",1) for x in obs["systemctl"]["stdout"].splitlines())
  need(props["CPUWeight"]=="100" and props["CPUQuotaPerSecUSec"]=="infinity" and props["MemoryMax"]=="2147483648" and props["RuntimeMaxUSec"]=="3min" and props["Nice"]=="0","actual original properties")
  for ancestor in obs["chain"]:
   c=ancestor["files"]["cpu.max"]
   need(not c["exists"] or c["text"].strip().split()[0]=="max","all actual ancestors have no CPU quota")
report["status"]="PASS_ACTUAL_CPU_WEIGHT_DEFAULT_ENABLES_CONTROLLER_WITH_ORIGINAL_SOURCE_LIMITS"
row=put(out/"REPORT.json",report)
fd=os.open(out,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
print(json.dumps(dict(status=report["status"],report=row),sort_keys=True),flush=True)
