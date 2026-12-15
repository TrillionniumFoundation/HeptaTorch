#!/usr/bin/env python3
"""Verify the complete original compact archive; restore only regular member bytes."""
from pathlib import Path,PurePosixPath
from decimal import Decimal
import hashlib,json,os,stat,tarfile,zipfile
R=Path("/tmp/heptatorch_runtime_raw220_compact_v1")
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def metadata(p):
 s=p.lstat();return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,nlink=s.st_nlink)
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 with os.fdopen(fd,"wb")as f:os.fchmod(f.fileno(),mode);f.write(b)
 assert p.read_bytes()==b and not p.is_symlink()
zip_path=R/"original.zip";before=metadata(zip_path);raw=zip_path.read_bytes()
assert len(raw)==3079431 and hashlib.sha256(raw).hexdigest()=="0b5fe4d717a2eeb6ccd23d2c7d67309d96ea496d5dffd4964f07c7d7069ecd68"
outer=R/"original-zip-members";outer.mkdir(mode=0o700)
with zipfile.ZipFile(zip_path)as z:
 infos=z.infolist()
 assert {i.filename for i in infos}=={"native-evidence.tar","manifest.json","SHA256SUMS"} and len(infos)==3
 assert sum(i.file_size for i in infos)<32*1024*1024
 for i in infos:
  assert i.flag_bits&1==0 and not i.is_dir()
  b=z.read(i.filename);assert len(b)==i.file_size
  write(outer/i.filename,b)
m=json.loads((outer/"manifest.json").read_bytes())
assert m["schema"]=="heptatorch-evidence-archive-v1" and m["qualification"]=="transport-only" and not m["missing_inputs"]
tar_raw=(outer/"native-evidence.tar").read_bytes()
assert len(tar_raw)==20623360==m["archive"]["size"]
assert hashlib.sha256(tar_raw).hexdigest()==m["archive"]["sha256"]=="a616b059c60fc4b9a986d833ca10c0ce46cf6e8aa199abf30abd302f27c2315b"
assert (outer/"SHA256SUMS").read_text()==m["archive"]["sha256"]+"  native-evidence.tar\n"+hashlib.sha256((outer/"manifest.json").read_bytes()).hexdigest()+"  manifest.json\n"
out=R/"original-regular";out.mkdir(mode=0o700)
rows=m["members"];assert len(rows)==124 and len({x["path"] for x in rows})==124
physical={};link_rows=[];directory_rows=[];regular_total=0
with tarfile.open(outer/"native-evidence.tar","r:")as t:
 members=t.getmembers();assert [v.name for v in members]==[v["path"] for v in rows]
 for ti,row in zip(members,rows):
  name=row["path"];path=PurePosixPath(name)
  assert str(path)==name and not path.is_absolute() and ".." not in path.parts and len(path.parts)>1
  assert path.parts[0] in m["source_roots"]
  assert ti.mode==int(row["mode"],8) and ti.uid==row["uid"] and ti.gid==row["gid"]
  assert int(Decimal(ti.pax_headers.get("mtime",str(ti.mtime)))*1000000000)==row["mtime_ns"]
  if row["kind"]=="directory":
   assert ti.isdir();directory_rows.append(row);continue
  if row["kind"]=="symlink":
   assert ti.issym() and ti.linkname==row["target"]
   assert hashlib.sha256(os.fsencode(ti.linkname)).hexdigest()==row["target_sha256"]
   link_rows.append(row);continue
  assert row["kind"]=="file" and (ti.isfile() or ti.islnk())
  if ti.islnk():assert ti.linkname==row["hardlink_to"]
  b=t.extractfile(ti).read()
  assert len(b)==row["size"] and hashlib.sha256(b).hexdigest()==row["sha256"]
  dest=out/name;write(dest,b,int(row["mode"],8))
  physical[name]=dict(identity=pin(b),new_physical=metadata(dest),original_archive=row)
  regular_total+=len(b)
assert len(physical)==94 and len(link_rows)==5 and len(directory_rows)==25
assert metadata(zip_path)==before
report=dict(schema="heptatorch.saved-original220.compact.complete-transport.v1",
 status="PASS_FULL_ZIP_TAR_MEMBER_BYTES",original_zip=pin(raw),archive=pin(tar_raw),
 manifest=pin((outer/"manifest.json").read_bytes()),checksum=pin((outer/"SHA256SUMS").read_bytes()),
 members=124,regular_files=94,regular_bytes=regular_total,directories=directory_rows,
 symlinks_metadata_only=link_rows,complete_regular_files=physical,
 original_roots=m["source_roots"],new_physical_root=str(out),
 symlinks_followed=False,symlinks_materialized=False,historical_inode_recreated=False,
 private_12567_installed_member_bodies_available=False,product_executed=False,reader_executed=False)
text=json.dumps(report,indent=2,sort_keys=True)+"\n";write(R/"full-transport-result.json",text.encode())
print(json.dumps(dict(status=report["status"],report=pin(text.encode()),files=len(physical),members=124,bytes=regular_total,root=str(out))))
