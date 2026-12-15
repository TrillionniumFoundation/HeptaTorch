import hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path
out=Path("/data/heptatorch-1b03-unified2191-layout-complete-publication-v1")
assert not out.exists();out.mkdir()
payload=json.load(sys.stdin)
(out/"archive-program.py").write_text(sys.argv[1])
for name,value in payload.items():
 assert "/" not in name and name.endswith(".json")
 (out/name).write_text(value)
src=Path("/data/heptatorch-1b03-unified2191-layout-src-v2")
build=Path("/data/heptatorch-1b03-unified2191-build-v1")
native=Path("/data/heptatorch-1b03-unified2191-layout-v1")
integration=Path("/data/heptatorch-1b03-unified2191-integration36-v1")
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
def checked(p,h):
 b,_=read(p);assert sha(b)==h,(str(p),sha(b));return b
stage=json.loads(checked(src/"unified2191-layout-staging.json","82eb3ad4c1a60b9fbae497dbf6975c42cc617d23c9dae54033a510a30398cec7"))
bd=json.loads(checked(build/"driver-report.json","e3da911a53fcfd1c1673dc7fe1e8e98a2ec8e00188adc539b944d0807da0b244"))
nd=json.loads(checked(native/"driver-report.json","bcf60b569d0d7e1eefb6fd8bf47b589514066398ca10dd708672dad9d5ba9a13"))
itd=json.loads(checked(integration/"driver-report.json","09eccd8b3ad45729270317908cb50f7f3991bc6e4ef56c719be2dfe96c7e0848"))
inv=json.loads(checked(build/"fresh-build-inventory.json","499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825"))
assert bd["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_NATIVE_BUILD_DRIVER"
assert nd["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_LAYOUT_DRIVER"
assert itd["status"]=="PASS_FRESH_GUARDED_UNIFIED2191_INTEGRATION36_DRIVER"
sources=stage["files"];assert len(sources)==491 and len(inv)==527
for root,rows in((src,sources),(build/"fresh",inv)):
 for name,row in rows.items():assert read(root/name)[1]=={k:row[k]for k in("bytes","sha256","mode")},name
for name,row in bd["external_inputs"].items():assert read(Path(name))[1]==row,name
for d in(nd,itd):
 assert not d["failures"] and not d["input_changes_before"] and not d["input_changes_after"]
for label,job in(("build","1a2793be8cb-10ced-1d13d"),("layout","1a279476998-10ced-1d1d2"),("integration36","1a2796bed22-10ced-1d376")):
 a=json.loads(payload[label+"-H-status.json"]);s=json.loads(payload[label+"-H-streams.json"])
 assert a["job_id"]==s["job_id"]==job
 assert a["state"]=="succeeded" and a["exit_code"]==0 and a["output_complete"] and a["output_durable"] and a["terminal_publication_confirmed"] and not a["timed_out"]
 for channel in("stdout","stderr"):assert s[channel]["eof"] and s[channel]["size"]==s[channel]["next_offset"]==0
supervised=[]
for directory,driver in((native,nd),(integration,itd)):
 for name,receipt in driver["executions"].items():
  assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0
  assert not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and not receipt.get("running_descendants_after_cleanup")
  base=directory/(name+"-execution")
  assert json.loads(read(base/"runner.json")[0])==receipt
  for channel in("stdout","stderr"):
   raw,identity=read(base/("runner."+channel))
   assert identity["bytes"]==receipt[channel+"_bytes"] and identity["sha256"]==receipt[channel+"_sha256"]
   supervised.append(dict(path=str(base/("runner."+channel)),**identity))
for label,count in(("repeat2004",2004),("boundary432",432),("expand2814",2814),("unfold1800",1800)):
 gate=nd["gates"][label];r=json.loads(checked(native/label/"report.json",gate["report"]["sha256"]))
 assert r["status"]==gate["status"] and r["cases"]==gate["cases"]==count
 assert r["frames"]==gate["frames"] and r["owner_observations"]==gate["owner_observations"]
 if label=="expand2814":assert r["native_sha256"]=="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18" and r["fixed_cases"]==138 and r["supplied_reference_cases"]==2676
 else:assert r["actual_torch_comparison"] and r["build"]["native_sha256"]=="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
replay=json.loads(read(native/"expand-owner-replay.json")[0])
assert replay==nd["expand_complete_owner_storage_replay"] and replay["status"]=="PASS_COMPLETE_OWNER_STORAGE_READBACK"
assert(replay["observations"],replay["unique_owners"],replay["reconstructed_raw_bytes"])==(21951,16274,102845845872)
assert replay["owner_bytes_sampled"] is False and replay["native_executable_reexecuted"] is False
controls=json.loads(checked(native/"repeat-controls/report.json",nd["gates"]["repeat-controls"]["report"]["sha256"]))
assert controls["status"]=="PASS_NATIVE_REPEAT_CONTROLS" and controls["counts"]==dict(protocol_refusals=210,dimension_cap_successes=12,dimension_cap_refusals=12,autograd_refusals=26,actual_allocation_failures=6,same_child_recoveries=6)
isolation=json.loads(checked(native/"isolation8/report.json",nd["gates"]["isolation8"]["report"]["sha256"]))
assert isolation["status"]=="PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION" and isolation["complete8"] and isolation["cases_executed"]==len(isolation["cases"])==8
reference_cases=0
for label,count in(("repeat-reference",2004),("boundary-reference",432),("expand-reference",2676),("unfold-reference",1800)):
 gate=nd["references"][label];r=json.loads(checked(native/label/"report.json",gate["report"]["sha256"]))
 assert r["status"]==gate["status"] and gate["cases"]==count and r["torch_executed"] is True
 assert r["count"if label=="expand-reference"else"cases"]==count
 reference_cases+=count
assert reference_cases==6912
ir=json.loads(checked(integration/"integration36/report.json","acb2b3904da3cf6df6338a36e3f4f10a998b384724b0ef514c99e26e1b82ae4d"))
assert ir["status"]=="PASS_NATIVE_EXPAND_REPEAT_INTEGRATION" and(len(ir["cases"]),ir["frames"],ir["owner_observations"])==(36,325,180)
assert all(row["status"]=="PASS" and row["all_owners_reclaimed"] and row["copy_survives_source_mutation_and_release"] for row in ir["cases"])
assert itd["actual_torch_executed"] is False
assert nd["private_installation_files_unchanged"]==17482
pi1=read(native/"private-inventory-before.json")[0];pi2=read(native/"private-inventory-after.json")[0]
assert pi1==pi2 and len(json.loads(pi1))==17482
assert json.loads(read(native/"reference-before.json")[0])==json.loads(read(native/"reference-after.json")[0])
roots=[("source",src),("build",build),("layout",native),("integration36",integration)]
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
manifest=dict(schema="heptatorch.unified2191.layout.complete-fresh-build-and-all-layout-runs.v1",files=rows,total_files=len(rows),total_bytes=sum(r["bytes"]for r in rows),
 source_commit=stage["git_commit"],native_sha256="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18",
 source_sha256="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d",
 whole_fresh_build_files=527,bound_source_files=491,layout_gates=nd["gates"],integration36=itd["gates"]["integration36"],actual_torch_cases=6912,actual_torch_reference_populations=4,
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
archive_raw,archive_pin=read(archive)
parts=[]
if len(archive_raw)>90*1024*1024:
 for offset in range(0,len(archive_raw),64*1024*1024):
  p=out/("complete.tar.xz.part-"+str(len(parts)).zfill(3));p.write_bytes(archive_raw[offset:offset+64*1024*1024])
  b,pin=read(p);parts.append(dict(path=str(p),offset=offset,**pin))
 digest=hashlib.sha256();total=0
 for part in parts:
  b,pin=read(Path(part["path"]));assert pin=={k:part[k]for k in("bytes","sha256","mode")}
  assert part["offset"]==total;digest.update(b);total+=len(b)
 assert total==len(archive_raw) and digest.hexdigest()==archive_pin["sha256"]
receipt=dict(schema="heptatorch.unified2191.layout.complete-archive.receipt.v1",status="PASS_COMPLETE_ARCHIVE_READBACK",archive=dict(path=str(archive),**archive_pin),archive_parts=parts,archive_parts_concatenate_to_complete_xz=bool(parts),
 manifest=dict(path=str(out/"files.json"),**read(out/"files.json")[1]),files=len(rows),tar_members=len(seen),original_bytes=manifest["total_bytes"],
 all_files_read_back=True,input_inventory_unchanged=True,whole_fresh_build_files=527,bound_source_files=491,
 layout_gates=nd["gates"],integration36=itd["gates"]["integration36"],actual_torch_cases=6912,actual_torch_reference_populations=4,private_installation_files_unchanged=17482,
 private_git_object_cache_excluded=True,all_original_source_recovery_git_streams_included=True,original_collector_scope_fields_preserved=True,
 complete_contracts_closed=dict(native=0,derivatives=0,subsystems=0),full_pytorch_rewrite_complete=False,canonical_default_runtime_changed=False)
(out/"archive-receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n");print(json.dumps(receipt,sort_keys=True))
