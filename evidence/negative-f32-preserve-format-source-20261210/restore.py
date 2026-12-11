#!/usr/bin/env python3
"""Restore every immutable original file from a complete SHA256 CAS archive."""
import argparse,hashlib,json,lzma,os,re,shutil,stat,tarfile,tempfile
from pathlib import Path,PurePosixPath
SCHEMA="heptatorch.lossless-cas-package.v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def need(v,m):
 if not v:raise ValueError("complete evidence restore: "+m)
def stable(path):
 path=Path(path);a=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular canonical single-link input "+str(path));raw=path.read_bytes();b=path.lstat()
 key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b)and len(raw)==a.st_size,"input changed");return raw
def safe(name):
 need(type(name)is str and name and "\0"not in name,"path text")
 p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and all(v not in("","..",".")for v in p.parts),"no path escape or normalization")
 return p
def meta(raw,row):
 need(type(row["bytes"])is int and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"],"whole bytes/SHA256/GitSHA1")
def restore(evidence,output):
 evidence=Path(evidence).resolve(strict=True);output=Path(output)
 need(output.is_absolute()and not output.exists()and not output.is_symlink(),"new absent absolute output only")
 need(output.parent.resolve(strict=True)==output.parent,"canonical existing output parent")
 index_raw=stable(evidence/"archive-index.json");index=json.loads(index_raw)
 need(index["schema"]==SCHEMA and index["path_identity_preserved"]is True and index["regular_single_link_restore_required"]is True,"exact archive schema")
 parts=index["parts"];need(type(parts)is list and parts and len({r["file"]for r in parts})==len(parts),"exact distinct ordered archive parts")
 for i,row in enumerate(parts):need(row["ordinal"]==i and str(safe(row["file"])).startswith("archive/"),"ordered bounded archive part path")
 output.mkdir(exist_ok=False);written=set();seen_sources=set()
 with tempfile.TemporaryDirectory(prefix="negative-evidence-restore-",dir=output.parent)as temporary:
  tmp=Path(temporary);joined=tmp/"complete.tar.xz";h=hashlib.sha256();g=hashlib.sha1();g.update(b"blob "+str(index["container"]["bytes"]).encode()+b"\0");total=0
  with joined.open("xb")as out:
   for row in parts:
    raw=stable(evidence/safe(row["file"]));meta(raw,row);out.write(raw);h.update(raw);g.update(raw);total+=len(raw)
  need(total==index["container"]["bytes"]and h.hexdigest()==index["container"]["sha256"]and g.hexdigest()==index["container"]["git_blob_sha1"],"complete original compressed container identity")
  tarpath=tmp/"complete.tar";dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);count=0
  with joined.open("rb")as inp,tarpath.open("xb")as out:
   while chunk:=inp.read(1024*1024):
    need(not dec.eof,"no bytes after complete XZ stream")
    buf=dec.decompress(chunk);count+=len(buf);need(count<=index["uncompressed_tar_bytes"],"bounded complete tar size");out.write(buf)
   need(dec.eof and not dec.unused_data and count==index["uncompressed_tar_bytes"],"complete XZ EOF without trailing stream")
  cas_root=tmp/"cas";cas_root.mkdir();seen=set();catalog=None;last_data_end=0;expected_objects=None
  with tarfile.open(tarpath,"r:")as archive:
   for member in archive:
    need(member.isfile()and not member.issym()and not member.islnk()and not member.pax_headers,"only regular complete archive members")
    need(member.name not in seen and member.uid==member.gid==0 and member.mtime==0 and member.mode==0o644,"unique normalized tar metadata")
    seen.add(member.name);name=safe(member.name);handle=archive.extractfile(member);need(handle is not None,"regular complete member")
    raw=handle.read();need(len(raw)==member.size and handle.read()==b"","full member EOF");last_data_end=max(last_data_end,member.offset_data+((member.size+511)//512)*512)
    if str(name)=="complete-members.json":
     need(catalog is None and len(seen)==1,"catalog exactly first");meta(raw,index["catalog"]);catalog=json.loads(raw)
     need(catalog["schema"]=="heptatorch.lossless-complete-members.v1"and type(catalog["members"])is list,"complete catalog schema")
     expected_objects={}
     for row in catalog["members"]:
      key=row["sha256"];need(re.fullmatch("[0-9a-f]{64}",key)is not None,"canonical object SHA")
      size=expected_objects.setdefault(key,row["bytes"]);need(size==row["bytes"],"one size for each complete object")
     need(len(catalog["members"])==index["members"]and len(expected_objects)==index["cas_objects"]and sum(r["bytes"]for r in catalog["members"])==index["original_bytes"],"complete original and CAS denominators")
    else:
     need(catalog is not None and len(name.parts)==2 and name.parts[0]=="cas","catalog then exact CAS members")
     key=name.parts[1];need(key in expected_objects and len(raw)==expected_objects[key]and sha(raw)==key,"whole CAS object")
     with(cas_root/key).open("xb")as f:f.write(raw)
  need(catalog is not None and seen=={"complete-members.json"}|{"cas/"+key for key in expected_objects},"no missing or extra container members")
  with tarpath.open("rb")as f:f.seek(last_data_end);need(not any(f.read()),"only canonical tar zero padding after last complete member")
  paths=set();identities=set();total_original=0
  for row in catalog["members"]:
   rel=safe(row["restore_path"]);need(str(rel)not in paths and row["source_path"]not in seen_sources,"one exact original path per regular restored file")
   paths.add(str(rel));seen_sources.add(row["source_path"]);need(Path(row["source_path"]).is_absolute(),"record original absolute source path")
   mode=row["mode"];need(type(mode)is int and 0<=mode<=0o777,"ordinary permission bits only")
   raw=stable(cas_root/row["sha256"]);meta(raw,row);target=output/rel;target.parent.mkdir(parents=True,exist_ok=True)
   need(target.parent.resolve(strict=True)==target.parent,"restored parent never escapes")
   with target.open("xb")as f:f.write(raw)
   target.chmod(mode);after=target.lstat();need(stat.S_ISREG(after.st_mode)and after.st_nlink==1 and stat.S_IMODE(after.st_mode)==mode,"independent regular file and exact mode")
   identity=(after.st_dev,after.st_ino);need(identity not in identities,"no inode sharing between restored originals");identities.add(identity)
   restored=stable(target);meta(restored,row);total_original+=len(restored);written.add(target)
  actual={p for p in output.rglob("*")if p.is_file()};need(actual==written and len(actual)==index["members"]and total_original==index["original_bytes"],"all and only original regular files restored")
 return dict(status="PASS_COMPLETE_REGULAR_SINGLE_LINK_CAS_RESTORE_ONLY",members=len(written),original_bytes=total_original,cas_objects=index["cas_objects"],container_sha256=index["container"]["sha256"],catalog_sha256=index["catalog"]["sha256"],index_sha256=sha(index_raw),output=str(output),all_modes_and_full_SHA256_and_GitSHA1_verified=True,no_hardlinks_or_symlinks=True,no_missing_or_extra_members=True,native_qualification_transferred=False)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--evidence",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();print(json.dumps(restore(a.evidence,a.output),sort_keys=True),flush=True)
if __name__=="__main__":main()
