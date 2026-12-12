#!/usr/bin/env python3
"""Restore selected members with full bytes/mode verification; excluded raw remains external."""
import hashlib,io,json,stat,sys,tarfile
from pathlib import Path
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def restore(base,destination):
 base=Path(base);destination=Path(destination);index=json.loads((base/"selected-archive-index.json").read_bytes());parts=[]
 for row in index["parts"]:
  raw=(base/row["name"]).read_bytes();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole archive part");parts.append(raw)
 raw=b"".join(parts);need(len(raw)==index["bytes"]and sha(raw)==index["sha256"],"whole archive")
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz")as tar:
  members=tar.getmembers();names=[m.name for m in members];need(len(names)==len(set(names))and all(m.isfile()and not m.issym()and not m.islnk()for m in members),"ordinary unique exact tar members")
  data=tar.extractfile("catalog.json").read();need(sha(data)==index["catalog_sha256"],"whole catalog");catalog=json.loads(data)
  expected={"catalog.json"}|{"cas/"+r["sha256"]for r in catalog["selected_files"]};need(set(names)==expected,"full CAS census")
  destination.mkdir(parents=True,exist_ok=False);seen=set();total=0
  for row in catalog["selected_files"]:
   rel=Path(row["restore_path"]);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)not in seen,"bounded unique restore path");seen.add(str(rel))
   body=tar.extractfile("cas/"+row["sha256"]).read();need(len(body)==row["bytes"]and sha(body)==row["sha256"],"whole original member")
   out=destination/rel;out.parent.mkdir(parents=True,exist_ok=True)
   with out.open("xb")as f:f.write(body)
   out.chmod(row["mode"]);need(out.read_bytes()==body and stat.S_IMODE(out.stat().st_mode)==row["mode"],"restored original bytes and mode");total+=len(body)
 return dict(status="PASS_ALL_SELECTED_MEMBERS_BYTES_AND_MODES_RESTORED",selected_files=len(seen),selected_bytes=total,cas_members=len(expected)-1,archive_sha256=sha(raw),catalog_sha256=sha(data),large_native_raw_archive_included=False)
if __name__=="__main__":print(json.dumps(restore(Path(__file__).resolve().parent,sys.argv[1]),sort_keys=True))
