#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,lzma,os,resource,stat,tarfile,time
B=Path("/tmp/HeptaTorch-inplace-ad-leaf12-primary-transfer-v1")
cfg=json.loads((B/"independent-library-config-v1.json").read_bytes())
start=time.monotonic()
expected=[
 (2116564,"bfc86ef625d9ec2beb1e3d948f6d8da135cca4ff9a958dd39ab291e51169c900"),
 (438707,"45de940757a6eba0c9ba87dd7bef9df6e9a065651c1ff05f2f68e3bbc8246a20"),
 (24970,"c4b818ad478345a6efcbbc375da18af99aed2d8dbf7bc7b055a2a761166e593b")]
def identity(p):
 st=p.lstat();assert stat.S_ISREG(st.st_mode) and not p.is_symlink()
 h=hashlib.sha256()
 with p.open("rb") as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b)
 return dict(path=str(p),bytes=st.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(st.st_mode),device=st.st_dev,inode=st.st_ino,mtime_ns=st.st_mtime_ns)
validated=[]
for i,(ack,d) in enumerate(zip(cfg["acknowledgments"],cfg["downloads"])):
 assert ack["status"]=="succeeded" and d["status"]=="succeeded"
 assert ack["library_file_id"]==d["library_file_id"]==d["selected_library_file_id"]
 assert ack["file_id"]==d["file_id"] and ack["current_version_number"]==d["current_version_number"]==0
 orig=Path(cfg["original_dir"])/ack["file_name"];fresh=Path(d["workspace_path"])
 assert orig.resolve()!=fresh.resolve()
 oi,fi=identity(orig),identity(fresh)
 assert (oi["bytes"],oi["sha256"])==expected[i]==(fi["bytes"],fi["sha256"])
 attrs={"user.library-file-id":ack["library_file_id"],"user.library-file-version":"0"}
 for p in (orig,fresh):
  for k,v in attrs.items():assert os.getxattr(p,k).decode()==v
 validated.append(dict(library_file_id=ack["library_file_id"],file_id=ack["file_id"],version=0,original=oi,fresh=fi,all_xattrs=attrs))
archive=Path(cfg["downloads"][0]["workspace_path"])
manifest_raw=Path(cfg["downloads"][1]["workspace_path"]).read_bytes()
m=json.loads(manifest_raw)
files={r["archive_path"]:r for r in m["files"]};dirs={r["archive_path"]:r for r in m["original_directories"]}
assert len(files)==792 and len(dirs)==29
stream_h=hashlib.sha256();stream_n=0
with lzma.open(archive,"rb") as f:
 while True:
  block=f.read(1048576)
  if not block:break
  stream_h.update(block);stream_n+=len(block)
assert stream_n==23685120 and stream_h.hexdigest()=="974169c5584b44540345bb6a8ba34adf19b7beee6e3a567183890e7adebad59d"
seen=set();total=0;selected={}
with lzma.open(archive,"rb") as f:
 with tarfile.open(fileobj=f,mode="r|") as tf:
  for member in tf:
   assert member.name not in seen;seen.add(member.name)
   if member.name=="manifest.json":
    assert member.isfile() and member.mode==0o600 and member.size==len(manifest_raw)
    assert tf.extractfile(member).read()==manifest_raw
   elif member.isdir():
    assert member.name in dirs and member.mode==dirs[member.name]["mode"]
   else:
    r=files[member.name]
    assert member.isfile() and member.size==r["bytes"] and member.mode==r["mode"]
    digest=hashlib.sha256();n=0;parts=[]
    capture=member.name in ("raw/report.json","official-process/exit.json","raw/scope.json")
    with tf.extractfile(member) as source:
     while True:
      block=source.read(1048576)
      if not block:break
      n+=len(block);digest.update(block)
      if capture:parts.append(block)
    assert n==r["bytes"] and digest.hexdigest()==r["sha256"]
    total+=n
    if capture:selected[member.name]=b"".join(parts)
 while f.read(1048576):pass
assert seen==set(files)|set(dirs)|{"manifest.json"} and len(seen)==822 and total==21822145
report=json.loads(selected["raw/report.json"])
assert report["cases"]==12 and len(report["results"])==12 and report["total_observed_gaps"]==126
assert sum(len(r["gaps"]) for r in report["results"])==126
assert not report["runtime_qualified"] and not report["actual_Torch_executed"]
mutations=[g for r in report["results"] for g in r["gaps"] if g["stage"] in ("before-logical_not_","after-first-logical_not_")]
assert len(mutations)==24 and all(g["actual_status"]==7 for g in mutations)
assert all(r["terminal"]["exit_code"]==0 and r["terminal"]["complete_transport_finish_returned"] for r in report["results"])
assert json.loads(selected["official-process/exit.json"])["exit_code"]==0
assert hashlib.sha256(selected["raw/report.json"]).hexdigest()=="88f68cf918d18654ea872cee3c82c09b5bce7dbe6b261879df86aa2e008029e9"
for i,v in enumerate(validated):
 assert identity(Path(v["original"]["path"]))==v["original"]
 assert identity(Path(v["fresh"]["path"]))==v["fresh"]
proof=dict(schema="heptatorch.inplace-ad.leaf12.library-independent-readback.v1",
 status="PASS_COMPLETE_LIBRARY_CUSTODY_AND_INDEPENDENT_ALL_MEMBER_READBACK",
 library_objects=validated,whole_stream=dict(bytes=stream_n,sha256=stream_h.hexdigest()),
 original_PAX_members=822,original_files=792,original_directories=29,checked_original_file_bytes=total,
 original_cases=12,original_observed_gaps=126,all_24_logical_mutations_status=7,
 original_native_sessions_completed=12,original_process_exit_code=0,
 current_native_or_Torch_executed=False,runtime_qualification_granted=False,
 original_failure_not_reclassified=True,Library_xattrs_and_ids_all_exact=True,
 original_source_physical_metadata_preserved_inside_manifest=True,
 new_materializations_are_new_physical_entities=True,complete_xz_CRC_and_EOF=True,
 reader=identity(Path(__file__)),seconds=time.monotonic()-start,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
out=B/"HeptaTorch_Inplace_Logical_AD_12Leaf_Library_Readback_20261216.json"
raw=(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode();out.write_bytes(raw)
print(json.dumps(dict(status=proof["status"],report=str(out),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),members=822,seconds=proof["seconds"]),sort_keys=True))
