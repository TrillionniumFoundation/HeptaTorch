#!/usr/bin/env python3
"""Restore complete rankN first-execution evidence without rerunning any execution gate."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,lzma,os,re,stat,tarfile
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def stable(path):
 p=Path(path);s=p.lstat()
 need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link file: "+str(p))
 for q in (p,*p.parents):need(not q.is_symlink(),"no symlink: "+str(q))
 raw=p.read_bytes();z=p.lstat()
 fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(fields(s)==fields(z)and len(raw)==s.st_size,"stable full bytes: "+str(p))
 return raw
def checked(path,row):
 raw=stable(path)
 need(type(row["bytes"])is int and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"],"full object SHA256/GitSHA/size: "+str(path))
 return raw
def relative(value):
 need(type(value)is str and value and "\\"not in value and "\0"not in value,"relative path string")
 p=PurePosixPath(value)
 need(not p.is_absolute()and str(p)==value and all(x not in("",".","..")for x in p.parts),"canonical relative path")
 return p
def write(path,raw,mode=0o600):
 need(type(mode)is int and mode>=0 and mode&~0o777==0,"ordinary mode")
 path.parent.mkdir(parents=True,exist_ok=True)
 for p in (path.parent,*path.parent.parents):need(not p.is_symlink(),"safe output parent")
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode);s=path.lstat()
 need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode and s.st_size==len(raw),"exact output mode/size/single link")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--evidence",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 E=a.evidence.resolve(strict=True);O=a.output.absolute()
 need(not O.exists(),"fresh restore output")
 index=json.loads(stable(E/"archive/index.json"))
 need(index["schema"]=="heptatorch.scope-rankn-first-execution.complete-cas-archive.v1","archive schema")
 catalog_encoded=checked(E/relative(index["catalog"]["path"]),index["catalog"])
 need(index["catalog"]["compression"]=="xz","one declared catalog encoding")
 decoded=index["catalog"]["decoded"];need(type(decoded["bytes"])is int and decoded["bytes"]>=0,"complete decoded catalog size")
 catalog_decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
 catalog_raw=catalog_decoder.decompress(catalog_encoded,max_length=decoded["bytes"]+1)
 need(catalog_decoder.eof and not catalog_decoder.unused_data and len(catalog_raw)==decoded["bytes"]and sha(catalog_raw)==decoded["sha256"]and git(catalog_raw)==decoded["git_blob_sha1"],"one complete catalog XZ and decoded dual hash")
 catalog=json.loads(catalog_raw)
 need(catalog["schema"]=="heptatorch.scope-rankn-first-execution.complete-original-members.v1","catalog schema")
 rows=catalog["members"];objects=catalog["objects"]
 need(type(rows)is list and len(rows)==index["members"]and len(objects)==index["unique_objects"],"full member/object counts")
 paths=set();wanted={}
 for row in rows:
  path=str(relative(row["restore_path"]));need(path.startswith("rootfs/")and path not in paths,"unique rooted original path");paths.add(path)
  need(type(row["mode"])is int and row["mode"]>=0 and row["mode"]&~0o777==0,"original ordinary mode")
  h=row["sha256"];need(re.fullmatch("[0-9a-f]{64}",h)is not None,"SHA domain")
  obj=objects[h];need(row["bytes"]==obj["bytes"]and row["git_blob_sha1"]==obj["git_blob_sha1"],"same CAS complete byte identity")
  wanted[h]=obj
 need(set(wanted)==set(objects)and sum(x["bytes"]for x in rows)==index["original_bytes"],"no unreferenced or missing CAS object")
 O.mkdir(parents=True);joined=O/"complete.cas.tar.xz"
 full_sha=hashlib.sha256();full_git=hashlib.sha1(b"blob "+str(index["archive"]["bytes"]).encode()+b"\0");offset=0;volumes=set()
 with joined.open("xb")as output:
  for volume in index["volumes"]:
   p=str(relative(volume["path"]));need(p not in volumes and volume["offset"]==offset,"ordered complete archive pieces");volumes.add(p)
   raw=checked(E/p,volume);output.write(raw);full_sha.update(raw);full_git.update(raw);offset+=len(raw)
 need(offset==index["archive"]["bytes"]and full_sha.hexdigest()==index["archive"]["sha256"]and full_git.hexdigest()==index["archive"]["git_blob_sha1"],"whole compressed archive dual hash")
 # Verify one complete XZ stream and its EOF before allowing any tar member.
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);decompressed=O/"complete.cas.tar"
 with joined.open("rb")as src,decompressed.open("xb")as dst:
  while True:
   data=src.read(1048576)
   if not data:break
   need(not decoder.eof,"no trailing compressed data")
   out=decoder.decompress(data);dst.write(out)
   need(not decoder.unused_data,"no extra concatenated or trailing archive")
  need(decoder.eof,"complete XZ EOF")
 seen=set()
 with tarfile.open(decompressed,"r:")as archive:
  for member in archive:
   need(member.isfile()and not member.issym()and not member.islnk()and not member.pax_headers,"ordinary complete CAS member")
   name=str(relative(member.name));need(name.startswith("objects/")and len(PurePosixPath(name).parts)==2,"exact CAS path")
   h=name.split("/")[1];need(h in objects and h not in seen,"exact CAS member set")
   need(member.size==objects[h]["bytes"]and member.mode==0o600 and member.uid==member.gid==0 and member.mtime==0,"deterministic complete CAS header")
   stream=archive.extractfile(member);need(stream is not None,"actual member")
   raw=stream.read();need(len(raw)==member.size and sha(raw)==h and git(raw)==objects[h]["git_blob_sha1"],"whole CAS member byte hashes")
   write(O/"_objects"/h,raw);seen.add(h)
 need(seen==set(objects),"all and only declared CAS members")
 restored_bytes=0
 for row in rows:
  raw=checked(O/"_objects"/row["sha256"],row);write(O/row["restore_path"],raw,row["mode"]);restored_bytes+=len(raw)
 actual={str(p.relative_to(O))for p in (O/"rootfs").rglob("*")if p.is_file()}
 need(actual==paths,"no absent or extra restored original files")
 for row in rows:
  checked(O/row["restore_path"],row)
  need(stat.S_IMODE((O/row["restore_path"]).stat().st_mode)==row["mode"],"whole restored original mode")
 report=dict(status="PASS_COMPLETE_LOSSLESS_EVIDENCE_RESTORE_ONLY",members=len(rows),unique_objects=len(objects),restored_bytes=restored_bytes,
  catalog_sha256=sha(catalog_raw),archive_sha256=index["archive"]["sha256"],all_member_SHA256_GitSHA1_bytes_modes_exact=True,
  no_symlinks_or_hardlinks=True,exact_original_member_census=True,Torch_executed=False,HIA_executed=False,native_executed=False)
 raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();write(O/"restore-report.json",raw)
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
