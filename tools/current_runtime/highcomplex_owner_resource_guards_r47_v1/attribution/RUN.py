"""Record one unchanged41-body complete construction with diagnostic HIA accounting; no full196 or native dispatch."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
A=Path("/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1")
out=A/"owner41-hia-profile-actual-v1";out.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(name,b):
 b=b if isinstance(b,bytes)else(json.dumps(b,sort_keys=True,indent=2)+"\n").encode();p=out/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
command=["/usr/bin/python3","-I","-S","-B",str(A/"OWNER41_HIA_PROFILE.py"),str(A/"OWNER41_HIA_PROFILE_INPUTS.json"),"731fca31247cddf8fd6820cec5d1cc5d26d3cb6bd1d14955e2109ece7ce080ff"]
inputs={n:dict(path=str(A/n),**pin((A/n).read_bytes()))for n in("OWNER41_HIA_PROFILE.py","OWNER41_HIA_PROFILE_INPUTS.json")}
assert inputs["OWNER41_HIA_PROFILE.py"]["sha256"]=="5649a3208812ae1aa0e3d3c85cf541362b77f9aee3f57cff1c7ca261635eff08"
assert inputs["OWNER41_HIA_PROFILE_INPUTS.json"]["sha256"]=="731fca31247cddf8fd6820cec5d1cc5d26d3cb6bd1d14955e2109ece7ce080ff"
env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}
q=dict(host="desktop",command=command,cwd=str(A),environment=env,inputs=inputs,child_POSIX_limits=dict(cpu_seconds=60,address_space_bytes=2147483648,alarm_seconds=60),outer_wait_seconds=65,full_Owner_model=False,SOURCE=False,native=False)
qp=put("REQUEST.json",q);start=time.monotonic();timed_out=False
p=subprocess.Popen(command,cwd=A,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
try:stdout,stderr=p.communicate(timeout=65)
except subprocess.TimeoutExpired:
 timed_out=True;p.kill();stdout,stderr=p.communicate()
elapsed=time.monotonic()-start
r=dict(schema="r47.highcomplex41.hia-profile-subprocess-actual.v1",host="desktop",request=qp,pid=p.pid,exit_code=p.returncode,elapsed_seconds=elapsed,outer_timeout=timed_out,stdout=put("stdout.log",stdout),stderr=put("stderr.log",stderr),all_inputs_unchanged=all(pin((A/n).read_bytes())=={k:e[k]for k in("bytes","sha256")}for n,e in inputs.items()),full_Owner_model_executed=False,SOURCE_executed=False,native_executed=False)
rp=put("ACTUAL.json",r)
print(json.dumps(dict(actual=rp,exit_code=p.returncode,elapsed_seconds=elapsed,outer_timeout=timed_out,stdout_bytes=len(stdout),stderr_bytes=len(stderr)),sort_keys=True),flush=True)
raise SystemExit(0 if p.returncode==0 and not timed_out and r["all_inputs_unchanged"]else 1)
