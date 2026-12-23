import hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def bind(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();ph={k:str(getattr(s,k))for k in F};assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
 v={**pin(b),"physical":ph}
 if str(p)in watch:assert watch[str(p)]==v
 watch[str(p)]=v;return b
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(n,b):
 p=O/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert bind(p)==b;return{"path":str(p),**pin(b)}
put("controller.py",q["controller"].encode());put("request.json",enc(q))
oldinv=bind(q["frozen_invocation"]);inv=json.loads(oldinv);assert inv["argv"][0]==q["python"]and inv["argv"][1:3]==["-I","-B"]
put("ORIGINAL_TORCH_INVOCATION.json",oldinv)
nr=json.loads(bind(q["native_report"]["path"],q["native_report"]));assert nr["status"]=="PASS"and nr["cases"]==nr["passed"]==20 and nr["failed"]==0
plan=bind(q["native_plan"]);assert len(json.loads(plan))==20;put("native-plan.json",plan)
capture=q["capture"].encode();compile(capture,"capture.py","exec");put("capture.py",capture)
args=[q["python"],"-I","-B",str(O/"capture.py"),"--output",str(O/"actual"),"--native-plan",str(O/"native-plan.json")]
put("invocation.json",enc({"argv":args,"timeout_seconds":900,"automatic_retry":False,"known_frozen_torch_invocation":pin(oldinv)}));put("inputs-before.json",enc(watch));start=time.monotonic()
with(O/"stdout").open("xb")as so,(O/"stderr").open("xb")as se:p=subprocess.run(args,stdout=so,stderr=se,timeout=900)
process={"exit_code":p.returncode,"seconds":time.monotonic()-start,"stdout":pin((O/"stdout").read_bytes()),"stderr":pin((O/"stderr").read_bytes())};put("process.json",enc(process))
for path in list(watch):bind(path)
put("inputs-after.json",enc(watch))
rp=O/"actual/reference.json";raw=rp.read_bytes()if rp.exists()else b"";report=json.loads(raw)if raw else None
okay=p.returncode==0 and report is not None and report["status"]=="PASS_ACTUAL_TORCH20"and report["cases"]==report["passed"]==20 and report["failed"]==0 and report["torch_executed"]is True
result={"status":"PASS_INDEPENDENT_ACTUAL_TORCH20"if okay else"FAILURES_PRESERVED","reference":{"path":str(rp),**pin(raw)}if raw else None,"process":process,"all_original_native20_unchanged":True,"all_inputs_bytes_and_nine_fields_unchanged":True,"torch_version":None if report is None else report["torch_version"],"capture":pin(capture),"native_report":q["native_report"]}
rr=put("REPORT.json",enc(result));print(json.dumps({**result,"report":rr}),flush=True);raise SystemExit(0 if okay else 2)
