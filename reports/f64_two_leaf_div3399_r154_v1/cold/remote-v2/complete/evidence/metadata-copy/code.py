import gzip,hashlib,json,stat,sys,traceback
from pathlib import Path
AUDIT=dict(process_attempts=0,network_attempts=0)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):AUDIT["process_attempts"]+=1;raise RuntimeError("data-only metadata reader forbids execution")
 if event.startswith("socket."):AUDIT["network_attempts"]+=1;raise RuntimeError("data-only metadata reader forbids network")
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
inputs={}
def read(p,want=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary full input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 actual=pin(b);need(want is None or actual==want,"complete frozen input "+str(p));need(str(p) not in inputs or inputs[str(p)]==actual,"input changed");inputs[str(p)]=actual;return b
def write(p,b):
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"complete create-only output");return pin(b)
raw=sys.stdin.buffer.read();need(pin(raw)=={"bytes":2321,"sha256":"d3ff4077f6d1e4663c521836818f1e1b0a87d85519fc330d9deee0f54e0804d5"},"whole frozen metadata-copy configuration");C=json.loads(raw);R=Path(C["root"]);O=Path(C["output"]);O.mkdir(parents=True,exist_ok=False);write(O/"config.json",raw)
result=dict(schema=C["schema"],status="FAIL_RETAINED",compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False)
try:
 package=json.loads(read(R/"frozen-package.json",C["packet"]))
 for name,row in package["files"].items():need(read(R/name,row["pin"])==row["text"].encode(),"whole frozen source file "+name)
 values={name:read(R/name) for name in C["files"]};outer=json.loads(values["report.json"]);paired=json.loads(values["paired/report.json"])
 need(outer["status"]=="PASS_IDENTICAL_DIV3399_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS" and paired["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and outer["source"]==paired["source"]==C["source"] and outer["native"]==paired["native"]==C["native"],"complete successful source and both actual cold builds")
 need(outer["all_inputs_unchanged"] and paired["all_inputs_unchanged"] and paired["partition_units"]==29 and paired["product_count"]==94 and outer["complete_products_and_modes_match_both_local_builds"],"whole cross-host product predicates")
 for row in (outer,paired):
  for path,want in row["inputs"].items():read(path,want)
 read(R/"source-out/aggregate.hepta",C["source"])
 for name,want in C["source_artifacts"].items():read(R/"source-out"/(name.replace("_","-")+".json"),want)
 for name in ("native-first","native-second"):read(R/"paired"/name/"heptatorch",C["native"])
 packet=dict(schema="heptatorch.f64div3399.actual-cold-complete-texts.r154.v2",files={name:dict(pin=pin(value),text=value.decode()) for name,value in values.items()})
 data=(json.dumps(packet,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();g=gzip.compress(data,compresslevel=9,mtime=0);need(gzip.decompress(g)==data,"whole gzip round trip")
 gp=write(O/"metadata-packet.json.gz",g)
 for path,want in list(inputs.items()):need(pin(read(path))==want,"all complete inputs reread")
 need(AUDIT==dict(process_attempts=0,network_attempts=0),"no child or network")
 result.update(status="PASS_COMPLETE_ACTUAL_DIV3399_COLD_METADATA_COPY_ONLY",source=C["source"],native=C["native"],files=len(values),metadata=pin(data),gzip=gp,inputs=inputs,all_inputs_unchanged=True,audit=AUDIT)
except BaseException:result["error"]=traceback.format_exc()
write(O/"report.json",(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode());print(json.dumps(result),flush=True)
raise SystemExit(int(result["status"]!="PASS_COMPLETE_ACTUAL_DIV3399_COLD_METADATA_COPY_ONLY"))
