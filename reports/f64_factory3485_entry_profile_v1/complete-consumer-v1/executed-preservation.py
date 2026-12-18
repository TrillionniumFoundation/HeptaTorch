"""Preserve every current profile input and output, including original file modes."""
import hashlib,json,os,stat,sys,zipfile
from pathlib import Path
ROOT=Path("/tmp/heptatorch-root-entry-profile-integration-v1")
OUT=Path("/tmp/heptatorch-root-entry-profile-publication-v1")
PACKAGE=Path("tools/current_runtime/f64_factory3485_entry_profile_v1")
REPORTS=Path("reports/f64_factory3485_entry_profile_v1/complete-consumer-v1")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
sha=lambda b:hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def gitsha(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def regular(path,expected=None):
 before=path.lstat()
 assert path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,str(path)
 raw=path.read_bytes();after=path.lstat()
 identity={k:getattr(after,k) for k in FIELDS}
 assert identity=={k:getattr(before,k) for k in FIELDS} and len(raw)==after.st_size
 result=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode),physical_identity=identity)
 if expected:
  assert type(expected["bytes"]) is int and result["bytes"]==expected["bytes"] and result["sha256"]==expected["sha256"],str(path)
  if "mode" in expected:assert result["mode"]==expected["mode"],str(path)
  original=expected.get("physical_identity",expected.get("physical"))
  if original is not None:assert result["physical_identity"]==original,str(path)
 return raw,result
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(0o644);assert regular(path)[0]==raw
def collect_expected(report):
 result={}
 def visit(value):
  if type(value) is dict:
   for key,row in value.items():
    if type(key) is str and key.startswith("/") and type(row) is dict and {"bytes","sha256"}<=row.keys():
     if key in result:assert result[key]["bytes"]==row["bytes"] and result[key]["sha256"]==row["sha256"]
     if "physical_identity" in row or "physical" in row:result[key]=row
    visit(row)
  elif type(value) is list:
   for row in value:visit(row)
 visit(report)
 return result
def main():
 assert not OUT.exists();OUT.mkdir(mode=0o755)
 full_raw=regular(ROOT/"execution/report.json")[0];full=json.loads(full_raw)
 assert len(full_raw)==102719 and sha(full_raw)=="b96488933db69b9779e73627eba5570b7786da59fe6bf0a33c0abed948827f81"
 assert full["status"]=="PASS_ENTRY_PROFILE_SOURCE_AND_ALL_HELPER_CONTROLS_ONLY"
 assert full["complete_helper_controls"]["refusal_count"]==11
 assert full["complete_helper_controls"]["complete_actual_backend_files"]==32
 preparation=json.loads(regular(ROOT/"preparation-report.json")[0])
 expected=collect_expected(full);expected.update(preparation["originals"])
 expected["/tmp/heptatorch-root-v46-preparation-packet-v2.json"]=preparation["original_input_packet"]
 source_files={}
 for directory,dirs,files in os.walk(ROOT,followlinks=False):
  for name in dirs:assert not (Path(directory)/name).is_symlink()
  for name in files:
   path=Path(directory)/name;source_files[str(path)]="work/"+path.relative_to(ROOT).as_posix()
 original_census=set(source_files)
 for spelling in expected:
  if spelling not in source_files:
   source_files[spelling]="external/"+sha(spelling.encode())+"/"+Path(spelling).name
 own=Path(__file__).resolve();source_files[str(own)]="preserver/executed.py"
 payloads={};records={}
 for spelling,logical in sorted(source_files.items()):
  path=Path(spelling);before=path.lstat()
  if stat.S_ISLNK(before.st_mode):
   assert spelling not in expected
   target=os.readlink(path);raw=target.encode()
   after=path.lstat();assert all(getattr(before,k)==getattr(after,k) for k in FIELDS)
   record=dict(kind="symlink_target_text",bytes=len(raw),sha256=sha(raw),
    mode=stat.S_IMODE(after.st_mode),physical_identity={k:getattr(after,k) for k in FIELDS},original_target=target)
  else:
   raw,record=regular(path,expected.get(spelling));record["kind"]="regular"
  record.update(original_path=spelling,payload="payload/"+sha(raw));records[logical]=record
  if sha(raw) in payloads:assert payloads[sha(raw)]==raw
  payloads[sha(raw)]=raw
 manifest=dict(schema="heptatorch.entry3485.complete-profile-original-byte-archive.v1",
  files=records,logical_files=len(records),unique_payloads=len(payloads),
  logical_bytes=sum(r["bytes"] for r in records.values()),complete_expected_input_files=len(expected),
  all_original_physical_identities_verified=True,symlinks_stored_as_explicit_target_text_only=True)
 manifest_raw=encoded(manifest);archive=OUT/"complete-originals.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
  members={"manifest.json":manifest_raw}|{"payload/"+digest:raw for digest,raw in payloads.items()}
  for name,raw in sorted(members.items()):
   info=zipfile.ZipInfo(name,date_time=(2026,12,17,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
   info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16
   z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 archive_raw=archive.read_bytes();end=archive_raw.rfind(b"PK\x05\x06")
 assert end>=0 and end+22+int.from_bytes(archive_raw[end+20:end+22],"little")==len(archive_raw)
 with zipfile.ZipFile(archive) as z:
  assert not z.comment and sorted(z.namelist())==sorted(members) and len(set(z.namelist()))==len(members)
  for info in z.infolist():
   assert z.read(info.filename)==members[info.filename] and stat.S_IMODE(info.external_attr>>16)==0o644
  assert z.testzip() is None
 for record in records.values():
  path=Path(record["original_path"])
  if record["kind"]=="regular":assert regular(path,record)[0]==payloads[record["sha256"]]
  else:
   after=path.lstat();assert {k:getattr(after,k) for k in FIELDS}==record["physical_identity"]
   assert os.readlink(path)==record["original_target"]
 assert {str(Path(d)/n) for d,ds,fs in os.walk(ROOT,followlinks=False) for n in fs}==original_census
 repo=OUT/"repository";published=[]
 def publish(relative,raw,kind="added",old=None):
  write(repo/relative,raw)
  row=dict(path=relative.as_posix(),bytes=len(raw),sha256=sha(raw),git_sha1=gitsha(raw),status=kind)
  if old is not None:row["expected_previous_git_sha1"]=gitsha(old)
  published.append(row)
 for name in ("profile.py","helper_controls.py","profile-derivation.json","runtime_binding.py","basis-prior-helper_controls.py"):
  publish(PACKAGE/name,regular(ROOT/"repository"/PACKAGE/name)[0])
 publish(PACKAGE/"derive_profile.py",regular(ROOT/"derive-entry-profile.py")[0])
 publish(PACKAGE/"execute_profile_controls.py",regular(ROOT/"execute-profile-controls.py")[0])
 for relative in ("previous-ordered/inputs.json","previous-unordered/inputs.json","metadata/recipes_core.py","metadata/profile_interface.py"):
  publish(PACKAGE/"helper-basis"/relative,regular(ROOT/"prior-helper"/relative)[0])
 old=regular(ROOT/"repository"/PACKAGE/"README.md")[0]
 before="This increment supplies source-only components for the new entry profile. The complete profile consumer, new cold lock, two real cold builds, original 33 source gates and original 35 numerical suites require their own explicit integration and execution. No native or Torch qualification is transferred from previous sources.\n"
 assert old.decode().count(before)==1
 new="## Complete entry profile and original helper controls\n\nThe complete consumer now uses the fixed 32-file cold package published at `e71001bb0778569aa788047ce86460df0e78d896`. Its entire `inputs.json` is 5,256 bytes with SHA256 `6e02ac9c4717415e9cdf4afceb44f5c36616af7609b13d9b9ec7679afffb1b62`; the profile is `SOURCE_DERIVED_FRESH_COLD_3485_ENTRY_PARAMETERS`. Every declared file is bound before admission.\n\n`profile.py` is 28,581 bytes with SHA256 `e406b668bddfba15509739c5e22f8c658f3a3d18bdf01f97f707022d733fd33a`. Its thirteen explicit edits reconstruct the entire previous profile exactly in reverse. They bind the new source, unit prefix, partition, cold lock and original interpreter selector. `runtime_binding.py` remains byte-for-byte unchanged. The full pair reader still requires both complete source histories, all 96 original paired native artifacts, the actual physical inventories, all 3,485 source bodies and the complete original800 inverse. It executes under the original interpreter selected from both recorded plans.\n\n`helper_controls.py` preserves all ten original refusals and adds rejection of the complete previous 8c source lock. Its four edits also have an exact complete-file inverse. The actual run passed all eleven refusals, the complete 32-file backend, metadata-recipe compilation and full inverse, the permanent child audit hook, and a subsequent independent source process. Both outer source children and both inner isolation controls used the unchanged original 1,200-second, 15-second cleanup, 4-GiB and one-CPU runner. Both outer children exited zero with complete stdout/stderr EOF and zero stderr.\n\nThe complete execution report is 102,719 bytes with SHA256 `b96488933db69b9779e73627eba5570b7786da59fe6bf0a33c0abed948827f81`. Code, original files, process requests, terminals, streams and physical records are preserved in `reports/f64_factory3485_entry_profile_v1/complete-consumer-v1`. Its complete archive stores identical file payloads once and maps every original path, mode and physical identity explicitly; the original interpreter ELF is included. Refusal symlinks are stored as explicit target text and are never materialized during archive reading.\n\nThe retained `helper-basis` supplies both original refusal locks and the unchanged complete metadata recipe/interface. For a fresh helper run, invoke `helper_controls.py` with this package, a new absolute output directory, the fixed entry cold package, both retained refusal directories, and the two metadata files. `derive_profile.py` reconstructs the three generated files in a fresh copy of the original component package; it deliberately refuses existing output files. `execute_profile_controls.py` retains the complete actual derivation and helper command sequence.\n\nThis qualifies the complete source consumer and its helper controls. Actual two-cold admission, the original 33 source gates, all 35 numerical suites and public F64 qualification remain separate execution requirements. No prior native or numerical qualification is transferred.\n"
 publish(PACKAGE/"README.md",old.decode().replace(before,new).encode(),"modified",old)
 small={"report.json":ROOT/"execution/report.json",
  "source-derivation-report.json":ROOT/"execution/derivation/report.json",
  "helper-controls-report.json":ROOT/"execution/controls/report.json",
  "preparation-report.json":ROOT/"preparation-report.json",
  "original-desktop-recovery-report.json":ROOT/"original-desktop-recovery-report.json",
  "tool-receipts.json":ROOT/"tool-receipts.json",
  "executed-preparation.py":ROOT/"executed-preparation.py",
  "executed-control-driver.py":ROOT/"execution/executed.py","executed-preservation.py":own}
 for name,path in small.items():publish(REPORTS/name,regular(path)[0])
 for relative in ("derivation-process","controls-process","controls/permanent-reader","controls/parent-continuation"):
  for name in ("request.json","terminal.json","stdout","stderr"):
   publish(REPORTS/"processes"/relative/name,regular(ROOT/"execution"/relative/name)[0])
 parts=[]
 for i,offset in enumerate(range(0,len(archive_raw),180000)):
  block=archive_raw[offset:offset+180000];relative=REPORTS/"complete-originals"/("part-%04d.bin"%i)
  publish(relative,block);parts.append(dict(path=relative.as_posix(),bytes=len(block),sha256=sha(block)))
 assert b"".join((repo/row["path"]).read_bytes() for row in parts)==archive_raw
 archive_proof=dict(status="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_PHYSICAL_RECHECK",
  archive=dict(bytes=len(archive_raw),sha256=sha(archive_raw)),parts=parts,
  manifest=dict(bytes=len(manifest_raw),sha256=sha(manifest_raw)),
  logical_files=len(records),logical_bytes=manifest["logical_bytes"],unique_payloads=len(payloads),
  every_original_byte_mode_and_physical_identity_verified=True,
  every_archive_payload_read_with_CRC_and_exact_EOF=True,all_original_inputs_unchanged=True,
  actual_two_cold_admitted=False,native_executed=False,Torch_executed=False,original35_numerically_qualified=False)
 publish(REPORTS/"archive.json",encoded(archive_proof))
 publish(REPORTS/"README.md",("""# Complete entry profile consumer

The actual complete profile derivation and all eleven helper refusals passed. The three generated source files, the unchanged runtime reader, both complete previous source bases, retained refusal metadata and both isolated source-process boundaries are published with their full original reports.

report.json is the complete actual 102,719-byte result. The sixteen process files retain both outer source children and both inner isolation controls without truncation. archive.json fixes every ordered part of complete-originals.zip. Join those parts exactly, verify its whole size and SHA256, read manifest.json, and check every content-addressed payload and its full CRC. The archive includes the whole original Python ELF, all logical input/output files, their modes and physical records, and explicit text for the refusal symlink.

The old source-profile and helper files are reconstructed byte-for-byte by their declared inverse edits. The actual fixed 32-file cold package is bound in full. This publication performs no native application or Torch execution and does not qualify the original 35 numerical suites or full PyTorch contracts.
""").encode())
 manifest_out=dict(repository="TrillionniumFoundation/HeptaTorch",files=published,
  source_result=full["status"],archive=archive_proof,
  previous_profile_component_commit="24d4320afd2ab3a4a6c8fda66b5173a5d8598efb",
  cold_consumer_commit="e71001bb0778569aa788047ce86460df0e78d896",
  expected_modified_paths=[(PACKAGE/"README.md").as_posix()])
 write(OUT/"publication-manifest.json",encoded(manifest_out))
 print(json.dumps(dict(files=len(published),bytes=sum(x["bytes"] for x in published),
  archive=archive_proof["archive"],logical_files=len(records),logical_bytes=manifest["logical_bytes"],
  unique_payloads=len(payloads)),sort_keys=True))
if __name__=="__main__":main()
