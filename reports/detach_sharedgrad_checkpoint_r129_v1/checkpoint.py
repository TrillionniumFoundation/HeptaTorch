import base64,gzip,hashlib,json,os,stat,sys,zipfile
from pathlib import Path
q=json.load(sys.stdin)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete capture "+str(p));b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable full capture")
 return b,stat.S_IMODE(a.st_mode)
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
o=Path(q["output"]);o.mkdir(parents=True,exist_ok=False);(o/"request.json").write_bytes(encode(q));cargo=o/"cargo";cargo.mkdir()
rows={};roots={};seen=set()
for scope in q["scopes"]:
 root=Path(scope["root"]);prefix=scope["prefix"];need(root.is_dir() and not root.is_symlink() and "/" not in prefix,"explicit capture root")
 current={}
 for p in sorted(root.rglob("*")):
  need(not p.is_symlink(),"no indirect capture entries")
  if p.is_file():
   rel=p.relative_to(root).as_posix();name=prefix+"/"+rel;need(name not in seen,"unique archive path");seen.add(name)
   raw,mode=read(p);w=dict(path=str(p),mode=mode,**pin(raw));rows[name]=w;current[rel]=w
 roots[prefix]=dict(path=str(root),files=len(current),bytes=sum(w["bytes"] for w in current.values()))
manifest=dict(schema="heptatorch.detach.shared-gradient.actual-checkpoint.r129.v1",files=rows,roots=roots,all_original_captures_complete=True,
 exact_selected_image=q["native"],external_readonly_build_and_private_environment_not_copied=True,Library_saved=False,
 qualification_scope="Only each original actual case/image scope; no qualification transferred to different images.")
manifest_raw=encode(manifest);(o/"manifest.json").write_bytes(manifest_raw);archive=o/q["filename"]
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for name,w in sorted(rows.items()):
  raw,mode=read(w["path"]);need(pin(raw)=={k:w[k] for k in ("bytes","sha256")} and mode==w["mode"],"original raw unchanged before archive")
  zi=zipfile.ZipInfo(name,(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|mode)<<16;z.writestr(zi,raw)
 zi=zipfile.ZipInfo("MANIFEST.json",(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(zi,manifest_raw)
with zipfile.ZipFile(archive) as z:
 need(set(z.namelist())==set(rows)|{"MANIFEST.json"} and len(z.namelist())==len(rows)+1,"complete archive census")
 need(z.read("MANIFEST.json")==manifest_raw,"whole included manifest")
 for name,w in rows.items():
  need(pin(z.read(name))=={k:w[k] for k in ("bytes","sha256")} and stat.S_IMODE(z.getinfo(name).external_attr>>16)==w["mode"],"every complete inverse byte and mode")
for scope in q["scopes"]:
 root=Path(scope["root"]);prefix=scope["prefix"];actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
 need(actual=={name[len(prefix)+1:] for name in rows if name.startswith(prefix+"/")},"original complete capture census unchanged")
for name,w in rows.items():
 raw,mode=read(w["path"]);need(pin(raw)=={k:w[k] for k in ("bytes","sha256")} and mode==w["mode"],"every complete original unchanged after inverse")
cargo_rows=[]
for spec in q["cargo"]:
 raw,mode=read(spec["path"]);need(pin(raw)==spec["pin"],"exact complete original report for cargo");gz=gzip.compress(raw,compresslevel=9,mtime=0)
 need(gzip.decompress(gz)==raw,"whole gzip inverse")
 encoded=base64.b64encode(gz).decode("ascii");parts=[]
 for index,start in enumerate(range(0,len(encoded),48000)):
  name=spec["label"]+".part%03d.b64"%index;text=(encoded[start:start+48000]+"\n").encode();(cargo/name).write_bytes(text);parts.append(dict(path=str(cargo/name),name=name,**pin(text)))
 need(base64.b64decode("".join((cargo/p["name"]).read_text().strip() for p in parts),validate=True)==gz,"all encoded parts exact complete gzip")
 cargo_rows.append(dict(label=spec["label"],source=spec["path"],original=pin(raw),gzip=pin(gz),parts=parts))
cargo_manifest=dict(schema="heptatorch.detach.shared-gradient.whole-report-cargo.r129.v1",files=cargo_rows,complete_original_bytes_recoverable=True,raw_Owner_and_custody_in_complete_checkpoint=True,Library_saved=False)
(cargo/"manifest.json").write_bytes(encode(cargo_manifest))
araw,amode=read(archive)
result=dict(status="PASS_COMPLETE_CHECKPOINT_AND_EVERY_FILE_INVERSE",archive=dict(path=str(archive),mode=amode,**pin(araw)),manifest=dict(path=str(o/"manifest.json"),**pin(manifest_raw)),files=len(rows),uncompressed_bytes=sum(w["bytes"] for w in rows.values()),roots=roots,cargo_manifest=dict(path=str(cargo/"manifest.json"),**pin(encode(cargo_manifest))),cargo_parts=sum(len(r["parts"]) for r in cargo_rows),all_complete_source_bytes_and_modes_unchanged=True,Library_saved=False,native_executed=False,Torch_executed=False)
(o/"summary.json").write_bytes(encode(result));print(json.dumps(result,sort_keys=True),flush=True)
