#!/usr/bin/env python3
"""Archive the completed original batch64..71 without native, Torch, compiler or gate reruns."""
import base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
D=T/"integrated_activation1177_owned_view_case71";RUN=B/"integrated-owned-view1177/case71-original-batch-v1"
PREP=B/"owned-view1177-case71-source-v1";OLD=B/"cross1173-first-failure71-physical-v1"
CENSUS=B/"owned-view1177-case71-publication-preflight-v1";EXTERNAL=B/"owned-view1177-case71-external-census-v1"
O=B/"publication-owned1177-case71-eight-executed-v1";E=Path("evidence/owned1177-original-batch64-71-executed-20261211")
SOURCE="3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861"
NATIVE="b2c6364923a1cce4b92e5415243fcbc1831f80c8454f50939d939e2ae21bb68b"
CONTRACT="825932a9a44e174f5aad6b7c5705e8e92c22b0c469182badb504d4529e5c7468"
PINS={"report.json":"3aa8dc1de69a2819c85114a69a993849e658f47a7b08012fb3ac36827a706832",
 "actual/report.json":"df8165d24884d3f4ee58a58957a00fc713378d700731a17604e5d88d2ab2904f",
 "pure/report.json":"d228522aa71e1bdf680f6414c2c6fc2fd86a7fb009e5a0b42e979faed2f0ee8c",
 "authoritative-terminal.json":"d1e38031b35ce39fdfe5968a8ad23ca63febe13fcad49b9517b3e352129472e3",
 "authoritative-output.json":"1daec9a667f26fc3cb128cd57ad4380aff5f6541f17036da86c961e6156829a0"}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def js(obj):return(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(p,pin=None):
 p=Path(p);a=p.lstat();assert p.is_absolute()and p.resolve()==p and stat.S_ISREG(a.st_mode)and not p.is_symlink(),str(p)
 raw=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 assert key(a)==key(z)and len(raw)==a.st_size
 if pin is not None:assert sha(raw)==pin,(str(p),sha(raw),pin)
 return raw,stat.S_IMODE(a.st_mode)
def census(root):
 rows=[]
 for p in sorted(root.rglob("*")):
  a=p.lstat();assert not p.is_symlink()
  if stat.S_ISREG(a.st_mode):rows.append(p)
  else:assert stat.S_ISDIR(a.st_mode)
 return rows
assert not O.exists()
pinned={n:stable(RUN/n,pin)[0]for n,pin in PINS.items()}
overall=json.loads(pinned["report.json"]);native=json.loads(pinned["actual/report.json"]);pure=json.loads(pinned["pure/report.json"])
authority=json.loads(pinned["authoritative-terminal.json"]);output=json.loads(pinned["authoritative-output.json"])
assert authority["job_id"]=="1a26308dcf9-10ced-667b"and authority["state"]=="succeeded"and authority["exit_code"]==0
assert authority["output_complete"]and authority["output_durable"]and authority["terminal_publication_confirmed"]and not authority["timed_out"]and not authority["cancelled"]
assert authority["log_synced"]==dict(stdout=True,stderr=True)and authority["log_truncated"]==dict(stdout=False,stderr=False)and authority["log_errors"]==dict(stdout=None,stderr=None)
assert authority["log_bytes"]==dict(stdout=dict(seen=10356,stored=10356),stderr=dict(seen=0,stored=0))
assert output["job_id"]==authority["job_id"]and output["stdout"]["eof"]and output["stderr"]["eof"]
assert output["stdout"]["offset"]==output["stderr"]["offset"]==0 and output["stdout"]["next_offset"]==10356 and output["stderr"]["next_offset"]==0
assert bytes.fromhex(output["stdout"]["bytes_hex"]).decode()==output["stdout"]["text"]and output["stderr"]["bytes_hex"]==output["stderr"]["text"]==""
assert overall["status"]=="PASS_ORIGINAL_NATIVE008_BATCH64_TO71_AND_PURE_ONLY"
assert native["status"]=="PASS_TARGETED_ORIGINAL_BATCH64_TO71_ONLY"and pure["status"]=="PASS_TARGETED_BATCH64_TO71_AND_COMPLETE_PHYSICAL_REPLAY_ONLY"
for report in(overall,native,pure):
 assert report["source_sha256"]==SOURCE and report["native_sha256"]==NATIVE and report["functions"]==1177
 assert report["source_contract_sha256"]==CONTRACT and report["indices"]==list(range(64,72))and report["cases"]==8
 assert report["backward_successes"]==16 and report["native_processes"]==1 and report["full4014_executed"]is False and report["old_failure_reclassified"]is False
assert native["numerical_checks"]==pure["numerical_checks"]==dict(words=14785,finite=9615,NaN_classification=1149,infinity=1135,zero_sign=2886,max_absolute_error=0,max_relative_error=0)
assert pure["frames"]==1404 and pure["wire_refusal_frames"]==8 and pure["physical_owner_files"]==328 and pure["physical_owner_bytes"]==228580848
assert pure["every_entire_actual_result_equal"]and pure["all_original_physical_frames_and_Owners_consumed"]and pure["complete_numerical_counters_equal"]and pure["complete_two_cold_and_original800_inverse_recomputed"]
assert native["reference_custody"]["installed_before_members"]==native["reference_custody"]["installed_after_members"]==12567
assert len(native["reference_custody"]["original_eleven_checks"])==11 and all(native["reference_custody"]["original_eleven_checks"].values())
assert overall["native_report_sha256"]==PINS["actual/report.json"]and overall["pure_report_sha256"]==PINS["pure/report.json"]
prod_raw,prod_mode=stable(D/"source-contract.json",CONTRACT)
old_raw,old_mode=stable(OLD/"report.json","597bf7602e8df475b32ddef5248c32225f5c16ca04c9b3d84a440ba4fa127c4f")
old=json.loads(old_raw);assert old["index"]==71 and old["qualification_granted"]is False and old["status"]=="DIAGNOSED_ORIGINAL_FAILURE"
inventory=json.loads(stable(CENSUS/"inventory.json","19389492193bd2bc07040996f444f61e7d8233afaf92876f9ddf872570fd2789")[0])
assert len(inventory["files"])==1469
for row in inventory["files"]:
 raw,mode=stable(Path(row["path"]),row["sha256"]);assert len(raw)==row["bytes"]and mode==row["mode"]
records={};objects={};captured_censuses={}
def add(path,logical=None,role="original"):
 path=Path(path);raw,mode=stable(path)
 if logical is None:logical="physical/"+path.as_posix().lstrip("/")
 assert not logical.startswith("/")and".."not in Path(logical).parts
 row=dict(logical_path=logical,original_path=str(path),bytes=len(raw),sha256=sha(raw),mode=mode,role=role)
 if logical in records:
  assert all(records[logical][k]==row[k]for k in("original_path","bytes","sha256","mode"));return records[logical]
 if row["sha256"]in objects:assert objects[row["sha256"]]==raw
 else:objects[row["sha256"]]=raw
 records[logical]=row;return row
def addtree(root,prefix,role):
 before=census(root);captured_censuses[str(root)]=[p.relative_to(root).as_posix()for p in before]
 for p in before:add(p,prefix+"/"+p.relative_to(root).as_posix(),role)
 assert census(root)==before
addtree(D,"production","production")
assert len(captured_censuses[str(D)])==19
addtree(RUN,"execution","actual-and-pure")
addtree(PREP,"source-preparation","source-preparation")
addtree(OLD,"preserved-original-failure-diagnosis","old-failure")
addtree(CENSUS,"publication-preflight","read-only-packaging-census")
addtree(EXTERNAL,"external-census","read-only-packaging-census")
add(B/"runtime-publications/run-owned1177-case71-original-batch-v1.py","controller/run.py","actual-executed-controller")
assert records["controller/run.py"]["sha256"]=="f41d04ec9f4ffcaf208e7f0b2b903f9a07a29a36e42ab27b177a13d884190de2"

sources=json.loads(stable(RUN/"actual/source-input-manifest.json",native["source_input_manifest_sha256"])[0])
read_files=json.loads(stable(RUN/"pure/read-files.json",pure["read_files_manifest_sha256"])[0])
assert len(sources)==1262 and len(read_files)==15250
source_map=[]
for path,row in sorted(sources.items()):
 snapshot=RUN/"actual"/row["snapshot"];captured,_=stable(snapshot,row["sha256"]);raw,mode=stable(Path(path),row["sha256"])
 assert captured==raw and len(raw)==row["bytes"]and mode==row["mode"]
 record=add(Path(path),role="source-and-two-cold-physical-input")
 source_map.append(dict(path=path,bytes=row["bytes"],sha256=row["sha256"],mode=mode,snapshot=row["snapshot"],restored_path=record["logical_path"]))
external_official=[];read_mapping=[]
wheel=R/"build/pytorch-reference-wheel.whl";installed=R/"build/pytorch-reference-installed"
for path,row in sorted(read_files.items()):
 p=Path(path)
 raw,mode=stable(p,row["sha256"]);assert len(raw)==row["bytes"]and mode==row["mode"]
 if p==wheel or p.is_relative_to(installed):
  external_official.append(dict(path=path,**row,role="fixed-official-wheel"if p==wheel else"fixed-official-installed-member"))
  continue
 record=add(p,role="complete-pure-read-physical-input")
 read_mapping.append(dict(path=path,**row,restored_path=record["logical_path"]))
assert len(external_official)==12568 and sum(r["role"]=="fixed-official-installed-member"for r in external_official)==12567
assert len(read_mapping)==2682
official_wheel=[r for r in external_official if r["role"]=="fixed-official-wheel"][0]
assert official_wheel["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"and official_wheel["bytes"]==209530490
assert sum(r["bytes"]for r in external_official if r["role"]=="fixed-official-installed-member")==751277549
owner_rows=native["owner_files"];owner_rows=list(owner_rows.values())if isinstance(owner_rows,dict)else owner_rows
assert len(owner_rows)==328
owner_proof=[]
for row in owner_rows:
 p=RUN/"actual"/row["path"];compressed,_=stable(p,row.get("compressed_sha256"));raw=lzma.decompress(compressed)
 assert len(raw)==row["bytes"]and sha(raw)==row["sha256"]
 if"compressed_bytes"in row:assert len(compressed)==row["compressed_bytes"]
 owner_proof.append(dict(path=row["path"],bytes=len(raw),sha256=sha(raw),compressed_bytes=len(compressed),compressed_sha256=sha(compressed)))
assert sum(r["bytes"]for r in owner_proof)==228580848
assert len({r["path"]for r in owner_proof})==328
all_xz={p.relative_to(RUN/"actual").as_posix()for p in (RUN/"actual/owners").rglob("*")if p.is_file()}
assert all_xz=={r["path"]for r in owner_proof}
def generated(name,obj):
 raw=js(obj);pin=sha(raw);logical="packaging-derived/"+name
 assert logical not in records
 records[logical]=dict(logical_path=logical,original_path=None,bytes=len(raw),sha256=pin,mode=0o644,role="packaging-derived")
 if pin in objects:assert objects[pin]==raw
 else:objects[pin]=raw
 return raw
source_map_raw=generated("complete-source-1262-restoration-map.json",dict(files=source_map,source_input_manifest_sha256=native["source_input_manifest_sha256"],all1262_complete_sources_and_build_inputs_included=True))
read_mapping_raw=generated("complete-pure-read-input-restoration-map.json",dict(files=read_mapping,external_fixed_official_inputs=external_official,read_files_manifest_sha256=pure["read_files_manifest_sha256"],
 total_read_files=15250,complete_included_non_official_inputs=2682,official_wheel_or_installed_raw_files_copied=False,
 external_official_installed_members=12567,external_official_installed_bytes=751277549,
 exclusion_scope="Only the already externally supplied official wheel archive and its 12567 installed members are shared dependencies; all provenance manifests, independent official anchor, raw before/after censuses, interpreter and installation receipts are included."))
owner_proof_raw=generated("complete-owner-decompression-proof.json",dict(files=owner_proof,files_count=328,uncompressed_bytes=228580848,all_complete_owner_hashes_verified=True))
scope=dict(status="PASS_ORIGINAL_BATCH64_TO71_AND_COMPLETE_PURE_ONLY",source_sha256=SOURCE,native_sha256=NATIVE,
 source_contract_sha256=CONTRACT,indices=list(range(64,72)),cases=8,backward_successes=16,native_processes=1,
 physical_frames=1404,wire_refusals=8,owners=328,owner_uncompressed_bytes=228580848,numerical_checks=native["numerical_checks"],
 entire_actual_and_pure_directories_included=True,complete_source_inputs=1262,all_non_official_read_inputs_included=True,
 official_wheel_and12567_installed_files_are_explicit_external_dependencies=True,
 full4014_pass_claimed=False,qualification_transferred_to_final9e65=False,old_failure_reclassified=False,
 original_failure_report_sha256=sha(old_raw),native_or_Torch_or_compiler_executed_by_packager=False)
actual_rows=[json.loads(line)for line in stable(RUN/"actual/actual.jsonl",native["actual_rows_sha256"])[0].splitlines()]
assert [r["index"]for r in actual_rows]==list(range(64,72))
target=actual_rows[-1];root_gradients=[r["gradients"]["root"]["metadata"]for r in target["rounds"]]
root_aliases=[r["first_aliases"]["root"]["metadata"]for r in target["rounds"]]
assert [r["version"]for r in root_gradients]==[0,1]
assert [r["version"]for r in root_aliases]==[0,1]
assert len({r["storage_id"]for r in root_gradients+root_aliases})==len({r["version_id"]for r in root_gradients+root_aliases})==1
scope["case71_actual_root_gradient_metadata"]=root_gradients
scope["case71_first_alias_metadata_after_each_backward"]=root_aliases
scope["old_reported_root_version_failure"]="first backward actual2 versus expected0; old run remains FAIL"
scope_raw=generated("qualification-scope.json",scope)
O.mkdir();(O/"payload").mkdir()
catalog=js(dict(schema="heptatorch.owned1177-batch64-71.complete-restorable-catalog.v1",files=[records[k]for k in sorted(records)],
 original_directory_censuses=captured_censuses,all_captured_original_files_included=True,source_inputs=1262,
 complete_pure_read_inputs=15250,non_official_inputs_included=2682,external_fixed_official_inputs=12568,
 native_scope=scope,external_official_dependencies_included_as_bytes=False))
archive=O/"complete-native008-batch64-71.cas.tar.xz"
with lzma.open(archive,"wb",preset=6,format=lzma.FORMAT_XZ)as stream:
 with tarfile.open(fileobj=stream,mode="w|")as tar:
  for name,raw in[("complete-members.json",catalog)]+[("objects/"+pin,body)for pin,body in sorted(objects.items())]:
   m=tarfile.TarInfo(name);m.size=len(raw);m.mode=0o444;m.mtime=m.uid=m.gid=0;m.uname=m.gname="";tar.addfile(m,io.BytesIO(raw))
with tarfile.open(archive,"r:xz")as tar:
 members=tar.getmembers()
 assert len(members)==len(objects)+1 and len({m.name for m in members})==len(members)
 assert all(m.isfile()and m.mode==0o444 for m in members)
 assert tar.extractfile("complete-members.json").read()==catalog
 for pin,raw in objects.items():assert tar.extractfile("objects/"+pin).read()==raw
for row in records.values():
 if row["original_path"]is not None:
  raw,mode=stable(Path(row["original_path"]),row["sha256"]);assert len(raw)==row["bytes"]and mode==row["mode"]
for root,names in captured_censuses.items():assert[p.relative_to(root).as_posix()for p in census(Path(root))]==names
payload=[]
def put(path,raw,mode=0o644):
 dest=O/"payload"/path;dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open("xb")as f:f.write(raw)
 dest.chmod(mode);assert stable(dest)==(raw,mode)
 payload.append(dict(path=path.as_posix(),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode="100755"if mode&0o111 else"100644",physical_mode=mode))
for p in census(D):raw,mode=stable(p);put(p.relative_to(R),raw,mode)
raw_archive=archive.read_bytes();parts=[]
for offset in range(0,len(raw_archive),9000000):
 raw=raw_archive[offset:offset+9000000];name="archive/complete-native008-batch64-71.cas.tar.xz.part-%04d"%len(parts)
 put(E/name,raw);parts.append(dict(path=name,offset=offset,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
put(E/"complete-members.json",catalog);put(E/"complete-source-1262-restoration-map.json",source_map_raw)
put(E/"complete-pure-read-input-restoration-map.json",read_mapping_raw);put(E/"complete-owner-decompression-proof.json",owner_proof_raw)
put(E/"qualification-scope.json",scope_raw)
for name in PINS:put(E/("executed/"+name),pinned[name])
put(E/"original-failure-report.json",old_raw)
for name in("report.json","authoritative-terminal.json","authoritative-output.json"):put(E/("source-preparation/"+name),stable(PREP/name)[0])
put(E/"executed-controller.py",objects[records["controller/run.py"]["sha256"]])
put(E/"packager.py",Path(__file__).read_bytes())
archive_index=js(dict(schema="heptatorch.owned1177-batch64-71.complete-archive-index.v1",archive_bytes=len(raw_archive),archive_sha256=sha(raw_archive),
 parts=parts,catalog_bytes=len(catalog),catalog_sha256=sha(catalog),records=len(records),cas_objects=len(objects),
 uncompressed_record_bytes=sum(r["bytes"]for r in records.values()),distinct_object_bytes=sum(map(len,objects.values())),
 captured_directory_counts={k:len(v)for k,v in captured_censuses.items()},all_captured_records_standalone_restorable=True,
 explicit_shared_official_raw_dependencies=12568,shared_official_raw_bytes=sum(r["bytes"]for r in external_official),
 complete_source_inputs=1262,complete_non_official_pure_inputs=2682,scope=scope))
put(E/"archive-index.json",archive_index)

restore=r'''#!/usr/bin/env python3
"""Restore every captured original and non-official physical input without running native or Torch."""
import argparse,hashlib,io,json,stat,tarfile
from pathlib import Path
INDEX_SHA256="__INDEX__";CATALOG_SHA256="__CATALOG__"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and not p.is_symlink()
 raw=p.read_bytes();z=p.lstat();assert(a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_mtime_ns,z.st_ctime_ns)
 assert len(raw)==a.st_size
 return raw
def rel(s):
 p=Path(s);assert not p.is_absolute()and p.parts and".."not in p.parts and"."not in p.parts and p.as_posix()==s
 return p
def restore(output):
 home=Path(__file__).resolve().parent;output=Path(output)
 raw_index=read(home/"archive-index.json");assert sha(raw_index)==INDEX_SHA256
 index=json.loads(raw_index);cat=read(home/"complete-members.json");assert sha(cat)==CATALOG_SHA256==index["catalog_sha256"]and len(cat)==index["catalog_bytes"]
 catalog=json.loads(cat);rows=catalog["files"];assert len(rows)==index["records"]and len({r["logical_path"]for r in rows})==len(rows)
 chunks=[];offset=0
 for part in index["parts"]:
  raw=read(home/rel(part["path"]));assert part["offset"]==offset and len(raw)==part["bytes"]and sha(raw)==part["sha256"]
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==part["git_blob_sha1"]
  chunks.append(raw);offset+=len(raw)
 archive=b"".join(chunks);assert len(archive)==index["archive_bytes"]and sha(archive)==index["archive_sha256"]
 assert not output.exists();output.mkdir()
 pins={r["sha256"]for r in rows}
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tar:
  members=tar.getmembers();assert len(members)==len(pins)+1==index["cas_objects"]+1
  assert {m.name for m in members}=={"complete-members.json"}|{"objects/"+p for p in pins}
  assert len({m.name for m in members})==len(members)and all(m.isfile()and m.mode==0o444 for m in members)
  assert tar.extractfile("complete-members.json").read()==cat
  objects={}
  for pin in pins:
   raw=tar.extractfile("objects/"+pin).read();assert sha(raw)==pin;objects[pin]=raw
  for row in rows:
   raw=objects[row["sha256"]];assert len(raw)==row["bytes"]
   target=output/rel(row["logical_path"]);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("xb")as f:f.write(raw)
   target.chmod(row["mode"]);assert read(target)==raw and stat.S_IMODE(target.stat().st_mode)==row["mode"]
 actual={p.relative_to(output).as_posix()for p in output.rglob("*")if p.is_file()}
 assert actual=={r["logical_path"]for r in rows}
 originals={r["original_path"]:r for r in rows if r["original_path"]is not None}
 for root,names in catalog["original_directory_censuses"].items():
  present={Path(p).relative_to(root).as_posix()for p in originals if Path(p).is_relative_to(root)}
  assert present==set(names)and len(present)==len(names)
 source_map=json.loads(read(output/"packaging-derived/complete-source-1262-restoration-map.json"))["files"]
 assert len(source_map)==1262
 for row in source_map:
  raw=read(output/rel(row["restored_path"]));snapshot=read(output/"execution/actual"/rel(row["snapshot"]))
  assert raw==snapshot and len(raw)==row["bytes"]and sha(raw)==row["sha256"]
  assert stat.S_IMODE((output/rel(row["restored_path"])).stat().st_mode)==row["mode"]
 reading=json.loads(read(output/"packaging-derived/complete-pure-read-input-restoration-map.json"))
 assert len(reading["files"])==2682 and len(reading["external_fixed_official_inputs"])==12568
 for row in reading["files"]:
  target=output/rel(row["restored_path"]);raw=read(target)
  assert len(raw)==row["bytes"]and sha(raw)==row["sha256"]and stat.S_IMODE(target.stat().st_mode)==row["mode"]
 result=dict(status="PASS_COMPLETE_CAPTURED_EVIDENCE_RESTORED",files=len(rows),bytes=sum(r["bytes"]for r in rows),
  cas_objects=len(pins),complete_source_inputs=1262,complete_non_official_read_inputs=2682,
  official_wheel_and_installed_members_remain_explicit_external_dependencies=12568,
  native_or_Torch_or_compiler_executed=False,complete_numerical_gate_rerun=False)
 return result
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 print(json.dumps(restore(a.output),sort_keys=True),flush=True)
'''
restore=restore.replace("__INDEX__",sha(archive_index)).replace("__CATALOG__",sha(catalog))
put(E/"restore.py",restore.encode())
namespace=dict(__file__=str(O/"payload"/E/"restore.py"),__name__="archival_restore_only")
exec(compile(restore,namespace["__file__"],"exec",dont_inherit=True,optimize=0),namespace)
restored=namespace["restore"](O/"restore-verification")
assert restored["files"]==len(records)
put(E/"restore-verification.json",js(restored))

readme=("# Original native008 batch 64–71: actual and complete pure replay\n\n"
 "This publication qualifies the eight unchanged original cross-operator cases 64 through 71 on the owned-view1177 image only. "
 "It does not qualify the full 4014-case matrix, the later four-body view/Saved candidate, or a complete PyTorch rewrite.\n\n"
 "The original native child completed all eight cases and 16 backwards; the independent pure reader replayed all 1404 frames, eight refusal frames and 328 complete Owner images "
 "(228,580,848 uncompressed bytes). The original numerical, public metadata, shared-gradient alias, release and full-Owner predicates and counters were retained. "
 "The 14,785 word checks include finite, infinity, signed-zero and NaN-classification checks; this legacy mixed gate does not claim bitwise NaN-payload equivalence.\n\n"
 "The case71 root gradient is now observed at Version 0 after the first backward and Version 1 after the second; the previously retained alias keeps the same Storage and Version identity. "
 "The older 1173 failure (first gradient Version 2 versus expected 0) remains a failure. Its entire diagnosis, whole failure Owner, immutable original failure/reference identities and the successful run's whole-byte derivations are retained.\n\n"
 "## Complete recoverable material\n\n"
 "All 19 qualification files are published at their repository paths. This directory contains the complete source/contract inverse, source controls and authoritative terminal, "
 "the executed coordinator, every file of the actual and pure run, every raw request/response/transport/Owner stream, all captured reference entities, "
 "all 1262 source/build inputs and all 2682 non-official inputs read by the pure verifier, including both actual cold-build receipts and images. "
 "CAS restores exact original bytes and POSIX modes; it never runs native, Torch or a compiler.\n\n"
 "The official Torch wheel (209,530,490 bytes, SHA256 0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3) and its 12,567 installed members "
 "(751,277,549 bytes) are explicit shared external dependencies, not copied binaries in this publication. "
 "Their full before/after member censuses, all individual hashes/modes, independent official member anchor, all eleven original provenance checks, installation receipts "
 "and complete pure-reader bindings are included. Archive recovery of the captured evidence is standalone; rerunning the original pure custody check also requires these exact official physical dependencies.\n\n"
 "## Restore\n\n"
 "Run python3 restore.py --output /a/fresh/empty/path from this directory. The restorer binds the complete archive/index/catalog, rejects extra or missing CAS members, "
 "restores every record and mode, and checks every original directory census, all 1262 source snapshots and all 2682 non-official pure inputs. "
 "The packager actually executed this restore into a fresh directory and compared every original again.\n\n"
 "This packaging run did not repeat any numerical qualification. Blob transfer and Git publication receipts are separate subsequent evidence.\n")
put(E/"README.md",readme.encode())
result_text=("# Executed scope and fixed identities\n\n"
 "Actual and pure PASS applies only to original batch 64–71, one native child, eight cases and sixteen backward transactions.\n\n"
 f"- HIA source: {SOURCE}\n- Native ELF: {NATIVE}\n- Qualification source contract: {CONTRACT}\n"
 f"- Complete executed coordinator report: {PINS['report.json']}\n- Actual report: {PINS['actual/report.json']}\n- Pure report: {PINS['pure/report.json']}\n"
 "- Actual H job: 1a26308dcf9-10ced-667b, authoritative succeeded/0, full 10,356-byte stdout, zero stderr, complete durable streams.\n"
 "- Original fixture and all comparison predicates remain unchanged. The older failure remains preserved and the newer final9e65 image receives no result transfer.\n\n"
 f"Archive: {len(raw_archive):,} compressed bytes in {len(parts)} parts; {len(records):,} original/alias/derived records, "
 f"{sum(r['bytes']for r in records.values()):,} record bytes and {len(objects):,} distinct complete CAS objects.\n\n"
 "All original captured evidence and all non-official pure inputs are included. The exact official wheel and installed files remain external as stated in README; "
 "their complete provenance/census/byte bindings are included and must not be confused with publishing their binaries.\n")
put(E/"RESULTS.md",result_text.encode())
for row in payload:
 raw,mode=stable(O/"payload"/row["path"],row["sha256"])
 assert len(raw)==row["bytes"]and mode==row["physical_mode"]and git(raw)==row["git_blob_sha1"]
inline=[];binary=[]
for row in sorted(payload,key=lambda x:x["path"]):
 raw=stable(O/"payload"/row["path"])[0]
 if "/archive/"in row["path"]:
  binary.append(dict(path=row["path"],mode=row["mode"],type="blob",sha=row["git_blob_sha1"],bytes=row["bytes"],sha256=row["sha256"],physical_path=str(O/"payload"/row["path"])))
 else:
  text=raw.decode("utf-8");assert text.encode()==raw
  inline.append(dict(path=row["path"],mode=row["mode"],type="blob",content=text))
entries=sorted(inline+[dict(path=r["path"],mode=r["mode"],type="blob",sha=r["sha"])for r in binary],key=lambda x:x["path"])
assert len(entries)==len(payload)and len({r["path"]for r in entries})==len(entries)
manifest=dict(schema="heptatorch.publication-owned1177-original-eight.complete.v1",files=sorted(payload,key=lambda x:x["path"]),
 root_owns_commit_and_ref=True,all_binary_blobs_created_and_verified=False,source_candidate=SOURCE,native_candidate=NATIVE,
 scope=scope,archive_index_sha256=sha(archive_index),catalog_sha256=sha(catalog),
 original_source_census=19,all_actual_raw_evidence_included=True,
 official_wheel_and_installed_binaries_not_in_publication=True)
for name,obj in(("publication-manifest.json",manifest),("tree-entries.json",entries),("inline-entries.json",inline),("binary-entries.json",binary)):
 with(O/name).open("xb")as f:f.write(js(obj))
report=dict(status="PASS_COMPLETE_ORIGINAL_BATCH_EVIDENCE_PACKED_AND_RESTORED_ONLY",publication=str(O),payload_files=len(payload),
 production_files=19,archive_bytes=len(raw_archive),archive_sha256=sha(raw_archive),parts=parts,records=len(records),cas_objects=len(objects),
 complete_source_inputs=1262,complete_pure_read_inputs=15250,non_official_read_inputs_included=2682,
 archive_catalog_sha256=sha(catalog),uncompressed_record_bytes=sum(r["bytes"]for r in records.values()),
 all_raw_owner_images_verified=True,owner_bytes=228580848,restore_report=restored,
 publication_manifest_sha256=sha((O/"publication-manifest.json").read_bytes()),tree_entries_sha256=sha((O/"tree-entries.json").read_bytes()),
 native_or_Torch_or_compiler_executed=False,Git_created=False)
with(O/"report.json").open("xb")as f:f.write(js(report))
print(json.dumps(report,sort_keys=True),flush=True)
