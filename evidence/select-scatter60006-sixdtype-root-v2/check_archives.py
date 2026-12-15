#!/usr/bin/env python3
"""Read every original finite archive member; never execute native or a compiler."""
import hashlib,json,os,stat,tarfile
from pathlib import Path
EXPECTED=json.loads("{\"native\":{\"archive\":{\"bytes\":1200720,\"git_blob_sha1\":\"6b4be334e7c0ac9c7838f2cf018a83ab58b770c1\",\"sha256\":\"05d2509ea2c6c9cd15d74fe1cb1fe29e0f4381a3f47af104b3d7c61ea3fd17dc\"},\"manifest\":{\"bytes\":2365822,\"git_blob_sha1\":\"2c5d1dd84bb6a8682643f488b160e7ca47818fcb\",\"sha256\":\"e95ca743c13f535b2ab7b1efedbd7465c7f6899490abee643231b360ae4fdc08\"},\"files\":5439,\"bytes\":17856926,\"root\":\"/tmp/heptatorch_select_scatter60006_sixdtype_v2/public-sixdtype-native-v1\"},\"pure\":{\"archive\":{\"bytes\":415892,\"git_blob_sha1\":\"7b17fe69cd8dbea3e0ac51fac4aeb84d1d7fa44e\",\"sha256\":\"8a0ab54e2b7a6c121bf459140fb7ac8c4cec134138550a916f2443c6171cc98e\"},\"manifest\":{\"bytes\":11390,\"git_blob_sha1\":\"7ccce3fc97e8c633e22a81947d10bb7e2e528ae3\",\"sha256\":\"0d47ba2030195ac381e1971ea4ef0422f10487857f323aec9cf220466c72cb02\"},\"files\":23,\"bytes\":2744067,\"root\":\"/tmp/heptatorch_select_scatter60006_sixdtype_v2/public-sixdtype-pure-v1\"}}")
PACKAGE=Path("/tmp/heptatorch_select_scatter60006_sixdtype_v2")
OUTPUT=Path("/workspace/scratch/96be4b2d4f31/root_recovery_v973/sixdtype356-root-archives-v1138.json")
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def sig(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and p.resolve(strict=True)==p
 with p.open("rb") as f:
  assert sig(os.fstat(f.fileno()))==sig(a)
  b=f.read();assert sig(os.fstat(f.fileno()))==sig(a)
 assert sig(p.lstat())==sig(a) and len(b)==a.st_size
 return b,sig(a)
rows={}
for stage,want in EXPECTED.items():
 root=Path(want["root"]);mraw,_=read(root/"complete-manifest.json");assert pin(mraw)==want["manifest"]
 m=json.loads(mraw);assert m["files"]==len(m["members"])==want["files"] and m["bytes"]==want["bytes"]
 arc,_=read(root/"complete.tar.xz");assert pin(arc)==want["archive"]
 assert all(m["archive"][k]==v for k,v in want["archive"].items())
 seen=set();total=0
 with tarfile.open(root/"complete.tar.xz","r:xz") as tar:
  for item in tar:
   assert item.isfile() and item.name in m["members"] and item.name not in seen
   v=m["members"][item.name];b=tar.extractfile(item).read()
   assert pin(b)=={k:v[k] for k in ("bytes","sha256","git_blob_sha1")} and item.mode==v["mode"],item.name
   p=PACKAGE/"finite-v1"/item.name.removeprefix("execution-source/") if item.name.startswith("execution-source/") else root/item.name
   original,physical=read(p)
   assert original==b and physical==v["physical"],item.name
   seen.add(item.name);total+=len(b)
 assert seen==set(m["members"]) and total==want["bytes"]
 proc=json.loads(read(root/"process/runner.json")[0]);assert proc==m["original_process"]
 assert proc["started"] and proc["exit_code"]==0 and proc["stdout_EOF"] and proc["stderr_EOF"] and proc["stderr_bytes"]==0
 assert not any(proc.get(k) for k in ("forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup","timed_out"))
 for stream in ("stdout","stderr"):
  b=read(root/("process/runner."+stream))[0]
  assert len(b)==proc[stream+"_bytes"] and pin(b)["sha256"]==proc[stream+"_sha256"]
 rows[stage]=dict(archive=want["archive"],manifest=want["manifest"],members=len(seen),member_bytes=total,all_whole_bytes_modes_and_original_physical_identities_equal=True,original_exit_code=0,original_double_EOF=True)
result=dict(schema="heptatorch.root-sixdtype356-complete-original-archive-review.v1",status="PASS_ALL_COMPLETE_ORIGINAL_ARCHIVE_MEMBERS",stages=rows,files=sum(x["members"] for x in rows.values()),bytes=sum(x["member_bytes"] for x in rows.values()),native_executed=False,compiler_executed=False,Torch_executed=False)
raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
with OUTPUT.open("xb") as f:f.write(raw)
assert read(OUTPUT)[0]==raw
print(json.dumps(dict(status=result["status"],files=result["files"],member_bytes=result["bytes"],result=pin(raw)),sort_keys=True))
