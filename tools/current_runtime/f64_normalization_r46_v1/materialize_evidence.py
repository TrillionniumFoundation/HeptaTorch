import argparse,base64,hashlib,io,json,os,pathlib,stat,sys,tarfile,time,traceback
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(n):
 p=pathlib.Path(n)
 assert n and not p.is_absolute()and p.as_posix()==n and all(c not in("","..",".")for c in p.parts),n
 return p
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 a={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert a=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=a);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b,mode=0o600):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 assert not any(x.is_symlink()for x in(p.parent,*p.parent.parents))
 with p.open("xb")as f:f.write(b)
 os.chmod(p,mode);assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def finish():
 for p,e in list(watch.items()):read(p,e)
ap=argparse.ArgumentParser(description="Restore complete byte-pinned normalization evidence, including preserved failures.")
ap.add_argument("--evidence-index-sha256",required=True);ap.add_argument("--output",required=True);ap.add_argument("--groups",nargs="*")
a=ap.parse_args();P=pathlib.Path(__file__).resolve().parent;repo=P.parents[2];O=pathlib.Path(a.output).absolute();O.mkdir(parents=True,exist_ok=False)
R={"schema":"heptatorch.f64norm.public-evidence-restore.r46.v1","status":"FAIL_PRESERVED","groups":{}}
start=time.monotonic()
try:
 I=json.loads(read(P/"EVIDENCE_INDEX.json",a.evidence_index_sha256));groups=sorted(a.groups if a.groups is not None else I["groups"])
 assert groups and len(groups)==len(set(groups))and set(groups)<=set(I["groups"])
 for name in groups:
  safe(name);e=I["groups"][name];ip=repo/safe(e["repository_path"]);idx=json.loads(read(ip,e));assert idx["group"]==name
  parts=idx["parts"];assert parts and sorted(parts)==["part-%04d.b85"%i for i in range(len(parts))]
  z=base64.b85decode(b"".join(read(ip.parent/safe(n),v).rstrip(b"\n")for n,v in sorted(parts.items())))
  assert pin(z)==idx["archive"]
  D=O/name;D.mkdir();seen=set();M=None
  with tarfile.open(fileobj=io.BytesIO(z),mode="r:xz")as t:
   for item in t:
    n=item.name;safe(n);assert item.isfile()and n not in seen,n;seen.add(n)
    b=t.extractfile(item).read();assert len(b)==item.size
    if M is None:
     assert n==idx["manifest"]["member"]=="INVENTORY.json"and pin(b)=={k:idx["manifest"][k]for k in("bytes","sha256")}
     M=json.loads(b);assert len(M)==idx["files"]and sum(x["bytes"]for x in M.values())==idx["bytes"]
     assert all(set(x["physical"])==set(F)for x in M.values())
    else:
     assert n in M and pin(b)=={k:M[n][k]for k in("bytes","sha256")}and item.mode==M[n]["mode"],n
    eout=put(D/safe(n),b,item.mode);read(eout["path"],eout)
  assert M is not None and seen==set(M)|{"INVENTORY.json"}
  assert{p.relative_to(D).as_posix()for p in D.rglob("*")if p.is_file()}==seen
  R["groups"][name]={"files":len(M),"bytes":sum(x["bytes"]for x in M.values()),"archive":idx["archive"],"manifest":idx["manifest"],"public_index":e,"complete_membership_and_byte_identity":True,"original_modes_preserved":True}
 finish();R.update(status="PASS_PUBLIC_COMPLETE_EVIDENCE_RESTORE",files=sum(x["files"]for x in R["groups"].values()),bytes=sum(x["bytes"]for x in R["groups"].values()),all_bound_files_bytes_and9_unchanged=True,seconds=time.monotonic()-start)
except Exception as e:R["error"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
ref=put(O/"REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=ref,files=R.get("files"),bytes=R.get("bytes"),groups=list(R["groups"]),error=R.get("error")),sort_keys=True));sys.exit(0 if R["status"].startswith("PASS_")else 1)
