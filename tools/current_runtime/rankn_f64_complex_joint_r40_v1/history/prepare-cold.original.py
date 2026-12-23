import hashlib,json,os,re,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"unlinked absolute path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());s={k:str(getattr(a,k))for k in P};need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link");b=f.read();need(s=={k:str(getattr(os.fstat(f.fileno()),k))for k in P},"open changed")
 need(s=={k:str(getattr(p.lstat(),k))for k in P},"path changed")
 return b,{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"physical":s}
watch={}
def bind(p,h):
 b,s=read(p);need(s["sha256"]==h,"pin "+str(p));watch[str(p)]=s;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True);need(not any(x.is_symlink()for x in(p,*p.parents)),"unlinked output")
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 a,s=read(p);need(a==b,"readback");return s
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
import io
root=Path(q["request"]["root"]);srpath=Path(q["numeric_report"]["path"]);raw=bind(srpath,q["numeric_report"]["sha256"]);src=json.loads(raw)
need(len(raw)==q["numeric_report"]["bytes"]and src["status"]=="PASS_SOURCE_ONLY"and src["wholebody_inverse"]is True and src["errors"]==[],"qualified numeric source")
need(src["functions"]==3950 and src["new_functions"]==[] and 3<=src["units"]<=64 and src["source_external_calls"]<=32768,"numeric bounded census")
for p,st in src["input_states"].items():
 expected={k:st[k]for k in("bytes","sha256","physical")};need(read(p)[1]==expected,"numeric input changed");watch[p]=expected
cp=root/"controller.py";cr,cst=read(cp);need(cr==q["numeric_driver_source"].encode(),"exact numeric controller");watch[str(cp)]=cst
ip=root/"request.json";ir,ist=read(ip);iv=json.loads(ir);need(iv["driver_source"]==q["numeric_driver_source"]and iv["output"]==str(root),"exact numeric request");watch[str(ip)]=ist
bp=root/"candidate/tools/current_runtime/build.py";bb,bst=read(bp);need(bst["sha256"]==q["builder_sha256"],"fixed builder");watch[str(bp)]=bst
m=types.ModuleType("numeric_inverse_check");m.__file__=str(bp);exec(compile(bb,str(bp),"exec"),m.__dict__)
mp=root/"candidate/tools/current_runtime/source/manifest.json";mr,ms=read(mp);need({k:ms[k]for k in("bytes","sha256")}=={k:src["manifest"][k]for k in("bytes","sha256")},"actual manifest");watch[str(mp)]=ms;man=json.loads(mr)
runtime=bind(root/"candidate/tools/current_runtime/source"/man["runtime"]["path"],src["runtime"]["sha256"]);defs=m.parse_source(runtime)["definitions"];inverse=runtime
for name in src["new_functions"]:need(inverse.count(defs[name])==1,"unique new function");inverse=inverse.replace(defs[name],b"")
for row in reversed(src["deltas"]):
 old,os_=read(row["old"]["path"]);new,ns_=read(row["new"]["path"])
 for label,body,state in(("old",old,os_),("new",new,ns_)):
  need({k:state[k]for k in("bytes","sha256","physical")}=={k:row[label][k]for k in("bytes","sha256","physical")},"whole function fixed "+row["function"]);watch[row[label]["path"]]=state
 need(defs[row["function"]]==new and inverse.count(new)==1,"complete inverse exact body");inverse=inverse.replace(new,old)
need(hashlib.sha256(inverse).hexdigest()==q["inverse_sha256"]and len(inverse)==13055772,"complete qualified numeric inverse")
Q=root/"source-qualification-v1";Q.mkdir(mode=0o700,exist_ok=False);d=q["request"];need(d["limits"]==src["limits"],"fixed cold limits")
qualified={"schema":"heptatorch.f64-numeric-complex-v6.source-qualified.r40.v1","status":"PASS","source_only":True,"native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,"accepted_inputs_unchanged":True,"source_summary":src["source_summary"],"external_calls":{"parent":32767,"union":src["source_external_calls"],"delta":src["source_external_calls"]-32767,"headroom":32768-src["source_external_calls"]},"limits":src["limits"],"full_numeric_wholebody_inverse":True,"complex_functions":len(src["deltas"]),"ownership_changes":src["ownership_changes"],"new_helpers":src["new_functions"],"accepted_inputs":[{"path":p,"bytes":st["bytes"],"sha256":st["sha256"],"identity":[st["physical"][k]for k in P]}for p,st in sorted(watch.items())]}
qp=Q/"report.json";qs=put(qp,js(qualified));d["source_report"]={"path":str(qp),"bytes":qs["bytes"],"sha256":qs["sha256"]}
d["source_external_calls"]=src["source_external_calls"];d["units"]=src["units"];d["manifest"]={k:src["manifest"][k]for k in("bytes","sha256")};d["runtime"]={k:src["source_summary"][k]for k in("functions","blocks","instructions")};d["runtime"].update(src["runtime"])
original=Path(q["cold_original"]["path"]);b,bs=read(original);need(bs["bytes"]==q["cold_original"]["bytes"]and bs["sha256"]==q["cold_original"]["sha256"],"cold driver pin");s=b.decode()
for e in q["edits"]:
 need(e["old"]!=e["new"]and s.count(e["old"])==1,"unique cold edit");s=s.replace(e["old"],e["new"],1)
need(s==q["cold_source"],"exact cold transformation")
d["driver_files"]={str(original):bs}
for name,body in {"prepare-cold.py":q["driver_source"].encode(),"request-input.json":js(q),"cold-plan.py":s.encode(),"literal-edits.json":js(q["edits"])}.items():
 p=Q/name;d["driver_files"][str(p)]=put(p,body)
sys.stdin=io.StringIO(json.dumps(d));exec(compile(s,str(Q/"cold-plan.py"),"exec"),{"__file__":str(Q/"cold-plan.py"),"__name__":"__main__"})
