"""Create-only Desktop locator projection of the frozen38-function Owner controls. No model execution."""
import ast,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(120)
A=Path("/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"exact input "+str(p))
 return b
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original Python flags")
PARTS=json.loads("[{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/OWNER_V8_CONTROL_TRANSPORT.000.jsonpart\",\"bytes\":700000,\"sha256\":\"1e5186a06b3c66883229736a3863a6ed29b6817c7388b874d268476df9dae4f9\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/OWNER_V8_CONTROL_TRANSPORT.001.jsonpart\",\"bytes\":700000,\"sha256\":\"50e914192ca864f5713bb13d46661076241a59dcc9553935aac3ad2bc92a3691\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/OWNER_V8_CONTROL_TRANSPORT.002.jsonpart\",\"bytes\":90818,\"sha256\":\"efb96cd6f15559861ed9b09d09311c6acf59752d38b1ef7ca964ed2554e16638\"}]")
TRANSPORT=json.loads("{\"bytes\":1490818,\"sha256\":\"7ffb14c47c9e88ecab65b89f0618c6968c6f875f4b5d6d69cbb8e4902eac7626\"}")
start=time.monotonic();R=dict(schema="r47.highcomplex196.desktop-owner-lexical-preparation.v1",status="STARTING",host="desktop",pid=os.getpid(),started_time_ns=time.time_ns(),resource_limits_actual=dict(cpu=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds_declared=120),model_executed=False,numerical_rerun=False,SOURCE_executed=False,native_executed=False)
try:
 raw=b"".join(read(e["path"],e)for e in PARTS);need(pin(raw)==TRANSPORT,"complete transport");T=json.loads(raw)
 need(T["schema"]=="r47.highcomplex196.desktop-owner-v8-controls-transport.v1","exact transport schema")
 need(set(T["existing"]).isdisjoint(T["embedded"])and set(T["existing"])|set(T["embedded"])==set(T["all_files"]),"complete input partition")
 F={n:read(e["path"],e)for n,e in T["existing"].items()}
 for n,e in T["embedded"].items():
  b=e["whole_utf8"].encode();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete embedded control");F[n]=b
 need(len(F)==T["expected_members"]==52,"complete52 controls")
 for n,b in F.items():need(Path(n).name==n and pin(b)==T["all_files"][n],"safe exact member")
 original=T["original_manifest"];need(pin(original["whole_utf8"].encode())=={k:original[k]for k in("bytes","sha256")}==T["previous_pending_manifest"],"complete prior manifest")
 OM=json.loads(original["whole_utf8"]);need(set(T["original_control_files"])==set(OM["files"])|{"CONTROL_MANIFEST.json"}and len(T["original_control_files"])==51,"complete original51 membership")
 for n,e in OM["files"].items():need(e==T["original_control_files"][n],"complete original control identity")
 changed={"CONTROL_MANIFEST.json","REQUEST_OWNER.json","RUN_MODEL_INPUTS.json"}
 for n,e in T["original_control_files"].items():
  if n not in changed:need(pin(F[n])==e,"all product/model/interpreter/controller/runner bytes unchanged")
 need(set(F)-set(T["original_control_files"])=={"DESKTOP_OWNER_V8_LOCATOR_PROJECTION.json"},"only explicit projection added")
 P=json.loads(F["DESKTOP_OWNER_V8_LOCATOR_PROJECTION.json"]);need(pin(F["DESKTOP_OWNER_V8_LOCATOR_PROJECTION.json"])==T["projection"],"whole locator projection")
 old={};new={}
 for row in P["whole_controls"]:
  n=row["name"];need(n in changed-{"CONTROL_MANIFEST.json"},"only request/config projection")
  for side in("before","after"):need(pin(row[side]["whole_utf8"].encode())=={k:row[side][k]for k in("bytes","sha256")},"whole control endpoint")
  need(row["before"]["sha256"]==T["original_control_files"][n]["sha256"]and row["after"]["whole_utf8"].encode()==F[n],"exact old/new request")
  old[n]=json.loads(row["before"]["whole_utf8"]);new[n]=json.loads(row["after"]["whole_utf8"])
 projected=copy.deepcopy(old)
 def field_apply(objects,row,reverse=False):
  keys=[x.replace("~1","/").replace("~0","~")for x in row["pointer"].split("/")[1:]];p=objects
  for k in keys[:-1]:p=p[int(k)]if isinstance(p,list)else p[k]
  k=int(keys[-1])if isinstance(p,list)else keys[-1];a,b=("after","before")if reverse else("before","after")
  need(p[k]==row[a],"exact scalar locator predecessor");p[k]=row[b]
 for row in P["changed_fields"]:field_apply(projected,row)
 need(projected==new,"only declared fields changed")
 for row in reversed(P["changed_fields"]):field_apply(projected,row,True)
 need(projected==old,"complete path-only inverse")
 q=new["REQUEST_OWNER.json"];cfg=new["RUN_MODEL_INPUTS.json"]
 for k,e in q["inputs"].items():need({x:e[x]for x in("bytes","sha256")}=={x:old["REQUEST_OWNER.json"]["inputs"][k][x]for x in("bytes","sha256")},"all9 input content identities unchanged")
 need(q["timeout_seconds"]==180 and q["memory_max_bytes"]==2147483648 and q["mode"]=="owner"and set(cfg["modes"])=={"owner"},"original Owner limits and mode")
 I=json.loads(F["OWNER_MODEL_LEXICAL_CACHE_INVERSE.json"]);text=I["before"]["whole_utf8"]
 for row in I["exact_edits"]:need(text.count(row["before"])==1,"unique forward control");text=text.replace(row["before"],row["after"],1)
 need(text.encode()==F["OWNER_MODEL.py"]and text==I["after"]["whole_utf8"],"whole cached model forward")
 for row in reversed(I["exact_edits"]):need(text.count(row["after"])==1,"unique reverse control");text=text.replace(row["after"],row["before"],1)
 need(text==I["before"]["whole_utf8"],"whole model reverse")
 need(F["OWNER_MODEL.py"].count(F["LEXICAL_CACHE.py"])==1,"whole explicit lexical helper")
 MF=json.loads(F["CONTROL_MANIFEST.json"]);need(set(MF["files"])==set(F)-{"CONTROL_MANIFEST.json"},"complete52 final manifest")
 for n,e in MF["files"].items():need(pin(F[n])==e,"whole final manifest member")
 for n,b in F.items():
  if n.endswith(".py"):ast.parse(b,filename=n);compile(b,n,"exec")
 out=Path(T["output"]);need(out==A/"controls-lexical-v8"and not out.exists(),"fresh explicit output");out.mkdir(mode=0o700)
 jobs=list(F.items());need(len({str(out/n)for n,b in jobs})==len(jobs),"independent file paths")
 def write(job):
  n,b=job;p=out/n
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(read(p)==b,"whole control write readback");return dict(path=str(p),**pin(b))
 with ThreadPoolExecutor(max_workers=4)as pool:
  futures=[pool.submit(write,j)for j in jobs];outputs=[f.result()for f in futures]
 inputs={k:dict(path=e["path"],**pin(read(e["path"],e)))for k,e in q["inputs"].items()}
 mo=cfg["modes"]["owner"];need(mo["stage"]["timeout_seconds"]==180 and mo["stage"]["memory_max_bytes"]==2147483648,"original stage resources")
 need(mo["stage"]["unit"]=="heptatorch-r47-c188-"+mo["stage"]["name"]+"-followupv2.service","exact original unit convention")
 need(mo["request"]==dict(path=str(out/"REQUEST_OWNER.json"),**pin(F["REQUEST_OWNER.json"])),"exact new request")
 need(not Path(q["output"]).exists()and not Path(mo["actual_output"]).exists(),"fresh model/actual outputs")
 need(Path("/run/user/"+str(os.getuid())+"/bus").exists(),"existing authorized user bus")
 R.update(status="PASS_DESKTOP_OWNER_LEXICAL_CONTROLS_ONLY",controls=len(F),inputs=inputs,all_outputs=outputs,whole_control_inverse=True,locator_projection=dict(path=str(out/"DESKTOP_OWNER_V8_LOCATOR_PROJECTION.json"),**T["projection"]),original180s2GiB=True,all38_and2clients_unchanged=True,all_model_and_supervisor_bytes_unchanged=True,request=mo["request"],write_schedule=dict(workers=4,whole_write_flush_fsync_readback=True,all_futures_joined=True))
except BaseException as e:R.update(status="FAIL_DESKTOP_OWNER_LEXICAL_CONTROLS_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R["elapsed_seconds"]=time.monotonic()-start;R["finished_time_ns"]=time.time_ns();data=enc(R);p=A/"PREPARE_OWNER_LEXICAL_DESKTOP_V8_REPORT.json"
with p.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
need(read(p)==data,"complete preparation report")
print(json.dumps(dict(status=R["status"],elapsed_seconds=R["elapsed_seconds"],report=dict(path=str(p),**pin(data)),controls=R.get("controls")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
