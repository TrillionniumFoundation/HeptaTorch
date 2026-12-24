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

import io,lzma,tarfile
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
for e in q["additional_pins"].values():read(e["path"],e)
prior_index=json.loads(read(q["prior_inventory"]["path"],q["prior_inventory"]));assert prior_index["count"]==17101 and prior_index["bytes"]==220782246 and prior_index["all_complete_bytes_and_nine_fields_double_read"]
prior_root=Path(prior_index["root"]);assert str(prior_root)==q["sources"][0]["root"]
for rel,e in prior_index["files"].items():
 p=prior_root/rel;assert str(p)==e["source"];read(p,e);actual={k.removeprefix("st_"):int(v)for k,v in watch[str(p)]["physical"].items()};assert actual==e["physical"],str(p);assert actual["mode"]&0o777==e["mode"]
assert len(prior_index["files"])==17101 and sum(e["bytes"]for e in prior_index["files"].values())==220782246
paths=[];dirs=[];roots={}
def scan(spec):
 prefix=spec["prefix"];R=Path(spec["root"]);assert Path(prefix).name==prefix and R.is_dir()and not R.is_symlink();pairs=[];ds=[prefix]
 starts=[R/g for g in spec["groups"]]if spec.get("groups")else[R]
 for D in starts:
  assert D.is_dir()and not D.is_symlink()
  if D!=R:ds.append(prefix+"/"+D.relative_to(R).as_posix())
  for p in sorted(D.rglob("*")):
   assert not p.is_symlink(),str(p)
   rel=prefix+"/"+p.relative_to(R).as_posix()
   if p.is_file():pairs.append((rel,p))
   elif p.is_dir():ds.append(rel)
   else:raise AssertionError(str(p))
 return pairs,ds
for spec in q["sources"]:
 ps,ds=scan(spec);paths.extend(ps);dirs.extend(ds);roots[spec["prefix"]]=dict(root=spec["root"],groups=spec.get("groups"))
assert len(paths)==len({rel for rel,p in paths})and len(dirs)==len(set(dirs))
files={};blobs={};blob_paths={}
for rel,p in paths:
 raw=read(p);row=dict(watch[str(p)]);files[rel]=row;sha=row["sha256"]
 if sha in blobs:assert blobs[sha]==pin(raw)
 else:blobs[sha]=pin(raw);blob_paths[sha]=p
M=dict(schema="heptatorch.complete-byte-evidence-archive.r46.v1",original_roots=roots,directories=sorted(dirs),files=files,contents=blobs,files_count=len(files),total_file_bytes=sum(e["bytes"]for e in files.values()),unique_contents=len(blobs),unique_content_bytes=sum(e["bytes"]for e in blobs.values()),same_bytes_deduplicated_without_hardlinks=True,all_original_physical_fields_retained=True)
mb=(json.dumps(M,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode();mp=put(O/"MANIFEST.json",mb)
print(json.dumps(dict(phase="ALL_INPUT_FILES_PINNED",files=M["files_count"],bytes=M["total_file_bytes"],unique_files=M["unique_contents"],unique_bytes=M["unique_content_bytes"])),flush=True)
archive=O/"complete-evidence.tar.xz"
def add(t,name,raw):
 info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o600;info.uid=info.gid=info.mtime=0;info.uname=info.gname="";t.addfile(info,io.BytesIO(raw))
with archive.open("xb")as dest:
 with lzma.LZMAFile(dest,"w",preset=3)as compressed:
  with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT)as tar:
   add(tar,"MANIFEST.json",mb)
   for sha,p in blob_paths.items():add(tar,"contents/"+sha,read(p,blobs[sha]))
 dest.flush();os.fsync(dest.fileno())
ap=dict(path=str(archive),**pin(read(archive)))
again=[];adirs=[]
for spec in q["sources"]:ps,ds=scan(spec);again.extend(rel for rel,p in ps);adirs.extend(ds)
assert set(again)==set(files)and set(adirs)==set(dirs)
finish_watch();rp=put(O/"REPORT.json",enc(dict(status="PASS_COMPLETE_EVIDENCE_ARCHIVE_CREATED",manifest=mp,archive=ap,files=M["files_count"],raw_bytes=M["total_file_bytes"],unique_contents=M["unique_contents"],unique_bytes=M["unique_content_bytes"],sources=q["sources"],additional_pins=q["additional_pins"],all_input_bytes_and9_reread_unchanged=True,all_input_membership_unchanged=True,actual_restore_complete=False,prior_failures_not_changed=True)))
print(json.dumps(dict(status="PASS_COMPLETE_EVIDENCE_ARCHIVE_CREATED",report=rp,manifest=mp,archive=ap,files=M["files_count"],raw_bytes=M["total_file_bytes"],unique_contents=M["unique_contents"],unique_bytes=M["unique_content_bytes"]),sort_keys=True),flush=True)
