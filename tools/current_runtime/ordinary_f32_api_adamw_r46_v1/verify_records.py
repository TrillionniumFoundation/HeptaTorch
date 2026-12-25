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

def verify(ns,root,out):
 inventory(ns,"LOCK.json");Q=parse(read(ns/"RECORDS_BUNDLE.json"));I=parse(read(root/"INDEX.json",Q["index"]))
 assert not out.exists();out.mkdir(parents=True,mode=0o700)
 files=root/"files";assert {p.relative_to(files).as_posix()for p in files.rglob("*")if p.is_file()}==set(I["files"])
 for rel,e in I["files"].items():
  safe(rel);read(files/rel,e["public"]);assert not(files/rel).is_symlink()
 def get(rel):return parse(read(files/rel,I["files"][rel]["public"]))
 P=get("controls/PLAN.json");M=get("QUALIFICATIONS.json");ids=[r["id"]for r in P["cases"]]
 assert len(ids)==len(set(ids))==124 and M["case_ids"]==ids and M["policy"]==P["comparison_policy"]
 assert M["public_plan"]==pin(read(files/"controls/PLAN.json"))and M["original_plan"]==I["files"]["controls/PLAN.json"]["original"]
 for n in("worker.py","compare.py","CAPTURE.py","helpers/owner_observer.py","helpers/owner_client.py"):
  e=I["files"]["controls/"+n];assert not e["projected"]and e["original"]==e["public"]
 dataset_checks={};original_ref=files/"datasets/reference/actual/REPORT.json";R=get("datasets/reference/actual/REPORT.json");assert R["backend"]=="torch"
 for label in("reference","baseline","candidate122","candidate124"):
  A=get("datasets/"+label+"/actual/REPORT.json");dm=M["datasets"][label]
  assert[x["id"]for x in A["cases"]]==ids and A["plan_sha256"]==M["original_plan"]["sha256"]and dm["cases"]==124
  owner=replay=frames=0
  for row in A["cases"]:
   base="datasets/"+label+"/actual/"+row["id"]+"/";assert get(base+"RESULT.json")==row and row["status"]=="CAPTURED"
   if label=="reference":continue
   assert row["owner"]["only_descriptor_pages_remain"]and row["owner"]["all_eight_tables_checked"]and row["replay"]["all_wire_bytes_equal"]
   owner+=1;replay+=1
   for name in("requests.frames.bin","responses.frames.bin"):
    n=base+"native/"+name;r=base+"replay/"+name
    assert I["files"][n]["original"]==I["files"][n]["public"]==I["files"][r]["original"]==I["files"][r]["public"]
    assert read(files/n)==read(files/r)
   b=read(files/(base+"native/requests.frames.bin"));at=count=0
   while at<len(b):
    magic,size=struct.unpack_from("<8sQ",b,at);assert magic==b"HTOWNR01"and at+16+size<=len(b);at+=16+size;count+=1
   assert count==row["replay"]["frames"];frames+=count
   full=get(base+"replay/full-owner-replay.json");assert full["status"]=="PASS"and full["reads"]==row["replay"]["owner_reads"]
  assert(owner,replay,frames)==(dm["owner"],dm["replay"],dm["frames"])
  dataset_checks[label]={"cases":124,"owner":owner,"replay":replay,"frames":frames,"all_case_RESULT_rows_equal_aggregate":True,"all_original_wire_bytes_preserved":True}
 comparisons={}
 for label,expected in(("baseline",0),("candidate122",122),("candidate124",124)):
  actual=files/"datasets"/label/"actual/REPORT.json";dest=out/(label+"-COMPARISON.json")
  argv=[sys.executable,"-I","-B","-S",str(files/"controls/compare.py"),"--plan",str(files/"controls/PLAN.json"),"--reference",str(original_ref),"--actual",str(actual),"--output",str(dest)]
  p=subprocess.run(argv,capture_output=True,env={"PATH":""},timeout=300);put(out/(label+".stdout"),p.stdout);put(out/(label+".stderr"),p.stderr)
  assert p.returncode==(0 if expected==124 else 1)and not p.stderr
  C=parse(read(dest));original=read(files/"datasets"/label/"COMPARISON.json");Old=parse(original)
  assert C["cases"]==C["owner"]==C["replay"]==124 and C["passed"]==expected and C["policy"]==P["comparison_policy"]
  for k,path in(("plan",files/"controls/PLAN.json"),("reference",original_ref),("actual",actual)):
   assert C["inputs"][k]==dict(path=str(path),**pin(read(path)))
  prior=copy.deepcopy(C);prior["inputs"]=Old["inputs"];assert enc(prior)==original
  comparisons[label]={"cases":124,"passed":expected,"owner":124,"replay":124,"original_comparer":I["files"]["controls/compare.py"]["public"],"computed":pin(read(dest)),"public_original_comparison":pin(original),"only_inputs_identity_fields_changed":True,"complete_comparison_input_inverse":True,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr)}
 inventory(ns,"LOCK.json")
 report={"status":"PASS_ORIGINAL124_RECORDED_COMPARISONS_AND_WIRE_INTEGRITY","dataset_checks":dataset_checks,"comparisons":comparisons,"current_native":M["native"],"current124_passed":124,"historical_baseline_passed":0,"historical_candidate_passed":122,"original3918_separately_recorded":M["original_3918_separate"],"records_recomparison_only":True,"new_native_Torch_or_compiler_executed":False,"full_pytorch_rewrite_complete":False}
 put(out/"REPORT.json",enc(report));return report
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--records",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 r=verify(Path(__file__).absolute().parent,Path(a.records).absolute(),Path(a.output).absolute());print(json.dumps(r,sort_keys=True))
if __name__=="__main__":main()
