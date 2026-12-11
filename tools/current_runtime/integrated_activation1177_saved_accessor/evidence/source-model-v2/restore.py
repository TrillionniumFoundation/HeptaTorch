#!/usr/bin/env python3
"""Verify fixed published parent CAS plus all delta parts, then restore every original byte and mode."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,stat,tarfile,tempfile
sha=lambda raw:hashlib.sha256(raw).hexdigest()
PARENT_COMMIT="2add84554b9c4c953db88e7aedbd99dd45211b6a"
PARENT_INDEX="bd74a6c7b791c632ac124f6dcf219c52f79ac9a5417bf1a2233d71808e54de80"
PARENT_MANIFEST="82d55a3770d0a6c98ca376cdb87095f02d02e3b9eb4c5ffa4eaff714459008c1"
PARENT_ARCHIVE="74e4ea516df9ff23eb32036989ed0c117f060e986cf88e234b149c5c2d2b253f"
PARENT_EVIDENCE="tools/current_runtime/integrated_activation1177_owned_view/evidence/source-model-v1"
def whole_file(path):
 path=Path(path);a=path.lstat()
 assert path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1
 raw=path.read_bytes();b=path.lstat()
 stamp=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 assert stamp(a)==stamp(b);return raw
def parent_cas(here,idx,tmp,needed):
 here=Path(here).resolve(strict=True)
 declaration=dict(repository="TrillionniumFoundation/HeptaTorch",commit=PARENT_COMMIT,
  evidence_path=PARENT_EVIDENCE,archive_index_sha256=PARENT_INDEX,
  manifest_sha256=PARENT_MANIFEST,archive_sha256=PARENT_ARCHIVE)
 assert idx["parent"]==declaration
 iraw=whole_file(here/"archive-index.json");assert sha(iraw)==PARENT_INDEX;pi=json.loads(iraw)
 mraw=whole_file(here/"pack/complete-members.json");assert sha(mraw)==PARENT_MANIFEST
 m=json.loads(mraw)
 assert m["files_count"]==len(m["files"])==1406 and m["raw_bytes"]==sum(r["bytes"] for r in m["files"].values())==138732501
 expected={r["sha256"] for r in m["files"].values()};assert len(expected)==m["unique_objects"]==1170
 archive=tmp/"parent.tar.xz";hh=hashlib.sha256();total=0
 with archive.open("xb") as out:
  for row in pi["parts"]:
   rel=PurePosixPath(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts and row["offset"]==total
   raw=whole_file(here/row["path"]);assert len(raw)==row["bytes"] and sha(raw)==row["sha256"]
   assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
   out.write(raw);hh.update(raw);total+=len(raw)
 assert len(pi["parts"])==3 and total==pi["archive_bytes"]==23986372 and hh.hexdigest()==pi["archive_sha256"]==PARENT_ARCHIVE
 raw=whole_file(archive)
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==pi["archive_git_blob_sha1"]
 seen=set()
 with tarfile.open(archive,"r:xz") as tf:
  for info in tf:
   assert info.isfile() and info.name not in seen and info.mode==0o444;seen.add(info.name)
   content=tf.extractfile(info).read();assert len(content)==info.size
   if info.name=="manifest.json":assert content==mraw
   else:
    assert info.name.startswith("cas/");h=info.name[4:];assert h in expected and sha(content)==h
    if h in needed:
     with (tmp/h).open("xb") as f:f.write(content)
 assert seen=={"manifest.json"}|{"cas/"+h for h in expected}
 assert len(expected&needed)==idx["reused_parent_objects"]==953
 return expected
def restore(here,out,parent_evidence):
 here=Path(here).resolve(strict=True);out=Path(out).absolute()
 idx=json.loads((here/"archive-index.json").read_bytes())
 mraw=(here/"pack/complete-members.json").read_bytes()
 assert sha(mraw)==idx["manifest_sha256"]=="8364bcfb2d204e5bd350929825152a184a0b2a24bed7ba5084864a87e5df7d88";m=json.loads(mraw)
 assert m["files_count"]==len(m["files"])==2541 and m["raw_bytes"]==sum(r["bytes"] for r in m["files"].values())==334615663
 expected={r["sha256"] for r in m["files"].values()};assert len(expected)==m["unique_objects"]
 assert not out.exists()
 with tempfile.TemporaryDirectory(prefix="verified-source-cas-",dir=out.parent) as tmp:
  tmp=Path(tmp);parent_expected=parent_cas(parent_evidence,idx,tmp,expected)
  added=expected-parent_expected;assert len(added)==idx["delta_objects"]==505
  archive=tmp/"complete.tar.xz";hh=hashlib.sha256();total=0
  with archive.open("xb") as dest:
   for row in idx["parts"]:
    rel=PurePosixPath(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts and row["offset"]==total
    raw=whole_file(here/row["path"]);assert len(raw)==row["bytes"] and sha(raw)==row["sha256"]
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
    dest.write(raw);hh.update(raw);total+=len(raw)
  assert len(idx["parts"])==2 and total==idx["archive_bytes"] and hh.hexdigest()==idx["archive_sha256"]
  raw=whole_file(archive)
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==idx["archive_git_blob_sha1"]
  seen=set()
  with tarfile.open(archive,"r:xz") as tf:
   for info in tf:
    assert info.isfile() and info.name not in seen and info.mode==0o444;seen.add(info.name)
    content=tf.extractfile(info).read();assert len(content)==info.size
    if info.name=="manifest.json":assert content==mraw
    else:
     assert info.name.startswith("cas/");h=info.name[4:];assert h in added and sha(content)==h
     with (tmp/h).open("xb") as f:f.write(content)
  assert seen=={"manifest.json"}|{"cas/"+h for h in added}
  assert all((tmp/h).is_file() for h in expected)
  out.mkdir()
  for name,row in sorted(m["files"].items()):
   rel=PurePosixPath(name);assert not rel.is_absolute() and ".." not in rel.parts
   raw=(tmp/row["sha256"]).read_bytes();assert len(raw)==row["bytes"]
   p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb") as f:f.write(raw)
   p.chmod(row["mode"]);s=p.lstat()
   assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"]
   assert p.read_bytes()==raw and sha(raw)==row["sha256"]
 return dict(status="PASS_COMPLETE_ORIGINAL_BYTES_MODES_PARENT_AND_ALL_DELTA_PARTS_RESTORATION",files=m["files_count"],bytes=m["raw_bytes"],objects=m["unique_objects"],tar_members=len(added)+1,parent_tar_members=len(parent_expected)+1,reused_objects=len(expected&parent_expected),delta_objects=len(added),parent_commit=PARENT_COMMIT,qualification_transferred=False)
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);a.add_argument("--parent-evidence",type=Path,required=True);args=a.parse_args()
 print(json.dumps(restore(Path(__file__).resolve().parent,args.output,args.parent_evidence),sort_keys=True))
if __name__=="__main__":main()
