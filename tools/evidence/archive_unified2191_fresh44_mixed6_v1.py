import hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path
out=Path("/data/heptatorch-1b03-unified2191-fresh44-mixed6-publication-v1")
assert not out.exists();out.mkdir()
payload=json.load(sys.stdin)
(out/"archive-program.py").write_text(sys.argv[1])
for name,value in payload.items():
 assert "/" not in name and name.endswith(".json")
 (out/name).write_text(value)
src=Path("/data/heptatorch-1b03-unified2191-fresh44-src-v1")
build=Path("/data/heptatorch-1b03-unified2191-build-v1")
native=Path("/data/heptatorch-1b03-unified2191-fresh44-v1")
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
def checked(p,h):
 b,_=read(p);assert sha(b)==h,(str(p),sha(b));return b
stage=json.loads(checked(src/"unified2191-fresh44-staging.json","9f3b0941dd12b382be7e32d87f4636416cc628808ccd11b71a69e3c2962b2bef"))
bd=json.loads(checked(build/"driver-report.json","e3da911a53fcfd1c1673dc7fe1e8e98a2ec8e00188adc539b944d0807da0b244"))
nd=json.loads(checked(native/"driver-report.json","b3ee6aaa8be5b355cbe5118ddc209f98d1e50f0e8c6e570cb1babddae7ca1c3d"))
inv=json.loads(checked(build/"fresh-build-inventory.json","499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825"))
assert bd["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_NATIVE_BUILD_DRIVER"
assert nd["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_FRESH44_DRIVER"
sources=stage["files"];assert len(sources)==549 and len(inv)==527
for root,rows in((src,sources),(build/"fresh",inv)):
 for name,row in rows.items():assert read(root/name)[1]=={k:row[k]for k in("bytes","sha256","mode")},name
for name,row in bd["external_inputs"].items():assert read(Path(name))[1]==row,name
for d in(nd,):
 assert not d["failures"] and not d["input_changes_before"] and not d["input_changes_after"]
for label,job in(("build","1a2793be8cb-10ced-1d13d"),("fresh44","1a279612a50-10ced-1d313")):
 a=json.loads(payload[label+"-H-status.json"]);s=json.loads(payload[label+"-H-streams.json"])
 assert a["job_id"]==s["job_id"]==job
 assert a["state"]=="succeeded" and a["exit_code"]==0 and a["output_complete"] and a["output_durable"] and a["terminal_publication_confirmed"] and not a["timed_out"]
 for channel in("stdout","stderr"):assert s[channel]["eof"] and s[channel]["size"]==s[channel]["next_offset"]==0
supervised=[]
for directory,driver in((native,nd),):
 for name,receipt in driver["executions"].items():
  assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0
  assert not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and not receipt.get("running_descendants_after_cleanup")
  base=directory/(name+"-execution")
  assert json.loads(read(base/"runner.json")[0])==receipt
  for channel in("stdout","stderr"):
   raw,identity=read(base/("runner."+channel))
   assert identity["bytes"]==receipt[channel+"_bytes"] and identity["sha256"]==receipt[channel+"_sha256"]
   supervised.append(dict(path=str(base/("runner."+channel)),**identity))
nr=json.loads(checked(native/"native44/report.json","0f176470272381bb87e1cc7c86768dce4b051c7519e69bd5323c47580634d12e"))
assert nr["status"]=="PASS_NEW_NATIVE44_AGAINST_FRESH_TORCH30" and len(nr["cases"])==44
assert (nr["children"],nr["supported_lifetimes"],nr["native_domain_refusal_children"],nr["native_control_children"],nr["frames"],nr["owners"],nr["snapshots"])==(44,26,4,14,736,2554,688)
assert nr["actual_torch_comparison"] is True and nr["original_private_reference_qualification_replayed"] is False
rr=json.loads(checked(native/"fresh30/report.json","1f5a4aacf943ca26df3c5e67aeec5f6e46446fb87370c7d2942bf7419852aeab"))
assert rr["status"]=="PASS_ACTUAL_TORCH_FROZEN30_FINITE_REFERENCE" and rr["cases"]==30 and rr["actual_torch_executed"] is True
assert rr["actual_counts"]==dict(cases=30,errors=0,fields=31858,snapshots=1874,successful_backward_calls=82)
assert rr["complete_private_reference_custody"] is False and rr["original_private_collector_executed"] is False
capture=json.loads(read(native/"fresh30/capture-process.json")[0])
assert capture["started"] and capture["exit_code"]==0 and capture["stdout_EOF"] and capture["stderr_EOF"] and not capture["timed_out"]
for channel in("stdout","stderr"):
 raw,pin=read(native/"fresh30"/("capture."+channel));assert {k:pin[k]for k in("bytes","sha256")}==capture[channel]
mr=json.loads(checked(native/"layout-mixed6/report.json","57535a01dbeacf847f31b99fbea6255fa3034d4b611c5c2e8d54e385af750ebb"))
assert mr["status"]=="PASS_NATIVE_LAYOUT_AUTOGRAD_INTERLEAVING" and len(mr["cases"])==6
assert (mr["case_count"],mr["backward_calls"],mr["layout_successes"],mr["layout_complete_rollbacks"],mr["original_branching_rollbacks"],mr["frames"])==(6,42,42,42,54,492)
assert nd["private_installation_files_unchanged"]==17482 and nd["full_private_environment_supervision"] is True
pi1=read(native/"private-inventory-before.json")[0];pi2=read(native/"private-inventory-after.json")[0]
assert pi1==pi2 and len(json.loads(pi1))==17482
assert json.loads(read(native/"reference-before.json")[0])==json.loads(read(native/"reference-after.json")[0])
roots=[("source",src),("build",build),("native50-actual30",native)]
extras=[("authority/"+p.name,p)for p in sorted(out.iterdir())]
for i,(name,row)in enumerate(sorted(bd["external_inputs"].items())):extras.append(("external-build-inputs/"+str(i)+"-"+Path(name).name,Path(name)))
pm=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
assert read(pm)[1]==nd["private_manifest"]
extras.append(("private-reference/original-copy-manifest.json",pm))
def inventory():
 entries=[]
 for prefix,root in roots:
  assert root.is_dir() and not root.is_symlink()
  for p in sorted(root.rglob("*")):
   relative=p.relative_to(root)
   if prefix=="source" and relative.parts[:2]==("git-recovery","objects"):continue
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
manifest=dict(schema="heptatorch.unified2191.fresh44-mixed6.complete-fresh-build-and50-run.v1",files=rows,total_files=len(rows),total_bytes=sum(r["bytes"]for r in rows),
 source_commit=stage["git_commit"],native_sha256="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18",
 source_sha256="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d",
 whole_fresh_build_files=527,bound_source_files=549,native44=nd["gates"]["native44"],mixed6=nd["gates"]["layout-mixed6"],actual_torch_cases=30,actual_torch_backward_calls=82,
 actual_reference_full_private_files=17482,private_installation_binaries_duplicated=False,private_complete_copy_manifest_included=True,
 all_build_outputs_and_source_and_test_raw_files_included=True,complete_supervised_stream_readbacks=supervised,
 private_git_object_cache_excluded=True,all_original_source_recovery_git_streams_included=True,original_collector_scope_fields_preserved=True,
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
receipt=dict(schema="heptatorch.unified2191.fresh44-mixed6.complete-archive.receipt.v1",status="PASS_COMPLETE_ARCHIVE_READBACK",archive=dict(path=str(archive),**read(archive)[1]),
 manifest=dict(path=str(out/"files.json"),**read(out/"files.json")[1]),files=len(rows),tar_members=len(seen),original_bytes=manifest["total_bytes"],
 all_files_read_back=True,input_inventory_unchanged=True,whole_fresh_build_files=527,bound_source_files=549,
 native44=nd["gates"]["native44"],mixed6=nd["gates"]["layout-mixed6"],actual_torch_cases=30,actual_torch_backward_calls=82,private_installation_files_unchanged=17482,
 private_git_object_cache_excluded=True,all_original_source_recovery_git_streams_included=True,original_collector_scope_fields_preserved=True,
 complete_contracts_closed=dict(native=0,derivatives=0,subsystems=0),full_pytorch_rewrite_complete=False,canonical_default_runtime_changed=False)
(out/"archive-receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n");print(json.dumps(receipt,sort_keys=True))
