"""Observe one new cold/native318 task before its exact original command; no historical job replay."""
import hashlib,json,os,pathlib,re,stat,subprocess,sys,time
from pathlib import Path
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);need(p.is_absolute() and not any(x.is_symlink() for x in(p,*p.parents)),"absolute ordinary file")
 with p.open("rb") as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link input");raw=f.read();b=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(b,k)==getattr(c,k) for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete read");return raw
def seconds(text):
 units={"us":0.000001,"ms":0.001,"s":1,"min":60,"h":3600,"d":86400}
 parts=re.findall(r"([0-9]+(?:\.[0-9]+)?)(us|ms|min|s|h|d)",text)
 need(parts and "".join(n+u for n,u in parts)==text.replace(" ",""),"complete systemd duration")
 return sum(float(n)*units[u] for n,u in parts)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated Python without optimization")
 need(len(sys.argv)==3,"request and observation paths")
 request=Path(sys.argv[1]);output=Path(sys.argv[2]);raw=read(request);q=json.loads(raw)
 need(q["schema"]=="r47.original318.local-task-request.v1" and q["new_local_execution"]is True,"new explicit local task")
 kind=q["task_kind"];need(kind=="diagnostic128","dedicated frozen original128 CPU diagnostic task adapter")
 timeout,memory={"cold":(600,4294967296),"native318":(1200,4294967296),"native16":(1200,4294967296),"native3043":(1200,4294967296),"native196":(1200,4294967296),"native344":(1200,4294967296),"diagnostic128":(1200,4294967296)}[kind]
 need(q["timeout_seconds"]==timeout and q["memory_max_bytes"]==memory,"unchanged original budgets")
 need(Path.cwd()==Path(q["cwd"]) and os.getuid()==q["uid"] and os.getgid()==q["gid"],"actual cwd and account")
 launch_raw=read(q["original_launch"]["path"]);need(pin(launch_raw)=={k:q["original_launch"][k]for k in("bytes","sha256")},"whole original launch")
 original=json.loads(launch_raw);command=q["command"]
 need(command==[original["executable"],*original["args"]]and command[1:4]==["-I","-S","-B"],"exact original interpreter and argv")
 need(q["cwd"]==original["cwd"]and q["env"]==original["env"],"exact original working directory and environment")
 need(original["timeout_seconds"]==timeout and original["memory_max_bytes"]==memory and original.get("nice",0)==0 and original.get("cpu_quota_percent")is None,"original resource declaration")
 need(q["env"]==({}if kind=="cold"else{"PYTHONHASHSEED":"0"}),"original task environment")
 interpreter=Path(command[0]).resolve(strict=True)
 need(str(interpreter)==q["interpreter"]["path"]and q["interpreter_invocation_path"]==command[0],"explicit interpreter resolution")
 need(pin(read(interpreter))=={k:q["interpreter"][k]for k in("bytes","sha256")}and os.access(command[0],os.X_OK),"complete executable identity")
 controller=read(q["controller"]["path"]);need(pin(controller)=={k:q["controller"][k]for k in("bytes","sha256")},"whole controller identity")
 if kind=="cold":
  need(q["execution_mode"]=="code"and len(command)==6 and command[4]=="-c"and command[5].encode()==controller,"original cold sys.orig_argv final complete source")
 elif kind=="native318":
  need(q["execution_mode"]=="script"and len(command)==5 and command[4]==q["controller"]["path"],"original318 exact script")
  need(pin(controller)=={"bytes":24677,"sha256":"c1090e9bbd6ceb281bef409b30e5d5fa3927d189a056c6a829874542b8c4edf6"},"frozen original318 derived controller")
 else:
  need(q["execution_mode"]=="script"and len(command)==5 and command[4]==q["controller"]["path"],"explicit original16 or original3043 script")
  need(pin(controller)=={"diagnostic128":{"bytes":39797,"sha256":"743afa7e2224e1019ba7d80cf3dca4266285ad60b616556248d67f3bf73682fd"},"native16":{"bytes":26798,"sha256":"db4f5842d961099aa8d923303cbc01aca61f76fd51d61ff57c124e841b5b707e"},"native3043":{"bytes":29175,"sha256":"f5cdbcf4ecde73794819f3201b6b8128cfa572976faac07c5553c8350f37bb7f"},"native196":{"bytes":26367,"sha256":"1b404250e4dee7d0a144ac5dd87601d95e27bea71f8ccedde12a3c028727dd62"},"native344":{"bytes":27999,"sha256":"10e19bc2938e4c6b0e7bd0a7705cb381afd5677881f8bdd65e84eef6e2aba0d7"}}[kind],"fixed complete original16 or original3043 derived controller")
  need(pin(read(interpreter))=={"bytes":31062600,"sha256":"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"},"unchanged native interpreter byte identity")
 stdin=read(q["stdin"]["path"]);need(pin(stdin)=={k:q["stdin"][k]for k in("bytes","sha256")}and stdin==original["stdin"].encode(),"all original stdin bytes")
 with open(q["stdin"]["path"],"rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"original stdin ordinary file")
  need(f.read()==stdin,"second exact stdin read");b=os.fstat(f.fileno())
  need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stdin stable before delivery")
  f.seek(0);os.dup2(f.fileno(),0,inheritable=True)
 stdin_stat=os.fstat(0)
 need(stdin_stat.st_dev==a.st_dev and stdin_stat.st_ino==a.st_ino and os.lseek(0,0,os.SEEK_CUR)==0,"verified original stdin installed at fd0")
 rows=[x.split(":",2) for x in Path("/proc/self/cgroup").read_text().splitlines()]
 groups=[p for h,c,p in rows if h=="0" and c==""]
 need(len(groups)==1,"unified cgroup v2")
 group=groups[0];root=Path("/sys/fs/cgroup")/group.lstrip("/")
 memory=(root/"memory.max").read_text().strip();need(memory==str(q["memory_max_bytes"]),"actual memory.max")
 argv=["/usr/bin/systemctl","--user","show",q["unit"],"--property=RuntimeMaxUSec,MemoryMax,ControlGroup,Nice,CPUQuotaPerSecUSec,MainPID,ExecStart,LoadState"]
 props=subprocess.run(argv,capture_output=True,check=True,timeout=10)
 need(not props.stderr,"systemd properties stderr")
 p=dict(line.split("=",1) for line in props.stdout.decode().splitlines() if "=" in line)
 need(p["LoadState"]=="loaded" and p["ControlGroup"]==group and p["MemoryMax"]==memory,"actual service cgroup")
 need(p["Nice"]=="0" and p["CPUQuotaPerSecUSec"]=="infinity" and int(p["MainPID"])==os.getpid(),"actual main process and original CPU policy")
 duration=seconds(p["RuntimeMaxUSec"]);need(duration==q["timeout_seconds"],"actual service wall deadline")
 ancestors=[];cursor=root
 while cursor!=Path("/sys/fs/cgroup").parent:
  row={"path":str(cursor)}
  for name in("memory.max","cpu.max"):
   f=cursor/name
   if f.is_file():row[name]=f.read_text().strip()
  ancestors.append(row)
  if cursor==Path("/sys/fs/cgroup"):break
  cursor=cursor.parent
 finite=[int(r["memory.max"]) for r in ancestors if r.get("memory.max","max")!="max"]
 need(finite and min(finite)==q["memory_max_bytes"],"effective memory cap equals requested original cap")
 fact=dict(schema="r47.original318.local-task-observed-cgroup.v1",task_kind=kind,unit=q["unit"],request=pin(raw),cwd=str(Path.cwd()),
  original_launch=q["original_launch"],controller=q["controller"],resolved_interpreter=q["interpreter"],interpreter_invocation_path=command[0],
  stdin=q["stdin"],stdin_bytes=len(stdin),stdin_delivery="verified-original-regular-file-fd0",
  stdin_physical={"device":stdin_stat.st_dev,"inode":stdin_stat.st_ino,"bytes":stdin_stat.st_size,"nlink":stdin_stat.st_nlink,"offset":0},
  actual_command=q["command"],memory_max=memory,memory_max_file=str(root/"memory.max"),runtime_max_seconds=duration,
  systemd_query=argv,systemd_query_stdout=props.stdout.decode(),systemd_properties=p,ancestor_cgroups=ancestors,
  cgroup_path=group,uid=os.getuid(),gid=os.getgid(),pid=os.getpid(),boot_id=Path("/proc/sys/kernel/random/boot_id").read_text().strip(),
  python=sys.version,flags=str(sys.flags),observed_time_ns=time.time_ns(),new_local_execution=True,GitHub_execution=False,old_H_job_replayed=False)
 b=(json.dumps(fact,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with output.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(output)==b,"complete observed limits readback")
 os.execve(q["command"][0],q["command"],q["env"])
if __name__=="__main__":main()
