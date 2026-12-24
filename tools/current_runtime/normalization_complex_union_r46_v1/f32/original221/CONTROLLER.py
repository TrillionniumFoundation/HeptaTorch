import concurrent.futures,hashlib,io,json,os,stat,subprocess,sys,types
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)
O=Path(q["root"]);O.mkdir(parents=True,mode=0o700,exist_ok=False);S=Path(q["tests"])
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole write");return {"path":str(p),**pin(b)}
put("controller.py",q["controller"].encode());put("request.json",enc(q))
for p,v in q["pins"].items():bind(p,v)
for d in q["directories"]:
 for name in members(Path(d)):bind(Path(d)/name)
before=dict(watch)
def one(name):
 entry=S/("tools/current_runtime/view_partition_aggregate_v1/test_"+name+".py");out=O/name
 boot="import runpy,sys;from pathlib import Path;p=sys.argv[1];sys.path.insert(0,str(Path(p).parent));sys.argv=sys.argv[1:];runpy.run_path(p,run_name='__main__')"
 argv=[q["python"],"-I","-B","-c",boot,str(entry),"--binary",q["binary"],"--bindings",q["client"],"--output",str(out)]
 env=dict(os.environ);env.update(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
 p=subprocess.run(argv,capture_output=True,timeout=600,env=env)
 put(name+".stdout",p.stdout);put(name+".stderr",p.stderr)
 row={"name":name,"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(p.stdout),"stderr":pin(p.stderr)}
 rp=out/"report.json"
 if rp.exists():
  raw=read(rp)[0];value=json.loads(raw);row.update(report={"path":str(rp),**pin(raw)},result={k:value[k]for k in("status","passed","failed","frames")if k in value})
 put(name+".process.json",enc(row));return row
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:rows=list(pool.map(one,("partitions","protocol","stale")))
need(all(read(p)[1]==v for p,v in before.items()),"all bytes/nine fields unchanged")
result={"status":"PASS_ORIGINAL_PARTITION_TESTS"if all(x["exit_code"]==0 for x in rows)else"FAILURES_PRESERVED","processes":rows,"all_inputs_bytes_and_nine_fields_unchanged":True,"full_pytorch_rewrite_complete":False};rp=put("REPORT.json",enc(result));put("INPUTS.json",enc(before));print(json.dumps({**result,"report":rp},sort_keys=True),flush=True)
