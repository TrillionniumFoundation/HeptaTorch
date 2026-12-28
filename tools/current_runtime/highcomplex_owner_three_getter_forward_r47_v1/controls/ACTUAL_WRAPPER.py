"""Record exact three-forwarder boundaries and one fresh complete original construction per source; no full196 or native dispatch."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
A=Path("/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1")
out=A/"three-getter-forward-actual-v1";out.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(name,b):
 b=b if isinstance(b,bytes)else(json.dumps(b,sort_keys=True,indent=2)+"\n").encode();p=out/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
command=["/usr/bin/python3","-I","-S","-B",str(A/"RUN_GETTER3_FORWARD_BOUNDARY.py")]
inputs={n:dict(path=str(A/n),**pin((A/n).read_bytes()))for n in("RUN_GETTER3_FORWARD_BOUNDARY.py","GETTER3_FORWARD_INPUTS.json","GETTER3_FORWARD_CONTROLLER_INVERSE.json")}
assert inputs["RUN_GETTER3_FORWARD_BOUNDARY.py"]["sha256"]=="8ab930e051abaa482aaa18777982a597c08931815496fca2a4d833ef32f1b657"
assert inputs["GETTER3_FORWARD_INPUTS.json"]["sha256"]=="cf419f76eb4e05594b12ad8b7c6d437f51da1f0656d91d8dccf3e29e57e7f05a"
assert inputs["GETTER3_FORWARD_CONTROLLER_INVERSE.json"]["sha256"]=="0e00b9e4f7a48b9ca80283e4b6ba1f147391d3da9b70559c3ce77b1fed8da5ac"
env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}
q=dict(host="desktop",command=command,cwd=str(A),environment=env,inputs=inputs,child_POSIX_limits=dict(cpu_seconds=60,address_space_bytes=2147483648,alarm_seconds=60),outer_wait_seconds=65,full_Owner_model=False,SOURCE=False,native=False)
qp=put("REQUEST.json",q);start=time.monotonic();timed_out=False
p=subprocess.Popen(command,cwd=A,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
try:stdout,stderr=p.communicate(timeout=65)
except subprocess.TimeoutExpired:
 timed_out=True;p.kill();stdout,stderr=p.communicate()
elapsed=time.monotonic()-start
r=dict(schema="r47.highcomplex196.complete-construction-profile-subprocess-actual.v1",host="desktop",request=qp,pid=p.pid,exit_code=p.returncode,elapsed_seconds=elapsed,outer_timeout=timed_out,stdout=put("stdout.log",stdout),stderr=put("stderr.log",stderr),all_inputs_unchanged=all(pin((A/n).read_bytes())=={k:e[k]for k in("bytes","sha256")}for n,e in inputs.items()),full_Owner_model_executed=False,SOURCE_executed=False,native_executed=False)
rp=put("ACTUAL.json",r)
print(json.dumps(dict(actual=rp,exit_code=p.returncode,elapsed_seconds=elapsed,outer_timeout=timed_out,stdout_bytes=len(stdout),stderr_bytes=len(stderr)),sort_keys=True),flush=True)
raise SystemExit(0 if p.returncode==0 and not timed_out and r["all_inputs_unchanged"]else 1)
