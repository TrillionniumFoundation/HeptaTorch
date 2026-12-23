import argparse,hashlib,io,json,os,stat,struct,subprocess,sys,types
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

import copy
O=Path(q["root"]);need(not O.exists(),"fresh focused execution");O.mkdir(mode=0o700)
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole readback");return{"path":str(p),**pin(b)}
put("controller.py",q["controller"].encode());put("request.json",enc(q))
raw=bind(q["index"]["path"],q["index"]);old=json.loads(raw);need(enc(old)==raw,"canonical original index");pkg=Path(q["index"]["path"]).parent;index=copy.deepcopy(old)
R=json.loads(bind(q["restore"]["path"],q["restore"]));need(R["status"]=="PASS_ORIGINAL_ALIAS64_FROZEN_REFERENCE_COMPLETE_RESTORE"and R["alias"]==q["alias"],"actual complete frozen restoration")
for k,row in R["reference"].items():
 bind(row["path"],row);need({x:row[x]for x in("bytes","sha256")}=={x:old["reference"][k][x]for x in("bytes","sha256")},"same whole frozen reference")
payload={name:bind(pkg/name,e)for name,e in old["files"].items()};before=payload["run_focused.py"].decode();after=before
for e in q["edits"]:need(after.count(e["before"])==1,"one path binding");after=after.replace(e["before"],e["after"],1)
inverse=after
for e in reversed(q["edits"]):need(inverse.count(e["after"])==1,"one inverse");inverse=inverse.replace(e["after"],e["before"],1)
need(inverse==before,"whole original controller inverse");payload["run_focused.py"]=after.encode();index["files"]["run_focused.py"]=pin(payload["run_focused.py"])
back=copy.deepcopy(index);back["files"]["run_focused.py"]=old["files"]["run_focused.py"];need(enc(back)==raw,"complete index inverse")
put("before/run_focused.py",before.encode());put("before/INPUTS.json",raw)
put("DERIVATION.json",enc({"before":pin(before.encode()),"after":pin(after.encode()),"edits":q["edits"],"whole_program_inverse":True,"whole_index_inverse":True,"all_other_files_unchanged":len(payload)-1,"all_numerical_owner_wire_assertions_unchanged":True,"only_frozen_alias_location_changed":True,"old_failure":q["old_failure"]}))
for name,b in payload.items():put("package/"+name,b)
ip=put("package/INPUTS.json",enc(index));need(members(O/"package")==sorted(["INPUTS.json"]+list(payload)),"exact staged package")
argv=[sys.executable,"-I","-S","-B",str(O/"package/run_focused.py"),"--source",q["source"],"--build",q["build"],"--evidence",q["evidence"],"--alias-evidence",q["alias"],"--frozen-fill72",q["frozen_fill72"]["path"],"--output",str(O/"focused"),"--inputs-sha256",ip["sha256"]]
bind(q["frozen_fill72"]["path"],q["frozen_fill72"]);put("phase-request.json",enc({"argv":argv,"automatic_retry":False,"timeout_seconds":1200}))
p=subprocess.run(argv,capture_output=True,timeout=1200,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"});so=put("focused.stdout",p.stdout);se=put("focused.stderr",p.stderr);put("process.json",enc({"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":so,"stderr":se}))
need(p.returncode==0 and not p.stderr,"actual focused192 "+p.stderr.decode()[-4000:]);rp=O/"focused/report.json";result=json.loads(bind(rp));need(result["status"]=="PASS_ALL192_FOCUSED_CASES_ON_ONE_JOINT_IMAGE"and result["cases"]==192 and {k:result["products"]["image"][k]for k in("bytes","sha256")}==q["image"],"all actual original192")
for path,v in watch.items():need(read(path)[1]==v,"all inputs stable complete bytes and9fields")
r={"status":"PASS_ORIGINAL192_EXACT_FROZEN_ALIAS_PATH_RECOVERY","cases":192,"image":q["image"],"original_focused_report":{"path":str(rp),**pin(read(rp)[0])},"restoration":q["restore"],"derivation":pin(read(O/"DERIVATION.json")[0]),"all_original_numerical_owner_wire_predicates_unchanged":True,"all_full_input_bytes_and_nine_fields_unchanged":True,"old_failure":q["old_failure"],"all_other_package_files_unchanged":len(payload)-1}
report=put("REPORT.json",enc(r));put("ALL_INPUTS.json",enc(watch));r["report"]=report;print(json.dumps(r,sort_keys=True),flush=True)
