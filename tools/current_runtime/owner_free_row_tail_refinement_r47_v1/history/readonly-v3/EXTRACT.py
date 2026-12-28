import ast,base64,hashlib,json,os,re,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(30)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(x):return {"bytes":len(x),"sha256":hashlib.sha256(x).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"])
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 q=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and all(getattr(a,k)==getattr(z,k)==getattr(q,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable file")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"pin "+str(p));return b
Q=json.loads(base64.b64decode(sys.argv[1],validate=True));out=Path(Q["output"]);out.mkdir()
start=time.monotonic();cpu=time.process_time()
def write(n,b):
 p=out/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"write");return dict(path=str(p),**pin(b))
R={"schema":"r47.highcomplex.next-hia-hotspots.readonly.v3","host":"desktop","inputs":Q["inputs"],"targets":Q["targets"],"product_edits":False,"model_executed":False,"SOURCE_executed":False,"native_executed":False}
try:
 raw={k:read(e)for k,e in Q["inputs"].items()};S=json.loads(raw["spec41"]);I=json.loads(raw["index"]);P=json.loads(raw["map"])["files"];old={}
 for m in re.finditer(rb"(?m)^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n(?:.*\n)*?end\n",raw["runtime"]):
  n=m.group(1).decode();need(n not in old,"unique aggregate");old[n]=m.group(0)
 need(len(old)==4459,"all original4459");current=dict(old)
 for n,e in S["functions"].items():
  before=e["before"]["text"].encode();after=e["after"]["text"].encode()
  need(old.get(n,b"")==before,"whole feature before");current[n]=after
 owners={};owner_rows=[];private_namespaces=[]
 for path,e in P["source82"].items():
  if "/source/units/"not in path or not path.endswith(".hepta"):continue
  need({k:e[k]for k in("bytes","sha256")}=={k:I["source82"][path][k]for k in("bytes","sha256")},"unit identity")
  u=read(e);found=[]
  for n in Q["targets"]:
   matches=list(re.finditer(rb"(?m)^fn "+re.escape(n.encode())+rb"\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n(?:.*\n)*?end\n",u))
   for m in matches:
    if m.group(0)!=old[n]:
     private_namespaces.append(dict(owner=path,name=n,body=dict(pin(m.group(0)),whole_utf8=m.group(0).decode()),unit=dict(path=e["path"],**pin(u)),matches_aggregate=False));continue
    owners.setdefault(n,[]).append(path);found.append(n)
  if found:owner_rows.append({"owner":path,"physical":e,"whole_pin":pin(u),"targets":found,"imports":[x.decode()for x in re.findall(rb"(?m)^fn [^\n]+ external\(\)",u)],"instructions":u.count(b" = "),"defined_functions":len(re.findall(rb"(?m)^fn [^\n]+ entry\(\w+\)",u)),"signatures":len(re.findall(rb"(?m)^fn ",u))})
 rows={}
 for n in Q["targets"]:
  body=current[n];rows[n]={"name":n,"current41":dict(pin(body),whole_utf8=body.decode()),"original_ef9b":dict(pin(old[n]),whole_utf8=old[n].decode()),"feature41_overlap":n in S["functions"],"owners":owners.get(n,[]),"blocks":len(re.findall(rb"(?m)^block ",body)),"instructions":body.count(b" = "),"callees":sorted(set(x.decode()for x in re.findall(rb'"function":"([^"]+)"',body)))}
 H=json.loads(raw["hotspot_report"])
 R.update(status="PASS_READONLY_EXACT_HOTSPOT_EXTRACTION",functions=rows,owner_rows=owner_rows,nonmatching_complete_unit_definitions=private_namespaces,profile_rows=[x for x in H["top_exclusive_functions"]if x["name"]in Q["targets"]],all_4459_original_aggregate_indexed=True,all64_unit_files_read=True)
except BaseException as e:R.update(status="FAIL_READONLY_EXACT_HOTSPOT_EXTRACTION",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
R.update(elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,limits={"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"AS":list(resource.getrlimit(resource.RLIMIT_AS)),"alarm":30})
rp=write("REPORT.json",enc(R));hp=write("HANDOFF.json",enc({"status":R["status"],"report":rp}))
print(json.dumps({"status":R["status"],"report":rp,"handoff":hp},sort_keys=True),flush=True)
sys.exit(0 if R["status"].startswith("PASS_")else 1)
