from pathlib import Path
import hashlib,json,os,stat,zipfile
root=Path("/tmp/heptatorch-final3485-entry-parameter-diagnostic-c10d-v1")
out=Path("/tmp/heptatorch-final3485-entry-parameter-diagnostic-complete-c10d-v1.zip")
files=sorted(p for p in root.rglob("*") if not p.is_dir())
def whole(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 b=p.read_bytes();t=p.lstat();assert (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns,t.st_nlink)
 return b,dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(s.st_mode),inode=s.st_ino,device=s.st_dev,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
records={}
with zipfile.ZipFile(out,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in files:
  raw,record=whole(p);name=p.relative_to(root).as_posix();records[name]=record
  info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|record["mode"])<<16;info.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 manifest=(json.dumps(records,sort_keys=True,indent=2)+"\n").encode()
 z.writestr("complete-manifest.json",manifest)
os.chmod(out,0o644)
with zipfile.ZipFile(out) as z:
 assert z.namelist()==list(records)+["complete-manifest.json"]
 assert z.read("complete-manifest.json")==manifest
 for name,record in records.items():
  raw=z.read(name);assert len(raw)==record["bytes"] and hashlib.sha256(raw).hexdigest()==record["sha256"]
  assert stat.S_IMODE(z.getinfo(name).external_attr>>16)==record["mode"]
  assert whole(root/name)[1]==record
 assert z.testzip() is None
assert sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if not p.is_dir())==list(records)
raw,record=whole(out)
report=dict(schema="heptatorch.finite-native-compile-diagnostic.complete-archive.v1",status="PASS_COMPLETE_ORIGINAL_DIAGNOSTIC_ARCHIVE",archive=dict(path=str(out),**record),files=records,original_files=len(records),original_bytes=sum(r["bytes"] for r in records.values()),original_inputs_unchanged=True,numeric_or_cold_qualification=False)
p=out.with_suffix(".readback.json")
with p.open("x") as f:os.fchmod(f.fileno(),0o644);json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(dict(status=report["status"],archive=report["archive"],original_files=len(records),readback=whole(p)[1]),sort_keys=True))
