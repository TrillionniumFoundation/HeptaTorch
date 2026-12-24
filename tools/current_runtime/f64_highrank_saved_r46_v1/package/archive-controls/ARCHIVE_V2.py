import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in (p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

import io,tarfile
Q=json.loads(sys.stdin.read());O=Path(Q["output"]);assert not O.exists();O.mkdir(parents=True)
put(O/"CONTROLLER.py",Q["controller_text"].encode());put(O/"REQUEST.json",enc({k:v for k,v in Q.items()if k!="controller_text"}))
P=Path(Q["package"]);read(P/"SOURCE_INPUTS.json",Q["source_inputs"])
index=json.loads(read(P/"SOURCE_INPUTS.json"))
for name,expected in index["files"].items():read(P/name,expected)
for expected in Q["anchors"]:read(expected["path"],expected)
members={};snapshots={};roots={x["name"]:x["path"]for x in Q["sources"]}
for source in Q["sources"]:
 root=Path(source["path"]);assert root.is_dir()and not root.is_symlink()
 files=[]
 for p in sorted(root.rglob("*")):
  s=p.lstat();assert stat.S_ISDIR(s.st_mode)or stat.S_ISREG(s.st_mode),str(p)
  if stat.S_ISREG(s.st_mode):files.append(p)
 snapshots[str(root)]=sorted(p.relative_to(root).as_posix()for p in files)
 for p in files:
  name=source["name"]+"/"+p.relative_to(root).as_posix();assert name not in members and ".."not in Path(name).parts
  raw=read(p);members[name]={"source_path":str(p),**watch[str(p)]}
archive=P/"evidence"/(Q["name"]+".tar.xz");archive.parent.mkdir(parents=True,exist_ok=True)
if not Q.get("reuse_archive"):
 with archive.open("xb")as target:
  with tarfile.open(fileobj=target,mode="w:xz",preset=6,format=tarfile.PAX_FORMAT)as tar:
   for name,expected in sorted(members.items()):
    raw=read(expected["source_path"],expected);m=tarfile.TarInfo(name);m.size=len(raw);m.mode=0o444;m.uid=m.gid=m.mtime=0;m.uname=m.gname="";tar.addfile(m,io.BytesIO(raw))
  target.flush();os.fsync(target.fileno())
else:
 assert str(archive)==Q["reuse_archive"]
 assert Q["prior_failure"]["exit_code"]==1 and Q["prior_failure"]["output_complete"]and Q["prior_failure"]["output_durable"]and Q["prior_failure"]["terminal_publication_confirmed"]
archive_pin={"path":str(archive),**pin(read(archive))};seen=set();total=0
with tarfile.open(archive,mode="r:xz")as tar:
 for m in tar:
  assert m.isfile()and m.name in members and m.name not in seen and m.size==members[m.name]["bytes"]
  stream=tar.extractfile(m);assert stream is not None;raw=stream.read(m.size+1);assert pin(raw)=={k:members[m.name][k]for k in("bytes","sha256")};seen.add(m.name);total+=len(raw)
assert seen==set(members)
for root,names in snapshots.items():assert sorted(p.relative_to(root).as_posix()for p in Path(root).rglob("*")if p.is_file())==names
finish_watch()
mp=put(P/"evidence"/(Q["name"]+".MEMBERS.json"),enc({"schema":"heptatorch.f64-highrank.complete-evidence-members.r46.v1","roots":roots,"files":members,"file_count":len(members),"uncompressed_bytes":total,"all_source_bytes_and_nine_fields_unchanged":True,"archive_all_members_reread":True}))
report={"schema":"heptatorch.f64-highrank.complete-archive.r46.v1","status":"PASS_COMPLETE_READONLY_ARCHIVE","archive":archive_pin,"members":mp,"roots":roots,"files":len(members),"uncompressed_bytes":total,"anchors":Q["anchors"],"all_source_bytes_and_nine_fields_unchanged":True,"complete_archive_membership_and_bytes_verified":True,"numerical_tests_reexecuted":False,"source_inputs":Q["source_inputs"],"prior_archive_inventory_failure":Q.get("prior_failure"),"existing_archive_verified_without_recompression":bool(Q.get("reuse_archive"))}
rp=put(O/"REPORT.json",enc(report));put(P/"evidence"/(Q["name"]+".ARCHIVE.json"),enc(report))
print(json.dumps({"status":report["status"],"report":rp,"archive":archive_pin,"members":mp,"files":len(members),"uncompressed_bytes":total}),flush=True)
