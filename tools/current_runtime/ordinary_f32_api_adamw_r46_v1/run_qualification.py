import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Restore the qualified AdamW source increment and verify exact parent inverses."""
import argparse,collections,copy,hashlib,json,lzma,os,re,stat,struct,subprocess,types
from pathlib import Path,PurePosixPath
sys.dont_write_bytecode=True
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def safe(s):
 p=PurePosixPath(s)
 assert isinstance(s,str)and s and not p.is_absolute()and p.as_posix()==s and "\\"not in s and "\x00"not in s and all(x not in("",".","..")for x in p.parts)
 return p
def read(p,e=None):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents))
 fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  identity=tuple(getattr(a,k)for k in fields);b=f.read();assert identity==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert identity==tuple(getattr(p.stat(),k)for k in fields)
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def put(p,b,mode=0o600):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),mode);f.flush();os.fsync(f.fileno())
 assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode
def inventory(ns,name,expected=None):
 lock=parse(read(ns/name,expected));files=lock["files"]
 assert {p.relative_to(ns).as_posix()for p in ns.rglob("*")if p.is_file()}==set(files)|{name}
 assert not any(p.is_symlink()for p in ns.rglob("*"))
 for rel,e in files.items():safe(rel);read(ns/rel,e);assert stat.S_IMODE((ns/rel).stat().st_mode)==e["mode"]
 return lock
def module(p,name):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(read(p),str(p),"exec"),m.__dict__);return m
def run(root,label,argv,timeout=900,parse_output=True):
 p=subprocess.run(argv,capture_output=True,env={"PATH":""},timeout=timeout)
 put(root/"processes"/(label+".stdout"),p.stdout);put(root/"processes"/(label+".stderr"),p.stderr)
 put(root/"processes"/(label+".json"),enc({"argv":argv,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True}))
 assert p.returncode==0 and not p.stderr,label
 return parse(p.stdout)if parse_output else {"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr)}

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--source-output",required=True);ap.add_argument("--records",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 ns=Path(__file__).absolute().parent;inventory(ns,"LOCK.json");E=parse(read(ns/"SOURCE_INDEX.json"));Q=parse(read(ns/"RECORDS_BUNDLE.json"))
 source=Path(a.source_output).absolute();records=Path(a.records).absolute();O=Path(a.output).absolute();assert not O.exists();O.mkdir(parents=True,mode=0o700)
 I=parse(read(records/"INDEX.json",Q["index"]));files=records/"files"
 for rel,e in I["files"].items():safe(rel);read(files/rel,e["public"])
 for which,folder in(("source","source"),("client","client14")):
  root=source/"candidate"/folder;view=E["views"]["candidate"][which]
  assert{p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(view)
  for rel,e in view.items():safe(rel);read(root/rel,e["content"])
 cold=source/"candidate/cold"
 for rel,e in E["current"]["products"].items():safe(rel);read(cold/rel,e)
 native=cold/"heptatorch";read(native,E["current"]["native"])
 original_plan=read(files/"controls/PLAN.json",I["files"]["controls/PLAN.json"]["public"]);P=parse(original_plan);original_owner=P["owner"]["path"]
 owner=files/"controls/helpers/owner_observer.py";read(owner,P["owner"]);P["owner"]["path"]=str(owner);plan=O/"PLAN.json";put(plan,enc(P))
 inverse=copy.deepcopy(P);inverse["owner"]["path"]=original_owner;assert enc(inverse)==original_plan
 for n in("worker.py","compare.py","CAPTURE.py","helpers/owner_observer.py","helpers/owner_client.py"):
  e=I["files"]["controls/"+n];assert e["original"]==e["public"]and not e["projected"]
 argv=[sys.executable,"-I","-B","-S",str(files/"controls/worker.py"),"--backend","native","--plan",str(plan),"--output",str(O/"actual"),"--client",str(source/"candidate/client14"),"--native",str(native),"--expected",E["current"]["native"]["sha256"]]
 start=__import__("time").time();p=subprocess.run(argv,capture_output=True,env={"PATH":""},timeout=7200)
 put(O/"capture.stdout",p.stdout);put(O/"capture.stderr",p.stderr);put(O/"CAPTURE_PROCESS.json",enc({"argv":argv,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"elapsed_seconds":__import__("time").time()-start}))
 assert p.returncode==0
 A=parse(read(O/"actual/REPORT.json"));assert A["backend"]=="native"and A["captured"]==124 and[x["id"]for x in A["cases"]]==[x["id"]for x in P["cases"]]
 command=[sys.executable,"-I","-B","-S",str(files/"controls/compare.py"),"--plan",str(plan),"--reference",str(files/"datasets/reference/actual/REPORT.json"),"--actual",str(O/"actual/REPORT.json"),"--output",str(O/"COMPARISON.json")]
 c=subprocess.run(command,capture_output=True,env={"PATH":""},timeout=300);put(O/"compare.stdout",c.stdout);put(O/"compare.stderr",c.stderr)
 C=parse(read(O/"COMPARISON.json"));assert c.returncode==0 and C["passed"]==C["cases"]==C["owner"]==C["replay"]==124
 inventory(ns,"LOCK.json")
 result={"status":"PASS_NEW_ORIGINAL124_NATIVE_CAPTURE_AND_COMPARISON","native":pin(read(native)),"cases":124,"passed":124,"owner":124,"replay":124,"original_comparer":I["files"]["controls/compare.py"]["original"],"original_worker":I["files"]["controls/worker.py"]["original"],"plan_owner_path_only_rebound":True,"original_public_plan":pin(original_plan),"execution_plan":pin(read(plan)),"original_public_owner_path":original_owner,"execution_owner_path":str(owner),"new_native_behavior_executed":True,"new_Torch_behavior_executed":False,"parent3918_scores_transferred":False,"full_pytorch_rewrite_complete":False}
 put(O/"REPORT.json",enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
