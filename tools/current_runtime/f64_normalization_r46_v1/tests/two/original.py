import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in (p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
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

import concurrent.futures
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc(q));B=json.loads(read(q["binding"]["path"],q["binding"]));bounds=json.loads(read(B["all_bound_inputs"]["path"],B["all_bound_inputs"]))
for p,e in bounds.items():read(p,e);assert watch[p]["physical"]==e["physical"]
Q=json.loads(read(q["original_request"]["path"],q["original_request"]));R=json.loads(read(q["original_report"]["path"],q["original_report"]));assert R["passed"]==33 and R["failed"]==2 and len(Q["cases"])==35
ids={r["id"]for r in R["comparison"]if not r["candidate_matches_Torch"]};assert ids=={"complex64-requires-grad-ad","complex128-requires-grad-ad"};cases=[c for c in Q["cases"]if c["id"]in ids];assert len(cases)==2
worker=read(q["worker"]["path"],q["worker"]);assert worker==Q["worker"].encode();wp=put(O/"inputs/worker.py",worker);cp=put(O/"inputs/CASES.json",enc(cases));put(O/"ORIGINAL35.json",enc(Q["cases"]))
for name,e in Q["helpers"].items():
 restored=Path(q["original_request"]["path"]).parent/"inputs"/name;put(O/"inputs"/name,read(restored,e))
put(O/"HELPER_REBINDING.json",enc(dict(original=Q["helpers"],restored_from=str(Path(q["original_request"]["path"]).parent/"inputs"),all_original_helper_bytes_exact=True,old_missing_directories_not_written=True)))
for rel,e in B["client14_pins"].items():read(Path(B["client14_directory"])/rel,e)
native=B["native"];read(native["path"],native)
torch_source=Path("/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/lib/python3.12/site-packages/torch")
for rel in ("__init__.py","version.py","_C.cpython-312-x86_64-linux-gnu.so","lib/libtorch_cpu.so","lib/libc10.so"):
 p=torch_source/rel;read(p)
for py in (Q["python"],Q["torch_python"]):read(Path(py).resolve())
def run(label):
 argv=[Q["torch_python"]if label=="torch"else Q["python"],"-I","-B"]+([]if label=="torch"else["-S"])+[wp["path"],"--backend",label,"--cases",cp["path"],"--output",str(O/label)]
 if label=="native":argv+=["--client",B["client14_directory"],"--binary",native["path"],"--image",native["sha256"]]
 start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=240,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"});v=dict(argv=argv,exit_code=p.returncode,stdout=put(O/(label+".stdout"),p.stdout),stderr=put(O/(label+".stderr"),p.stderr),stdout_EOF=True,stderr_EOF=True,seconds=time.monotonic()-start);put(O/(label+".PROCESS.json"),enc(v));return v
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:processes=list(pool.map(run,("native","torch")))
nr=json.loads(read(O/"native/REPORT.json"));tr=json.loads(read(O/"torch/REPORT.json"));assert nr["cases"]==tr["cases"]==2 and tr["passed"]==2 and tr["status"]=="PASS";assert [r["case"]for r in nr["results"]]==[r["case"]for r in tr["results"]]==cases
frozen=json.loads(read(Q["frozen_reports"]["torch"]["path"],Q["frozen_reports"]["torch"]));old={r["id"]:r for r in frozen["results"]};rows=[]
for n,t in zip(nr["results"],tr["results"]):
 assert t["observations"]==old[t["id"]]["observations"]and t["lifetime"]["status"]=="PASS"
 good=n["status"]=="PASS"and n["lifetime"]["status"]=="PASS"and n["observations"]==t["observations"]and n.get("replay",{}).get("all_owner_raw_equal")is True
 rows.append(dict(id=n["id"],qualified=bool(good),native_error=n.get("error"),native_observations=n["observations"],torch_observations=t["observations"],lifetime=n["lifetime"],replay=n.get("replay")))
finish_watch();passed=sum(r["qualified"]for r in rows);result=dict(schema="heptatorch.complex-original35.two-gap-confirmation.r46.v1",status="PASS_ORIGINAL_COMPLEX_AD_TWO"if passed==2 else"FAILURES_PRESERVED_ORIGINAL_COMPLEX_AD_TWO",cases=2,passed=passed,original35_qualified=False,original_request=q["original_request"],original_report=q["original_report"],worker=q["worker"],all_original_worker_and_two_case_data_unchanged=True,fresh_actual_torch_matches_original_reference=True,binding=q["binding"],native=native,client14=B["client14_pins"],processes=processes,comparison=rows,reports={k:dict(path=str(O/k/"REPORT.json"),**pin(read(O/k/"REPORT.json")))for k in("native","torch")},all_input_bytes_and_nine_fields_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)));rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],passed=passed,report=rp,failures=[{"id":r["id"],"error":r["native_error"],"lifetime":r["lifetime"]["status"],"replay":r["replay"]}for r in rows if not r["qualified"]])),flush=True);raise SystemExit(0 if passed==2 else 1)
