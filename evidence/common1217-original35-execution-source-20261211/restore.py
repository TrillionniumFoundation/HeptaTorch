#!/usr/bin/env python3
"""Restore every complete source-only input as a distinct regular file."""
import argparse,hashlib,io,json,stat,tarfile,lzma
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def restore(evidence,output):
 need(not output.exists(),"fresh restoration output")
 index=json.loads((evidence/"archive-index.json").read_bytes())
 catalog_raw=(evidence/"complete-members.json").read_bytes()
 need(sha(catalog_raw)==index["catalog_sha256"],"whole catalog")
 pieces=[]
 for row in index["parts"]:
  need(Path(row["name"]).name==row["name"],"safe volume basename")
  path=evidence/row["name"];s=path.lstat();raw=path.read_bytes()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not path.is_symlink()and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete regular archive volume")
  pieces.append(raw)
 packed=b"".join(pieces);need(len(packed)==index["archive_bytes"]and sha(packed)==index["archive_sha256"],"whole reconstructed container")
 catalog=json.loads(catalog_raw);records=catalog["members"];expected={r["member"]:r for r in records}
 need(len(expected)==len(records),"unique catalog members")
 seen=set();contents={}
 with tarfile.open(fileobj=io.BytesIO(lzma.decompress(packed)),mode="r:")as archive:
  for info in archive:
   need(info.isfile()and not info.issym()and not info.islnk()and info.name not in seen,"unique regular tar member")
   seen.add(info.name);raw=archive.extractfile(info).read()
   if info.name=="member-map.json":
    need(raw==catalog_raw,"whole embedded map");continue
   need(info.name in expected,"no excess member");row=expected[info.name]
   need(info.name=="members/"+("%06d"%row["index"])and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and info.mode==row["mode"],"every whole member/mode")
   contents[info.name]=raw
 need(seen==set(expected)|{"member-map.json"},"exact complete archive census")
 output.mkdir(parents=True)
 for name,row in expected.items():
  path=output/name;path.parent.mkdir(parents=True,exist_ok=True)
  with path.open("xb")as f:f.write(contents[name])
  path.chmod(row["mode"]);s=path.lstat()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not path.is_symlink()and stat.S_IMODE(s.st_mode)==row["mode"]and path.read_bytes()==contents[name],"independent regular restored bytes/mode")
 return dict(status="PASS_ALL_COMPLETE_SOURCE_MEMBERS_RESTORED",members=len(records),bytes=sum(r["bytes"]for r in records),all_single_link_regular_files=True,all_complete_bytes_and_modes_equal=True)
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--evidence",type=Path,required=True);a.add_argument("--output",type=Path,required=True);v=a.parse_args();print(json.dumps(restore(v.evidence,v.output),sort_keys=True))
