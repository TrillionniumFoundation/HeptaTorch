#!/usr/bin/env python3
"""Fixed whole-input and same-CI prerequisite checks; no HIA application is executed."""
import ast,hashlib,json,os,pwd,re,resource,stat,subprocess,sys,time,types,zlib
from pathlib import Path,PurePosixPath
PREFIX="tools/current_runtime/currentaf72_native22_once_v1"
SOURCE={"bytes":15869210,"sha256":"8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd"}
NATIVE={"bytes":16445440,"sha256":"663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057"}
CAPS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def ident(r):return {k:r[k]for k in ("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 def bad(x):raise ValueError("nonfinite JSON "+x)
 return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def clean(p):
 p=Path(os.path.abspath(p));need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def read(p,expected=None):
 p=clean(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one ordinary file")
  chunks=[]
  while True:
   b=os.read(fd,65536)
   if not b:break
   chunks.append(b)
  b=b"".join(chunks);z=os.fstat(fd)
  need(fields(a)==fields(z)==fields(p.lstat())and len(b)==a.st_size,"whole stable physical EOF")
  if expected is not None:
   need(pin(b)==ident(expected),"whole fixed input "+str(p))
   if "git_blob_sha"in expected:need(git(b)==expected["git_blob_sha"],"whole fixed Git body")
  return b,{"path":str(p),**pin(b),"git_blob_sha":git(b),"physical_fields":fields(a)}
 finally:os.close(fd)
def put(p,b):
 p=clean(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete output write");f.flush();os.fsync(f.fileno())
 raw,row=read(p);need(raw==b,"complete output readback");return row
def dump(p,x):return put(p,enc(x))
def same(row):
 now=read(Path(row["path"]),row)[1];need(set(row)<=set(now)|{"commit","commit_path"}and all(row[k]==v for k,v in now.items()),"all physical bytes and identity unchanged")
def committed(repo,head,relative,expected=None):
 rel=PurePosixPath(relative);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==relative,"contained committed input")
 need(re.fullmatch("[0-9a-f]{40}",head)is not None,"exact head")
 raw,row=read(repo.joinpath(*rel.parts),expected)
 r=subprocess.run(["/usr/bin/git","--no-replace-objects","-C",str(repo),"cat-file","blob",head+":"+relative],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
 need(r.returncode==0 and not r.stderr and r.stdout==raw,"whole original committed body "+relative)
 row["commit"]=head;row["commit_path"]=relative
 return raw,row
def module(name,path,expected=None):
 b,row=read(path,expected);ast.parse(b,filename=str(path));m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(b,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m,row
def events(text):return {k:int(v)for k,v in(line.split()for line in text.splitlines())}
def observed_group(unit,memory,wall,cpu,nice):
 need(re.fullmatch("heptatorch-af72-(?:source-prepare|native22-prepare)-[0-9]+-[0-9]+",unit)is not None,"one fixed preparation service")
 cg=Path("/proc/self/cgroup").read_text();rows=[x[3:]for x in cg.splitlines()if x.startswith("0::")]
 need(len(rows)==1 and rows[0].startswith("/")and ".."not in Path(rows[0]).parts,"one actual cgroup")
 group=Path("/sys/fs/cgroup")/rows[0].lstrip("/");s=group.stat()
 names=("MemoryMax","RuntimeMaxUSec","Nice","KillMode","User","ControlGroup","ExecMainPID","CPUQuotaPerSecUSec","LimitCPU","LimitCPUSoft")
 cmd=["/usr/bin/systemctl","show",unit]+["--property="+x for x in names]
 r=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
 need(r.returncode==0 and not r.stderr,"whole actual preparation service properties")
 props=dict(line.split("=",1)for line in r.stdout.decode().splitlines());need(set(props)==set(names),"all actual service properties")
 need(props["MemoryMax"]==str(memory)and props["RuntimeMaxUSec"]in (str(wall)+"s","3min")and wall==180 and props["Nice"]==str(nice)and props["KillMode"]=="control-group"and props["ControlGroup"]==rows[0]and props["ExecMainPID"]==str(os.getpid())and props["User"]in(str(os.geteuid()),pwd.getpwuid(os.geteuid()).pw_name)and props["CPUQuotaPerSecUSec"]=="infinity"and props["LimitCPU"]==props["LimitCPUSoft"]==str(cpu),"original preparation limits and owner")
 need(resource.getrlimit(resource.RLIMIT_CPU)==(cpu,cpu)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)and os.getpriority(os.PRIO_PROCESS,0)==nice,"actual original CPU address-space and nice")
 row={"unit":unit,"pid":os.getpid(),"cgroup":rows[0],"proc_cgroup":cg,"path":str(group),"dev":s.st_dev,"ino":s.st_ino,"properties":props,"systemctl_argv":cmd,"systemctl_stdout":r.stdout.decode(),"systemctl_stderr":r.stderr.decode(),"RLIMIT_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"RLIMIT_AS":list(resource.getrlimit(resource.RLIMIT_AS)),"nice":nice}
 for k in("memory.max","memory.current","memory.peak","memory.events","cpu.max","cpu.stat","cgroup.procs","cgroup.events"):row[k]=(group/k).read_text()
 need(row["memory.max"].strip()==str(memory)and row["cpu.max"].split()[0]=="max"and {int(x)for x in row["cgroup.procs"].split()}=={os.getpid()}and not any(x.is_dir()for x in group.iterdir()),"dedicated original preparation resources and no descendants")
 return row
def same_preparation(before,after):
 for k in("unit","pid","cgroup","proc_cgroup","path","dev","ino","properties","RLIMIT_CPU","RLIMIT_AS","nice","memory.max","cpu.max"):need(before[k]==after[k],"unchanged original preparation resources "+k)
 need(events(after["memory.events"])==events(before["memory.events"]),"all original memory event counters unchanged")
 usage=events(after["cpu.stat"])["usage_usec"]-events(before["cpu.stat"])["usage_usec"]
 need(0<=usage<=120000000,"observed aggregate preparation CPU does not exceed original120s")
 return usage
def admit_ci(args,R,watched):
 def bind(path,expected=None):
  raw,row=read(path,expected);key=str(clean(path))
  need(key not in watched or watched[key]==row,"one physical prerequisite identity");watched[key]=row;return raw
 suffix=args.suffix;need(re.fullmatch("[0-9]+-[0-9]+",suffix)is not None,"one new CI run and attempt")
 outer={};statuses={"source":"PASS_COMPLETE110_SOURCE_ONLY","toolchain":"PASS_NEW_EXACT_TOOLCHAIN_BUILD","native":"PASS_INDEPENDENT_NATIVE_BUILD_ONLY","machine":"PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY"}
 for stage,wanted in statuses.items():
  d=parse(bind(args.ci_root/stage/"REPORT.json"));lim=d["limits"];process=d["process"]
  need(d["schema"]=="heptatorch.current110.independent-ci-stage.v1"and d["head"]==args.head and d["stage"]==stage and d["status"]==wanted and d["all_watched_inputs_unchanged"]is True,"same-head actual original prerequisite")
  need(lim["service"]=="heptatorch-current110-"+stage+"-"+suffix and lim["runtime_max_seconds"]==600 and lim["aggregate_memory_max_bytes"]==4294967296 and lim["nice"]==(0 if stage in("source","native")else 19)and lim["service_CPU_quota"]is None,"same-run all original stage limits")
  need(process["exit_code"]==0 and process["child_reaped"]and process["stdout_EOF"]and process["stderr_EOF"]and process["all_child_processes_terminated"]and process["stderr"]["bytes"]==0 and process["elapsed_seconds"]<=600,"all four original actual terminals")
  for role in("stdout","stderr"):
   row=process[role];need(Path(row["path"]).is_relative_to(args.ci_root/stage),"same-stage entire stream");bind(Path(row["path"]),row)
  b,a=events(lim["memory_events_before"]),events(d["memory_events_after"])
  need(all(a[k]==b[k]for k in("oom","oom_kill","oom_group_kill")),"all prerequisites without aggregate OOM")
  outer[stage]=d
 source=outer["source"]["source_result"];need(source["source_files"]==110 and source["all_inputs_unchanged"]and source["source"]["source_sha256"]==SOURCE["sha256"],"whole exact8b83 source")
 need({k:source["source"][k]for k in("functions","complete_core_bodies_matched","blocks","instructions","units_planned")}=={"functions":4540,"complete_core_bodies_matched":4540,"blocks":44506,"instructions":210363,"units_planned":64},"exact new4540 population")
 nr=bind(args.ci_root/"native/result/REPORT.json");mr=bind(args.ci_root/"machine/result/REPORT.json");native=parse(nr);machine=parse(mr)
 need(native==outer["native"]["native_result"]and machine==outer["machine"]["machine_result"],"all actual inner and outer joins")
 cold=args.ci_root/"native/result/cold";binary=cold/"heptatorch"
 need(native["status"]=="PASS_CI_FRESH_ORIGINAL65_BUILD"and len(native["children"])==65 and native["all65_children_completed"]and native["all65_products_fully_read"],"all65 new actual native processes")
 need(native["native"]=={"path":str(binary),**NATIVE}and machine["native"]==native["native"],"this exact complete8b83 image")
 bind(binary,NATIVE);bind(cold/"runtime.hepta",SOURCE)
 build=parse(bind(cold/"build.json",native["build"]))
 need(build["native_sha256"]==NATIVE["sha256"]and build["native_bytes"]==NATIVE["bytes"]and build["source_sha256"]==SOURCE["sha256"]and len(build["units"])==64 and len(build["processes"])==65 and build["objects_reused"]is False and build["limits"]==CAPS,"same complete actual cold build")
 for p in build["processes"]:need(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 and p["elapsed_seconds"]<=120 and not p.get("timed_out",False),"all original65 terminals and120-second bounds")
 for u in build["units"]:
  name=u["name"];need(re.fullmatch("[A-Za-z0-9_]+",name)is not None,"exact object basename")
  bind(cold/(name+".o"),{"bytes":u["object_bytes"],"sha256":u["object_sha256"]})
 proof=R.complete_machine_result(machine,native,args.ci_root/"machine",lambda p,expected=None:bind(p,{"bytes":expected[0],"sha256":expected[1]}if expected is not None else None))
 need(proof==outer["machine"]["machine_proof_readback"]and machine["imported_call_occurrences"]==26770 and machine["stack"]["required_stack_bytes"]==470272 and machine["original_limits"]==CAPS,"whole original machine proof and current bounded stack")
 for row in watched.values():same(row)
 return {"outer":outer,"native":native,"machine":machine,"native_report":watched[str(args.ci_root/"native/result/REPORT.json")],"machine_report":watched[str(args.ci_root/"machine/result/REPORT.json")],"proof_summary":proof,"binary":str(binary),"source":str(cold/"runtime.hepta"),"all_original14_caps":CAPS,"historical_H_state_changed":False,"application_executed_by_admission":False}
