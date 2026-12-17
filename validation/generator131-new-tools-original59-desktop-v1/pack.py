import gzip,hashlib,json,lzma,stat,sys,tarfile,types
from pathlib import Path
ROOT=Path("/tmp/heptatorch-new-tools-original59-c10d-v1")
PACKAGER=Path("/tmp/heptatorch-full35-generator-tool-c10d-v1-packager.py")
GZ=Path(str(ROOT)+"-complete-originals.tar.gz")
XZ=Path(str(ROOT)+"-complete-originals.tar.xz")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,obj):
 with path.open("x") as stream:stream.write(json.dumps(obj,sort_keys=True,indent=2)+"\n")
raw=(ROOT/"report.json").read_bytes();report=json.loads(raw)
assert report["status"]=="PASS_COMPLETE_ORIGINAL59_SUBSET_ONLY" and report["all_inputs_unchanged"] is True
assert report["native_application_executed"] is True and report["Torch_executed"] is False
assert report["actual_tool_and_probe_processes"]==71 and report["full35_qualified"] is False
entry=report["original_entry59_result"]
assert entry["status"]=="PASS" and entry["cases"]==59 and len(entry["native_children"])==2
original_path=ROOT/"entry59/original/report.json";original_raw=original_path.read_bytes();original=json.loads(original_raw)
assert original["status"]=="PASS" and len(original["cases"])==original["case_count"]==59
assert len({row["case"] for row in original["cases"]})==59 and all(row["status"]=="PASS" for row in original["cases"])
reads={}
for index,row in enumerate(entry["tool_and_probe_processes"]):
 assert row["index"]==index and row["started"] is True and row["timed_out"] is False
 assert row["stdout_EOF"] is True and row["stderr_EOF"] is True and row["error"] is None
 assert row["exit_code"] in (0,2) and row["proc_exe_sha256"]==row["binary_sha256"]
 directory=Path(row["directory"]);assert directory.is_relative_to(ROOT)
 assert json.loads((directory/"process.json").read_bytes())==row
 for name,key in (("input.bin","input"),("stdout.bin","stdout"),("stderr.bin","stderr")):
  path=directory/name;value=path.read_bytes()
  assert len(value)==row[key+"_bytes"] and sha(value)==row[key+"_sha256"]
  reads[str(path)]=dict(bytes=len(value),sha256=sha(value))
compact=dict(schema="heptatorch.original59-subset-complete-raw-readback.v1",
 status="PASS_ALL_ORIGINAL59_CASES_AND71_COMPLETE_TOOL_PROCESS_STREAMS",
 source_report=dict(bytes=len(raw),sha256=sha(raw)),
 original_case_report=dict(bytes=len(original_raw),sha256=sha(original_raw)),
 actual_tool_and_probe_processes=71,actual_native_session_children=2,original_cases=59,
 native_application_executed=True,Torch_executed=False,full35_qualification_transferred=False,
 all_original_inputs_unchanged=report["all_inputs_unchanged"],elapsed_seconds=report["elapsed_seconds"],
 original_entry_deadline_seconds=report["original_entry_deadline_seconds"],
 production_image_sha256=original["production_image_sha256"],
 entropy_linker_sha256=original["linker_sha256"],
 actual_probe_image_sha256=original["probe_image_sha256"],
 reordered_image_sha256=entry["actual_current54_reordered_image_sha256"],
 complete_stream_reads=reads)
save(ROOT/"complete-raw-readback.json",compact)
packer_raw=PACKAGER.read_bytes()
assert sha(packer_raw)=="38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598"
module=types.ModuleType("exact_complete_original_packager");module.__file__=str(PACKAGER)
exec(compile(packer_raw,str(PACKAGER),"exec",dont_inherit=True,optimize=0),module.__dict__)
sys.argv=[str(PACKAGER),"--root",str(ROOT),"--output",str(GZ)];module.main()
gz_report=json.loads(Path(str(GZ)+".verification.json").read_bytes())
gz_raw=GZ.read_bytes()
assert len(gz_raw)==gz_report["archive"]["bytes"] and sha(gz_raw)==gz_report["archive"]["sha256"]
tar_raw=gzip.decompress(gz_raw)
packed=lzma.compress(tar_raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9)
with XZ.open("xb") as stream:stream.write(packed)
assert XZ.read_bytes()==packed and lzma.decompress(XZ.read_bytes())==tar_raw
manifest_raw=Path(str(GZ)+".manifest.jsonl.gz").read_bytes()
assert sha(manifest_raw)==gz_report["manifest"]["sha256"]
expected={}
for line in gzip.decompress(manifest_raw).splitlines():
 row=json.loads(line);name=row.pop("path");assert name not in expected;expected[name]=row
observed={}
with tarfile.open(XZ,"r:xz") as archive:
 for member in archive:
  assert member.name in expected and member.name not in observed
  row=dict(mode=member.mode)
  if member.isfile():
   with archive.extractfile(member) as stream:value=stream.read()
   assert len(value)==member.size
   row.update(type="file",bytes=len(value),sha256=sha(value))
  elif member.isdir():row["type"]="directory"
  elif member.issym():row.update(type="symlink",target=member.linkname)
  else:raise ValueError("unexpected archive member")
  assert row==expected[member.name];observed[member.name]=row
assert observed==expected and GZ.read_bytes()==gz_raw and (ROOT/"report.json").read_bytes()==raw
value=dict(schema="heptatorch.original59-complete-original-archive.v1",
 status="PASS_COMPLETE_ORIGINAL59_DIRECTORY_AND_IDENTICAL_TAR",
 native_subset_report_sha256=sha(raw),original_directory_report=gz_report,
 identical_complete_tar=dict(bytes=len(tar_raw),sha256=sha(tar_raw)),
 archive=dict(path=str(XZ),bytes=len(packed),sha256=sha(packed)),
 complete_member_count=len(observed),all_members_bytes_modes_and_links_rechecked=True,
 full_xz_crc_read=True,original_gzip_and_result_unchanged=True,
 native_or_Torch_executed_by_packaging=False,full35_qualification_transferred=False)
save(Path(str(XZ)+".verification.json"),value)
print(json.dumps(value,sort_keys=True),flush=True)
