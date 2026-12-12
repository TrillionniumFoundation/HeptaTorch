#!/usr/bin/env python3
"""Join exact ordered archive volumes, then invoke the whole original restorer."""
import argparse,hashlib,json,stat
from pathlib import Path
MANIFEST_SHA256="04edc97d98999106d38372b2be98e2f45d23487dcd965d1bdc3010c598198c33"
def need(x,m):
 if not x:raise ValueError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def git(x):return hashlib.sha1(("blob %d\0"%len(x)).encode()+x).hexdigest()
def read(p):
 p=Path(p).absolute();a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and p.resolve(strict=True)==p,"regular single-link input without symlink")
 raw=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z),"stable entire input");return raw
def check(raw,row):
 need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete exact object bytes/SHA256")
 if"git_blob_sha1"in row:need(git(raw)==row["git_blob_sha1"],"complete exact Git blob SHA1")
def admit(evidence):
 e=Path(evidence).absolute();mr=read(e/"split-manifest.json");need(sha(mr)==MANIFEST_SHA256,"fixed whole split manifest")
 m=json.loads(mr);v=m["volumes"]
 need(len(v)==2 and [r["ordinal"]for r in v]==[0,1]and[r["path"]for r in v]==["archive/part-0000.bin","archive/part-0001.bin"],"fixed two-volume order, no duplicates")
 a=e/"archive";need(a.is_dir()and not a.is_symlink(),"ordinary volume directory")
 need({str(p.relative_to(a))for p in a.rglob("*")}=={"part-0000.bin","part-0001.bin"},"no missing or extra archive entry")
 parts=[]
 for row in v:
  p=e/row["path"];raw=read(p);check(raw,row);need(stat.S_IMODE(p.lstat().st_mode)==row["mode"],"fixed volume mode");parts.append(raw)
 archive=b"".join(parts);check(archive,m["original_archive"])
 catalog=read(e/m["catalog"]["path"]);check(catalog,m["catalog"])
 original=read(e/m["original_restorer"]["path"]);check(original,m["original_restorer"])
 namespace={"__name__":"original_single_archive_restore"}
 exec(compile(original,str(e/m["original_restorer"]["path"]),"exec"),namespace)
 need(namespace["EXPECTED"]["archive"]==m["original_archive"]and namespace["EXPECTED"]["catalog"]==m["catalog"],"original restorer fixed archive/catalog completely unchanged")
 for key in("original_files","original_bytes","unique_objects","unique_bytes"):
  need(namespace["EXPECTED"][key]==m[key],"all original restore denominators")
 return m,archive,catalog,namespace
def restore(evidence,output):
 e=Path(evidence).absolute();out=Path(output).absolute();m,archive,catalog,original=admit(e)
 need(not out.exists(),"fresh complete restore destination")
 for p in out.parents:need(not p.is_symlink(),"no output ancestor symlink")
 stage=out.parent/(out.name+".single-archive-input");need(not stage.exists(),"fresh joined-archive staging")
 stage.mkdir(parents=True);(stage/"archive").mkdir()
 with(stage/m["original_archive"]["path"]).open("xb")as f:f.write(archive)
 with(stage/"complete-members.json").open("xb")as f:f.write(catalog)
 result=original["restore"](stage,out)
 need(result["restored_files"]==m["original_files"]and result["restored_bytes"]==m["original_bytes"]and result["objects"]==m["unique_objects"],"whole original catalog restored")
 for row in m["volumes"]:check(read(e/row["path"]),row)
 return dict(status="PASS_ORDERED_SPLIT_AND_UNCHANGED_ORIGINAL_FULL_RESTORE",volumes=2,whole_archive_sha256=sha(archive),whole_archive_git_sha1=git(archive),original_result=result,product_executed=False)
def main():
 p=argparse.ArgumentParser();p.add_argument("--evidence",type=Path,default=Path(__file__).resolve().parent);p.add_argument("--output",type=Path,required=True);a=p.parse_args();print(json.dumps(restore(a.evidence,a.output),sort_keys=True))
if __name__=="__main__":main()
