import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
C=json.loads(read(q["controls"]["path"],q["controls"]));assert C["status"]=="PASS_FROZEN_CONTROLS"and C["case_count"]==208
for x in C["files"].values():read(x["path"],x)
S=json.loads(read(q["source"]["path"],q["source"]));assert S["functions"]==4211 and S["unit_count"]==52 and S["external_calls_after"]==22154
tree(S["candidate"],S["after"]);tree(S["client14"],S["client_after"]);assert len(S["after"])==70 and len(S["client_after"])==14
M=json.loads(read(q["client_proof"]["path"],q["client_proof"]));assert M["status"]=="PASS_COMPLETE_CLIENT14_SOURCE_MERGE"and M["component_proofs"]["hardsigmoid"]==q["source"]and M["native"]==q["native"]
tree(M["client14"],M["after"]);assert len(M["after"])==14 and M["complete_parent_inverse"]and M["all_three_complete_component_deltas_commute"]
for path,e in M["input_snapshot"].items():read(path,e);assert watch[path]["physical"]==e["physical"]

cold=json.loads(read(q["cold"]["path"],q["cold"]));assert cold["status"]=="PASS_NATIVE_BUILD_ONLY"and cold["source"]==q["source"]and cold["processes"]==53 and cold["external_calls"]==22154
for x in cold["products"].values():read(x["path"],x)
I=json.loads(read(cold["inputs_after"]["path"],cold["inputs_after"]))
for path,e in I.items():read(path,e);assert watch[path]["physical"]==e["physical"]
read(q["native"]["path"],q["native"]);read(q["python"]["path"],q["python"])
pa=C["files"]["plan"];pr=C["files"]["worker"];inputs=read(pa["path"],pa);backend=q["backend"];argv=[q["python"]["path"],"-I","-B"]
if backend=="native":argv.append("-S")
argv +=[pr["path"],"--backend",backend,"--output",str(O/"actual"),"--image",q["native"]["path"],"--client",M["client14"],"--expected",q["native"]["sha256"]]
env={"PATH":"","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","PYTHONDONTWRITEBYTECODE":"1"}
p=subprocess.run(argv,input=inputs,capture_output=True,env=env,timeout=330);proc=put(O/"PROCESS.json",enc(dict(argv=argv,env=env,exit_code=p.returncode,stdout=put(O/"stdout.bin",p.stdout),stderr=put(O/"stderr.bin",p.stderr),stdout_EOF=True,stderr_EOF=True)))
actual=O/"actual"/"REPORT.json";b=read(actual);R=json.loads(b);assert p.returncode==0 and not p.stderr and len(R["cases"])==R["observed"]==208,p.stderr.decode(errors="replace")
if backend=="torch":
 assert R["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"and R["threads"]==1 and R["torch_cpu"]=="AVX512"
 assert all(x["outcome"]["kind"]=="observed"for x in R["cases"]),"every reference reaches public hardswish inplace"
else:assert R["native_sessions"]==208 and all(x["ownership"]["only_descriptor_pages_remain"]and x["replay"]["all_wire_bytes_equal"]for x in R["cases"])
comparison=None
if q.get("reference"):
 rb=read(q["reference"]["path"],q["reference"]);comp=C["files"]["compare"];ca=[q["python"]["path"],"-I","-B","-S",comp["path"],"--reference",q["reference"]["path"],"--actual",str(actual),"--plan",pa["path"],"--output",str(O/"COMPARISON.json")]
 cp=subprocess.run(ca,capture_output=True,env={"PATH":""},timeout=30);put(O/"COMPARISON_PROCESS.json",enc(dict(argv=ca,exit_code=cp.returncode,stdout=put(O/"comparison.stdout.bin",cp.stdout),stderr=put(O/"comparison.stderr.bin",cp.stderr))))
 cb=read(O/"COMPARISON.json");cr=json.loads(cb);assert cp.returncode in(0,1)and not cp.stderr and cr["count"]==208;comparison=dict(path=str(O/"COMPARISON.json"),**pin(cb),passed=cr["passed"],count=208,status=cr["status"])
finish_watch();rep=dict(status="PASS_OBSERVATION_AND_BINDING",active_client14=M["client14"],client_proof=q["client_proof"],backend=backend,controls=q["controls"],source=q["source"],cold=q["cold"],native=q["native"],actual=dict(path=str(actual),**pin(b)),comparison=comparison,process=proc,inputs=put(O/"ALL_INPUTS.json",enc(watch)),all70_source14_client53_cold_products_bound=True,original_reference_CPU_unchanged=True,source_modified=False,runtime_qualified=False,full_pytorch_rewrite_complete=False);rp=put(O/"REPORT.json",enc(rep));print(json.dumps(dict(report=rp,status=rep["status"],actual=rep["actual"],comparison=comparison),sort_keys=True),flush=True)
