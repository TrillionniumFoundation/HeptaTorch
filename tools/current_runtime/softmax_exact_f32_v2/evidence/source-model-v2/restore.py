#!/usr/bin/env python3
"""Restore exactly the selected originals; no source checks or numerical programs run."""
import argparse,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def stable(p,pin=None):
 a=p.lstat();raw=p.read_bytes();b=p.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and key(a)==key(b) and(pin is None or sha(raw)==pin),"complete stable artifact "+str(p));return raw
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--directory",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--expected-index-sha256",required=True);ap.add_argument("--expected-members-sha256",required=True);a=ap.parse_args()
 root=a.directory.resolve(strict=True);index=json.loads(stable(root/"archive-index.json",a.expected_index_sha256));catalog_raw=stable(root/"complete-members.json",a.expected_members_sha256);catalog=json.loads(catalog_raw)
 need(index["members_sha256"]==a.expected_members_sha256 and catalog["schema"]=="heptatorch.softmax1247.selected-originals.v1","exact selected catalog")
 need(index["complete_raw_run_archive"] is False,"selected-originals scope")
 chunks=[]
 for n,row in enumerate(index["parts"]):
  need(row["name"]=="archive/selected-originals.cas.tar.xz.part-"+str(n).zfill(4),"exact ordered archive parts")
  raw=stable(root/row["name"],row["sha256"]);need(len(raw)==row["bytes"],"entire archive part length");chunks.append(raw)
 packed=b"".join(chunks);need(len(packed)==index["archive_bytes"] and sha(packed)==index["archive_sha256"],"whole archive")
 raw=lzma.decompress(packed);need(len(raw)==index["tar_bytes"] and sha(raw)==index["tar_sha256"],"whole original tar")
 expected={"catalog.json":catalog_raw}
 for row in catalog["files"]:
  rel=Path(row["restore_path"]);need(not rel.is_absolute() and ".." not in rel.parts and str(rel).startswith("originals/"),"safe exact restore path")
  key="objects/"+row["sha256"]+".bin"
  if key in expected:continue
  expected[key]=None
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as tf:
  members=tf.getmembers();need(len(members)==len(expected) and len({m.name for m in members})==len(members) and {m.name for m in members}==set(expected),"complete exact archive member census")
  objects={}
  for m in members:
   need(m.isfile() and m.mtime==0 and m.uid==m.gid==0 and m.mode==0o644 and not m.uname and not m.gname,"fixed regular tar metadata")
   data=tf.extractfile(m).read()
   if m.name=="catalog.json":need(data==catalog_raw,"complete archive catalog")
   else:need(sha(data)==m.name[8:-4],"whole content-addressed object");objects[m.name]=data
 out=a.output;out.mkdir(parents=True,exist_ok=False)
 for row in catalog["files"]:
  p=out/row["restore_path"];p.parent.mkdir(parents=True,exist_ok=True);data=objects["objects/"+row["sha256"]+".bin"]
  need(len(data)==row["bytes"],"complete restored size")
  with p.open("xb") as f:f.write(data)
  p.chmod(row["mode"]);need(stable(p,row["sha256"])==data and stat.S_IMODE(p.stat().st_mode)==row["mode"],"entire restored bytes and physical mode")
 actual=[p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()]
 need(sorted(actual)==sorted(row["restore_path"] for row in catalog["files"]),"all and only original files restored")
 result=dict(status="PASS_ALL_SELECTED_ORIGINAL_BYTES_AND_MODES_RESTORED_ONLY",files=len(catalog["files"]),original_bytes=sum(r["bytes"] for r in catalog["files"]),cas_objects=len(objects),archive_sha256=index["archive_sha256"],members_sha256=a.expected_members_sha256,native_executed=False,source_or_model_rerun=False,complete_raw_run_archive=False)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
