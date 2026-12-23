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
nr=json.loads(bind(q["native_report"]["path"],q["native_report"]));assert nr["status"]=="FAILURES_PRESERVED"and nr["cases"]==76
phases={x["name"]:x for x in nr["phases"]};cases=[];source_bindings={}
for row in q["drivers"]:
 source=bind(row["source"],row["pin"]);assert source.count(b"    values = [1.0 + 2.0 ** -40, -2.0, 0.5, -0.0, 2.0 ** -500, -1.0]\n")==1
 phase=phases[row["phase"]];report=json.loads(bind(phase["report"]["path"],phase["report"]));assert report["cases"]==16 and report["passed"]==14 and report["failed"]==2 and report["runner"]==pin(source)
 plan_path=Path(phase["report"]["path"]).parent/"plan.json";rows=json.loads(bind(plan_path));selected=[x for x in rows if x["kind"]=="normal_backward"];assert len(rows)==16 and len(selected)==2 and {x["rank"]for x in selected}=={5,64}
 cases.extend({**x,"parent":row["kind"]}for x in selected);source_bindings[row["kind"]]={"source":row["pin"],"source_path":row["source"],"original_report":phase["report"],"original_plan":pin(bind(plan_path))}
assert len(cases)==4;plan=enc(cases);put("native-plan.json",plan);put("SOURCE_BINDINGS.json",enc(source_bindings))
capture=q["capture"].encode();compile(capture,"capture.py","exec");put("capture.py",capture)
args=[q["python"],"-I","-B",str(O/"capture.py"),"--output",str(O/"actual"),"--native-plan",str(O/"native-plan.json")]
put("invocation.json",enc({"argv":args,"timeout_seconds":900,"automatic_retry":False,"known_frozen_torch_invocation":pin(oldinv)}));put("inputs-before.json",enc(watch));start=time.monotonic()
with(O/"stdout").open("xb")as so,(O/"stderr").open("xb")as se:p=subprocess.run(args,stdout=so,stderr=se,timeout=900)
process={"exit_code":p.returncode,"seconds":time.monotonic()-start,"stdout":pin((O/"stdout").read_bytes()),"stderr":pin((O/"stderr").read_bytes())};put("process.json",enc(process))
for path in list(watch):bind(path)
put("inputs-after.json",enc(watch))
rp=O/"actual/reference.json";raw=rp.read_bytes()if rp.exists()else b"";report=json.loads(raw)if raw else None
okay=p.returncode==0 and report is not None and report["status"]=="PASS_ACTUAL_TORCH_ORIGINAL4"and report["cases"]==report["passed"]==4 and report["failed"]==0 and report["torch_executed"]is True
result={"status":"PASS_INDEPENDENT_ACTUAL_TORCH_ORIGINAL4"if okay else"FAILURES_PRESERVED","reference":{"path":str(rp),**pin(raw)}if raw else None,"process":process,"all_original_native_programs_unchanged":True,"all_inputs_bytes_and_nine_fields_unchanged":True,"torch_version":None if report is None else report["torch_version"],"capture":pin(capture),"native_report":q["native_report"]}
rr=put("REPORT.json",enc(result));print(json.dumps({**result,"report":rr}),flush=True);raise SystemExit(0 if okay else 2)
