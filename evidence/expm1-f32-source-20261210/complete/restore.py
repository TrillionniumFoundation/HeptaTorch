#!/usr/bin/env python3
"""Restore every archived source/evidence file as a new independent regular file."""
import argparse,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def sha(raw):return hashlib.sha256(raw).hexdigest()
def safe(name):
 p=PurePosixPath(name)
 if str(p)!=name or p.is_absolute() or not p.parts or any(x in ("",".","..") for x in p.parts) or "\\" in name:raise ValueError("unsafe member path")
 return p
def restore(index_path,destination):
 index_path=Path(index_path).resolve(strict=True);index=json.loads(index_path.read_bytes())
 assert index["schema"]=="heptatorch.expm1-source.complete-archive.v1"
 destination=Path(destination)
 assert destination.is_absolute() and not destination.exists() and not destination.is_symlink(),"fresh absolute output"
 parts=[]
 for row in index["parts"]:
  path=index_path.parent/safe(row["file"])
  s=path.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  raw=path.read_bytes();assert len(raw)==row["bytes"] and sha(raw)==row["sha256"]
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
  parts.append(raw)
 archive=b"".join(parts);assert len(archive)==index["archive_bytes"] and sha(archive)==index["archive_sha256"]
 manifest_path=index_path.parent/safe(index["members_file"]);manifest_raw=manifest_path.read_bytes()
 assert sha(manifest_raw)==index["members_sha256"]
 members=json.loads(manifest_raw);assert len(members)==index["original_files"]
 expected={row["archive_path"]:row for row in members};assert len(expected)==len(members)
 for name in expected:safe(name)
 destination.mkdir(parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz") as stream:
  actual=stream.getmembers();assert len(actual)==len(expected)+1
  assert len({m.name for m in actual})==len(actual)
  assert all(m.isfile() and not m.issym() and not m.islnk() for m in actual)
  assert {m.name for m in actual}==set(expected)|{"complete-members.json"}
  for member in actual:
   safe(member.name);data=stream.extractfile(member).read()
   if member.name=="complete-members.json":
    assert data==manifest_raw;continue
   row=expected[member.name]
   assert len(data)==member.size==row["bytes"] and sha(data)==row["sha256"] and member.mode==row["mode"]
   target=destination/member.name;target.parent.mkdir(parents=True,exist_ok=True)
   assert target.resolve().is_relative_to(destination.resolve())
   with target.open("xb") as output:output.write(data)
   target.chmod(row["mode"])
   s=target.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"]
   assert target.read_bytes()==data
 files=[p for p in destination.rglob("*") if p.is_file()]
 assert len(files)==len(expected)
 return dict(status="PASS_COMPLETE_ORIGINAL_MEMBER_ROUNDTRIP",original_files=len(expected),original_bytes=sum(x["bytes"] for x in members),
  archive_sha256=index["archive_sha256"],all_bytes_modes_paths_preserved=True,all_restored_regular_single_link=True,
  symlinks_or_hardlinks_created=False,native_executed=False)
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("index",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
 print(json.dumps(restore(a.index,a.output),sort_keys=True),flush=True)
