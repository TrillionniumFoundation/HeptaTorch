#!/usr/bin/env python3
"""Read immutable repository archives and verify every complete member before use."""
import base64,hashlib,io,json,stat,tarfile
from pathlib import Path,PurePosixPath
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def safe(root,name):
 p=PurePosixPath(name)
 assert not p.is_absolute() and p.parts and str(p)==name and all(x not in ("",".","..") for x in p.parts),name
 root=Path(root).resolve();path=root.joinpath(*p.parts)
 assert path.resolve().is_relative_to(root) and not path.is_symlink(),name
 return path
def admit(path,want,inputs):
 path=Path(path).resolve(strict=True);assert path.is_file()
 raw=path.read_bytes();actual=pin(raw)
 if want is not None:assert actual=={k:want[k] for k in ("bytes","sha256")},(str(path),actual,want)
 inputs[str(path)]=actual;return raw
def publication(repository,spec,inputs):
 root=safe(repository,spec["path"]);raw=admit(root/"publication-manifest.json",spec["manifest"],inputs);manifest=json.loads(raw)
 for name,row in manifest["files"].items():admit(safe(root,name),row,inputs)
 return root,manifest
def restore_encoded(root,destination,inputs,*,selection=None,expected_archive=None):
 indexraw=admit(root/"transport-index.json",None,inputs);transport=json.loads(indexraw)
 assert transport["schema"]=="heptatorch.complete-archive-transport.v1"
 if expected_archive is not None:assert transport["archive"]==expected_archive
 data=bytearray();parts=set()
 for row in transport["parts"]:
  assert row["path"] not in parts and row["offset"]==len(data);parts.add(row["path"])
  encoded=admit(safe(root,row["path"]),row["encoded"],inputs);assert encoded.endswith(b"\n")
  decoded=base64.b64decode(encoded[:-1],validate=True);assert pin(decoded)==row["decoded"];data.extend(decoded)
 assert pin(data)==transport["archive"]
 seen={};restored=[];index=None
 with tarfile.open(fileobj=io.BytesIO(data),mode="r|xz") as tf:
  for member in tf:
   assert member.isfile() and not member.issym() and not member.islnk() and member.uid==member.gid==member.mtime==0
   raw=tf.extractfile(member).read();assert len(raw)==member.size
   if member.name=="complete-index.json":
    assert index is None and pin(raw)==transport["index"];index=json.loads(raw);continue
   assert member.name.startswith("workbench/");name=member.name[len("workbench/"):];safe(destination,name)
   assert name not in seen;seen[name]=dict(path=name,mode=member.mode,**pin(raw))
   target=name if selection is None else selection(name)
   if target is not None:
    path=safe(destination,target);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(member.mode);assert stat.S_IMODE(path.stat().st_mode)==member.mode
    admit(path,seen[name],inputs);restored.append(dict(original=name,destination=target,**pin(raw),mode=member.mode))
 assert index is not None and index["schema"]=="heptatorch.scalar66.complete-workbench-index.v1"
 assert index["file_count"]==len(index["files"])==len(seen)
 expected={row["path"]:row for row in index["files"]};assert len(expected)==len(index["files"]) and expected==seen
 assert index["total_file_bytes"]==sum(row["bytes"] for row in seen.values())
 return dict(status="PASS_COMPLETE_ARCHIVE_AND_SELECTED_RESTORATION",archive=transport["archive"],index=transport["index"],verified_files=len(seen),verified_file_bytes=index["total_file_bytes"],restored_files=len(restored),selected=restored,all_complete_members_and_modes_verified=True)
