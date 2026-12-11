#!/usr/bin/env python3
"""Restore every complete original original35 registration source/control artifact."""
import argparse,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise ValueError("original35 registration restoration: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2);f.write("\n")
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--evidence",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--expected-index-sha256",required=True);ap.add_argument("--expected-catalog-sha256",required=True);a=ap.parse_args()
 root=a.evidence.resolve(strict=True);out=a.output.absolute()
 need(not out.exists() and not out.is_symlink(),"new independent restoration directory")
 ir=(root/"archive/index.json").read_bytes();cr=(root/"complete-members.json").read_bytes()
 need(sha(ir)==a.expected_index_sha256 and sha(cr)==a.expected_catalog_sha256,"external complete index and member catalog")
 index=json.loads(ir);cat=json.loads(cr);rows=cat["members"]
 need(len(rows)==cat["member_count"] and len({r["restore_path"] for r in rows})==len(rows),"exact unique original member census")
 ar=(root/index["path"]).read_bytes();need(len(ar)==index["bytes"] and sha(ar)==index["sha256"],"complete archive bytes")
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);plain=dec.decompress(ar)
 need(dec.eof and dec.unused_data==b"","one complete XZ container without trailing bytes")
 expected={r["archive_path"]:r for r in rows};expected["complete-members.json"]=dict(bytes=len(cr),sha256=sha(cr),mode=0o644)
 with tarfile.open(fileobj=io.BytesIO(plain),mode="r:") as tar:
  members=tar.getmembers()
  need(len(members)==len(expected) and {m.name for m in members}==set(expected),"all and only declared archive members")
  need(len({m.name for m in members})==len(members),"no duplicate archive names")
  contents={}
  for member in members:
   path=PurePosixPath(member.name)
   need(member.isfile() and not member.issym() and not member.islnk() and str(path)==member.name
    and not path.is_absolute() and all(x not in ("",".","..") for x in path.parts),"regular canonical contained archive path")
   row=expected[member.name];raw=tar.extractfile(member).read()
   need(member.size==len(raw)==row["bytes"] and sha(raw)==row["sha256"] and member.mode==row["mode"],"complete bytes, size and mode "+member.name)
   contents[member.name]=raw
  need(contents["complete-members.json"]==cr,"external and embedded catalog whole bytes equal")
 out.mkdir(parents=True)
 restored=[]
 for row in rows:
  relative=PurePosixPath(row["restore_path"])
  need(not relative.is_absolute() and str(relative)==row["restore_path"] and all(x not in ("",".","..") for x in relative.parts),"contained restoration path")
  target=out.joinpath(*relative.parts);target.parent.mkdir(parents=True,exist_ok=True)
  need(target.resolve().is_relative_to(out.resolve()) and not target.exists() and not target.is_symlink(),"new contained regular file")
  with target.open("xb") as f:f.write(contents[row["archive_path"]])
  os.chmod(target,row["mode"]);s=target.lstat();raw=target.read_bytes()
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"]
   and len(raw)==row["bytes"] and sha(raw)==row["sha256"],"independent full-byte regular single-link restoration")
  restored.append(row["restore_path"])
 actual={p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
 need(actual==set(restored),"no missing or extra restored files")
 result=dict(status="PASS_ALL_COMPLETE_ORIGINAL35_REGISTRATION_SOURCE_ARTIFACTS_RESTORED",members=len(rows),
  bytes=sum(r["bytes"] for r in rows),all_bytes_hashes_modes=True,independent_regular_single_link_files=True,
  original_failed77c8_reclassified=False,native_executed=False,Torch_executed=False,source_controls_reexecuted=False)
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
