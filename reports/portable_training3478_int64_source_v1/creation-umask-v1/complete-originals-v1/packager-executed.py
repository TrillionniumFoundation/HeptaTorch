import hashlib,json,os,stat,sys,zipfile
from pathlib import Path
ROOT=Path("/tmp/heptatorch-e891-source-mode-controls-ai395-c10d-v1")
OUT=Path("/tmp/heptatorch-e891-source-mode-controls-ai395-c10d-v1-archive")
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def physical(p):return {k:getattr(p.lstat(),k) for k in FIELDS}
def raw(p):
 a=physical(p);need(stat.S_ISREG(a["st_mode"]) and a["st_nlink"]==1,"ordinary independent input")
 b=p.read_bytes();need(a==physical(p) and len(b)==a["st_size"],"complete stable input");return b,a
def jb(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def save(p,b):
 need(not p.exists() and not p.is_symlink(),"fresh archive artifact")
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete artifact readback")
need(ROOT.resolve(strict=True)==ROOT and OUT.parent.resolve(strict=True)==OUT.parent and not OUT.exists(),"separate fresh archive")
OUT.mkdir()
save(OUT/"executed.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode())
entries=[]
for p in sorted(ROOT.rglob("*")):
 need(not p.is_symlink(),"no unrecorded link")
 rel=p.relative_to(ROOT).as_posix();m=p.lstat().st_mode
 if stat.S_ISDIR(m):entries.append({"path":rel+"/","type":"directory","mode":stat.S_IMODE(m)})
 else:
  b,identity=raw(p);entries.append({"path":rel,"type":"file","mode":stat.S_IMODE(m),**pin(b),"physical_identity":identity})
manifest={"schema":"heptatorch.e891.mode-controls.complete-originals.v1","source":str(ROOT),"entries":entries,"files":sum(r["type"]=="file" for r in entries),"original_bytes":sum(r.get("bytes",0) for r in entries),"exclusions":[],"numeric_qualification":False}
manifest_raw=jb(manifest);save(OUT/"manifest.json",manifest_raw)
archive=OUT/"Complete_E891_CreationMode_Controls_Originals_v1.zip"
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
 for r in entries:
  info=zipfile.ZipInfo(r["path"],(2020,1,1,0,0,0));info.create_system=3
  info.external_attr=((stat.S_IFDIR if r["type"]=="directory" else stat.S_IFREG)|r["mode"])<<16
  info.compress_type=zipfile.ZIP_DEFLATED
  b=b"" if r["type"]=="directory" else raw(ROOT/r["path"])[0]
  if r["type"]=="file":need(pin(b)=={"bytes":r["bytes"],"sha256":r["sha256"]},"whole original input")
  z.writestr(info,b)
 info=zipfile.ZipInfo("__complete_original_manifest__.json",(2020,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED
 z.writestr(info,manifest_raw)
archive.chmod(0o644)
with zipfile.ZipFile(archive) as z:
 need(set(z.namelist())=={r["path"] for r in entries}|{"__complete_original_manifest__.json"} and len(z.infolist())==len(entries)+1,"bidirectional whole archive population")
 for r in entries:
  info=z.getinfo(r["path"]);b=z.read(info)
  need(stat.S_IMODE(info.external_attr>>16)==r["mode"],"whole original mode")
  if r["type"]=="file":need(pin(b)=={"bytes":r["bytes"],"sha256":r["sha256"]} and not info.is_dir(),"whole original bytes and CRC")
  else:need(info.is_dir() and b==b"","whole original directory")
 need(z.read("__complete_original_manifest__.json")==manifest_raw and z.testzip() is None,"whole manifest CRC and EOF")
for r in entries:
 if r["type"]=="file":
  b,identity=raw(ROOT/r["path"]);need(identity==r["physical_identity"] and pin(b)=={"bytes":r["bytes"],"sha256":r["sha256"]},"all original physical files unchanged")
report={"status":"PASS_COMPLETE_FINITE_MODE_CONTROL_ORIGINAL_ARCHIVE_ONLY","manifest":pin(manifest_raw),"archive":dict(path=str(archive),**pin(archive.read_bytes())),"original_files":manifest["files"],"original_bytes":manifest["original_bytes"],"entries":len(entries),"all_original_files_unchanged":True,"compiler_executed":False,"native_application_executed":False}
save(OUT/"readback.json",jb(report))
print(json.dumps(report,sort_keys=True),flush=True)
