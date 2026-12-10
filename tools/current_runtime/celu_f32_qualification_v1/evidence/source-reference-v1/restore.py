#!/usr/bin/env python3
"""Verify every archived byte and optionally restore into one fresh directory."""
import argparse,hashlib,json,os,stat,tarfile,tempfile
from pathlib import Path,PurePosixPath
def sha(data):return hashlib.sha256(data).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def run():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--directory",type=Path,default=Path(__file__).resolve().parent)
 ap.add_argument("--output",type=Path)
 a=ap.parse_args();base=a.directory.resolve(strict=True)
 index=json.loads((base/"archive-index.json").read_bytes())
 manifest_raw=(base/"complete-members.json").read_bytes()
 need(sha(manifest_raw)==index["manifest_sha256"],"complete original manifest")
 manifest=json.loads(manifest_raw)
 with tempfile.TemporaryDirectory(prefix="heptatorch-celu-cas-") as tmp:
  temp=Path(tmp);archive=temp/"complete.cas.tar.xz"
  h=hashlib.sha256();total=0
  with archive.open("xb") as out:
   for part in index["parts"]:
    raw=(base/part["path"]).read_bytes()
    need(len(raw)==part["bytes"] and sha(raw)==part["sha256"],"whole archive part "+part["path"])
    need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==part["git_blob_sha1"],"Git blob "+part["path"])
    out.write(raw);h.update(raw);total+=len(raw)
  need(total==index["archive_bytes"] and h.hexdigest()==index["archive_sha256"],"whole concatenated archive")
  expected={"manifest.json":dict(bytes=len(manifest_raw),sha256=sha(manifest_raw))}
  for row in manifest["files"]:
   name="objects/"+row["sha256"]
   if name in expected:need(expected[name]["bytes"]==row["bytes"],"one hash one length")
   expected[name]=dict(bytes=row["bytes"],sha256=row["sha256"])
  seen=set()
  with tarfile.open(archive,"r:xz") as tf:
   for member in tf:
    need(member.name in expected and member.name not in seen and member.isfile(),"exact regular CAS member")
    need(member.mode==0o400 and member.uid==0 and member.gid==0 and member.mtime==0,"deterministic tar metadata")
    raw=tf.extractfile(member).read();want=expected[member.name]
    need(len(raw)==want["bytes"] and sha(raw)==want["sha256"],"all complete member bytes")
    if member.name=="manifest.json":need(raw==manifest_raw,"internal and external complete manifest")
    else:(temp/member.name.rsplit("/",1)[1]).write_bytes(raw)
    seen.add(member.name)
  need(seen==set(expected),"no missing or extra archive member")
  if a.output is not None:
   a.output.mkdir(parents=True,exist_ok=False);out=a.output.resolve(strict=True)
   for row in manifest["files"]:
    p=PurePosixPath(row["path"])
    need(not p.is_absolute() and ".." not in p.parts and "." not in p.parts,"safe relative restore path")
    dest=out.joinpath(*p.parts);dest.parent.mkdir(parents=True,exist_ok=True)
    raw=(temp/row["sha256"]).read_bytes()
    with dest.open("xb") as stream:stream.write(raw)
    os.chmod(dest,row["mode"])
    need(dest.read_bytes()==raw and stat.S_IMODE(dest.stat().st_mode)==row["mode"],"restored whole bytes and mode")
  print(json.dumps(dict(status="PASS_COMPLETE_ARCHIVE_AND_ALL_ORIGINAL_MEMBERS",
   logical_files=len(manifest["files"]),original_bytes=sum(x["bytes"] for x in manifest["files"]),
   cas_members=len(seen),restored=a.output is not None,native_executed=False),sort_keys=True))
if __name__=="__main__":run()
