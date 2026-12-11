#!/usr/bin/env python3
"""Restore every declared original as an independent regular single-link file."""
import argparse,hashlib,json,lzma,os,stat,tarfile,tempfile
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def gitsha(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def read(path):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable whole regular input "+str(path))
 return raw
def relative(name):
 need(type(name)is str and name and not Path(name).is_absolute()and ".."not in Path(name).parts and str(Path(name))==name and name!=".","normalized relative member")
 return Path(name)
def restore(index_path,archive_directory,output):
 index_path=Path(index_path).absolute();archive_directory=Path(archive_directory).absolute();output=Path(output).absolute()
 need(output.resolve()==output and not output.exists(),"new output only; no path alias")
 index_raw=read(index_path);index=json.loads(index_raw);need(index["schema"]=="retaintrue1271-complete-cas-archive-index-v1","exact archive schema")
 with tempfile.TemporaryFile()as assembled:
  offset=0;whole=hashlib.sha256()
  for part in index["parts"]:
   name=relative(part["name"]);need(len(name.parts)==1 and part["offset"]==offset,"ordered complete archive part")
   raw=read(archive_directory/name)
   need(len(raw)==part["bytes"]and sha(raw)==part["sha256"]and gitsha(raw)==part["git_blob_sha1"],"whole original archive part")
   assembled.write(raw);whole.update(raw);offset+=len(raw)
  need(offset==index["archive"]["bytes"]and whole.hexdigest()==index["archive"]["sha256"],"whole assembled container")
  assembled.seek(0);output.mkdir(parents=True)
  with tempfile.TemporaryDirectory(prefix="retaintrue1271-cas-",dir=output.parent)as temporary:
   cas=Path(temporary);seen=set();catalog=None;expected=None
   with tarfile.open(fileobj=assembled,mode="r:xz")as archive:
    for ordinal,item in enumerate(archive):
     need(item.isfile()and not item.issym()and not item.islnk()and item.name not in seen and item.mode==0o600 and item.uid==0 and item.gid==0 and item.mtime==0,"exact regular archive member")
     seen.add(item.name);f=archive.extractfile(item);need(f is not None,"complete archive content");raw=f.read();need(len(raw)==item.size,"whole tar member")
     if ordinal==0:
      need(item.name=="catalog.json"and len(raw)==index["catalog"]["bytes"]and sha(raw)==index["catalog"]["sha256"],"exact first complete catalog")
      catalog=json.loads(raw);need(catalog["schema"]=="retaintrue1271-complete-member-catalog-v1","exact member catalog schema")
      need(len(catalog["members"])==index["catalog"]["member_count"],"complete original member denominator")
      expected={r["sha256"]:r["bytes"]for r in catalog["objects"]}
      need(len(expected)==len(catalog["objects"])==index["catalog"]["unique_objects"],"unique entire CAS denominator")
     else:
      need(catalog is not None and item.name.startswith("objects/")and len(item.name)==72,"strict CAS object path")
      digest=item.name[8:];need(digest in expected and len(raw)==expected[digest]and sha(raw)==digest,"entire CAS object")
      with (cas/digest).open("xb")as f:f.write(raw)
   need(catalog is not None and seen=={"catalog.json"}|{"objects/"+h for h in expected}and len(seen)==index["archive"]["tar_members"],"not one extra or missing archive member")
   names=set();total=0
   for row in catalog["members"]:
    rel=relative(row["relative_path"]);need(str(rel)not in names,"unique original path");names.add(str(rel))
    need(type(row["mode"])is int and 0<=row["mode"]<=0o777 and row["sha256"]in expected,"strict original file metadata")
    raw=read(cas/row["sha256"]);need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and gitsha(raw)==row["git_blob_sha1"],"whole original member bytes")
    target=output/rel;need(target.resolve().is_relative_to(output),"no path escape");target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("xb")as f:f.write(raw)
    os.chmod(target,row["mode"]);a=target.lstat()
    need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==row["mode"]and read(target)==raw,"independent regular single-link restored member")
    total+=len(raw)
   actual={str(p.relative_to(output))for p in output.rglob("*")if p.is_file()}
   need(actual==names and total==index["catalog"]["total_member_bytes"],"entire restored member census")
 return dict(status="PASS_COMPLETE_RETAINTRUE1271_ARCHIVE_RESTORATION_ONLY",members=len(names),total_bytes=total,unique_objects=len(expected),all_bytes_sha256_git_sha1_modes_verified=True,all_regular_single_link=True,exact_archive_members=True,archive_sha256=index["archive"]["sha256"],catalog_sha256=index["catalog"]["sha256"],index_sha256=sha(index_raw),output=str(output),native_or_model_executed=False)
def main():
 p=argparse.ArgumentParser();p.add_argument("--index",required=True);p.add_argument("--archive-directory",required=True);p.add_argument("--output",required=True);p.add_argument("--report",required=True);a=p.parse_args()
 result=restore(a.index,a.archive_directory,a.output)
 path=Path(a.report);need(not path.exists(),"new report only")
 with path.open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
