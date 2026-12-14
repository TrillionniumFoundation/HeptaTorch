from pathlib import Path
import hashlib,json,stat,tarfile
ROOT=Path("/workspace/scratch/7806b6816f33")
REPO=ROOT/"HeptaTorch"
RAW=ROOT/"builds/actual-torch1888"
OUT=ROOT/"recovery"
ARCHIVE=OUT/"clone1888-actual-qualification.tar.xz"
MANIFEST=OUT/"clone1888-actual-qualification.originals.json"
RECEIPT=OUT/"clone1888-actual-qualification.receipt.json"
selected=set()
def add(path):
 path=Path(path)
 assert path.exists(),str(path)
 if path.is_dir():selected.update(p for p in path.rglob("*") if p.is_file())
 else:selected.add(path)
add(RAW)
add(REPO/"tests/rankn_clone_common_v1")
for relative in ("recovery/pack_clone_actual_evidence.py","recovery/write_clone_qualification.py",
 "recovery/clone1888-boolfix-native-cold.receipt.json","recovery/clone1888-boolfix-native-cold.originals.json",
 "builds/clone1888-boolfix-cold2/native/heptatorch","builds/clone1888-boolfix-cold2/native/build.json",
 "builds/clone1888-boolfix-cold2/native/runtime.hepta",
 "HeptaTorch/tools/current_runtime/rankn_clone_common_v1/profile.json",
 "HeptaTorch/tools/current_runtime/rankn_clone_common_v1/check_build.py"):
 add(ROOT/relative)
for name in ("clone-reference/report.json","bool-probe/clone-reference/report.json"):
 report=json.loads((RAW/name).read_text())
 assert report["complete_environment_unchanged"] and report["private_interpreter_verified"]
 for relative in report["sources"]:add(REPO/relative)
for name in ("clone-matrix","clone-controls","bool-probe/clone-matrix"):
 for suffix in ("inputs.json","execution/inputs.json"):
  path=RAW/name/suffix
  if not path.exists():continue
  report=json.loads(path.read_text())
  for relative in report["sources"]:add(REPO/relative)
build=json.loads((ROOT/"builds/clone1888-boolfix-cold2/native/build.json").read_text())
assert build["native_sha256"]=="d39f5c06df064e300fc11ddf31fa150cc3c2f330d8fdc4c4f6d732618c05433d"
for name in ("clone-matrix-replay.json","bool-probe/clone-matrix-replay.json","clone-controls-replay.json"):
 report=json.loads((RAW/name).read_text())
 assert report["status"].startswith("PASS_") and report["all_original_frames_and_owners_consumed"]
 assert report["native_executed"] is False and report["torch_executed"] is False
def archive_name(path):
 return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else "external/"+str(path).lstrip("/")
def file_digest(stream):
 digest=hashlib.sha256();size=0
 while True:
  block=stream.read(1024*1024)
  if not block:break
  digest.update(block);size+=len(block)
 return size,digest.hexdigest()
def observe(path):
 before=path.lstat()
 assert stat.S_ISREG(before.st_mode) and not path.is_symlink()
 with path.open("rb") as stream:size,digest=file_digest(stream)
 after=path.lstat()
 keys=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 assert keys(before)==keys(after) and size==before.st_size
 return dict(path=archive_name(path),absolute_path=str(path),bytes=size,sha256=digest,
  device=before.st_dev,inode=before.st_ino,links=before.st_nlink,mode=stat.S_IMODE(before.st_mode),
  mtime_ns=before.st_mtime_ns,ctime_ns=before.st_ctime_ns)
files=[observe(path) for path in sorted(selected)]
assert len({r["path"] for r in files})==len(files)
manifest=dict(schema="heptatorch.original-clone1888-actual-qualification.v1",original_workspace=str(ROOT),
 files=files,file_count=len(files),total_bytes=sum(r["bytes"] for r in files),
 fixed_native_sha256=build["native_sha256"],fixed_source_sha256=build["source_sha256"],
 actual_torch_main_cases=2817,actual_torch_main_calls=2817,actual_torch_main_values=324060,
 actual_torch_bool_probe_cases=244,actual_torch_bool_probe_calls=244,actual_torch_bool_probe_values=13854,
 original_executed_image_source_and_build_report_included=True,original_cold_build_pair_included=False,
 cold_pair_complete_originals=dict(commit_prefix="7e9f15c1",
  repository_index="tools/current_runtime/rankn_clone_common_v1/evidence/boolfix-cold/archive-index.json",
  archive_sha256="ccf75c8b62393152337ae4736d84e920e54f1ccc46eeb6e6ddc1c588e6918394"),
 original_full_reference_and_native_streams_included=True,original_private_file_inventory_included=True,
 private_installation_bytes_included=False,original_bool_numerical_failure_and_old_image_included=True,
 contains_three_complete_physical_replays=True,
 preserved_file_identity_is_capture_metadata_not_process_attestation=True,
 restored_copy_is_not_an_independent_cold_build=True,parent_native_acceptance_inherited=False,
 runtime_qualified=False,full_pytorch_rewrite_complete=False)
with MANIFEST.open("x") as stream:stream.write(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(stage="original_inventory",files=len(files),bytes=manifest["total_bytes"])),flush=True)
with tarfile.open(ARCHIVE,"x:xz",preset=3,dereference=True) as stream:
 for path in sorted(selected):stream.add(path,arcname=archive_name(path),recursive=False)
 stream.add(MANIFEST,arcname="originals.json",recursive=False)
assert all(observe(Path(row["absolute_path"]))==row for row in files),"every original unchanged through archival"
with MANIFEST.open("rb") as stream:manifest_size,manifest_sha=file_digest(stream)
expected={r["path"]:r for r in files}
expected["originals.json"]=dict(bytes=manifest_size,sha256=manifest_sha)
with tarfile.open(ARCHIVE,"r:xz") as stream:
 names=[]
 for entry in stream:
  assert entry.isfile() and entry.name in expected
  with stream.extractfile(entry) as content:size,digest=file_digest(content)
  assert size==expected[entry.name]["bytes"] and digest==expected[entry.name]["sha256"]
  names.append(entry.name)
 assert len(names)==len(set(names))==len(expected) and set(names)==set(expected)
with ARCHIVE.open("rb") as stream:archive_size,archive_sha=file_digest(stream)
receipt=dict(status="PASS_CLONE1888_ACTUAL_QUALIFICATION_ARCHIVE_READBACK",archive=str(ARCHIVE),
 archive_bytes=archive_size,archive_sha256=archive_sha,originals_manifest=str(MANIFEST),
 originals_manifest_bytes=manifest_size,originals_manifest_sha256=manifest_sha,
 files=len(files),original_bytes=manifest["total_bytes"],all_originals_unchanged=True,
 every_archive_member_rehashed=True,native_executed_by_archiver=False,torch_executed_by_archiver=False,
 parent_native_acceptance_inherited=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
with RECEIPT.open("x") as stream:stream.write(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
print(json.dumps(receipt,sort_keys=True),flush=True)

