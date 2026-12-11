#!/usr/bin/env python3
"""Restore the exact selected large JSON records from the published metadata archive."""
import argparse,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path
def need(x,m):
 if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--index",type=Path,required=True);p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 index=json.loads(a.index.read_bytes());compressed=a.archive.read_bytes();need(len(compressed)==index["archive"]["bytes"]and sha(compressed)==index["archive"]["sha256"],"whole compressed archive identity")
 raw=lzma.decompress(compressed);need(len(raw)==index["tar_bytes"]and sha(raw)==index["tar_sha256"],"whole original tar identity")
 expected={r["name"]:r for r in index["members"]};need(len(expected)==len(index["members"]),"unique expected members")
 out=a.output.absolute();need(not out.exists(),"fresh output required");out.mkdir(parents=True);seen=set()
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as tar:
  for member in tar:
   need(member.isfile()and not member.issym()and not member.islnk()and member.name in expected and member.name not in seen,"regular unique declared member")
   path=Path(member.name);need(not path.is_absolute()and ".."not in path.parts and str(path)==member.name,"safe relative member")
   row=expected[member.name];need(member.size==row["bytes"]and member.mode==row["mode"],"exact declared member size/mode")
   stream=tar.extractfile(member);data=stream.read();need(len(data)==row["bytes"]and sha(data)==row["sha256"],"complete original bytes")
   target=out/path;target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("xb")as f:f.write(data)
   target.chmod(row["mode"]);need(target.read_bytes()==data and stat.S_IMODE(target.stat().st_mode)==row["mode"],"complete restored file")
   seen.add(member.name)
 need(seen==set(expected),"complete exact member census")
 print(json.dumps(dict(status="PASS_SELECTED_LARGE_METADATA_RESTORED",members=len(seen),logical_bytes=sum(r["bytes"]for r in expected.values()),raw_frames_or_owners_included=False),sort_keys=True))
if __name__=="__main__":main()
