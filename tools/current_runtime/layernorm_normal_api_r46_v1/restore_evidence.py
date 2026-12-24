#!/usr/bin/env python3
"""Restore the complete LayerNorm qualification corpus; prior physical identities remain historical."""
import argparse,base64,hashlib,io,json,os,stat,tarfile,time
from pathlib import Path,PurePosixPath
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def nine(s):return {k:getattr(s,"st_"+k) for k in ("dev","ino","mode","nlink","uid","gid","size","mtime_ns","ctime_ns")}
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,(str(p),"regular single-link file")
 with p.open("rb")as f:
  assert nine(os.fstat(f.fileno()))==nine(s);b=f.read();assert nine(os.fstat(f.fileno()))==nine(s)
 assert nine(p.lstat())==nine(s)
 if e is not None:assert len(b)==e["bytes"] and digest(b)==e["sha256"],str(p)
 return b
def pin(p):
 b=read(p);return {"path":str(p),"bytes":len(b),"sha256":digest(b)}
def put(p,b,mode=0o644):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert read(p)==b;return pin(p)
def safe(rel):
 p=PurePosixPath(rel);assert not p.is_absolute() and p.parts and all(s not in ("",".","..")for s in p.parts) and str(p)==rel,rel
 return p
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",default=str(Path(__file__).resolve().parent));ap.add_argument("--evidence-sha256",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 K=Path(a.package).resolve(strict=True);eb=read(K/"EVIDENCE.json");assert digest(eb)==a.evidence_sha256;E=json.loads(eb);assert E["schema"]=="heptatorch.layernorm.complete-cas-evidence.r46.v1"
 O=Path(a.output);O.mkdir(parents=True,exist_ok=False);T=O/"transport";T.mkdir();A=T/"complete-evidence.tar.xz";H=hashlib.sha256();size=0
 with A.open("xb")as f:
  for e in E["parts"]:
   s=read(K/e["path"],e);assert s.endswith(b"\n")and not s[:-1].endswith(b"\n");b=base64.b64decode(s[:-1],validate=True);assert base64.b64encode(b)+b"\n"==s
   assert len(b)==e["decoded_bytes"] and digest(b)==e["decoded_sha256"];H.update(b);size+=len(b);f.write(b)
  f.flush();os.fsync(f.fileno())
 assert (size,H.hexdigest())==(E["archive"]["bytes"],E["archive"]["sha256"])
 objects=O/"objects";objects.mkdir();seen=set();M=None
 with tarfile.open(A,"r|xz")as tar:
  for member in tar:
   assert member.isfile() and not member.issparse(),member.name
   if M is None:
    assert member.name=="MANIFEST.json" and member.size==E["manifest"]["bytes"]
    f=tar.extractfile(member);b=f.read();assert digest(b)==E["manifest"]["sha256"];M=json.loads(b);put(O/"ORIGINAL_FILES.json",b)
    assert M["logical_files"]==E["logical_files"] and M["logical_bytes"]==E["logical_bytes"]
    assert len(M["files"])==M["logical_files"] and sum(e["bytes"]for e in M["files"].values())==M["logical_bytes"]
    assert len(M["objects"])==E["unique_objects"]
    continue
   assert member.name.startswith("contents/");h=member.name[9:];assert len(h)==64 and all(c in "0123456789abcdef"for c in h) and h in M["objects"] and h not in seen
   e=M["objects"][h];assert member.size==e["bytes"];seen.add(h);f=tar.extractfile(member);target=objects/h;hh=hashlib.sha256();n=0
   with target.open("xb")as g:
    while True:
     b=f.read(1048576)
     if not b:break
     hh.update(b);n+=len(b);g.write(b)
    g.flush();os.fsync(g.fileno())
   assert (n,hh.hexdigest())==(e["bytes"],h);assert pin(target)["sha256"]==h
 assert M is not None and seen==set(M["objects"])
 R=O/"restored";R.mkdir();restored={}
 for rel,e in sorted(M["files"].items()):
  path=R/str(safe(rel));path.parent.mkdir(parents=True,exist_ok=True);src=objects/e["sha256"];mode=e["mode"];assert mode&0o7000==0
  h=hashlib.sha256();n=0
  with src.open("rb")as f,path.open("xb")as g:
   while True:
    b=f.read(1048576)
    if not b:break
    n+=len(b);h.update(b);g.write(b)
   g.flush();os.fsync(g.fileno())
  os.chmod(path,mode);assert (n,h.hexdigest())==(e["bytes"],e["sha256"]);b=read(path,e);s=path.lstat()
  assert stat.S_IMODE(s.st_mode)==mode
  restored[rel]={"bytes":len(b),"sha256":digest(b),"mode":mode,"new_physical":nine(s),"original_physical":e["original_physical"],"original_source":e["source"]}
 assert sorted(str(p.relative_to(R))for p in R.rglob("*")if p.is_file())==sorted(M["files"])
 ip=put(O/"RESTORED_FILES.json",enc({"schema":"heptatorch.layernorm.restored-full-nine-fields.r46.v1","files":restored,"old_physical_identities_not_claimed":True}))
 report={"schema":"heptatorch.layernorm.complete-evidence-restoration.r46.v1","status":"PASS_COMPLETE_ORIGINAL_BYTES_MODES_AND_NEW_PHYSICAL_BINDINGS","files":len(restored),"bytes":sum(e["bytes"]for e in restored.values()),"unique_objects":len(seen),"all_objects_and_restored_files_independently_reread":True,"original_physical_identities_retained_only_as_history":True,"stopped_geometry_task_resumed":False,"evidence":pin(K/"EVIDENCE.json"),"manifest":pin(O/"ORIGINAL_FILES.json"),"restored_files":ip,"root":str(R),"external_dependencies":E["external_dependencies"],"H_authority_claimed":False}
 rp=put(O/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp,"files":report["files"],"bytes":report["bytes"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
