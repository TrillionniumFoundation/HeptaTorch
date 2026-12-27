"""Refuse to start a stage unless its actual cgroup and systemd limits match."""
import hashlib,json,os,pathlib,re,subprocess,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def seconds(text):
 units={"us":0.000001,"ms":0.001,"s":1,"min":60,"h":3600,"d":86400}
 parts=re.findall(r"([0-9]+(?:\.[0-9]+)?)(us|ms|min|s|h|d)",text)
 assert parts and "".join(n+u for n,u in parts)==text.replace(" ","")
 return sum(float(n)*units[u]for n,u in parts)
def main():
 request=pathlib.Path(sys.argv[1]);output=pathlib.Path(sys.argv[2]);q=json.loads(request.read_bytes())
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 assert pathlib.Path.cwd()==pathlib.Path(q["cwd"])and os.getuid()==q["uid"]and os.getgid()==q["gid"]
 rows=[x.split(":",2)for x in pathlib.Path("/proc/self/cgroup").read_text().splitlines()]
 groups=[p for h,c,p in rows if h=="0"and c==""]
 assert len(groups)==1,"unified cgroup v2 required"
 group=groups[0];root=pathlib.Path("/sys/fs/cgroup")/group.lstrip("/")
 memory=(root/"memory.max").read_text().strip();assert memory==str(q["memory_max_bytes"]),"actual memory.max mismatch"
 props=subprocess.run(["/usr/bin/systemctl","show",q["unit"],"--property=RuntimeMaxUSec,MemoryMax,ControlGroup,Nice,CPUQuotaPerSecUSec"],capture_output=True,check=True)
 assert not props.stderr
 p=dict(line.split("=",1)for line in props.stdout.decode().splitlines()if"="in line)
 assert p["ControlGroup"]==group and p["MemoryMax"]==memory and p["Nice"]=="0"and p["CPUQuotaPerSecUSec"]=="infinity"
 duration=seconds(p["RuntimeMaxUSec"]);assert duration==q["timeout_seconds"],"actual wall deadline mismatch"
 fact=dict(schema="github-actions.observed-cgroup.r47.v1",unit=q["unit"],cwd=str(pathlib.Path.cwd()),actual_command=q["command"],
 request=pin(request.read_bytes()),memory_max=memory,memory_max_file=str(root/"memory.max"),runtime_max_seconds=duration,systemd_properties=p,
 cgroup_path=group,uid=os.getuid(),gid=os.getgid(),pid=os.getpid(),new_CI_execution=True)
 b=(json.dumps(fact,sort_keys=True,indent=2)+"\n").encode()
 with output.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert output.read_bytes()==b
 os.execve(q["command"][0],q["command"],q["env"])
if __name__=="__main__":main()
