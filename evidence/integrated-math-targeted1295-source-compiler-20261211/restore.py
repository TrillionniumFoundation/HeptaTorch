#!/usr/bin/env python3
"""Restore every declared original from the exact multipart CAS archive, then verify bytes and modes."""
import argparse,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def safe(root,name):
 p=PurePosixPath(name)
 need(not p.is_absolute() and p.parts and all(x not in("..",".","")for x in p.parts),"safe relative original path")
 target=root.joinpath(*p.parts)
 need(target.is_relative_to(root),"restored path inside fresh output")
 return target
def restore(index_path,output):
 index_path=Path(index_path).resolve(strict=True);index=json.loads(index_path.read_bytes())
 output=Path(output).absolute();need(not output.exists(),"fresh restoration directory")
 output.mkdir(parents=True);root=output/"restored";root.mkdir();objects=output/"objects";objects.mkdir()
 parts=[]
 for row in index["parts"]:
  raw=safe(index_path.parent,row["path"]).read_bytes()
  need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"entire archive part")
  parts.append(raw)
 archive=b"".join(parts)
 need(len(archive)==index["archive_bytes"] and sha(archive)==index["archive_sha256"],"entire deterministic archive")
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
  members=tf.getmembers()
  need(len({m.name for m in members})==len(members) and all(m.isfile()and not(m.issym()or m.islnk())for m in members),"only unique ordinary CAS members")
  catalog_raw=tf.extractfile("catalog.json").read()
  need(sha(catalog_raw)==index["catalog_sha256"],"entire original member catalog")
  catalog=json.loads(catalog_raw)
  declared={"catalog.json"}|{"objects/"+row["sha256"]for row in catalog["objects"]}
  need({m.name for m in members}==declared,"exact entire CAS archive census")
  for row in catalog["objects"]:
   raw=tf.extractfile("objects/"+row["sha256"]).read()
   need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"whole actual CAS object")
   with(objects/row["sha256"]).open("xb")as f:f.write(raw)
   (objects/row["sha256"]).chmod(0o400)
 for row in catalog["files"]:
  p=safe(root,row["path"]);p.parent.mkdir(parents=True,exist_ok=True)
  raw=(objects/row["sha256"]).read_bytes()
  need(len(raw)==row["bytes"],"whole original extent")
  with p.open("xb")as f:f.write(raw)
  p.chmod(row["mode"])
  s=p.lstat()
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"] and
   s.st_size==row["bytes"] and sha(p.read_bytes())==row["sha256"],"actual restored original bytes and physical mode")
 actual=sorted(p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file())
 need(actual==[row["path"]for row in catalog["files"]],"complete restored original path census")
 result=dict(status="PASS_COMPLETE_ARCHIVE_PHYSICAL_RESTORATION_ONLY",originals=len(catalog["files"]),
  original_bytes=sum(row["bytes"]for row in catalog["files"]),objects=len(catalog["objects"]),
  cas_bytes=sum(row["bytes"]for row in catalog["objects"]),all_original_bytes_and_modes=True,
  archive_sha256=index["archive_sha256"],catalog_sha256=index["catalog_sha256"],
  native_executed=False,compiler_executed=False)
 (output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 return result
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--index",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();print(json.dumps(restore(a.index,a.output),sort_keys=True))
