#!/usr/bin/env python3
"""Restore complete selected source, build, native and pure records with their original relative paths and modes."""
from pathlib import Path
import hashlib,io,json,os,tarfile
def restore(directory,destination):
 directory=Path(directory);destination=Path(destination)
 index=json.loads((directory/"archive-index.json").read_bytes())
 parts=[]
 for row in index["parts"]:
  rel=Path(row["file"]);assert not rel.is_absolute()and ".."not in rel.parts
  part=(directory/rel).read_bytes()
  assert len(part)==row["bytes"]and hashlib.sha256(part).hexdigest()==row["sha256"]
  parts.append(part)
 raw=b"".join(parts)
 assert len(raw)==index["bytes"]and hashlib.sha256(raw).hexdigest()==index["sha256"]
 assert not destination.exists();destination.mkdir()
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz")as tf:
  members=tf.getmembers();names=[m.name for m in members]
  assert len(names)==len(set(names))and all(m.isfile()for m in members)
  catalog_raw=tf.extractfile("catalog.json").read()
  assert hashlib.sha256(catalog_raw).hexdigest()==index["catalog_sha256"]
  catalog=json.loads(catalog_raw);wanted={"files/"+r["sha256"]for r in catalog}
  assert set(names)==wanted|{"catalog.json"}
  total=0;seen=set()
  for row in catalog:
   rel=Path(row["relative_path"]);assert not rel.is_absolute()and ".."not in rel.parts and str(rel)not in seen
   seen.add(str(rel));body=tf.extractfile("files/"+row["sha256"]).read()
   assert len(body)==row["bytes"]and hashlib.sha256(body).hexdigest()==row["sha256"]
   p=destination/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(body)
   os.chmod(p,row["mode"])
   assert p.read_bytes()==body and(p.stat().st_mode&0o777)==row["mode"]
   total+=len(body)
 return dict(status="PASS_ALL_SELECTED_ORIGINAL_BYTES_AND_MODES_RESTORED",files=len(catalog),bytes=total,cas_members=len(wanted),archive_sha256=index["sha256"])
if __name__=="__main__":
 import sys
 print(json.dumps(restore(Path(__file__).resolve().parent,Path(sys.argv[1])),sort_keys=True))
