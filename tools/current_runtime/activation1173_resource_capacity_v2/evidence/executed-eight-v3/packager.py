#!/usr/bin/env python3
"""Archive all eight completed capacity-aware resource executions and pure readers, without rerunning them."""
import hashlib,io,json,lzma,stat,tarfile
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
D=R/"tools/current_runtime/activation1173_resource_capacity_v2"
ACTUAL=B/"activation1173-resource-capacity-native-v3"
O=B/"publication-activation1173-capacity-eight-executed-v4"
E=Path("tools/current_runtime/activation1173_resource_capacity_v2/evidence/executed-eight-v3")
CONTRACT="a28c8cdf2235be5b23b4e1f2e1afcd1446559b6f6d2008e2cc3833faa7594ff2"
NATIVE="934fd5e51bf6adae90fe6d5c4275b3cebcfd0aa8c9e59cd799d740f91dbabe71"
SOURCE="ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62"
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def dumps(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(p):
 a=p.lstat();assert p.is_absolute() and p.resolve()==p and stat.S_ISREG(a.st_mode) and not p.is_symlink()
 raw=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 assert key(a)==key(z) and len(raw)==a.st_size
 return raw,stat.S_IMODE(a.st_mode)
files={};trees={}
def add(p,pin=None):
 p=Path(p);raw,mode=stable(p);assert pin is None or sha(raw)==pin,(p,pin,sha(raw))
 key=str(p.relative_to(B));row=dict(original_path=str(p),bytes=len(raw),sha256=sha(raw),mode=mode)
 if key in files:assert files[key]==(row,raw)
 else:files[key]=(row,raw)
 return raw
def tree(p):
 assert p.is_dir() and not p.is_symlink()
 names=[]
 for f in sorted(p.rglob("*")):
  assert not f.is_symlink()
  if f.is_file():add(f);names.append(str(f.relative_to(p)))
  else:assert f.is_dir()
 trees[str(p)]=names
 return names
terminal=json.loads(add(ACTUAL/"authoritative-terminal.json"))
assert terminal["job_id"]=="1a262eb98ed-10ced-62ec" and terminal["state"]=="succeeded" and terminal["exit_code"]==0
assert terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"]
assert not terminal["timed_out"] and not terminal["cancelled"]
assert terminal["log_synced"]==dict(stdout=True,stderr=True) and terminal["log_errors"]==dict(stdout=None,stderr=None)
assert terminal["log_truncated"]==dict(stdout=False,stderr=False)
root=json.loads(add(ACTUAL/"report.json"))
assert root["status"]=="PASS_EIGHT_CAPACITY_AWARE_RESOURCES_AND_COMPLETE_PURE_REPLAY_ONLY"
assert root["resource_cases"]==8 and root["source_sha256"]==SOURCE and root["native_sha256"]==NATIVE
assert root["fixture_contract_sha256"]==CONTRACT and root["original_fixed_window_failures_unchanged"]
assert not root["main_rerun"] and not root["lifecycle_rerun"] and not root["budget_adaptive_retries"]
reports={};stat_rows=[]
for op in ("gelu","celu"):
 original=json.loads(add(ACTUAL/op/"actual/report.json",root["results"][op]["native_report_sha256"]))
 pure=json.loads(add(ACTUAL/op/"pure/report.json",root["results"][op]["pure_report_sha256"]))
 assert original["status"]=="PASS_FOUR_CAPACITY_AWARE_RESOURCE_CASES_ONLY"
 assert pure["status"]=="PASS_FOUR_CAPACITY_AWARE_RESOURCE_CASES_AND_COMPLETE_PHYSICAL_REPLAY_ONLY"
 assert original["resource_cases"]==pure["resource_cases"]==4 and original["native_processes"]==pure["native_processes"]==4
 assert original["native_sha256"]==pure["native_sha256"]==NATIVE and original["source_sha256"]==pure["source_sha256"]==SOURCE
 assert original["numerical_checks"]==pure["complete_numerical_checks"]
 assert pure["complete_capacity_evidence_recomputed"] and pure["all_original_requests_responses_and_owners_consumed"]
 assert not pure["native_executed_by_reader"] and not pure["Torch_executed_by_reader"]
 assert not original["original_failed_qualification_reclassified"] and not pure["original_failed_qualification_reclassified"]
 assert original["reference_custody"]["installed_before_members"]==original["reference_custody"]["installed_after_members"]==12567
 assert len(original["reference_custody"]["original_eleven_checks"])==11 and all(original["reference_custody"]["original_eleven_checks"].values())
 reports[op]=(original,pure)
 for direction,field in (("forward","actual_forward_allocation_refusal"),("backward","actual_backward_allocation_refusal")):
  for mode,value in original[field].items():
   capacity=original["capacities"][direction+":"+mode]
   assert value["status"]==3 and value["native_limit_bytes"]==capacity["native_limit_bytes"]
   assert value["recovery_backward_succeeded"]
   if direction=="forward":assert value["successful_pressure_allocations"]>=1 and value["attempt"]<=128 and value["recovery_forward_succeeded"]
   stat_rows.append(dict(operator=op,mode=mode,direction=direction,status=value["status"],
    successful_pressure_allocations=value.get("successful_pressure_allocations"),attempt=value.get("attempt"),
    owner_bytes=capacity["owner_bytes"],pool_bytes=capacity["pool_bytes"],slots=capacity["slots"],
    native_limit_bytes=capacity["native_limit_bytes"],vm_size_bytes=capacity["vm_size_bytes"],
    additional_virtual_bytes=capacity["additional_virtual_bytes"],
    trial_page_aligned_bytes=capacity["trial_page_aligned_bytes"],scratch_page_aligned_bytes=capacity["scratch_page_aligned_bytes"],
    fixed_margin_bytes=capacity["fixed_original_margin_bytes"],recovery_backward_succeeded=True))
assert len(stat_rows)==8
tree(ACTUAL)
own=json.loads(add(D/"source-contract.json",CONTRACT))
assert len(own["local_inputs"])==16
for name,pin in own["local_inputs"].items():add(D/name,pin)
tree(B/"activation1173-resource-capacity-source-v2")
for name in ("run-capacity8-native-and-pure1173-v2.py","run-capacity8-native-and-pure1173-v3.py",
             "capacity8-controller-environment-derivation-v3.json"):
 add(B/"runtime-publications"/name)
previous=B/"publication-activation1173-capacity-resource-source-v2"
add(previous/"complete.cas.tar.xz","0097ce20ffdaaa4d62a607ebbf3d70ffbdff6cf46fa2f443703276b7e7ea32fb")
add(previous/"publication-manifest-v2.json","2c018b9d73913f8fae471d7575c674725a251ee39cd71f05a5d1172729756d3e")
packaging_paths=[["failed-packager.py","runtime-publications/pack-capacity8-executed-evidence-v3.py","fb6ed2f9137960d6254899446776610b7a42ec3dddd11c2fed94ebef3cb71919"],["failed-authoritative-terminal.json","publication-activation1173-capacity-eight-executed-v3/authoritative-terminal.json","50464e44b5f5fb72b52dd87bf7413bef93be16ea5b7e52b85069e15233d1e0b4"],["failed-authoritative-output.json","publication-activation1173-capacity-eight-executed-v3/authoritative-output.json","0446064ae5c00d4c28de58223b77bfeb8dbf4bb1b3e023f3b41cb0f845962821"],["diagnose-census.py","runtime-publications/diagnose-capacity8-package-census-v1.py","82b5aabe0c8d9ad26f16986be1cd70e032b2c3047e0350221ea31202fe6745e7"],["diagnosis-report.json","capacity8-executed-package-census-diagnosis-v1/report.json","79134b20dd1f4663384fe85e51debd5b8d3b52c5d75817044c2d3a8a5bdf5751"],["diagnosis-authoritative-terminal.json","capacity8-executed-package-census-diagnosis-v1/authoritative-terminal.json","20eb9f62d5658d34a713407d479c643f22d66033dd08426727399d91914e8f12"],["diagnosis-authoritative-output.json","capacity8-executed-package-census-diagnosis-v1/authoritative-output.json","5d0751ba4fed015aec840c1e70496287d8dd51862e82fc5c18a2b69917d6dd58"]]
for _,path,pin in packaging_paths:add(B/path,pin)
derivation_path=B/"runtime-publications/pack-capacity8-executed-evidence-v4-derivation.json"
derivation=json.loads(add(derivation_path))
original=stable(B/"runtime-publications/pack-capacity8-executed-evidence-v3.py")[0]
current=Path(__file__).read_bytes();assert sha(original)==derivation["before_sha256"] and sha(current)==derivation["after_sha256"]
inverse=current.decode()
for edit in reversed(derivation["edits"]):
 assert inverse.count(edit["after"])==1
 inverse=inverse.replace(edit["after"],edit["before"],1)
assert inverse.encode()==original==derivation["complete_before_source"].encode()
assert not O.exists();O.mkdir();(O/"payload").mkdir()
rows=[dict(logical_path=name,**row) for name,(row,raw) in sorted(files.items())]
catalog=dumps(dict(schema="heptatorch.capacity-eight.complete-original-member-catalog.v1",files=rows,complete_directory_censuses=trees))
objects={}
for row,raw in files.values():
 pin=row["sha256"]
 if pin in objects:assert objects[pin]==raw
 else:objects[pin]=raw
archive=O/"complete.cas.tar.xz"
print(json.dumps(dict(stage="compressing-all-original-execution-files",files=len(rows),bytes=sum(r["bytes"] for r in rows),objects=len(objects))),flush=True)
with lzma.open(archive,"wb",preset=6,format=lzma.FORMAT_XZ) as z:
 with tarfile.open(fileobj=z,mode="w|") as tar:
  for name,raw in [("complete-members.json",catalog)]+[("objects/"+pin,raw) for pin,raw in sorted(objects.items())]:
   item=tarfile.TarInfo(name);item.size=len(raw);item.mode=0o444;item.mtime=0;item.uid=item.gid=0;item.uname=item.gname=""
   tar.addfile(item,io.BytesIO(raw))
with tarfile.open(archive,"r:xz") as tar:
 members=tar.getmembers();assert len(members)==len(objects)+1 and len({m.name for m in members})==len(members)
 assert all(m.isfile() and m.mode==0o444 for m in members)
 assert tar.extractfile("complete-members.json").read()==catalog
 for pin,raw in objects.items():assert tar.extractfile("objects/"+pin).read()==raw
for name,(row,raw) in files.items():
 current,mode=stable(B/name);assert current==raw and mode==row["mode"]
for path,names in trees.items():assert [str(p.relative_to(path)) for p in sorted(Path(path).rglob("*")) if p.is_file()]==names
raw_archive=archive.read_bytes();payload=[]
def put(path,raw,mode=0o644,source=None):
 dest=O/"payload"/path;dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open("xb") as f:f.write(raw)
 dest.chmod(mode);assert dest.read_bytes()==raw
 payload.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),
  mode="100755" if mode&0o111 else "100644",physical_mode=mode,source=source))
parts=[]
for offset in range(0,len(raw_archive),9000000):
 raw=raw_archive[offset:offset+9000000];name="archive/complete.cas.tar.xz.part-%04d"%len(parts)
 put(E/name,raw)
 parts.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),offset=offset))
put(E/"complete-members.json",catalog)
for rel in ("report.json","execution-plan.json","executed-coordinator.py"):
 put(E/rel,stable(ACTUAL/rel)[0],source=str(ACTUAL/rel))
for path in sorted(ACTUAL.glob("authoritative-*")):
 assert path.is_file();put(E/path.name,stable(path)[0],source=str(path))
for op in ("gelu","celu"):
 for phase in ("actual","pure"):
  path=ACTUAL/op/phase/"report.json";put(E/op/phase/"report.json",stable(path)[0],source=str(path))
 for rel in ("chain.json","logs/actual-four-resources.process.json","logs/pure-four-resources.process.json"):
  path=ACTUAL/op/rel;put(E/op/rel,stable(path)[0],source=str(path))
put(E/"source-contract.json",stable(D/"source-contract.json")[0],source=str(D/"source-contract.json"))
put(E/"resource-results.json",dumps(stat_rows))
for name,path,pin in packaging_paths:put(E/"packaging-v3-failure"/name,stable(B/path)[0],source=str(B/path))
put(E/"packager-derivation-v4.json",stable(derivation_path)[0],source=str(derivation_path))
index=dict(schema="heptatorch.capacity-eight.complete-cas-archive.v1",parts=parts,archive_bytes=len(raw_archive),
 archive_sha256=sha(raw_archive),archive_git_blob_sha1=git(raw_archive),catalog_sha256=sha(catalog),
 original_files=len(rows),original_bytes=sum(r["bytes"] for r in rows),unique_objects=len(objects),
 complete_all_native_and_pure_directories_included=True,all_eight_native_process_streams_and_all_owner_files_included=True,
 all_exact_executed_source_snapshots_included=True,shared_official_wheel_archives_copied=False,
 complete_original_shared_wheel_readback_receipts_included=True,source_contract_sha256=CONTRACT,
 complete_roundtrip_and_original_live_hash_mode_verified=True,root_job="1a262eb98ed-10ced-62ec",
 scope="eight additional capacity-aware resource cases only",
 original_fixed_window_failures_reclassified=False,main_or_lifecycle_rerun=False)
put(E/"archive-index.json",dumps(index))
restore="""#!/usr/bin/env python3
import argparse,hashlib,io,json,stat,tarfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
here=Path(__file__).resolve().parent
index=json.loads((here/'archive-index.json').read_bytes());chunks=[];offset=0
for r in index['parts']:
 rel=Path(r['path']);assert not rel.is_absolute() and '..' not in rel.parts
 raw=(here/rel).read_bytes()
 assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'] and r['offset']==offset
 chunks.append(raw);offset+=len(raw)
archive=b''.join(chunks)
assert len(archive)==index['archive_bytes'] and hashlib.sha256(archive).hexdigest()==index['archive_sha256']
catalog=(here/'complete-members.json').read_bytes()
assert hashlib.sha256(catalog).hexdigest()==index['catalog_sha256']
rows=json.loads(catalog)['files'];assert len(rows)==index['original_files']
args.output.mkdir(exist_ok=False)
with tarfile.open(fileobj=io.BytesIO(archive),mode='r:xz') as tar:
 members=tar.getmembers();names=[r.name for r in members]
 assert len(names)==len(set(names))==index['unique_objects']+1
 assert all(r.isfile() and r.mode==0o444 for r in members)
 assert set(names)=={'complete-members.json'}|{'objects/'+r['sha256'] for r in rows}
 assert tar.extractfile('complete-members.json').read()==catalog
 for r in rows:
  rel=Path(r['logical_path']);assert not rel.is_absolute() and '..' not in rel.parts
  raw=tar.extractfile('objects/'+r['sha256']).read()
  assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256']
  target=args.output/rel;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(raw)
  target.chmod(r['mode'])
  assert target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==r['mode']
print(json.dumps(dict(status='PASS_COMPLETE_EXECUTED_EVIDENCE_RESTORE',files=len(rows),bytes=sum(r['bytes'] for r in rows)),sort_keys=True))
"""
put(E/"restore.py",restore.encode(),0o755)
totals=dict(resource_cases=8,native_processes=8,frames=sum(x[1]["frames"] for x in reports.values()),
 physical_owner_files=sum(x[1]["physical_owner_files"] for x in reports.values()),
 physical_owner_bytes=sum(x[1]["physical_owner_bytes"] for x in reports.values()),
 F32_words=sum(x[0]["numerical_checks"]["words"] for x in reports.values()))
note=f"""# Eight capacity-aware GELU and CELU resources: actual execution and complete replay

All eight new concrete resource cases completed on the same 1173 native image, followed by two independent pure readers. The unique execution job was 1a262eb98ed-10ced-62ec. The complete authoritative terminal, original process logs and exact parameters are included.

| Operator | Forward cases | Backward cases |
|---|---|---|
| GELU | none, tanh | none, tanh |
| CELU | alpha 1.0, alpha 0.5 | alpha 1.0, alpha 0.5 |

The image is {NATIVE}, from source {SOURCE}. The frozen independent fixture contract is {CONTRACT}, published previously in commit 0028ea61033a50aa5bf84a4662753e3f14651941. All 17 exact fixture source files are also included inside this complete evidence archive. No native HIA was changed.

Each forward case completed three real pressure allocations and recorded status 3 on attempt 4. Both successful forward and backward recovery then matched the unchanged original exact F32 and metadata reference. Every backward resource case recorded a real status 3 at its original target request and recovered with the same original input/seed graph. Full Owner rollback and original terminal release checks were replayed from all recorded frames. The original 128-attempt bound and successful-allocation requirement were retained.

The fixed new window was calculated once from the captured Owner slots/pool, the complete emitted allocator's 16-byte header, actual 4096-byte page size, the 5056-byte trial scratch allocation, and the original 65536-byte margin. Forward cases used Owner 699024 bytes, extra 774144 bytes and limit 17391616 bytes. Backward cases used Owner 4369040 bytes, extra 4444160 bytes and limit 24731648 bytes. There were no adaptive limit increases or retries. These are new capacity-aware fixtures: the old fixed +65536 window failures remain failures, and their complete selected evidence was already published with the source fixture.

The pure readers re-executed every original resource predicate and checked complete result dictionaries and counters, all native wire streams and Owner bytes, independent two-cold physical admission and the whole source inverse to original 800. They read no live /proc data, executed no process and imported no Torch. Each actual operator retained the original 11 provenance checks and both complete 12567-member installed-wheel captures.

This evidence contains {totals['resource_cases']} resource cases, {totals['native_processes']} native children, {totals['frames']} total frames, {totals['physical_owner_files']} distinct captured Owner records totaling {totals['physical_owner_bytes']} uncompressed bytes, and {totals['F32_words']} exact F32 word comparisons. See resource-results.json for every individual fixed limit, refusal and recovery. Resource cases do not confer main-matrix or lifecycle qualification; those were not rerun.

The CAS archive contains all files from both complete actual execution directories, both complete pure output directories, the execution controller and process receipts, all 17 fixture sources and the original source-check evidence: {len(rows)} original files / {index['original_bytes']} bytes, represented by {len(objects)} unique content objects. Every member's bytes/hash/mode was roundtrip-verified and compared with its unchanged physical original. All {len(parts)} archive parts are in this publication payload. Run restore.py --output <fresh directory> to recover the exact originals.

The previous packaging job 675c failed after compression and content/mode roundtrip because its final census compared component-sorted Path objects with character-sorted strings. The independent diagnostic 67d6 proved zero added or removed paths; this packager now compares the exact original Path ordering. The original failed packager, its complete authoritative terminal/logs, the diagnostic and full source inverse are included. The old incomplete package archive remains at its original physical path and is not duplicated here; all of its original execution files are included completely in this new archive. No qualification predicates or completed execution were changed.

The shared official wheel archive and installed tree are not copied again; the complete actual before/after manifests, physical source receipts and pure read-files hashes bind those shared official entities. Their omission from the archive is explicit and does not replace the actual full original reference admission. This publication does not claim all PyTorch functionality complete or transfer these results to any newer image.
"""
put(E/"RESULTS.md",note.encode());put(E/"packager.py",Path(__file__).read_bytes())
entries=[];binary=[]
for row in sorted(payload,key=lambda x:x["path"]):
 raw=(O/"payload"/row["path"]).read_bytes();entry=dict(path=row["path"],mode=row["mode"],type="blob")
 try:entry["content"]=raw.decode("utf-8")
 except UnicodeDecodeError:entry["sha"]=row["git_blob_sha1"];binary.append(dict(**row,physical_path=str(O/"payload"/row["path"])))
 entries.append(entry)
assert len(binary)==len(parts)
manifest=dict(schema="heptatorch.capacity-eight-executed.publication.v1",files=sorted(payload,key=lambda x:x["path"]),
 archive=index,totals=totals,root_owns_commit_and_ref=True,binary_upload_completed=False,
 no_native_or_Torch_executed_by_packager=True,qualification_of_newer_images_transferred=False)
for name,value in (("publication-manifest.json",manifest),("tree-entries.json",entries),
                   ("inline-entries.json",[r for r in entries if "content" in r]),("binary-entries.json",binary)):
 with (O/name).open("xb") as f:f.write(dumps(value))
result=dict(status="PASS_COMPLETE_EIGHT_RESOURCE_EVIDENCE_PACKAGE_ONLY",payload_files=len(payload),
 original_files=len(rows),original_bytes=index["original_bytes"],archive_bytes=len(raw_archive),archive_parts=len(parts),
 archive_sha256=sha(raw_archive),archive_git_blob_sha1=git(raw_archive),totals=totals,
 manifest_sha256=sha((O/"publication-manifest.json").read_bytes()),tree_entries_sha256=sha((O/"tree-entries.json").read_bytes()),
 all_originals_roundtrip_and_live_modes_verified=True,no_new_native_or_Torch_execution=True)
with (O/"report.json").open("xb") as f:f.write(dumps(result))
print(json.dumps(result,sort_keys=True),flush=True)
