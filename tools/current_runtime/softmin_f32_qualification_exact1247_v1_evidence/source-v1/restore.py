#!/usr/bin/env python3
"""Restore every indexed original from this exact deterministic content archive into a new directory."""
import argparse,hashlib,json,stat,tarfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def run(args):
 raw=args.archive.read_bytes();need(sha(raw)==args.expected_archive_sha256,"whole archive bytes")
 output=args.output.absolute();need(not output.exists(),"fresh restoration destination")
 with tarfile.open(args.archive,"r:xz")as archive:
  members=archive.getmembers();names=[m.name for m in members]
  need(len(names)==len(set(names))and all(m.isfile()and not m.issym()and not m.islnk()for m in members),"all and only ordinary unique content members")
  catalog_raw=archive.extractfile("catalog.json").read()
  need(sha(catalog_raw)==args.expected_catalog_sha256,"full original catalog")
  catalog=json.loads(catalog_raw);need(catalog["schema"]=="heptatorch.softmin1247.complete-source-control-originals.v1","exact archive role")
  rows=catalog["files"];objects={row["sha256"]for row in rows}
  need(set(names)=={"catalog.json"}|{"objects/"+digest for digest in objects},"complete exact member census")
  need(len(rows)==len({row["original_path"]for row in rows})==catalog["files_count"],"all original paths exactly once")
  object_bytes={}
  for digest in sorted(objects):
   content=archive.extractfile("objects/"+digest).read();need(sha(content)==digest,"all complete CAS bytes");object_bytes[digest]=content
  output.mkdir(parents=True)
  for i,row in enumerate(rows):
   name=PurePosixPath(row["restore_path"])
   need(not name.is_absolute()and all(p not in("","..",".")for p in name.parts),"safe original restoration member")
   dest=output/str(name);need(dest.resolve().is_relative_to(output),"restoration stays inside destination")
   content=object_bytes[row["sha256"]]
   need(len(content)==row["bytes"],"complete restored original length")
   dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open("xb")as stream:stream.write(content)
   dest.chmod(row["mode"])
  for row in rows:
   dest=output/row["restore_path"];content=dest.read_bytes()
   need(sha(content)==row["sha256"]and len(content)==row["bytes"]and stat.S_IMODE(dest.stat().st_mode)==row["mode"],
    "all restored original bytes and original physical modes")
  actual={p.relative_to(output).as_posix()for p in output.rglob("*")if p.is_file()}
  need(actual=={row["restore_path"]for row in rows},"all and only indexed restored originals")
 result=dict(status="PASS_ALL_INDEXED_ORIGINAL_BYTES_AND_MODES_RESTORED",
  files=len(rows),bytes=sum(row["bytes"]for row in rows),objects=len(objects),
  archive_sha256=args.expected_archive_sha256,catalog_sha256=args.expected_catalog_sha256,
  numerical_execution_performed=False)
 print(json.dumps(result,sort_keys=True),flush=True);return result
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 p.add_argument("--expected-archive-sha256",required=True);p.add_argument("--expected-catalog-sha256",required=True)
 run(p.parse_args())
