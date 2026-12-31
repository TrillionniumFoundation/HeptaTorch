#!/usr/bin/env python3
"""Materialize exact official Git objects and a selected immutable checkout."""
import argparse,base64,hashlib,json,os,subprocess,zlib
from pathlib import Path
def need(ok,msg):
 if not ok: raise AssertionError(msg)
def oid(kind,b): return hashlib.sha1(kind.encode()+b" "+str(len(b)).encode()+b"\0"+b).hexdigest()
def object_write(repo,kind,body,expected):
 need(oid(kind,body)==expected,"complete official "+kind+" identity")
 target=repo/".git/objects"/expected[:2]/expected[2:]
 target.parent.mkdir(parents=True,exist_ok=True)
 packed=zlib.compress(kind.encode()+b" "+str(len(body)).encode()+b"\0"+body)
 if target.exists(): need(zlib.decompress(target.read_bytes())==zlib.decompress(packed),"existing exact object")
 else:
  with target.open("xb") as f: f.write(packed)
def run():
 ap=argparse.ArgumentParser();ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--payload",type=Path,required=True);a=ap.parse_args()
 d=json.loads(a.payload.read_text());repo=a.repo
 if not (repo/".git").exists():
  repo.mkdir(parents=True,exist_ok=True)
  subprocess.run(["git","init","--quiet",str(repo)],check=True)
 count=0;total=0
 for t in d.get("trees",[]):
  rows=sorted(t["tree"],key=lambda e:(e["path"]+("/" if e["type"]=="tree" else "")).encode())
  pieces=[]
  for e in rows:
   need("/" not in e["path"] and "\0" not in e["path"],"ordinary tree component")
   mode=e["mode"].lstrip("0")
   pieces.append(mode.encode()+b" "+e["path"].encode()+b"\0"+bytes.fromhex(e["sha"]))
  object_write(repo,"tree",b"".join(pieces),t["sha"])
 for row in d.get("files",[]):
  path=Path(row["path"]);need(not path.is_absolute() and ".." not in path.parts,"closed path")
  body=base64.b64decode(row["base64"],validate=True) if "base64" in row else row["utf8"].encode()
  need(len(body)==row["bytes"] and hashlib.sha256(body).hexdigest()==row["sha256"],"whole file identity "+str(path))
  object_write(repo,"blob",body,row["sha"])
  target=repo/path;target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():need(target.is_file() and not target.is_symlink() and target.read_bytes()==body,"existing whole file equality")
  else:
   with target.open("xb") as f:f.write(body)
  count+=1;total+=len(body)
 if "commit" in d:
  c=d["commit"];object_write(repo,"commit",c["body"].encode(),c["sha"])
  (repo/".git/HEAD").write_text(c["sha"]+"\n")
  (repo/".git/shallow").write_text(c["sha"]+"\n")
 print(json.dumps({"status":"EXACT_OFFICIAL_OBJECTS_MATERIALIZED","files":count,"bytes":total,"trees":len(d.get("trees",[])),"commit":d.get("commit",{}).get("sha")},sort_keys=True))
if __name__=="__main__":run()

