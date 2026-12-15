#!/usr/bin/env python3
import ast, base64, hashlib, io, json, os, stat, tarfile, types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 b=p.read_bytes();t=p.lstat()
 assert (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_nlink)
 assert len(b)==s.st_size
 return b
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);assert read(p)==b
 return pin(b)
payload=json.loads(read(ROOT/"staging-input.json"))
idx=payload["parent_index"];parts=payload["parent_parts"]
encoded=b""
for row in idx["parts"]:
 b=parts[row["name"]].encode();assert pin(b)=={k:row[k]for k in pin(b)} and len(encoded)==row["offset"]
 encoded+=b
assert pin(encoded)==idx["encoded"]
archive=base64.b64decode(encoded,validate=True);assert pin(archive)==idx["archive"]
put(ROOT/"original-parent-cold.tar.xz",archive)
original=idx["small_full_originals"]["own-cold-complete-manifest.json"];raw=original["text"].encode()
assert pin(raw)=={k:original[k]for k in pin(raw)}
manifest=json.loads(raw);rows=manifest["members"];seen=[];selected={}
with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
 for member in tf:
  assert member.isreg()and member.name in rows and member.name not in seen
  b=tf.extractfile(member).read();row=rows[member.name]
  assert pin(b)=={k:row[k]for k in pin(b)} and member.mode==row["mode"] and member.size==len(b)
  seen.append(member.name)
  prefix="own-cold-v1/complete-inputs/"
  if member.name.startswith(prefix):
   rel=member.name[len(prefix):]
   if rel.startswith("repository/")or rel.startswith("tools/"):
    assert rel not in selected;selected[rel]=put(ROOT/rel,b,member.mode)
assert seen==sorted(rows) and len(seen)==213 and sum(rows[n]["bytes"]for n in seen)==70763569
assert len(selected)==12,len(selected)
for name,text in payload["files"].items():put(ROOT/name,text.encode())
candidate=Path("/tmp/heptatorch_scope_2303_resume_v2/generated/aggregate.hepta")
raw=read(candidate)
assert pin(raw)==dict(bytes=7187397,sha256="20dcabfcdd51ff619f20cce4f2eb3c7cbb53264b71904d0a3443a60c5e699c1f",git_blob_sha1="bff511af98a3dbd7c86da4f2ef6aa1ac4bb878f8")
put(ROOT/"aggregate.hepta",raw)
asts={}
for name in ("cold-source-v1/build.py","cold-source-v1/artifacts42.py","run-cold-supervised.py"):
 raw=read(ROOT/name);ast.parse(raw,filename=name);asts[name]=pin(raw)
inv=json.loads(read(ROOT/"cold-source-v1/whole-inverse.json"))
for name,row in inv["files"].items():
 current=read(ROOT/name).decode();assert current==row["after"]
 for e in reversed(row["edits"]):
  assert current.count(e["after"])==e["count"];current=current.replace(e["after"],e["before"])
 assert current==row["before"]
path=ROOT/"cold-source-v1/artifacts42.py";m=types.ModuleType("source_only_reader");m.__file__=str(path)
exec(compile(read(path),str(path),"exec"),m.__dict__)
proof=m.proof(ROOT/"repository")
report=dict(schema="heptatorch.main2303.cold-staging-source-only.v1",status="PASS_SOURCE_ONLY",parent_archive=pin(archive),parent_members=len(seen),parent_bytes=sum(rows[n]["bytes"]for n in seen),selected12=selected,new_input_files={n:pin(read(ROOT/n))for n in payload["files"]},aggregate=pin(read(ROOT/"aggregate.hepta")),three_ast=asts,all_whole_inverses=True,reader_derivation=proof,original_parent_physical_metadata_not_reused=True,native_or_tools_executed=False)
put(ROOT/"staging-report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=report["status"],members=len(seen),selected=len(selected),source=report["aggregate"],reader=proof["derived"]),sort_keys=True))
