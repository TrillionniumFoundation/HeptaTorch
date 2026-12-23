import hashlib,json,os,stat,sys
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def read(p):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();ph={k:str(getattr(s,k))for k in F};assert ph=={k:str(getattr(p.lstat(),k))for k in F};return b,{"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"physical":ph}
def small(v):return{k:v[k]for k in("path","bytes","sha256")}
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(n,b):
 p=O/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 rb,v=read(p);assert rb==b;return small(v)
put("controller.py",q["controller"].encode());put("request.json",enc(q))
C=Path(q["candidate"]);D=C.parent;pr,pp=read(D/"SOURCE_PROOF.json");proof=json.loads(pr);assert proof["status"]=="PASS_SOURCE_ONLY"and proof["functions"]==3966 and proof["external_after"]==32303 and proof["all_existing_owner_positions_unchanged"]
cr,cp=read(q["cold_report"]["path"]);assert small(cp)==q["cold_report"];cold=json.loads(cr);assert cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32303 and cold["source"]==proof["source_summary"]
sr,sp=read(D/"source-qualification-v1/report.json");source=json.loads(sr);row=next(x for x in source["accepted_inputs"]if x["path"]==pp["path"]);assert all(row[k]==pp[k]for k in("bytes","sha256"))and row["identity"]==[pp["physical"][k]for k in F]
expected=proof["full60_forward_inverse"]["after"];assert len(expected)==60
def members(root):
 rows=[]
 for dr,ds,fs in os.walk(root,followlinks=False):
  assert all(not(Path(dr)/n).is_symlink()for n in ds)
  rows.extend(str((Path(dr)/n).relative_to(root))for n in fs)
 return sorted(rows)
assert members(C)==sorted(expected);physical={}
for name,value in expected.items():
 b,v=read(C/name);assert{k:v[k]for k in("bytes","sha256")}==value;physical[str(C/name)]={k:v[k]for k in("bytes","sha256","physical")}
assert sorted(p.name for p in(C/"client/heptatorch").iterdir())==sorted(q["client_modules"])
assert all(expected["client/heptatorch/"+n]==p for n,p in q["client_modules"].items())
snap={"schema":"heptatorch.selfmul-layout.source60-snapshot.r43.v1","status":"PASS60_SNAPSHOT","candidate":str(C),"proof":small(pp),"files":expected,"physical":physical,"client":q["client_modules"]}
snap_pin=put("CANDIDATE_SNAPSHOT.json",enc(snap));products={}
for name in("heptatorch","runtime.hepta","manifest.json","build.json"):
 b,v=read(D/"cold-qualification-v1/cold1"/name);products[name]=small(v)
inventory={}
for name in("SOURCE_PROOF.json","FULL60_INVERSE.json","SOURCE_AFTER_COLD.json","FUNCTION_CENSUS.json","source-qualification-v1/report.json","source-qualification-v1/cold-plan.py","source-qualification-v1/cold-derivation.json","cold-qualification-v1/request.json","controller.py","request.json"):
 b,v=read(D/name);inventory[name]=small(v)
result={"status":"PASS_SNAPSHOT60_COLD43_32303","snapshot":snap_pin,"candidate":str(C),"cold_report":small(cp),"source_proof":small(pp),"products":products,"inventory":inventory}
rp=put("REPORT.json",enc(result));print(json.dumps({**result,"report":rp}),flush=True)
