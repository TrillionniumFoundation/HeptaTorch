#!/usr/bin/env python3
"""Restore only the explicitly catalogued Neg SOURCE terminal records."""
import argparse,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def regular(p):
 s=p.lstat()
 if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or p.resolve(strict=True)!=p:raise ValueError("noncanonical regular single-link file: "+str(p))
 b=p.read_bytes();t=p.lstat()
 if (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)!=(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns):raise ValueError("file changed")
 return b
def safe(n):
 p=PurePosixPath(n)
 if not n or p.is_absolute() or ".." in p.parts or "." in p.parts or str(p)!=n:raise ValueError("unsafe member")
 return p
def main():
 a=argparse.ArgumentParser();a.add_argument("--evidence",type=Path,required=True);a.add_argument("--output",type=Path,required=True);a=a.parse_args()
 E=a.evidence.resolve(strict=True);O=a.output
 if O.exists() or O.is_symlink():raise ValueError("output already exists")
 index_raw=regular(E/"archive/index.json");index=json.loads(index_raw)
 if index["schema"]!="heptatorch.negative-source-terminal-archive.v1":raise ValueError("schema")
 if sha(regular(Path(__file__).resolve()))!=index["restorer_sha256"]:raise ValueError("restorer source")
 catalog_raw=regular(E/"original-members.json")
 if sha(catalog_raw)!=index["catalog_sha256"]:raise ValueError("catalog hash")
 catalog=json.loads(catalog_raw)
 rows=catalog["members"];byname={r["archive_path"]:r for r in rows}
 if len(byname)!=len(rows):raise ValueError("duplicate catalogue members")
 chunks=[]
 for part in index["parts"]:
  safe(part["path"]);b=regular(E/part["path"])
  if len(b)!=part["bytes"] or sha(b)!=part["sha256"] or git(b)!=part["git_blob_sha1"]:raise ValueError("part identity")
  chunks.append(b)
 raw=b"".join(chunks)
 if len(raw)!=index["archive_bytes"] or sha(raw)!=index["archive_sha256"]:raise ValueError("whole archive")
 O.mkdir(parents=False)
 seen=set();total=0;inodes=set()
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz") as tar:
  for member in tar:
   name=member.name;safe(name)
   if name in seen or name not in byname or not member.isfile() or member.issym() or member.islnk():raise ValueError("unexpected member type/name")
   r=byname[name];expected_mode=int(r["mode"],8)
   if member.size!=r["bytes"] or member.mode!=expected_mode:raise ValueError("archive size/mode")
   f=tar.extractfile(member);b=f.read()
   if len(b)!=r["bytes"] or sha(b)!=r["sha256"]:raise ValueError("member identity")
   p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
   if not p.resolve().is_relative_to(O.resolve()):raise ValueError("output path escape")
   with p.open("xb") as f:f.write(b)
   p.chmod(expected_mode);s=p.lstat()
   if s.st_nlink!=1 or not stat.S_ISREG(s.st_mode) or stat.S_IMODE(s.st_mode)!=expected_mode or regular(p)!=b:raise ValueError("physical restore")
   inode=(s.st_dev,s.st_ino)
   if inode in inodes:raise ValueError("physical files share inode")
   inodes.add(inode);seen.add(name);total+=len(b)
 if seen!=set(byname):raise ValueError("missing members")
 actual={str(p.relative_to(O)) for p in O.rglob("*") if p.is_file()}
 if actual!=seen:raise ValueError("output census")
 print(json.dumps(dict(status="PASS_ALL_NEG_SOURCE_TERMINAL_MEMBERS_RESTORED_BYTES_AND_MODES",files=len(rows),bytes=total,archive_sha256=index["archive_sha256"],catalog_sha256=index["catalog_sha256"],all_files_regular_single_link=True,distinct_file_inodes=len(inodes)),sort_keys=True))
if __name__=="__main__":main()
