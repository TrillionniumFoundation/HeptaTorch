#!/usr/bin/env python3
"""Restore all frozen source, cold product, and evidence bytes."""
import argparse,base64,hashlib,io,json,pathlib,tarfile,os
P=pathlib.Path
a=argparse.ArgumentParser()
a.add_argument("--repository",type=P,required=True)
a.add_argument("--output",type=P,required=True)
a.add_argument("--archives-sha256",required=True)
q=a.parse_args()
assert q.repository.is_absolute() and q.output.is_absolute() and not q.output.exists()
assert not any(p.is_symlink()for p in(q.repository,*q.repository.parents,q.output.parent,*q.output.parent.parents))
raw_manifest=(q.repository/"tools/current_runtime/normalization_complex_union_r46_v1/ARCHIVES.json").read_bytes()
assert hashlib.sha256(raw_manifest).hexdigest()==q.archives_sha256
manifest=json.loads(raw_manifest)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
q.output.mkdir()
for name,row in manifest["archives"].items():
 chunks=[]
 for part in row["parts"]:
  raw=(q.repository/part["path"]).read_bytes();assert pin(raw)==part["encoded"]
  b=base64.b64decode(raw,validate=False);assert pin(b)==part["decoded"];chunks.append(b)
 archive=b"".join(chunks);assert pin(archive)==row["archive"]
 index={}
 for part in row["index_files"]:
  raw=(q.repository/part["path"]).read_bytes();assert pin(raw)==part["pin"];section=json.loads(raw);assert not(set(index)&set(section));index.update(section)
 assert len(index)==row["files"]
 destination=q.output/name;destination.mkdir()
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as t:
  members=t.getmembers();assert sorted(m.name for m in members)==sorted(index)
  for m in members:
   rel=P(m.name);assert m.isfile()and not rel.is_absolute()and ".."not in rel.parts and str(rel)==m.name
   b=t.extractfile(m).read();assert pin(b)=={k:index[m.name][k]for k in("bytes","sha256")}and m.mode==index[m.name]["mode"]
   p=destination/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
   p.chmod(m.mode);assert p.read_bytes()==b
 print(json.dumps({"archive":name,"files":len(index),"status":"PASS_COMPLETE_BYTES_AND_MODES"}),flush=True)
