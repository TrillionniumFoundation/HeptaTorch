#!/usr/bin/env python3
"""Restore the complete old 897 originals, the three missing sources, and the correction evidence."""
import argparse,hashlib,io,json,stat,tarfile
from pathlib import Path
INDEX_SHA256 = "d4fc5a60416ace2917fca9db07cc79b1ba188e78acb3e3d673fa6f2cee662bab"
CATALOG_SHA256 = "3ef120cf6aa5ffe6de8bc36703cc7b825a04d9227f649364b6599cebe272645d"
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p):
 p=Path(p);s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 b=p.read_bytes();z=p.lstat()
 assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 assert len(b)==s.st_size
 return b
def relative(s):
 p=Path(s);assert not p.is_absolute() and p.parts and ".." not in p.parts and "." not in p.parts
 assert p.as_posix()==s
 return p
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",required=True,type=Path);o=a.parse_args().output
 home=Path(__file__).resolve().parent
 raw_index=read(home/"archive-index.json");assert sha(raw_index)==INDEX_SHA256
 index=json.loads(raw_index);catalog=read(home/"complete-members.json")
 assert sha(catalog)==CATALOG_SHA256==index["catalog_sha256"] and len(catalog)==index["catalog_bytes"]
 items=json.loads(catalog)["files"]
 assert len(items)==index["files"] and len({r["logical_path"] for r in items})==len(items)
 assert sum(r["kind"] in ("previous-original","missing-source-correction") for r in items)==900
 assert sum(r["kind"]=="previous-original" for r in items)==897
 assert sum(r["kind"]=="missing-source-correction" for r in items)==3
 assert index["full_source_inputs"]==799 and index["standalone_full_restore"] is True
 chunks=[];offset=0
 for r in index["parts"]:
  b=read(home/relative(r["path"]))
  assert r["offset"]==offset and len(b)==r["bytes"] and sha(b)==r["sha256"]
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==r["git_blob_sha1"]
  chunks.append(b);offset+=len(b)
 archive=b"".join(chunks)
 assert len(archive)==index["archive_bytes"] and sha(archive)==index["archive_sha256"]
 assert hashlib.sha1(b"blob "+str(len(archive)).encode()+b"\0"+archive).hexdigest()==index["archive_git_blob_sha1"]
 assert not o.exists()
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz") as t:
  members=t.getmembers();names={m.name for m in members}
  expected={"complete-members.json"}|{"objects/"+r["sha256"] for r in items}
  assert len(members)==len(names)==index["cas_objects"]+1 and names==expected
  assert all(m.isfile() and m.mode==0o444 and m.uid==0 and m.gid==0 and m.mtime==0 for m in members)
  assert t.extractfile("complete-members.json").read()==catalog
  for r in items:
   b=t.extractfile("objects/"+r["sha256"]).read()
   assert len(b)==r["bytes"] and sha(b)==r["sha256"]
  o.mkdir(parents=True)
  for r in items:
   dest=o/relative(r["logical_path"]);dest.parent.mkdir(parents=True,exist_ok=True)
   b=t.extractfile("objects/"+r["sha256"]).read()
   with dest.open("xb") as f:f.write(b)
   dest.chmod(r["mode"])
   assert read(dest)==b and stat.S_IMODE(dest.lstat().st_mode)==r["mode"]
 assert {p.relative_to(o).as_posix() for p in o.rglob("*") if p.is_file()}=={r["logical_path"] for r in items}
 source_map=json.loads(read(o/"correction-records/observed-source-inputs-799.json"))
 assert len(source_map["files"])==799 and sha(read(o/"correction-records/observed-source-inputs-799.json"))==index["observed_source_map_sha256"]
 for r in source_map["files"]:
  p=o/relative(r["archive_path"]);b=read(p)
  assert len(b)==r["bytes"] and sha(b)==r["sha256"] and stat.S_IMODE(p.lstat().st_mode)==r["mode"]
 print(json.dumps(dict(status="PASS_COMPLETE_SOURCE799_RESTORE_ONLY",original_files=900,source_inputs=799,records=len(items),bytes=sum(r["bytes"] for r in items),native_execution_performed=False),sort_keys=True))
if __name__=="__main__":main()
