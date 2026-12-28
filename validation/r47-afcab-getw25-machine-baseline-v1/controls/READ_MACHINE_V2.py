import sys,os,json,time,stat,hashlib,resource,signal,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
start=time.monotonic();root=Path("/home/qq/HeptaTorch-work/r47-afcab-getw-machine-census-root-v2");root.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,e=None):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 if e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def put(n,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p=root/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
put("READ_MACHINE.py",sys.argv[1].encode())
cold=Path("/home/qq/HeptaTorch-work/r47-latest7f-compiler-correction-original64-numeric-v1/original-cold-v1/cold")
raw=read(cold/"build.json",dict(bytes=106166,sha256="f59d5cd423aa3f96b0299cecfed0a18bb1d5b1b35875d223205543dfc0a7ff3a"));build=json.loads(raw)
assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["units_planned"]==64 and len(build["processes"])==65
helper=next(n for n in build["inputs"]if n.endswith("/tools/stack_budget/inspect_stack.py"));helper_raw=read(helper,build["inputs"][helper])
assert pin(helper_raw)==dict(bytes=4962,sha256="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
M=types.ModuleType("_original_afcab_stack_inspector");M.__file__=helper;exec(compile(helper_raw,helper,"exec"),M.__dict__)
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("read-only machine census")
sys.addaudithook(deny)
units=[];selected=[]
for u,p in zip(build["units"],build["processes"][:64]):
 name=u["name"];assert name==p["name"]and p["exit_code"]==0
 src=read(cold/(name+".hepta"),dict(bytes=p["input_bytes"],sha256=u["source_sha256"]));obj=read(cold/(name+".o"),dict(bytes=u["object_bytes"],sha256=u["object_sha256"]))
 v=M.inspect(src,obj);units.append(v)
 for x in v["records"]:
  if not x["imported"]and(x["name"]=="getw"or x["name"].startswith("r43_local_getw_")):
   selected.append(dict(unit=name,**x,complete_machine_code=pin(obj[v["text_at"]+x["offset"]:v["text_at"]+x["offset"]+x["size"]])))
print(json.dumps({"selection_rows":[{"unit":x["unit"],"name":x["name"],"size":x["size"],"symbol":x["symbol"]}for x in selected],"count":len(selected)}),flush=True)
stack=M.longest(units)
for k,v in build["stack"].items():assert stack[k]==v
native=read(cold/"heptatorch",dict(bytes=16756736,sha256="afcab5cdf5c091018a770ae7cbf29ed95c19cbb5d80f2b4ff08253b43b340aea"))
complete=put("COMPLETE_ORIGINAL64_STACK_RECORDS.json",dict(schema="r47.afcab.original64.machine-stack-full-read.v1",units=units,stack=stack))
report=put("REPORT.json",dict(schema="r47.afcab.getw.machine-census.v1",status="PASS_EXISTING_IMAGE_READ_ONLY_SELECTION_REVIEW_PENDING",build=pin(raw),inspector=pin(helper_raw),native=pin(native),units=64,selected_functions=selected,current_alias_text_bytes=sum(x["size"]for x in selected if x["name"]!="getw"),original_stack={k:stack[k]for k in build["stack"]},complete_records=complete,elapsed_seconds=time.monotonic()-start,new_machine_bytes_saved=None,SOURCE_executed=False,compiler_executed=False,linker_executed=False,native_executed=False))
print(json.dumps(dict(status="PASS_EXISTING_IMAGE_READ_ONLY_SELECTION_REVIEW_PENDING",report=report,complete=complete,functions=len(selected),elapsed_seconds=time.monotonic()-start)),flush=True)
