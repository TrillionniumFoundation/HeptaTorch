import json,os,pathlib,signal,subprocess,sys
signal.alarm(12)
unit=sys.argv[1]
rows=[x.split(":",2) for x in pathlib.Path("/proc/self/cgroup").read_text().splitlines()]
assert len(rows)==1 and rows[0][:2]==["0",""]
root=pathlib.Path("/sys/fs/cgroup")
own=root/rows[0][2].lstrip("/")
assert own.name==unit
chain=[]
for p in (own,*own.parents):
 if p!=root and root not in p.parents:break
 files={}
 for name in ("cpu.max","cpu.weight","memory.max","cgroup.controllers","cgroup.subtree_control"):
  q=p/name
  try:files[name]={"exists":True,"text":q.read_text()}
  except FileNotFoundError:files[name]={"exists":False}
 chain.append({"path":str(p),"files":files})
 if p==root:break
props=["Id","MemoryMax","RuntimeMaxUSec","Nice","CPUQuotaPerSecUSec","CPUWeight","CPUAccounting","ControlGroup"]
argv=["/usr/bin/systemctl","--user","show",unit,"--property="+",".join(props)]
q=subprocess.run(argv,capture_output=True,text=True,timeout=5,check=False)
assert q.returncode==0
print(json.dumps({"schema":"r54.c8fd.actual-cpu-controller-observation.v1","unit":unit,"cgroup":rows[0][2],"chain":chain,"nice":os.getpriority(os.PRIO_PROCESS,0),"systemctl":{"argv":argv,"exit_code":q.returncode,"stdout":q.stdout,"stderr":q.stderr}},sort_keys=True),flush=True)
