import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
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

import base64,io,lzma,tarfile
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);P=Path(q["publish"]);P.mkdir(parents=True,exist_ok=False)
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
started=time.monotonic();report={"schema":"heptatorch.f64norm.evidence-archive.r46.v1","group":q["group"],"status":"FAIL_PRESERVED"}
try:
 raw=read(q["manifest"]["path"],q["manifest"]);M=json.loads(raw)
 assert len(M)==q["files"]and sum(e["bytes"]for e in M.values())==q["bytes"]
 def safe(n):
  p=Path(n);assert not p.is_absolute()and n and all(c not in("","..",".")for c in p.parts)and p.as_posix()==n,n
 def add(t,n,b,mode):
  safe(n);a=tarfile.TarInfo(n);a.size=len(b);a.mode=mode;a.uid=0;a.gid=0;a.uname="";a.gname="";a.mtime=0;t.addfile(a,io.BytesIO(b))
 A=O/"complete.tar.xz"
 with tarfile.open(A,"w:xz",format=tarfile.PAX_FORMAT,preset=6)as t:
  add(t,"INVENTORY.json",raw,0o600)
  for n,e in sorted(M.items()):
   safe(n);b=read(e["source"],e);assert watch[e["source"]]["physical"]==e["physical"]and stat.S_IMODE(Path(e["source"]).lstat().st_mode)==e["mode"],n
   add(t,n,b,e["mode"])
 with A.open("rb")as f:os.fsync(f.fileno())
 archive=read(A);ap=dict(path=str(A),**pin(archive));encoded=base64.b85encode(archive);parts={}
 for i in range(0,len(encoded),524288):
  name="part-%04d.b85"%(i//524288);b=encoded[i:i+524288]+b"\n";e=put(P/name,b);read(P/name,e);parts[name]={k:e[k]for k in("bytes","sha256")}
 index={"schema":"heptatorch.f64norm.complete-evidence-archive.r46.v1","group":q["group"],"encoding":"python-base85-concatenated-lines","archive":pin(archive),"manifest":dict(member="INVENTORY.json",**pin(raw)),"files":len(M),"bytes":sum(e["bytes"]for e in M.values()),"parts":parts,"physical_nine_fields":list(F),"all_members_regular":True,"source_original_permissions_preserved":True}
 ip=put(P/"ARCHIVE.json",enc(index));read(P/"ARCHIVE.json",ip)
 decoded=base64.b85decode(b"".join(read(P/n,e).rstrip(b"\n")for n,e in sorted(parts.items())));assert pin(decoded)==pin(archive)
 D=O/"restored";D.mkdir();seen=set()
 with tarfile.open(fileobj=io.BytesIO(decoded),mode="r:xz")as t:
  for m in t:
   safe(m.name);assert m.isfile()and m.name not in seen and (m.name=="INVENTORY.json"or m.name in M),m.name;seen.add(m.name)
   expected=pin(raw)if m.name=="INVENTORY.json"else M[m.name];b=t.extractfile(m).read();assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
   dest=D/m.name;put(dest,b);os.chmod(dest,m.mode);read(dest,expected)
   if m.name!="INVENTORY.json":assert m.mode==M[m.name]["mode"]
 assert seen==set(M)|{"INVENTORY.json"}and {p.relative_to(D).as_posix()for p in D.rglob("*")if p.is_file()}==seen
 finish_watch()
 report.update(status="PASS_COMPLETE_ARCHIVE_AND_REAL_RESTORE",manifest=q["manifest"],source_files=len(M),source_bytes=sum(e["bytes"]for e in M.values()),archive=ap,public_index=ip,parts=len(parts),restored=str(D),all_source_bytes_and9_unchanged=True,all_original_modes_preserved=True,complete_membership_and_bytes_restored=True,seconds=time.monotonic()-started)
except Exception as e:report["error"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()};report["seconds"]=time.monotonic()-started
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(report=rp,status=report["status"],group=q["group"],index=report.get("public_index"),files=report.get("source_files"),archive=report.get("archive"),parts=report.get("parts"),error=report.get("error")),sort_keys=True))
sys.exit(0 if report["status"].startswith("PASS_")else 1)
