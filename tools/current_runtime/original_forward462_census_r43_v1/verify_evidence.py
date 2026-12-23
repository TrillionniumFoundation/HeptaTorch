#!/usr/bin/env python3
"""Reconstruct and fully verify the complete retained evidence archive."""
import argparse,base64,gzip,hashlib,io,json,stat,tarfile
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=Path(__file__).resolve().parent;m=json.loads((root/"EVIDENCE.json").read_bytes());rows=json.loads((root/"ARCHIVE_MEMBERS.json").read_bytes())
 data=b""
 for part in m["parts"]:
  raw=(root/part["path"]).read_bytes()
  assert len(raw)==part["bytes"] and sha(raw)==part["sha256"]
  data+=base64.b64decode(raw,validate=True)
 assert len(data)==m["gzip_bytes"] and sha(data)==m["gzip_sha256"]
 tar=gzip.decompress(data);assert len(tar)==m["tar_bytes"]and sha(tar)==m["tar_sha256"]
 out=a.output.absolute();assert not out.exists();out.mkdir(parents=True)
 with tarfile.open(fileobj=io.BytesIO(tar),mode="r:")as archive:
  members=archive.getmembers();assert [x.name for x in members]==[x["path"]for x in rows]
  for item,row in zip(members,rows):
   name=Path(item.name);assert item.isfile()and not name.is_absolute()and ".."not in name.parts
   raw=archive.extractfile(item).read()
   assert len(raw)==row["bytes"]==item.size and sha(raw)==row["sha256"]and item.mode==row["mode"]
   target=out/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);target.chmod(row["mode"])
   assert target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==row["mode"]
 print(json.dumps(dict(status="PASS_COMPLETE_ARCHIVED_EVIDENCE_BYTES",members=len(rows),native_executed=False,original35_qualified=False),sort_keys=True))
if __name__=="__main__":main()
