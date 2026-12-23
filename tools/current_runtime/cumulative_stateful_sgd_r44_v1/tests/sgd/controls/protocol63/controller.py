import hashlib,json,os,pathlib,stat,subprocess,sys,time
q=json.load(sys.stdin);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");inputs={}
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def read(p):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes();v={**pin(b),"physical":{k:str(getattr(s,k))for k in F}}
 assert v["physical"]=={k:str(getattr(p.lstat(),k))for k in F};inputs[str(p)]=v;return b
def put(n,b):p=O/n;p.write_bytes(b);assert p.read_bytes()==b;return pin(b)
assert pin(read(q["image"]))["sha256"]==q["expected"]
for p in pathlib.Path(q["client"]).rglob("*.py"):read(p)
read(q["plan"]["owner_path"]);read(pathlib.Path(q["plan"]["owner_path"]).with_name("owner_client.py"))
put("CONTROLLER.py",q["controller"].encode());put("REQUEST.json",enc(q));put("worker.py",q["worker"].encode());put("PLAN.json",enc(q["plan"]))
argv=["/usr/bin/python3","-I","-S","-B",str(O/"worker.py"),"--output",str(O/"actual"),"--image",q["image"],"--client",q["client"],"--expected",q["expected"]]
start=time.monotonic();p=subprocess.run(argv,input=enc(q["plan"]),capture_output=True,timeout=240,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1"})
put("stdout",p.stdout);put("stderr",p.stderr);process={"argv":argv,"exit_code":p.returncode,"seconds":time.monotonic()-start,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True};put("PROCESS.json",enc(process))
for path,old in list(inputs.items()):read(path);assert inputs[path]==old
report=O/"actual/REPORT.json";r=json.loads(read(report))if report.exists()else{}
out={"status":"PASS"if p.returncode==0 and r.get("status")=="PASS"else"FAIL","process":process,"report":dict(path=str(report),**pin(report.read_bytes()))if report.exists()else None,"inputs":inputs,"summary":{k:r.get(k)for k in("count","passed","errors")}}
rp=put("REPORT.json",enc(out));print(json.dumps({"status":out["status"],"report":rp,"summary":out["summary"],"stderr":p.stderr.decode(),"native_summary":p.stdout.decode()}));sys.exit(0 if out["status"]=="PASS"else 1)
