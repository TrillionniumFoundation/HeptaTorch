#!/usr/bin/env python3
"""Restore every exact Rsqrt source/reference/model original to independent regular files."""
import argparse,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def read(path,pin=None):
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink(),"regular single-link complete input")
 raw=path.read_bytes();z=path.lstat()
 need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
  and len(raw)==s.st_size and (pin is None or sha(raw)==pin),"stable whole input identity")
 return raw
def safe(name):
 p=PurePosixPath(name)
 need(isinstance(name,str) and name and not p.is_absolute() and p.as_posix()==name
  and all(x not in ("",".","..") for x in p.parts) and "\\" not in name,"bounded canonical relative path")
 return p
def main(a):
 evidence=a.evidence.resolve(strict=True)
 index=json.loads(read(evidence/"archive/index.json",a.expected_index_sha256))
 cat_raw=read(evidence/"complete-members.json",a.expected_catalog_sha256);cat=json.loads(cat_raw)
 need(index["catalog_sha256"]==sha(cat_raw) and index["schema"]=="heptatorch.rsqrt1197.complete-CAS-archive.v1"
  and cat["schema"]=="heptatorch.rsqrt1197.complete-originals.v1","complete exact artifact roles")
 need(cat["native_executed"] is cat["compiler_executed"] is cat["cold_build_executed"] is False,"source/reference/model scope")
 members=cat["members"];objects=cat["objects"]
 need(len(members)==cat["member_count"] and len(objects)==cat["object_count"]
  and len({r["restore_path"] for r in members})==len(members),"all original paths once")
 paths=set();sum_bytes=0
 for row in members:
  safe(row["restore_path"]);need(row["restore_path"]=="original-files/"+row["source_path"].lstrip("/")
   and Path(row["source_path"]).is_absolute() and row["sha256"] in objects,"exact original path and content object")
  obj=objects[row["sha256"]]
  need(row["bytes"]==obj["bytes"] and type(row["mode"]) is int and 0<=row["mode"]<=0o777,"complete size/mode")
  paths.add(row["restore_path"]);sum_bytes+=row["bytes"]
 need(sum_bytes==cat["original_bytes"],"all original bytes counted")
 joined=[];next_offset=0
 for part in index["parts"]:
  safe(part["path"]);raw=read(evidence/part["path"],part["sha256"])
  need(len(raw)==part["bytes"] and git(raw)==part["git_blob_sha1"] and part["offset"]==next_offset,
   "all complete ordered archive parts")
  joined.append(raw);next_offset+=len(raw)
 archive=b"".join(joined)
 need(next_offset==index["archive_bytes"] and sha(archive)==index["archive_sha256"],"complete compressed container identity")
 expected={"complete-members.json"}|{"cas/"+d+".bin" for d in objects}
 contents={};seen=set()
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz") as tar:
  for entry in tar:
   safe(entry.name)
   need(entry.isfile() and not entry.issym() and not entry.islnk() and entry.name in expected and entry.name not in seen,
    "all and only distinct regular CAS archive entries")
   need(entry.mode==0o644,"canonical content-object mode")
   value=tar.extractfile(entry).read();need(len(value)==entry.size,"whole tar member")
   seen.add(entry.name)
   if entry.name=="complete-members.json":need(value==cat_raw,"embedded entire catalog identical")
   else:
    digest=entry.name[4:-4];row=objects[digest]
    need(len(digest)==64 and sha(value)==digest and len(value)==row["bytes"] and git(value)==row["git_blob_sha1"],
     "whole immutable content object")
    contents[digest]=value
 need(seen==expected and len(contents)==len(objects),"no missing or extra archive content")
 need(not a.output.exists() and not a.output.is_symlink(),"independent fresh restore root")
 a.output.mkdir(parents=True,exist_ok=False);root=a.output.resolve(strict=True)
 for row in members:
  target=root.joinpath(*safe(row["restore_path"]).parts);target.parent.mkdir(parents=True,exist_ok=True)
  current=target.parent
  while current!=root:
   need(not current.is_symlink() and current.is_dir(),"ordinary output parent");current=current.parent
  with target.open("xb") as f:f.write(contents[row["sha256"]])
  target.chmod(row["mode"])
  need(read(target,row["sha256"])==contents[row["sha256"]]
   and stat.S_IMODE(target.stat().st_mode)==row["mode"],"all complete original bytes/modes recovered")
 actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
 need(actual==paths and all(not p.is_symlink() for p in root.rglob("*")),"exact independent restored census")
 result=dict(status="PASS_ALL_COMPLETE_RSQRT_SOURCE_REFERENCE_MODEL_ORIGINALS_RESTORED",
  members=len(members),objects=len(objects),bytes=sum_bytes,all_bytes_hashes_modes=True,
  independent_regular_single_link_files=True,native_executed=False,Torch_executed=False,old_failures_reclassified=False)
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--evidence",type=Path,required=True)
 p.add_argument("--output",type=Path,required=True);p.add_argument("--expected-index-sha256",required=True)
 p.add_argument("--expected-catalog-sha256",required=True);main(p.parse_args())
