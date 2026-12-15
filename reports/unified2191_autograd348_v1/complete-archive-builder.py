import hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path
out=Path("/data/heptatorch-1b03-unified2191-autograd348-publication-v1")
assert not out.exists();out.mkdir()
payload=json.load(sys.stdin)
(out/"archive-program.py").write_text(sys.argv[1])
for name,value in payload.items():
 assert "/" not in name and name.endswith(".json")
 (out/name).write_text(value)
src=Path("/data/heptatorch-1b03-unified2191-src-v1")
build=Path("/data/heptatorch-1b03-unified2191-build-v1")
finite=Path("/data/heptatorch-1b03-unified2191-finite284-v1")
torch=Path("/data/heptatorch-1b03-unified2191-torch64-v1")
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
def checked(p,h):
 b,_=read(p);assert sha(b)==h,(str(p),sha(b));return b
stage=json.loads(checked(src/"unified2191-staging.json","24f40639704172082827541fdfe186023b2329cc714416dabb2fbd054f5bb03c"))
bd=json.loads(checked(build/"driver-report.json","e3da911a53fcfd1c1673dc7fe1e8e98a2ec8e00188adc539b944d0807da0b244"))
fd=json.loads(checked(finite/"driver-report.json","a8a814162cf04362640f7bb24e2f3cd81d0b803f00738d02c6c775a55b27f2c3"))
td=json.loads(checked(torch/"driver-report.json","bcc8b8bdb41494b9bbd5a80d1fd0fa23b312134a656586e39fd24ff6226dbc87"))
inv=json.loads(checked(build/"fresh-build-inventory.json","499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825"))
assert bd["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_NATIVE_BUILD_DRIVER"
assert fd["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_FINITE284_DRIVER" and td["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_TORCH64_DRIVER"
sources=stage["files"];assert len(sources)==488 and len(inv)==527
for root,rows in((src,sources),(build/"fresh",inv)):
 for name,row in rows.items():assert read(root/name)[1]=={k:row[k]for k in("bytes","sha256","mode")},name
for name,row in bd["external_inputs"].items():assert read(Path(name))[1]==row,name
for d in(fd,td):
 assert not d["failures"] and not d["input_changes_before"] and not d["input_changes_after"]
for label,job in(("build","1a2793be8cb-10ced-1d13d"),("finite284","1a2793ff8c9-10ced-1d16b"),("torch64","1a27947a18f-10ced-1d1d7")):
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
fr=json.loads(checked(finite/"native/report.json","5003e9310e9f80b797df809aefe092ee0265bb735be3f12b92910d6d707e12dd"))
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
manifest=dict(schema="heptatorch.unified2191.autograd348.complete-fresh-build-and348-run.v1",files=rows,total_files=len(rows),total_bytes=sum(r["bytes"]for r in rows),
 source_commit=stage["git_commit"],native_sha256="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18",
 source_sha256="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d",
 whole_fresh_build_files=527,bound_source_files=488,finite284=fd["result"],actual_torch_cases=64,actual_torch_backward_calls=292,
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
receipt=dict(schema="heptatorch.unified2191.autograd348.complete-archive.receipt.v1",status="PASS_COMPLETE_ARCHIVE_READBACK",archive=dict(path=str(archive),**read(archive)[1]),
 manifest=dict(path=str(out/"files.json"),**read(out/"files.json")[1]),files=len(rows),tar_members=len(seen),original_bytes=manifest["total_bytes"],
 all_files_read_back=True,input_inventory_unchanged=True,whole_fresh_build_files=527,bound_source_files=488,
 finite284=fd["result"],actual_torch_cases=64,actual_torch_backward_calls=292,private_installation_files_unchanged=17482,
 complete_contracts_closed=dict(native=0,derivatives=0,subsystems=0),full_pytorch_rewrite_complete=False,canonical_default_runtime_changed=False)
(out/"archive-receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n");print(json.dumps(receipt,sort_keys=True))
