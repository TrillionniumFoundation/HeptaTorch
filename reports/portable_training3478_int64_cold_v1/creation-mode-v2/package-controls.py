import base64,hashlib,json,os,stat,zipfile
from pathlib import Path
ROOT=Path("/tmp/heptatorch-e891-cold-mode-c10d-v2");OUT=Path("/tmp/heptatorch-e891-cold-mode-publication-c10d-v2");OUT.mkdir()
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def ident(p):return {k:getattr(p.lstat(),k) for k in FIELDS}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def jb(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
entries=[]
for p in sorted(ROOT.rglob("*")):
 relative=p.relative_to(ROOT).as_posix();s=p.lstat();mode=stat.S_IMODE(s.st_mode)
 if p.is_symlink():row={"path":relative,"type":"symlink","mode":mode,"target":os.readlink(p)}
 elif p.is_dir():row={"path":relative+"/","type":"directory","mode":mode}
 else:
  before=ident(p);assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  raw=p.read_bytes();assert before==ident(p)
  row={"path":relative,"type":"file","mode":mode,**pin(raw),"physical_identity":before}
 entries.append(row)
manifest={"schema":"heptatorch.e891.cold-mode-controls.complete-originals.v1","source_root":str(ROOT),"entries":entries,"exclusions":[],"scope":"complete finite source/control originals, not a complete77 source or native build"}
manifest_raw=jb(manifest);(OUT/"manifest.json").write_bytes(manifest_raw)
archive=OUT/"Complete_E891_Cold_CreationMode_Controls_v2.zip"
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for row in entries:
  kind=row["type"];p=ROOT/row["path"];raw=b"" if kind=="directory" else (row["target"].encode() if kind=="symlink" else p.read_bytes())
  if kind=="file":assert pin(raw)=={"bytes":row["bytes"],"sha256":row["sha256"]}
  info=zipfile.ZipInfo(row["path"],(2020,1,1,0,0,0));info.create_system=3
  info.external_attr=({"directory":stat.S_IFDIR,"file":stat.S_IFREG,"symlink":stat.S_IFLNK}[kind]|row["mode"])<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw)
 info=zipfile.ZipInfo("__complete_original_manifest__.json",(2020,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,manifest_raw)
with zipfile.ZipFile(archive) as z:
 assert len(z.infolist())==len(entries)+1 and set(z.namelist())=={x["path"] for x in entries}|{"__complete_original_manifest__.json"}
 for row in entries:
  info=z.getinfo(row["path"]);raw=z.read(info);assert stat.S_IMODE(info.external_attr>>16)==row["mode"]
  if row["type"]=="file":assert pin(raw)=={"bytes":row["bytes"],"sha256":row["sha256"]}
  elif row["type"]=="symlink":assert stat.S_ISLNK(info.external_attr>>16) and raw.decode()==row["target"]
  else:assert info.is_dir() and not raw
 assert z.read("__complete_original_manifest__.json")==manifest_raw and z.testzip() is None
for row in entries:
 p=ROOT/row["path"]
 if row["type"]=="file":assert ident(p)==row["physical_identity"] and pin(p.read_bytes())=={"bytes":row["bytes"],"sha256":row["sha256"]}
 elif row["type"]=="symlink":assert os.readlink(p)==row["target"]
report={"status":"PASS_COMPLETE_FINITE_COLD_MODE_CONTROL_ARCHIVE_ONLY","archive":pin(archive.read_bytes()),"manifest":pin(manifest_raw),"entries":len(entries),"original_files":sum(x["type"]=="file" for x in entries),"original_bytes":sum(x.get("bytes",0) for x in entries),"symlinks":sum(x["type"]=="symlink" for x in entries),"all_original_inputs_unchanged":True,"full_source_or_native_executed":False}
(OUT/"readback.json").write_bytes(jb(report));print(json.dumps(report,sort_keys=True))
