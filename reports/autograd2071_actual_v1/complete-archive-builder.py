import hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path
out=Path("/data/heptatorch-1b03-autograd2071-complete-publication-v1")
assert not out.exists();out.mkdir()
payload=json.load(sys.stdin)
(out/"archive-program.py").write_text(sys.argv[1])
for name,value in payload.items():
 assert "/" not in name and name.endswith(".json")
 (out/name).write_text(value)
src=Path("/data/heptatorch-1b03-autograd2071-src-v1")
build=Path("/data/heptatorch-1b03-autograd2071-build-v1")
finite=Path("/data/heptatorch-1b03-autograd2071-finite284-v1")
torch=Path("/data/heptatorch-1b03-autograd2071-torch64-v1")
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
def checked(p,h):
 b,_=read(p);assert sha(b)==h,(str(p),sha(b));return b
stage=json.loads(checked(src/"autograd2071-staging.json","44d11147228297768d41c838a5f584200629355d3cff4e062703852825290d55"))
bd=json.loads(checked(build/"driver-report.json","0e5b0c85c7c6593b44f19946ee04decd65c4107c7d97fe536e9b4ff0f6908a48"))
fd=json.loads(checked(finite/"driver-report.json","f6d06fa7f1ddc6e0c6c5858251857d372a9931451af2c82b3c9259b82f0c568a"))
td=json.loads(checked(torch/"driver-report.json","7c9ef50f0c08deaca76861c2c4eda843980f44737f71b9d918bc697c1317b549"))
inv=json.loads(checked(build/"fresh-build-inventory.json","e7eab3d6e0d8c81b72dd3e4675d39b4794bf7d366ed3dcd5efbb0b82904ef740"))
assert bd["status"]=="PASS_FRESH2071_NATIVE_BUILD_DRIVER"
assert fd["status"]=="PASS_FRESH2071_FINITE284_DRIVER" and td["status"]=="PASS_FRESH2071_TORCH64_DRIVER"
sources={**stage["original_files"],**stage["published_files"]};assert len(sources)==408 and len(inv)==193
for root,rows in((src,sources),(build/"fresh",inv)):
 for name,row in rows.items():assert read(root/name)[1]=={k:row[k]for k in("bytes","sha256","mode")},name
for name,row in bd["external_inputs"].items():assert read(Path(name))[1]==row,name
for d in(fd,td):
 assert not d["failures"] and not d["input_changes_before"] and not d["input_changes_after"]
for label,job in(("build","1a2791dda0b-10ced-1cf6e"),("finite284","1a2791f3453-10ced-1cf83"),("torch64","1a2791f49a7-10ced-1cf86")):
 a=json.loads(payload[label+"-H-status.json"]);s=json.loads(payload[label+"-H-streams.json"])
 assert a["job_id"]==s["job_id"]==job
 assert a["state"]=="succeeded" and a["exit_code"]==0 and a["output_complete"] and a["output_durable"] and a["terminal_publication_confirmed"] and not a["timed_out"]
 for channel in("stdout","stderr"):assert s[channel]["eof"] and s[channel]["size"]==s[channel]["next_offset"]==0
supervised=[]
for directory,driver in((finite,fd),(torch,td)):
 for name,receipt in driver["executions"].items():
  assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0
  assert not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and not receipt.get("running_descendants_after_cleanup")
  base=directory/(name+"-execution")
  assert json.loads(read(base/"runner.json")[0])==receipt
  for channel in("stdout","stderr"):
   raw,identity=read(base/("runner."+channel))
   assert identity["bytes"]==receipt[channel+"_bytes"] and identity["sha256"]==receipt[channel+"_sha256"]
   supervised.append(dict(path=str(base/("runner."+channel)),**identity))
fr=json.loads(checked(finite/"native/report.json","1a751cbbb8f3cc35da16d303c87dcaabe86e5f0cacf92fe121878a72bca0115e"))
assert fr["complete284"] and fr["cases_executed"]==284 and fr["final_reclaimed_cases"]==284
assert (fr["backwards"],fr["transaction_rollbacks"],fr["full17_images"],fr["frames"])==(1174,2026,17428,12362)
assert not fr["actual_torch_executed"] and not fr["original_results_modified"]
assert td["private_installation_files_unchanged"]==17482
pi1=read(torch/"private-inventory-before.json")[0];pi2=read(torch/"private-inventory-after.json")[0]
assert pi1==pi2 and len(json.loads(pi1))==17482
assert json.loads(read(torch/"reference-before.json")[0])==json.loads(read(torch/"reference-after.json")[0])
for label,count,backwards in(("branching12",12,84),("ieee52",52,208)):
 result=json.loads(read(torch/label/"report.json")[0]);reference=json.loads(read(torch/label/"reference.json")[0])
 assert result["actual_torch_executed"] and result["torch_differential_passed"] and result["case_count"]==count and result["backward_calls"]==backwards
 assert len(result["cases"])==count and all(r["actual_torch_differential_passed"]for r in result["cases"])
 assert reference["torch_version"]=="2.15.0+cpu" and reference["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 for kind in("report","reference","reference_stdout","reference_stderr"):
  name={"report":"report.json","reference":"reference.json","reference_stdout":"reference.stdout","reference_stderr":"reference.stderr"}[kind]
  assert read(torch/label/name)[1]==td["gates"][label][kind]
roots=[("source",src),("build",build),("finite284",finite),("torch64",torch)]
extras=[("authority/"+p.name,p)for p in sorted(out.iterdir())]
for i,(name,row)in enumerate(sorted(bd["external_inputs"].items())):extras.append(("external-build-inputs/"+str(i)+"-"+Path(name).name,Path(name)))
pm=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
assert read(pm)[1]==td["private_manifest"]
extras.append(("private-reference/original-copy-manifest.json",pm))
def inventory():
 entries=[]
 for prefix,root in roots:
  assert root.is_dir() and not root.is_symlink()
  for p in sorted(root.rglob("*")):
   if p.is_dir():assert not p.is_symlink();continue
   entries.append((prefix+"/"+p.relative_to(root).as_posix(),p))
 entries.extend(extras);entries.sort(key=lambda x:x[0])
 rows=[];inodes=set()
 for name,p in entries:
  raw,identity=read(p);s=p.lstat();inode=(s.st_dev,s.st_ino)
  assert inode not in inodes,(name,"duplicate inode");inodes.add(inode)
  rows.append(dict(path=name,source_path=str(p),**identity))
 assert len({r["path"]for r in rows})==len(rows)
 return rows
rows=inventory()
manifest=dict(schema="heptatorch.autograd2071.complete-fresh-build-and348-run.v1",files=rows,total_files=len(rows),total_bytes=sum(r["bytes"]for r in rows),
 source_commit=stage["git_commit"],native_sha256="3ae131438dd35e6b2bd8d682ec9f604735560368daf945fa39ff79189cd34284",
 source_sha256="0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f",
 whole_fresh_build_files=193,bound_source_files=408,finite284=fd["result"],actual_torch_cases=64,actual_torch_backward_calls=292,
 actual_reference_full_private_files=17482,private_installation_binaries_duplicated=False,private_complete_copy_manifest_included=True,
 all_build_outputs_and_source_and_test_raw_files_included=True,complete_supervised_stream_readbacks=supervised,
 full_pytorch_rewrite_complete=False,canonical_default_runtime_changed=False)
mb=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();(out/"files.json").write_bytes(mb)
archive=out/"complete.tar.xz"
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=4)as tar:
 for row in rows:
  raw,identity=read(Path(row["source_path"]));assert identity=={k:row[k]for k in("bytes","sha256","mode")}
  ti=tarfile.TarInfo(row["path"]);ti.size=len(raw);ti.mode=row["mode"];ti.mtime=ti.uid=ti.gid=0;tar.addfile(ti,io.BytesIO(raw))
 ti=tarfile.TarInfo("SOURCE_FILES.json");ti.size=len(mb);ti.mode=0o644;ti.mtime=ti.uid=ti.gid=0;tar.addfile(ti,io.BytesIO(mb))
expected={r["path"]:r for r in rows};expected["SOURCE_FILES.json"]=dict(bytes=len(mb),sha256=sha(mb),mode=0o644);seen=set()
with tarfile.open(archive,"r:xz")as tar:
 for member in tar:
  assert member.name in expected and member.name not in seen and member.isfile()
  row=expected[member.name];assert member.size==row["bytes"] and member.mode==row["mode"] and member.mtime==member.uid==member.gid==0
  f=tar.extractfile(member);assert f is not None;raw=f.read();assert len(raw)==row["bytes"] and sha(raw)==row["sha256"],member.name
  seen.add(member.name)
 assert seen==set(expected)
assert inventory()==rows
receipt=dict(schema="heptatorch.autograd2071.complete-archive.receipt.v1",status="PASS_COMPLETE_ARCHIVE_READBACK",archive=dict(path=str(archive),**read(archive)[1]),
 manifest=dict(path=str(out/"files.json"),**read(out/"files.json")[1]),files=len(rows),tar_members=len(seen),original_bytes=manifest["total_bytes"],
 all_files_read_back=True,input_inventory_unchanged=True,whole_fresh_build_files=193,bound_source_files=408,
 finite284=fd["result"],actual_torch_cases=64,actual_torch_backward_calls=292,private_installation_files_unchanged=17482,
 complete_contracts_closed=dict(native=0,derivatives=0,subsystems=0),full_pytorch_rewrite_complete=False,canonical_default_runtime_changed=False)
(out/"archive-receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n");print(json.dumps(receipt,sort_keys=True))
