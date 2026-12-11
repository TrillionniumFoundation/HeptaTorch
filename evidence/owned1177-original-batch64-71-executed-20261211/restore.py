#!/usr/bin/env python3
"""Restore every captured original and non-official physical input without running native or Torch."""
import argparse,hashlib,io,json,stat,tarfile
from pathlib import Path
INDEX_SHA256="26e79c05a5a89a00f6ddaa1020054a610fadb3b75f24409173ab655d35d8f79f";CATALOG_SHA256="b2b7e6be080c6f89c817c1689b167060d7b9eefa6ab7d0d993295cbc1d144ac8"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and not p.is_symlink()
 raw=p.read_bytes();z=p.lstat();assert(a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_mtime_ns,z.st_ctime_ns)
 assert len(raw)==a.st_size
 return raw
def rel(s):
 p=Path(s);assert not p.is_absolute()and p.parts and".."not in p.parts and"."not in p.parts and p.as_posix()==s
 return p
def restore(output):
 home=Path(__file__).resolve().parent;output=Path(output)
 raw_index=read(home/"archive-index.json");assert sha(raw_index)==INDEX_SHA256
 index=json.loads(raw_index);cat=read(home/"complete-members.json");assert sha(cat)==CATALOG_SHA256==index["catalog_sha256"]and len(cat)==index["catalog_bytes"]
 catalog=json.loads(cat);rows=catalog["files"];assert len(rows)==index["records"]and len({r["logical_path"]for r in rows})==len(rows)
 chunks=[];offset=0
 for part in index["parts"]:
  raw=read(home/rel(part["path"]));assert part["offset"]==offset and len(raw)==part["bytes"]and sha(raw)==part["sha256"]
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==part["git_blob_sha1"]
  chunks.append(raw);offset+=len(raw)
 archive=b"".join(chunks);assert len(archive)==index["archive_bytes"]and sha(archive)==index["archive_sha256"]
 assert not output.exists();output.mkdir()
 pins={r["sha256"]for r in rows}
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tar:
  members=tar.getmembers();assert len(members)==len(pins)+1==index["cas_objects"]+1
  assert {m.name for m in members}=={"complete-members.json"}|{"objects/"+p for p in pins}
  assert len({m.name for m in members})==len(members)and all(m.isfile()and m.mode==0o444 for m in members)
  assert tar.extractfile("complete-members.json").read()==cat
  objects={}
  for pin in pins:
   raw=tar.extractfile("objects/"+pin).read();assert sha(raw)==pin;objects[pin]=raw
  for row in rows:
   raw=objects[row["sha256"]];assert len(raw)==row["bytes"]
   target=output/rel(row["logical_path"]);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("xb")as f:f.write(raw)
   target.chmod(row["mode"]);assert read(target)==raw and stat.S_IMODE(target.stat().st_mode)==row["mode"]
 actual={p.relative_to(output).as_posix()for p in output.rglob("*")if p.is_file()}
 assert actual=={r["logical_path"]for r in rows}
 originals={r["original_path"]:r for r in rows if r["original_path"]is not None}
 for root,names in catalog["original_directory_censuses"].items():
  present={Path(p).relative_to(root).as_posix()for p in originals if Path(p).is_relative_to(root)}
  assert present==set(names)and len(present)==len(names)
 source_map=json.loads(read(output/"packaging-derived/complete-source-1262-restoration-map.json"))["files"]
 assert len(source_map)==1262
 for row in source_map:
  raw=read(output/rel(row["restored_path"]));snapshot=read(output/"execution/actual"/rel(row["snapshot"]))
  assert raw==snapshot and len(raw)==row["bytes"]and sha(raw)==row["sha256"]
  assert stat.S_IMODE((output/rel(row["restored_path"])).stat().st_mode)==row["mode"]
 reading=json.loads(read(output/"packaging-derived/complete-pure-read-input-restoration-map.json"))
 assert len(reading["files"])==2682 and len(reading["external_fixed_official_inputs"])==12568
 for row in reading["files"]:
  target=output/rel(row["restored_path"]);raw=read(target)
  assert len(raw)==row["bytes"]and sha(raw)==row["sha256"]and stat.S_IMODE(target.stat().st_mode)==row["mode"]
 result=dict(status="PASS_COMPLETE_CAPTURED_EVIDENCE_RESTORED",files=len(rows),bytes=sum(r["bytes"]for r in rows),
  cas_objects=len(pins),complete_source_inputs=1262,complete_non_official_read_inputs=2682,
  official_wheel_and_installed_members_remain_explicit_external_dependencies=12568,
  native_or_Torch_or_compiler_executed=False,complete_numerical_gate_rerun=False)
 return result
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 print(json.dumps(restore(a.output),sort_keys=True),flush=True)
