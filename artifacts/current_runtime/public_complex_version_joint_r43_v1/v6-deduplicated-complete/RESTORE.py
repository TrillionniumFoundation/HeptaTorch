#!/usr/bin/env python3
"""Restore every original archived member from complete content-deduplicated payloads."""
import argparse,hashlib,json,os,shutil,tarfile,tempfile
from pathlib import Path,PurePosixPath
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(a.archive.is_absolute()and a.output.is_absolute()and not a.output.exists(),"fresh absolute destination")
 payload=Path(tempfile.mkdtemp(prefix="heptatorch-api-cas-",dir=a.output.parent));manifest=None;seen=set()
 try:
  with tarfile.open(a.archive,"r:xz")as t:
   for m in t:
    need(m.isfile()and m.name not in seen,"unique regular bundle member");seen.add(m.name);raw=t.extractfile(m).read()
    if m.name=="MANIFEST.json":need(manifest is None,"single manifest");manifest=json.loads(raw)
    else:
     path=PurePosixPath(m.name);need(len(path.parts)==2 and path.parts[0]=="payloads"and len(path.name)==64,"safe payload name")
     need(hashlib.sha256(raw).hexdigest()==path.name,"complete payload digest");(payload/path.name).write_bytes(raw)
  need(manifest is not None and seen=={"MANIFEST.json"}|{"payloads/"+h for h in manifest["payloads"]},"exact payload population")
  for h,v in manifest["payloads"].items():need(pin((payload/h).read_bytes())==v,"full payload bytes")
  a.output.mkdir(mode=0o700);dirs=[];files=0;total=0
  for row in manifest["members"]:
   rel=PurePosixPath(row["name"]);need(not rel.is_absolute()and ".."not in rel.parts and rel.parts,"safe original member")
   dest=a.output.joinpath(*rel.parts);dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
   if row["type"]=="directory":dest.mkdir(mode=0o700,exist_ok=True);dirs.append((dest,row["mode"]))
   else:
    need(row["type"]=="file","regular original member");raw=(payload/row["sha256"]).read_bytes();need(len(raw)==row["size"],"original size")
    with dest.open("xb")as f:f.write(raw)
    os.chmod(dest,row["mode"]);need(dest.read_bytes()==raw,"full original bytes read back");files+=1;total+=len(raw)
  for dest,mode in sorted(dirs,key=lambda x:len(x[0].parts),reverse=True):os.chmod(dest,mode)
  print(json.dumps({"status":"PASS_ALL_ORIGINAL_MEMBER_BYTES_AND_MODES_RESTORED","files":files,"directories":len(dirs),"bytes":total,"external_payloads_omitted":0},sort_keys=True))
 finally:shutil.rmtree(payload)
if __name__=="__main__":main()
