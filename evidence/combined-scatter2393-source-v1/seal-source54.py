#!/usr/bin/env python3
"""Seal the original combined2393 SOURCE outputs without rerunning any producer."""
import base64, hashlib, io, json, os, stat, tarfile
from pathlib import Path

ROOT=Path("/tmp/heptatorch_combined_scatter2393_v1")
OUT=Path("/workspace/scratch/96be4b2d4f31/root_recovery_v973/combined2393-source-seal-v1129")
EXPECTED={"bytes":59406,"sha256":"c8722e1cd50941550de9545f2392bd98fa598b8f6e67336667aa4aa6ac834c39","git_blob_sha1":"38d81b7ae1ed01d029fc7088e3d686fe1bf04428"}
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def physical(s):
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat()
 assert p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 with p.open("rb") as f:
  assert physical(os.fstat(f.fileno()))==physical(s)
  b=f.read()
  assert physical(os.fstat(f.fileno()))==physical(s)
 assert physical(p.lstat())==physical(s) and len(b)==s.st_size
 return b,dict(**pin(b),physical=physical(s),mode=stat.S_IMODE(s.st_mode))
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb") as f:f.write(b)
 assert read(p)[0]==b
 return pin(b)
assert not OUT.exists()
source=ROOT/"source-actual-v1"
report_raw,report_fact=read(source/"report.json")
assert pin(report_raw)==EXPECTED
report=json.loads(report_raw)
assert report["status"]=="PASS_SOURCE_ONLY" and not any(report[k] for k in ("compiler_executed","native_executed","Torch_executed","parent_qualifications_transferred"))
assert report["partition"]["functions"]==2393 and report["partition"]["units_planned"]==43
assert report["typed"]["reviewed_bodies"]==9 and report["typed"]["instructions"]==351
assert len(report["inputs"])==26 and len(report["outputs"])==53
inputs={}
for name,wanted in report["inputs"].items():
 raw,info=read(ROOT/name)
 assert all(info[k]==wanted[k] for k in ("bytes","sha256","git_blob_sha1","physical")),name
 inputs[name]=info
bodies={};members={}
for path in sorted(source.rglob("*")):
 if path.is_dir():
  assert not path.is_symlink();continue
 name=str(path.relative_to(source))
 raw,info=read(path)
 wanted=report_fact if name=="report.json" else report["outputs"][name]
 assert all(info[k]==wanted[k] for k in ("bytes","sha256","git_blob_sha1","physical")),name
 bodies[name]=raw;members[name]=info
assert set(members)==set(report["outputs"])|{"report.json"} and len(members)==54
for child in report["original_processes"]:
 name=child["name"];receipt=child["receipt"]
 assert json.loads(bodies["processes/"+name+"/runner.json"])==receipt
 assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
 assert not any(receipt.get(k) for k in ("forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup","timed_out"))
 for stream in ("stdout","stderr"):
  raw=bodies["processes/"+name+"/runner."+stream]
  assert len(raw)==receipt[stream+"_bytes"] and pin(raw)["sha256"]==receipt[stream+"_sha256"]
 assert receipt["stderr_bytes"]==0
OUT.mkdir()
archive=OUT/"source-complete.tar.xz"
with tarfile.open(archive,"x:xz",preset=6,format=tarfile.PAX_FORMAT) as tar:
 for name,raw in bodies.items():
  item=tarfile.TarInfo(name);item.size=len(raw);item.mode=members[name]["mode"];item.mtime=0;item.uid=item.gid=0
  tar.addfile(item,io.BytesIO(raw))
archive_raw,archive_info=read(archive)
with tarfile.open(archive,"r:xz") as tar:
 items=tar.getmembers()
 assert len(items)==54 and len({x.name for x in items})==54
 for item in items:
  assert item.isfile() and item.name in bodies and item.mode==members[item.name]["mode"]
  raw=tar.extractfile(item).read()
  assert raw==bodies[item.name] and pin(raw)=={k:members[item.name][k] for k in ("bytes","sha256","git_blob_sha1")}
for name,info in inputs.items():assert read(ROOT/name)[1]==info
for name,info in members.items():assert read(source/name)[1]==info
manifest=dict(schema="heptatorch.combined2393.original-source-archive.v1",status="PASS_COMPLETE_ORIGINAL_SOURCE_ARCHIVE",source_report=EXPECTED,source_report_physical=report_fact["physical"],inputs=inputs,members=members,files=54,bytes=sum(x["bytes"] for x in members.values()),archive={k:archive_info[k] for k in ("bytes","sha256","git_blob_sha1")},all_original_bytes_modes_and_physical_identities_unchanged=True,whole_archive_reread=True,producer_restarted=False,compiler_executed=False,native_executed=False,Torch_executed=False,outer_SOURCE_exec_SDK_not_durably_recovered=True,original_source_session=82771,original_source_terminal_chunk="5def52",original_inner_processes_complete=True)
manifest_pin=save(OUT/"source-manifest.json",manifest)
text=base64.b64encode(archive_raw).decode()+"\n"
with (OUT/"archive-base64.txt").open("x") as f:f.write(text)
assert base64.b64decode((OUT/"archive-base64.txt").read_text(),validate=False)==archive_raw
carrier_pin=pin(text.encode())
summary=dict(schema="heptatorch.combined2393.source-archive-transport.v1",status=manifest["status"],archive=manifest["archive"],manifest=manifest_pin,carrier=carrier_pin,files=54,member_bytes=manifest["bytes"],inputs=26,original_outputs_unchanged=True,no_producer_rerun=True,outer_SOURCE_SDK_gap=True)
summary_pin=save(OUT/"transport.json",summary)
print(json.dumps(dict(summary,transport=summary_pin),sort_keys=True))
