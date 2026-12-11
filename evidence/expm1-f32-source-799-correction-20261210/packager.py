#!/usr/bin/env python3
"""Prepare a complete 799-source correction; do not change or execute any frozen runtime."""
import base64,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";D=B/"expm1-native-draft-v1"
OLD=B/"publication-expm1-source-v1";OLD_E=OLD/"payload/evidence/expm1-f32-source-20261210/complete"
A=B/"expm799-closure-archive-difference-v1"
O=B/"publication-expm1-source799-correction-v1"
E=Path("evidence/expm1-f32-source-799-correction-20261210")
SOURCE="c3885f106d3e7e422d48cd87587b8cc3ce7a32bbeede629135727d06ec78a3bf"
CONTRACT="42ca3e7adbaa5119cd96f9f2a6a1293a5cf36d8e50f28cadfa6128ae71163fbe"
MISSING={
 str(R/"tools/current_runtime/canonical933_admission/transition.py"):(6898,"db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391"),
 str(R/"tools/current_runtime/f64_sqrt/cases.py"):(3215,"b462a958d71dd039ff30a9b5365c85a88238c1c6b2662524000c97cc9bca6c56"),
 str(R/"tools/current_runtime/source/runtime.hepta"):(2664217,"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")}
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def dumps(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(p,pin=None):
 p=Path(p);a=p.lstat();assert p.is_absolute() and p.resolve()==p and stat.S_ISREG(a.st_mode) and not p.is_symlink()
 raw=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 assert key(a)==key(z) and len(raw)==a.st_size
 if pin is not None:assert sha(raw)==pin,(str(p),sha(raw),pin)
 return raw,stat.S_IMODE(a.st_mode)
assert not O.exists()
old_index_raw,_=stable(OLD_E/"archive-index.json","30164dfc2b219cc4159f3b378d713e203cc75b5a67937e12ec2a8c82953921f8");old_index=json.loads(old_index_raw)
old_catalog_raw,_=stable(OLD_E/"complete-members.json","0d96d9660fadfc1eb9d28f88b2f4728da63e10b1988c44c9514496afe902bd6a");old_catalog=json.loads(old_catalog_raw)
old_inventory_raw,_=stable(D/"source-closure-inventory.json","ec0305b02649bce599d8a9ac0086140a622536fb2610dc4d15439ea545125e7d")
old_inventory=json.loads(old_inventory_raw);old_sources={r["path"]:r for r in old_inventory}
observation_path=B/"expm11104-independent-cold-v3/source-readback-observation.json"
observation_raw,_=stable(observation_path,"5d33f67997b98817a305afedae3095f53ca142fb854264b2e5042d68b6a38c12")
observation=json.loads(observation_raw);sources=observation["full_source_inputs"]
assert len(old_sources)==len(old_inventory)==old_index["full_source_inputs"]==796
assert len(sources)==observation["expected_source_input_count"]==799
assert set(sources)-set(old_sources)==set(MISSING) and not set(old_sources)-set(sources)
assert all(sources[p]["bytes"]==old_sources[p]["bytes"] and sources[p]["sha256"]==old_sources[p]["sha256"] for p in old_sources)
audit_raw,_=stable(A/"report.json","019a7486c31eb17ad991e437b28e1b8261e9430103a6872757bdea5bf951674d");audit=json.loads(audit_raw)
assert audit["old_inventory_count"]==796 and audit["current_observed_source_inputs"]==799 and audit["old_archive_original_files"]==897
assert audit["all_archive_members_read_and_sha_bytes_modes_verified"] and not audit["removed_from_current"] and not audit["changed_shared"]
assert all(not r["exact_path_and_bytes_present_in_published_archive"] and not r["other_archive_paths_with_same_bytes"] for r in audit["added_from_old_inventory"])
seal_stdout_raw,_=stable(D/"preflight-v1/source-seal/stdout","9a25a93d54edcb099cb0a55547ab3c4d52cdc335bf39076f1989f42923672c03")
seal_stdout=json.loads(seal_stdout_raw);assert seal_stdout["source_input_files"]==799 and seal_stdout["source_sha256"]==SOURCE
assert seal_stdout["source_contract_sha256"]==CONTRACT and seal_stdout["status"]=="SEALED_SOURCE_ONLY"
parts=[]
for row in old_index["parts"]:
 raw,_=stable(OLD_E/row["file"],row["sha256"]);assert len(raw)==row["bytes"];parts.append(raw)
old_archive=b"".join(parts);assert sha(old_archive)==old_index["archive_sha256"] and len(old_archive)==old_index["archive_bytes"]
records={};old_member_names=[]
with tarfile.open(fileobj=io.BytesIO(old_archive),mode="r:xz") as tar:
 members=tar.getmembers();assert len(members)==len({m.name for m in members})
 for row in old_catalog:
  name=row["archive_path"];m=tar.getmember(name);raw=tar.extractfile(m).read()
  assert m.isfile() and m.mode==row["mode"] and len(raw)==row["bytes"] and sha(raw)==row["sha256"]
  assert name not in records;records[name]=(dict(kind="previous-original",logical_path=name,**row),raw);old_member_names.append(name)
assert len(records)==len(old_catalog)==897 and sum(r["bytes"] for r in old_catalog)==36368273
for path,(size,pin) in MISSING.items():
 raw,mode=stable(Path(path),pin);assert len(raw)==size and sources[path]==dict(bytes=size,sha256=pin)
 name="originals/repository/"+str(Path(path).relative_to(R));assert name not in records
 records[name]=(dict(kind="missing-source-correction",logical_path=name,archive_path=name,original_path=path,bytes=size,sha256=pin,mode=mode),raw)
assert len(records)==900
originals=[dict(r) for r,_ in records.values()]
by_path={r["original_path"]:r for r in originals};assert len(by_path)==900
source_rows=[]
for path,identity in sorted(sources.items()):
 r=by_path[path];assert r["bytes"]==identity["bytes"] and r["sha256"]==identity["sha256"]
 raw,mode=stable(Path(path),identity["sha256"]);assert len(raw)==identity["bytes"] and mode==r["mode"]
 source_rows.append(dict(path=path,bytes=r["bytes"],sha256=r["sha256"],mode=r["mode"],archive_path=r["logical_path"]))
assert len(source_rows)==799
source_map=dumps(dict(schema="heptatorch.expm1-source799.actual-observed-map.v1",source_sha256=SOURCE,source_contract_sha256=CONTRACT,files=source_rows,
 observed_from_path=str(observation_path),observed_from_sha256=sha(observation_raw),
 original_seal_stdout_sha256=sha(seal_stdout_raw),original_seal_printed_count=799,
 original_sealer_did_not_persist_watched_path_map=True,source_inventory_796_corrected_without_modifying_original=True))
def extra(name,p,pin=None):
 raw,mode=stable(p,pin);key="correction-records/"+name;assert key not in records
 records[key]=(dict(kind="correction-evidence",logical_path=key,original_path=str(p),bytes=len(raw),sha256=sha(raw),mode=mode),raw)
extra("actual-source-readback-observation.json",observation_path,sha(observation_raw))
extra("previous-source-closure-inventory-796.json",D/"source-closure-inventory.json",sha(old_inventory_raw))
extra("previous-publication-archive-index.json",OLD_E/"archive-index.json",sha(old_index_raw))
extra("previous-publication-complete-members.json",OLD_E/"complete-members.json",sha(old_catalog_raw))
extra("previous-publication-github-receipts.json",B/"publication-github/expm1-source37-actual-github-receipts-v1.json")
for name in ("report.json","complete-input-comparison.json","complete-archive-member-verification.json","authoritative-terminal.json","authoritative-output.json"):
 extra("comparison/"+name,A/name)
extra("comparison/compare.py",B/"runtime-publications/compare-expm799-closure-and-archive-v1.py","17acb4a94101cf0a15920b12b86676c3ddd0c64ac08cb424229cd41bf2d03088")
extra("original-source-sealer.py",R/"tools/current_runtime/expm1_f32/seal.py","3b741a290839c87fa21e47013d00ccc5c8d8435f2528036dcac749f8359291c0")
extra("original-seal-stdout.txt",D/"preflight-v1/source-seal/stdout",sha(seal_stdout_raw))
records["correction-records/observed-source-inputs-799.json"]=(dict(kind="derived-observed-map",logical_path="correction-records/observed-source-inputs-799.json",original_path=None,bytes=len(source_map),sha256=sha(source_map),mode=0o644),source_map)
O.mkdir();(O/"payload").mkdir()
catalog=dumps(dict(schema="heptatorch.expm1-source799.complete-restorable-catalog.v1",files=[r for _,(r,_) in sorted(records.items())],
 previous_original_files=897,missing_source_files=3,complete_restored_original_files=900,observed_source_inputs=799,
 previous_source_archive_sha256=sha(old_archive),previous_source_archive_modified=False))
objects={}
for row,raw in records.values():
 if row["sha256"] in objects:assert objects[row["sha256"]]==raw
 else:objects[row["sha256"]]=raw
archive=O/"complete-source799.cas.tar.xz"
with lzma.open(archive,"wb",preset=6,format=lzma.FORMAT_XZ) as stream:
 with tarfile.open(fileobj=stream,mode="w|") as tar:
  for name,raw in [("complete-members.json",catalog)]+[("objects/"+pin,body) for pin,body in sorted(objects.items())]:
   m=tarfile.TarInfo(name);m.size=len(raw);m.mode=0o444;m.mtime=m.uid=m.gid=0;m.uname=m.gname="";tar.addfile(m,io.BytesIO(raw))
with tarfile.open(archive,"r:xz") as tar:
 members=tar.getmembers();assert len(members)==len(objects)+1 and len({m.name for m in members})==len(members)
 assert all(m.isfile() and m.mode==0o444 for m in members)
 assert tar.extractfile("complete-members.json").read()==catalog
 for row,raw in records.values():assert tar.extractfile("objects/"+row["sha256"]).read()==raw
for row,raw in records.values():
 if row["original_path"] is not None:
  physical,mode=stable(Path(row["original_path"]));assert physical==raw and mode==row["mode"],row["original_path"]
assert stable(OLD_E/"archive-index.json")[0]==old_index_raw and stable(OLD_E/"complete-members.json")[0]==old_catalog_raw
assert b"".join(stable(OLD_E/r["file"])[0] for r in old_index["parts"])==old_archive
payload=[]
def put(path,raw,mode=0o644):
 dest=O/"payload"/path;dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open("xb") as f:f.write(raw)
 dest.chmod(mode);assert dest.read_bytes()==raw
 payload.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode="100755" if mode&0o111 else "100644",physical_mode=mode))
raw_archive=archive.read_bytes();archive_parts=[]
for offset in range(0,len(raw_archive),9000000):
 raw=raw_archive[offset:offset+9000000];name="archive/complete-source799.cas.tar.xz.part-%04d"%len(archive_parts)
 put(E/name,raw);archive_parts.append(dict(path=name,offset=offset,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
put(E/"complete-members.json",catalog)
put(E/"observed-source-inputs-799.json",source_map)
put(E/"previous-source-closure-inventory-796.json",old_inventory_raw)
put(E/"original-seal-stdout.txt",seal_stdout_raw)
put(E/"original-sealer.py",stable(R/"tools/current_runtime/expm1_f32/seal.py")[0])
put(E/"comparison-report.json",audit_raw)
put(E/"comparison-authoritative-terminal.json",stable(A/"authoritative-terminal.json")[0])
put(E/"comparison-authoritative-output.json",stable(A/"authoritative-output.json")[0])
delta=[by_path[p] for p in sorted(MISSING)]
put(E/"three-missing-complete-source-members.json",dumps(delta))

archive_index=dumps(dict(schema="heptatorch.expm1-source799.complete-archive-index.v1",
 archive_bytes=len(raw_archive),archive_sha256=sha(raw_archive),archive_git_blob_sha1=git(raw_archive),parts=archive_parts,
 catalog_bytes=len(catalog),catalog_sha256=sha(catalog),files=len(records),cas_objects=len(objects),
 complete_restored_original_files=900,previous_original_files=897,missing_source_files=3,
 original_uncompressed_bytes=sum(r["bytes"] for r in originals),all_uncompressed_record_bytes=sum(r["bytes"] for r,_ in records.values()),
 full_source_inputs=799,observed_source_map_sha256=sha(source_map),
 candidate_source_sha256=SOURCE,source_contract_sha256=CONTRACT,
 previous_publication_commit="09511df60889a82b295f5521a7bafa9ee2412474",
 previous_original_archive_sha256=sha(old_archive),previous_original_archive_unchanged=True,
 standalone_full_restore=True,old_archive_or_git_dependency_required_for_restore=False,
 dynamic_cold_directory_included=False,native_execution_performed=False,compiler_execution_performed=False,
 provenance_note="The original seal printed 799 but did not persist its watched path map. The full 799-path map here is the later fixed source-readback observation, bound to the same source and contract; all 796 older paths match, and all three added members are complete bytes."))
put(E/"archive-index.json",archive_index)
restore= r'''#!/usr/bin/env python3
"""Restore the complete old 897 originals, the three missing sources, and the correction evidence."""
import argparse,hashlib,io,json,stat,tarfile
from pathlib import Path
INDEX_SHA256 = "__INDEX__"
CATALOG_SHA256 = "__CATALOG__"
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p):
 p=Path(p);s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 b=p.read_bytes();z=p.lstat()
 assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 assert len(b)==s.st_size
 return b
def relative(s):
 p=Path(s);assert not p.is_absolute() and p.parts and ".." not in p.parts and "." not in p.parts
 assert p.as_posix()==s
 return p
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",required=True,type=Path);o=a.parse_args().output
 home=Path(__file__).resolve().parent
 raw_index=read(home/"archive-index.json");assert sha(raw_index)==INDEX_SHA256
 index=json.loads(raw_index);catalog=read(home/"complete-members.json")
 assert sha(catalog)==CATALOG_SHA256==index["catalog_sha256"] and len(catalog)==index["catalog_bytes"]
 items=json.loads(catalog)["files"]
 assert len(items)==index["files"] and len({r["logical_path"] for r in items})==len(items)
 assert sum(r["kind"] in ("previous-original","missing-source-correction") for r in items)==900
 assert sum(r["kind"]=="previous-original" for r in items)==897
 assert sum(r["kind"]=="missing-source-correction" for r in items)==3
 assert index["full_source_inputs"]==799 and index["standalone_full_restore"] is True
 chunks=[];offset=0
 for r in index["parts"]:
  b=read(home/relative(r["path"]))
  assert r["offset"]==offset and len(b)==r["bytes"] and sha(b)==r["sha256"]
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==r["git_blob_sha1"]
  chunks.append(b);offset+=len(b)
 archive=b"".join(chunks)
 assert len(archive)==index["archive_bytes"] and sha(archive)==index["archive_sha256"]
 assert hashlib.sha1(b"blob "+str(len(archive)).encode()+b"\0"+archive).hexdigest()==index["archive_git_blob_sha1"]
 assert not o.exists()
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz") as t:
  members=t.getmembers();names={m.name for m in members}
  expected={"complete-members.json"}|{"objects/"+r["sha256"] for r in items}
  assert len(members)==len(names)==index["cas_objects"]+1 and names==expected
  assert all(m.isfile() and m.mode==0o444 and m.uid==0 and m.gid==0 and m.mtime==0 for m in members)
  assert t.extractfile("complete-members.json").read()==catalog
  for r in items:
   b=t.extractfile("objects/"+r["sha256"]).read()
   assert len(b)==r["bytes"] and sha(b)==r["sha256"]
  o.mkdir(parents=True)
  for r in items:
   dest=o/relative(r["logical_path"]);dest.parent.mkdir(parents=True,exist_ok=True)
   b=t.extractfile("objects/"+r["sha256"]).read()
   with dest.open("xb") as f:f.write(b)
   dest.chmod(r["mode"])
   assert read(dest)==b and stat.S_IMODE(dest.lstat().st_mode)==r["mode"]
 assert {p.relative_to(o).as_posix() for p in o.rglob("*") if p.is_file()}=={r["logical_path"] for r in items}
 source_map=json.loads(read(o/"correction-records/observed-source-inputs-799.json"))
 assert len(source_map["files"])==799 and sha(read(o/"correction-records/observed-source-inputs-799.json"))==index["observed_source_map_sha256"]
 for r in source_map["files"]:
  p=o/relative(r["archive_path"]);b=read(p)
  assert len(b)==r["bytes"] and sha(b)==r["sha256"] and stat.S_IMODE(p.lstat().st_mode)==r["mode"]
 print(json.dumps(dict(status="PASS_COMPLETE_SOURCE799_RESTORE_ONLY",original_files=900,source_inputs=799,records=len(items),bytes=sum(r["bytes"] for r in items),native_execution_performed=False),sort_keys=True))
if __name__=="__main__":main()
'''.replace("__INDEX__",sha(archive_index)).replace("__CATALOG__",sha(catalog))
compile(restore,"restore.py","exec")
put(E/"restore.py",restore.encode(),0o755)

readme="""# Expm1: correction from the incomplete 796-input inventory to 799 inputs

This packet corrects the independent source-evidence coverage in the Expm1 source publication at commit `09511df60889a82b295f5521a7bafa9ee2412474`. That publication's inventory and archive described 796 inputs. The original successful source seal printed 799. The subsequent complete physical comparison found exactly three source inputs absent from the old 897-member archive, both by path and by content hash.

The old archive, its inventory, and the runtime source remain unchanged. This new standalone archive restores all 897 old originals **plus the three missing complete source files**, with their original file modes, and the correction evidence. It does not require the older archive or a Git checkout to restore them.

Run `python3 restore.py --output /absolute/new/output/directory` from this directory, or invoke this script by its absolute path. The destination must not exist. The restore validates every archive part, the full compressed archive, the complete member catalog, all object bytes and modes, the exact restored file census, and the complete 799-input map.

The three added files are:

| Repository path | Bytes | SHA256 |
| --- | ---: | --- |
| tools/current_runtime/canonical933_admission/transition.py | 6,898 | db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391 |
| tools/current_runtime/f64_sqrt/cases.py | 3,215 | b462a958d71dd039ff30a9b5365c85a88238c1c6b2662524000c97cc9bca6c56 |
| tools/current_runtime/source/runtime.hepta | 2,664,217 | aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c |

All 796 common inputs have identical sizes and hashes; none was removed or replaced. The complete raw bytes of the three additions are inside the archive, with exact physical-path and mode mappings in the catalog.

## Provenance and scope

The original sealer did not persist its per-file watched map: it printed the count and wrote the sealed source and proof. Therefore observed-source-inputs-799.json is explicitly attributed to the later fixed full source readback, bound to the same candidate source and source contract. The original seal stdout, original sealer, old 796-entry inventory, full later observation, exact path/hash difference, and authoritative comparison output are all retained. This packet does not claim that the later map was emitted at the earlier seal time.

This correction is **source evidence only**. No HIA body, fixture, comparator, compiler output, native process, or historical result is changed. No compiler, Torch reference, or native qualification is run by this packet. The active cold directory is not archived; only the fixed source-readback observation used by the comparison is included. Any numerical or cold-build result remains a separate qualification.

See RESULTS.md, archive-index.json, and complete-members.json for exact scope and identities.
"""
put(E/"README.md",readme.encode())
results="""# Source799 evidence correction results

## Corrected conclusion

The previous **796-input** source-closure statement was incomplete. The original successful Expm1 seal reported **799 inputs**. Complete comparison of the previous inventory, the later fixed source-readback map, and every old archive member identified exactly three missing source files. They are now included as complete bytes in a standalone replacement evidence archive; no original record has been overwritten.

- Previous inventory: **796** paths.
- Actual fixed readback map: **799** paths.
- Common paths: **796**, all equal in full size and SHA256.
- Added paths: **3**, listed in three-missing-complete-source-members.json.
- Removed or changed common paths: **0**.
- Previous original archive: **897** files / **36,368,273** bytes, all independently read and verified.
- Restorable originals in this correction: **900** files / **__ORIGINAL_BYTES__** bytes.
- Additional correction records: **__EXTRAS__**; total restored records **__RECORDS__**.
- Complete observed source map: **799**, each mapped to a complete archive member with exact size, SHA256, and physical mode.
- Candidate HIA SHA256: __SOURCE__.
- Source-contract SHA256: __CONTRACT__.

## Actual evidence

The read-only comparator was job 1a26337fd49-10ced-6a58, with authoritative exit **0**, **1,987 bytes stdout**, **0 bytes stderr**, and complete durable EOF. Its full report is comparison-report.json; the original H terminal and output objects are retained without editing.

The comparator read all 897 old archive members, checked their complete bytes, sizes, and modes, and found the three additions absent both by exact path and by any matching content hash. The full per-input comparison and full old-member verification are preserved within the correction archive.

The original seal stdout is original-seal-stdout.txt, SHA256 9a25a93d54edcb099cb0a55547ab3c4d52cdc335bf39076f1989f42923672c03. It reported 799; the original sealer did not write a per-file watched map. The full 799-path map in this packet is the explicitly identified later observation, SHA256 5d33f67997b98817a305afedae3095f53ca142fb854264b2e5042d68b6a38c12. All 796 earlier paths and the three added files were physically re-read and matched.

## Preservation and limits

The old inventory, archive index, member catalog, archive bytes, original seal result, and HIA source remain unchanged. The correction retains the complete old 897 original files and adds the three complete missing sources. The archive is self-contained; its restoration does not rely on the old publication. Metadata and scripts explain the time and scope of each observation rather than retroactively changing the old record.

The package builder reads and restores source evidence only. It does not run the compiler, Torch, or native executable and confers no numerical qualification. No active cold directory or mutable native output is included. The source-count correction does not establish or revoke any separate numerical result.
""".replace("__ORIGINAL_BYTES__",format(sum(r["bytes"] for r in originals),",")).replace("__EXTRAS__",str(len(records)-900)).replace("__RECORDS__",str(len(records))).replace("__SOURCE__",SOURCE).replace("__CONTRACT__",CONTRACT)
put(E/"RESULTS.md",results.encode())
script_raw,script_mode=stable(Path(__file__).resolve())
put(E/"packager.py",script_raw,0o755)

# Execute the standalone restoration into a fresh directory and verify its output
# without importing any project, reference, or native-runtime module.
import contextlib
capture=io.StringIO()
namespace={"__name__":"__main__","__file__":str(O/"payload"/E/"restore.py")}
import sys
prior_argv=sys.argv[:]
try:
 sys.argv=[str(O/"payload"/E/"restore.py"),"--output",str(O/"restore-verification")]
 with contextlib.redirect_stdout(capture):exec(compile(restore,str(O/"payload"/E/"restore.py"),"exec"),namespace)
finally:sys.argv=prior_argv
restore_result=json.loads(capture.getvalue())
assert restore_result["status"]=="PASS_COMPLETE_SOURCE799_RESTORE_ONLY" and restore_result["original_files"]==900 and restore_result["source_inputs"]==799
put(E/"standalone-restore-verification.json",dumps(restore_result))
payload.sort(key=lambda r:r["path"])
entries=[];inline=[];binary=[]
for row in payload:
 raw=(O/"payload"/row["path"]).read_bytes()
 assert len(raw)==row["bytes"] and sha(raw)==row["sha256"] and git(raw)==row["git_blob_sha1"]
 if "/archive/" in row["path"]:
  e=dict(path=row["path"],mode=row["mode"],type="blob",sha=row["git_blob_sha1"]);entries.append(e)
  binary.append(dict(**row,physical_path=str(O/"payload"/row["path"]),entry=e))
 else:
  content=raw.decode("utf-8");assert content.encode()==raw
  e=dict(path=row["path"],mode=row["mode"],type="blob",content=content);entries.append(e);inline.append(e)
manifest=dict(schema="heptatorch.expm1-source799.publication-manifest.v1",files=payload,root_owns_commit_and_ref=True,
 status="SOURCE_EVIDENCE_CORRECTION_ONLY",all_binary_blobs_created_and_verified=False,
 source_sha256=SOURCE,source_contract_sha256=CONTRACT,
 previous_source_inputs=796,corrected_source_inputs=799,previous_originals=897,restored_originals=900,
 complete_archive_sha256=sha(raw_archive),complete_archive_bytes=len(raw_archive),
 complete_catalog_sha256=sha(catalog),complete_source_map_sha256=sha(source_map),
 original_archive_unchanged=True,standalone_restore_verified=restore_result,
 original_source_or_runtime_modified=False,native_execution_performed=False,
 note="Immutable pre-upload package manifest. Later blob transport receipts supersede only the binary-upload state.")
for name,obj in (("publication-manifest.json",manifest),("tree-entries.json",entries),("inline-entries.json",inline),("binary-entries.json",binary)):
 with (O/name).open("xb") as f:f.write(dumps(obj))
report=dict(status="PASS_COMPLETE_SOURCE799_CORRECTION_PACKAGE_ONLY",publication_directory=str(O),payload_files=len(payload),
 inline_files=len(inline),binary_files=len(binary),previous_source_inputs=796,observed_source_inputs=799,
 common_inputs_exact=796,missing_complete_sources=3,changed_common=0,removed=0,
 original_files=900,original_bytes=sum(r["bytes"] for r in originals),total_records=len(records),
 complete_record_bytes=sum(r["bytes"] for r,_ in records.values()),cas_objects=len(objects),
 archive_bytes=len(raw_archive),archive_sha256=sha(raw_archive),archive_git_blob_sha1=git(raw_archive),
 all_old_897_and_three_additions_restored=True,full799_source_map_restored=True,
 all_bytes_modes_and_census_verified=True,original_archive_unchanged=True,
 standalone_restore=restore_result,compiler_execution_performed=False,torch_execution_performed=False,native_execution_performed=False,
 manifest_sha256=sha((O/"publication-manifest.json").read_bytes()),
 tree_entries_sha256=sha((O/"tree-entries.json").read_bytes()))
with (O/"report.json").open("xb") as f:f.write(dumps(report))
print(json.dumps(report,sort_keys=True),flush=True)
