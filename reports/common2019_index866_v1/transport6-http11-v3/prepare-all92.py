"""Prepare the complete explicit Index866 remote manifest without changing any application or archive bytes."""
import hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-index866-complete-remote-readback-source-v1")
PUB=Path("/home/qian-qi/heptatorch-1b03-index866-publication-v1")
PREFIX="evidence/common2019-index866-complete/"
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 assert expected is None or hashlib.sha256(b).hexdigest()==expected,str(p);return b
def row(x):
 b=read(x["source"],x["sha256"]);assert len(b)==x["bytes"]and x["path"].startswith(PREFIX)
 g=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest();assert"git_blob_sha1"not in x or x["git_blob_sha1"]==g
 return dict(path=x["path"],source=x["source"],bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=g)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o077);ROOT.mkdir(exist_ok=False);(ROOT/"prepare.py").write_text(sys.argv[1])
plan=json.loads(read(PUB/"transport6-tail-v3/plan.json","ed1400eb247038376138c389ba25987fdc4fccf2696741f3d2eded82dc872ecd"))
connector=json.loads(read(PUB/"connector-firsttwo-retained-v1/report.json","1e9eddacb256961c68e14e553bea3f019ee843a49509b1f28e786320e30dded3"))
assert connector["status"]=="PASS_ALL8_EXACT_FIRSTTWO_COMMIT_TEXT_FILES_MATERIALIZED"and connector["commit"]=="e8951ba96393b755c6a8be5c5de14fc774e06a77"and len(connector["files"])==8
assert len(plan["selected_parts"])==24 and len(plan["original_metadata_files"])==60 and plan["selected_bytes"]==230635760
parts=[row(x)for x in plan["selected_parts"]];metadata=[row(x)for x in plan["original_metadata_files"]];firsttwo=[row(x)for x in connector["files"]]
files=parts+metadata+firsttwo;assert len(files)==len({x["path"]for x in files})==92
h=hashlib.sha256();n=0;archive=Path(plan["original_archive"]["path"])
a=archive.lstat();stamp=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
assert stamp(a)==plan["original_archive"]["physical"]
with archive.open("rb")as f:
 for original,x in zip(plan["selected_parts"],parts):
  b=read(x["source"],x["sha256"]);assert original["offset"]==n and original["ordinal"]==parts.index(x)and f.read(len(b))==b;h.update(b);n+=len(b)
 assert f.read(1)==b""
assert n==230635760 and h.hexdigest()=="edeae772ba6092dbd7070e622757539ad3324d53612d233cd71a9f4a8092b219"and stamp(archive.lstat())==stamp(a)
raw=(json.dumps(files,sort_keys=True,indent=2)+"\n").encode();(ROOT/"all92-manifest.json").write_bytes(raw)
read(Path("/home/qian-qi/heptatorch-1b03-exact-http-range-readback-v2/http_ranges.py"),"8d5294ceb128dc4c80eadf718c73f8c63f057c09feec8374608fa7aaea12ce7b")
report=dict(status="PASS_ALL92_EXACT_REMOTE_INPUTS_PREPARED",manifest=dict(path=str(ROOT/"all92-manifest.json"),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),files=92,archive_parts=24,original_metadata_files=60,retained_connector_files=8,total_remote_bytes=sum(x["bytes"]for x in files),canonical_archive_bytes=n,canonical_archive_sha256=h.hexdigest(),full_original_archive_and_all_original_866_scope_unchanged=True,remote_readback_executed=False,native_executed=False,Torch_executed=False)
(ROOT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True),flush=True)
