#!/usr/bin/env python3
"""Restore every original member from a lossless content-deduplicated evidence bundle."""
import argparse,hashlib,json,os,tarfile,tempfile
from pathlib import Path,PurePosixPath
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def safe(name):
 p=PurePosixPath(name);need(name and str(p)==name and not p.is_absolute()and all(x not in("","..",".")for x in p.parts),"unsafe member path");return p
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);g=p.add_mutually_exclusive_group(required=True)
 g.add_argument("--archive",type=Path);g.add_argument("--index",type=Path);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 src=a.archive or a.index;need(src.is_absolute()and a.output.is_absolute()and not a.output.exists(),"absolute input and fresh output required")
 joined=None
 if a.index:
  ix=json.loads(a.index.read_bytes());joined=tempfile.TemporaryFile();h=hashlib.sha256();total=0
  for row in ix["parts"]:
   name=row["path"];need(safe(name).name==name,"part must be a basename")
   raw=(a.index.parent/name).read_bytes();need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"part pin mismatch");joined.write(raw);h.update(raw);total+=len(raw)
  need({"bytes":total,"sha256":h.hexdigest()}==ix["archive"],"joined archive pin mismatch");joined.seek(0);archive=tarfile.open(fileobj=joined,mode="r:xz")
 else:archive=tarfile.open(a.archive,"r:xz")
 a.output.mkdir(mode=0o700);manifest=None;seen=set();restored=set();payload_seen=set();dirs=[]
 try:
  with archive:
   for member in archive:
    safe(member.name);need(member.name not in seen,"duplicate tar member");seen.add(member.name)
    need(member.uid==member.gid==member.mtime==0 and member.uname==member.gname=="","normalized archive headers")
    if member.name=="META/ARCHIVE-MANIFEST.json":
     need(manifest is None and member.isfile(),"one leading manifest")
     raw=archive.extractfile(member).read();manifest=json.loads(raw);need(manifest["schema"]=="heptatorch.complete-content-dedup.v1","supported format")
     q=a.output/member.name;q.parent.mkdir(parents=True);q.write_bytes(raw);os.chmod(q,member.mode)
     for name,row in manifest["members"].items():
      safe(name)
      if row["type"]=="directory":
       q=a.output/name;q.mkdir(parents=True,exist_ok=True);dirs.append((q,row["mode"]));restored.add(name)
      else:need(row["type"]=="file"and row["payload"]in manifest["payloads"],"valid member payload")
     continue
    need(manifest is not None and member.isfile(),"manifest followed by regular payloads")
    need(member.name.startswith("payload/")and len(member.name)==72,"canonical payload name")
    sha=member.name[8:];need(sha in manifest["payloads"]and sha not in payload_seen,"unique known payload")
    row=manifest["payloads"][sha];raw=archive.extractfile(member).read();need(pin(raw)=={"bytes":row["bytes"],"sha256":sha},"payload pin mismatch")
    need(member.size==row["bytes"]and member.mode==0o644,"payload header")
    for name in row["members"]:
     m=manifest["members"][name];need(m["type"]=="file"and m["payload"]==sha and pin(raw)=={k:m[k]for k in("bytes","sha256")},"member binds payload")
     q=a.output/name;q.parent.mkdir(parents=True,exist_ok=True)
     with q.open("xb")as f:f.write(raw)
     os.chmod(q,m["mode"]);restored.add(name)
    payload_seen.add(sha)
  need(manifest is not None and payload_seen==set(manifest["payloads"])and restored==set(manifest["members"]),"complete original member population")
  for q,mode in sorted(dirs,key=lambda v:len(v[0].parts),reverse=True):os.chmod(q,mode)
  print(json.dumps({"status":"PASS_FULL_MEMBER_BYTES_AND_MODES_RESTORED","files":sum(r["type"]=="file"for r in manifest["members"].values()),"directories":len(dirs),"payloads":len(payload_seen),"external_resources_not_restored":manifest["external_resources"]},sort_keys=True))
 finally:
  if joined is not None:joined.close()
if __name__=="__main__":main()
