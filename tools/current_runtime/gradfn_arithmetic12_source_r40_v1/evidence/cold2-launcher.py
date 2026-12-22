import hashlib,json,os,stat,sys
from pathlib import Path
I=json.load(sys.stdin);R=Path(I["root"]);O=R/"cold-driver-v2";O.mkdir(mode=0o700,exist_ok=False);os.umask(0o077)
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def state(p):
 st=p.stat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"regular nonlinked");return{k:str(getattr(st,k))for k in P}
def put(n,b):
 p=O/n
 with p.open("xb")as f:need(f.write(b)==len(b),"write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(p.read_bytes()==b,"readback");return{"bytes":len(b),"sha256":sha(b),"physical":state(p)}
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated")
rp=Path(I["source_report"]["path"]);a=state(rp);raw=rp.read_bytes();need(len(raw)==I["source_report"]["bytes"]and sha(raw)==I["source_report"]["sha256"]and state(rp)==a,"source report pin identity");r=json.loads(raw);need(r["status"]=="PASS_COMPLETE_SOURCE_BODY_DAG_LIMITS_AND_INVERSE","complete source qualified")
plan=I["plan"].encode();need(len(plan)==11947 and sha(plan)=="b59e7ea84691a442b8a7f2bd333147d13c6347e026f260108fe84bfc60ffa1eb","exact prior successful 37-process cold plan")
driver={}
driver[str(O/"plan.py")]=put("plan.py",plan);driver[str(O/"launcher.py")]=put("launcher.py",I["source"].encode());driver[str(O/"input.json")]=put("input.json",js(I))
d=dict(I["template"]);d["root"]=str(R);d["runtime"]={"path":"runtime.hepta","sha256":r["runtime"]["sha256"],"functions":r["target"]["functions"],"blocks":r["target"]["blocks"],"instructions":r["target"]["instructions"]}
d["manifest"]={k:r["manifest"][k]for k in("path","bytes","sha256")};d["source_report"]=I["source_report"];d["units"]=len(r["unit_details"]);d["source_external_calls"]=r["source_external_calls_including_support"];need(d["limits"]==r["limits"],"fourteen fixed limits");d["driver_files"]=driver
put("request.json",js(d));import io
sys.stdin=io.StringIO(json.dumps(d));exec(compile(plan,str(O/"plan.py"),"exec"),{"__file__":str(O/"plan.py"),"__name__":"__main__"})
