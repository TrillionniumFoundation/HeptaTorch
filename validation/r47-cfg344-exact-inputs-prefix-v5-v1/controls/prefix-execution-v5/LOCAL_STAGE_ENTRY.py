"""Observe the complete original344 dependency prefix under its original resource budget."""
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
 need(q["schema"]=="r47.cfg344.complete-prefix-request.v1" and q["new_local_execution"] is True,"new local request")
 need(Path.cwd()==Path(q["cwd"]) and os.getuid()==q["uid"] and os.getgid()==q["gid"],"actual cwd and account")
 need(q["command"][:4]==["/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12","-I","-S","-B"],"exact original prefix interpreter flags")
 need(pin(read(q["command"][0]))=={"bytes":31062600,"sha256":"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"},"original same-byte reference interpreter")
 need(pin(read(q["command"][4]))==q["source_script"],"complete original source CLI")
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
 fact=dict(schema="r47.cfg344.complete-prefix-observed-cgroup.v1",unit=q["unit"],request=pin(raw),cwd=str(Path.cwd()),
  actual_command=q["command"],memory_max=memory,memory_max_file=str(root/"memory.max"),runtime_max_seconds=duration,
  systemd_query=argv,systemd_query_stdout=props.stdout.decode(),systemd_properties=p,ancestor_cgroups=ancestors,
  cgroup_path=group,uid=os.getuid(),gid=os.getgid(),pid=os.getpid(),boot_id=Path("/proc/sys/kernel/random/boot_id").read_text().strip(),
  python=sys.version,flags=str(sys.flags),observed_time_ns=time.time_ns(),new_local_execution=True,GitHub_execution=False,old_H_job_replayed=False)
 b=(json.dumps(fact,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with output.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(output)==b,"complete observed limits readback")
 os.execve(q["command"][0],q["command"],q["env"])
if __name__=="__main__":main()
