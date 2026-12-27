#!/usr/bin/env python3
"""Apply the two exact client methods. No HIA/compiler/native execution."""
import argparse,ast,hashlib,json,os,pathlib
P=pathlib.Path
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def same(b,e):return pin(b)=={k:e[k]for k in("bytes","sha256")}
def read(path,e):
 assert not path.is_symlink()and path.is_file(),str(path)
 a=path.stat();b=path.read_bytes();assert a.st_ino==path.stat().st_ino and a.st_mtime_ns==path.stat().st_mtime_ns and same(b,e),str(path)
 return b
def checked_package(root):
 lock=json.loads((root/"LOCK.json").read_bytes());mb=read(root/"MANIFEST.json",lock["manifest"]);m=json.loads(mb)
 for name,e in m["files"].items():read(root/name,e)
 return m
def transform(role,raw,spec):
 s=spec["edits"][role];assert same(raw,s["before"]),(role,"complete client preimage")
 text=raw.decode()
 for edit in s["edits"]:
  assert text.count(edit["before_utf8"])==1
  text=text.replace(edit["before_utf8"],edit["after_utf8"],1)
 after=text.encode();assert same(after,s["after"])
 for edit in reversed(s["edits"]):
  assert text.count(edit["after_utf8"])==1
  text=text.replace(edit["after_utf8"],edit["before_utf8"],1)
 assert text.encode()==raw
 compile(after,"<client-source>","exec");return after
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",required=True,type=P);ap.add_argument("--output",required=True,type=P);q=ap.parse_args()
 root=P(__file__).resolve().parent;checked_package(root)
 spec=json.loads((root/"SOURCE_SPEC.json").read_bytes());before=json.loads((root/"PARENT_CLIENT28.json").read_bytes())
 assert not q.output.exists(),"output must be fresh"
 staged={};watched={}
 for role,rows in before.items():
  assert role in("client14","canonical-client14")and len(rows)==14
  staged[role]={}
  for name,e in rows.items():
   p=q.base_assembly/role/name;raw=read(p,e);watched[str(p)]=pin(raw)
   staged[role][name]=transform(role,raw,spec)if name=="heptatorch/_tensor.py"else raw
 q.output.mkdir(parents=True)
 output={};changed=[]
 for role,rows in staged.items():
  output[role]={}
  for name,b in rows.items():
   p=q.output/role/name;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
   assert p.read_bytes()==b;output[role][name]={"path":str(p.resolve()),**pin(b)}
   if not same(b,before[role][name]):changed.append(role+"/"+name)
 assert len(changed)==2
 for p,e in watched.items():read(P(p),e)
 report={"schema":"r47.complex32-warning-client-apply.v1","status":"PASS_EXACT_CLIENT28_TRANSFORM","files":output,"changed":changed,"unchanged":26,"source82":"not copied or edited by this client-only apply","native_executed":False,"torch_executed":False}
 (q.output/"REPORT.json").write_bytes(encode(report));print(json.dumps({"status":report["status"],"files":28,"changed":changed,"native_executed":False},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
