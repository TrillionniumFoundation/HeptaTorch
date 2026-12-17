#!/usr/bin/env python3
"""Stream a scoped complete multi-root checkpoint with full member and physical readback."""
import argparse,gzip,hashlib,json,os,stat,tarfile,zipfile
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def digest(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def record(p):
 s=p.lstat();d={"mode":stat.S_IMODE(s.st_mode)}
 if stat.S_ISREG(s.st_mode):d.update(type="file",bytes=s.st_size,sha256=digest(p))
 elif stat.S_ISDIR(s.st_mode):d.update(type="directory")
 elif stat.S_ISLNK(s.st_mode):d.update(type="symlink",target=os.readlink(p))
 else:raise AssertionError("unsupported physical entry")
 identity={"device":s.st_dev,"inode":s.st_ino,"size":s.st_size,"mode":s.st_mode,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
 return d,identity
def read(f):
 h=hashlib.sha256();n=0
 for b in iter(lambda:f.read(1048576),b""):h.update(b);n+=len(b)
 return n,h.hexdigest()
def save(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+"\n")
p=argparse.ArgumentParser();p.add_argument("--spec",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
spec=json.loads(a.spec.read_text());out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
name=spec["name"];need(name and "/" not in name,"simple archive basename")
items=dict(spec["roots"]);items["checkpoint/source-spec.json"]=str(a.spec.resolve());items["checkpoint/pack-scoped.py"]=str(Path(__file__).resolve())
mapping={}
for prefix,path in items.items():
 root=Path(path).resolve(strict=True)
 need(not out.is_relative_to(root) and not root.is_relative_to(out),"output outside original roots")
 need(not prefix.startswith("/") and ".." not in Path(prefix).parts,"safe prefix")
 todo=[root]
 if root.is_dir():
  for base,dirs,files in os.walk(root,followlinks=False):
   todo.extend(Path(base)/x for x in sorted(dirs+files))
 for original in sorted(todo,key=str):
  member=prefix+("/"+original.relative_to(root).as_posix() if original!=root else "")
  need(member not in mapping,"no overlapping archive name")
  row,physical=record(original);mapping[member]={"source_path":str(original),"row":row,"physical":physical}
mapping=dict(sorted(mapping.items()))
save(out/"physical-originals-before.json",mapping)
manifest=out/(name+".manifest.jsonl.gz")
with gzip.open(manifest,"wt",encoding="utf8") as f:
 for member,d in mapping.items():f.write(json.dumps({"path":member,**d["row"]},sort_keys=True)+"\n")
archive=out/(name+".tar.gz")
with tarfile.open(archive,"w:gz",format=tarfile.PAX_FORMAT,compresslevel=6) as tf:
 for member,d in mapping.items():
  source=Path(d["source_path"]);row,physical=record(source);need(row==d["row"] and physical==d["physical"],"stable original before add")
  s=source.lstat();ti=tarfile.TarInfo(member);ti.mode=row["mode"];ti.uid=s.st_uid;ti.gid=s.st_gid;ti.mtime=s.st_mtime
  if row["type"]=="directory":ti.type=tarfile.DIRTYPE;tf.addfile(ti)
  elif row["type"]=="symlink":ti.type=tarfile.SYMTYPE;ti.linkname=row["target"];tf.addfile(ti)
  else:
   ti.type=tarfile.REGTYPE;ti.size=row["bytes"]
   with source.open("rb") as f:tf.addfile(ti,f)
seen=set()
with gzip.open(archive,"rb") as gz:
 with tarfile.open(fileobj=gz,mode="r|") as tf:
  for ti in tf:
   need(ti.name in mapping and ti.name not in seen,"exact unique original archive member")
   row=mapping[ti.name]["row"];need(ti.mode==row["mode"],"original mode")
   if row["type"]=="file":
    need(ti.isfile() and ti.size==row["bytes"],"file type and size")
    n,h=read(tf.extractfile(ti));need(n==row["bytes"] and h==row["sha256"],"complete original file bytes")
   elif row["type"]=="directory":need(ti.isdir(),"directory")
   else:need(ti.issym() and ti.linkname==row["target"],"link")
   seen.add(ti.name)
 need(seen==set(mapping),"entire exact archive census")
 while gz.read(1048576):pass
after={}
for member,d in mapping.items():
 row,physical=record(Path(d["source_path"]));need(row==d["row"] and physical==d["physical"],"all original bytes and physical identities unchanged")
 after[member]={"source_path":d["source_path"],"row":row,"physical":physical}
save(out/"physical-originals-after.json",after)
report={"schema":"heptatorch.complete-scoped-checkpoint.v1","status":"PASS_COMPLETE_SCOPED_ORIGINALS_ARCHIVE",
 "scope":spec["scope"],"entries":len(mapping),"files":sum(x["row"]["type"]=="file" for x in mapping.values()),
 "original_bytes":sum(x["row"].get("bytes",0) for x in mapping.values()),"roots":items,
 "archive":{"bytes":archive.stat().st_size,"sha256":digest(archive)},"manifest":{"bytes":manifest.stat().st_size,"sha256":digest(manifest)},
 "full_file_SHA256_modes_types_links_and_all_member_census":True,"full_gzip_CRC_EOF":True,
 "all_original_physical_identities_before_after_unchanged":True,
 "numerical_qualification_added_by_packaging":False}
verification=out/(name+".verification.json");save(verification,report)
files=[archive,manifest,verification];zpath=out/(name+".zip")
with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_STORED,allowZip64=True) as z:
 for item in files:z.write(item,item.name)
with zipfile.ZipFile(zpath) as z:
 need(z.namelist()==[item.name for item in files],"exact ZIP members")
 for item in files:
  with z.open(item.name) as f:n,h=read(f)
  need(n==item.stat().st_size and h==digest(item),"complete ZIP member and CRC")
 need(z.testzip() is None,"ZIP CRC")
ready={"status":"PASS_COMPLETE_SCOPED_ARCHIVE_READY_FOR_LIBRARY","path":str(zpath),"bytes":zpath.stat().st_size,"sha256":digest(zpath),
 "entries":report["entries"],"files":report["files"],"raw_file_bytes":report["original_bytes"],"scope":spec["scope"],
 "Library_created":False}
save(out/"archive-ready.json",ready);print(json.dumps(ready,sort_keys=True))
