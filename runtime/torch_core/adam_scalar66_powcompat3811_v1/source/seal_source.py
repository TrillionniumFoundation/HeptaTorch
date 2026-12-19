#!/usr/bin/env python3
"""Seal complete source inputs and result, excluding separately running build outputs."""
import base64,hashlib,io,json,pathlib,shutil,stat,tarfile
ROOT=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-v1")
OUT=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-source-publication-v1")
PERSIST=pathlib.Path("/workspace/scratch/d5c0a953b5f8/heptatorch-scalar66-complete-evidence-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
OUT.mkdir(exist_ok=False);PUB=OUT/"publication";PUB.mkdir();(PUB/"transport").mkdir()
paths=sorted(p for p in ROOT.rglob("*") if p.is_file() and p.relative_to(ROOT).parts[0]!="build-v2")
archive=OUT/"complete-source.tar.xz";rows=[]
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=6) as tf:
 for path in paths:
  assert not path.is_symlink();raw=path.read_bytes();name=path.relative_to(ROOT).as_posix();row=dict(path=name,mode=stat.S_IMODE(path.stat().st_mode),**pin(raw));rows.append(row)
  ti=tarfile.TarInfo("workbench/"+name);ti.size=len(raw);ti.mode=row["mode"];ti.mtime=0;tf.addfile(ti,io.BytesIO(raw))
  if len(raw)<300000:
   target=PUB/"source"/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 index=dict(schema="heptatorch.scalar66.complete-workbench-index.v1",root_at_sealing=str(ROOT),files=rows,file_count=len(rows),total_file_bytes=sum(x["bytes"] for x in rows),all_regular=True,all_complete_bytes=True,tar_metadata_normalized=True,original_H_physical_identity_claimed_for_copies=False)
 ib=dump(index);ti=tarfile.TarInfo("complete-index.json");ti.size=len(ib);ti.mode=420;ti.mtime=0;tf.addfile(ti,io.BytesIO(ib))
for row in rows:assert pin((ROOT/row["path"]).read_bytes())=={k:row[k] for k in ("bytes","sha256")}
data=archive.read_bytes();(PERSIST/"powcompat3811-source.tar.xz").write_bytes(data);parts=[]
for n,offset in enumerate(range(0,len(data),196608)):
 raw=data[offset:offset+196608];encoded=base64.b64encode(raw)+b"\n";name=f"transport/part-{n:05d}.b64";(PUB/name).write_bytes(encoded);parts.append(dict(path=name,offset=offset,decoded=pin(raw),encoded=pin(encoded)))
transport=dict(schema="heptatorch.complete-archive-transport.v1",archive=pin(data),index=pin(ib),parts=parts,encoding="base64, each part independently decoded, concatenate decoded bytes",part_binary_bytes=196608)
(PUB/"transport-index.json").write_bytes(dump(transport));shutil.copyfile("/run/heptatorch-scalar66-complete-evidence-v1/publication-large-v2/restore.py",PUB/"restore.py")
report=dict(status="PASS_COMPLETE_SOURCE_ARCHIVE_SEALED",files=len(rows),total_file_bytes=index["total_file_bytes"],archive=pin(data),index=pin(ib),parts=len(parts),all_original_complete_bytes_unchanged=True,native_build_results_not_in_this_source_package=True,full_pytorch_rewrite_complete=False)
(PUB/"sealing-report.json").write_bytes(dump(report));print(json.dumps(report,sort_keys=True))

