#!/usr/bin/env python3
"""Restore exactly the selected original files; external raw is explicitly excluded."""
from pathlib import Path
import argparse,hashlib,io,json,lzma,os,stat,tarfile
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def stable(p):
 a=p.lstat();b=p.read_bytes();z=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(b)==a.st_size,"complete immutable input "+str(p));return b
def restore(evidence,output):
 evidence=evidence.resolve();idx=json.loads(stable(evidence/"archive-index.json"));catraw=stable(evidence/"complete-selected-members.json")
 need(sha(catraw)==idx["catalog_sha256"],"entire catalog identity");cat=json.loads(catraw)
 xz=stable(evidence/"external-files.json.xz");need(sha(xz)==idx["external_xz_sha256"],"entire external index");external=lzma.decompress(xz)
 need(sha(external)==idx["external_index_sha256"],"whole external raw index")
 parts=[]
 for p in idx["parts"]:
  rel=Path(p["name"]);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==p["name"],"safe archive volume")
  raw=stable(evidence/rel);need(len(raw)==p["bytes"]and sha(raw)==p["sha256"]and git(raw)==p["git_blob_sha1"],"full archive volume dual hash");parts.append(raw)
 archive=b"".join(parts);need(len(archive)==idx["archive_bytes"]and sha(archive)==idx["archive_sha256"],"complete archive")
 objects={};names=[]
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
  for member in tf:
   need(member.isfile()and not member.issym()and not member.islnk()and member.name not in names and member.uid==0 and member.gid==0 and member.mtime==0,"one regular canonical archive member")
   names.append(member.name);stream=tf.extractfile(member);raw=stream.read();need(len(raw)==member.size,"complete archive member")
   if member.name=="catalog.json":need(raw==catraw,"entire embedded catalog")
   elif member.name=="external-index.json":need(raw==external,"entire embedded external index")
   else:
    need(member.name.startswith("objects/")and member.name.count("/")==1,"safe object name");h=member.name[8:];need(len(h)==64 and sha(raw)==h,"whole CAS object");objects[h]=raw
 need(set(names)=={"catalog.json","external-index.json"}|{"objects/"+r["sha256"]for r in cat["members"]},"no missing or extra archive members")
 need(set(objects)=={r["sha256"]for r in cat["members"]},"complete unique object set")
 output=output.resolve();output.mkdir(parents=True,exist_ok=False);seen=set();total=0
 for row in cat["members"]:
  relative=Path(row["restore_path"]);need(not relative.is_absolute()and ".."not in relative.parts and str(relative)==row["restore_path"]and str(relative)not in seen,"unique canonical restored file")
  seen.add(str(relative));need(row["path"].startswith("/")and relative==Path(row["path"][1:]),"full original path mapping")
  raw=objects[row["sha256"]];need(len(raw)==row["bytes"]and git(raw)==row["git_blob_sha1"]and type(row["mode"])is int and 0<=row["mode"]<=0o777,"full original bytes and mode")
  target=output/relative;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb")as f:f.write(raw)
  os.chmod(target,row["mode"]);need(stable(target)==raw and stat.S_IMODE(target.stat().st_mode)==row["mode"],"exact original restoration")
  total+=len(raw)
 actual={str(p.relative_to(output))for p in output.rglob("*")if p.is_file()};need(actual==seen,"complete restored directory census")
 return dict(status="PASS_COMPLETE_SELECTED_ORIGINALS_RESTORED",files=len(seen),bytes=total,unique_objects=len(objects),catalog_sha256=sha(catraw),archive_sha256=sha(archive),external_files_restored=False,product_code_executed=False)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--evidence",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();print(json.dumps(restore(a.evidence,a.output),sort_keys=True))
