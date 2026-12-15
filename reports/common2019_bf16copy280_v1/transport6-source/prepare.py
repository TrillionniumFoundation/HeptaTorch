"""Prepare exact BF16copy280 archive slices and a namespace-only HTTP/1.1 publisher; no network execution."""
import ast,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-publication-v1")
ARCH=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-archive-v1")
UP=Path("/home/qian-qi/heptatorch-1b03-index866-publication-v1/serial-http11-v3")
PREFIX="evidence/common2019-bf16copy280-complete/"
def sha(b):return hashlib.sha256(b).hexdigest()
def stamp(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();assert stamp(a)==stamp(p.lstat())
 assert expected is None or sha(b)==expected,str(p);return b
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def entry(p,name):
 b=read(p);return dict(path=PREFIX+name,source=str(p),bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def unwrap(v):return v.get("structuredContent")or json.loads(next(x["text"]for x in v["content"]if x["type"]=="text"))
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o077);assert os.statvfs(ROOT.parent).f_bavail*os.statvfs(ROOT.parent).f_frsize>4*(1<<30)
ROOT.mkdir(exist_ok=False);(ROOT/"prepare.py").write_text(sys.argv[1]);payload_raw=sys.stdin.buffer.read();(ROOT/"authority.json").write_bytes(payload_raw);payload=json.loads(payload_raw)
state=unwrap(payload["archive_status"]);streams=unwrap(payload["archive_streams"])
assert state["job_id"]==streams["job_id"]=="1a27b8c28f7-10ced-1e8aa"and state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]
for ch in("stdout","stderr"):assert streams[ch]["offset"]==streams[ch]["next_offset"]==streams[ch]["size"]==0 and streams[ch]["eof"]and state["log_bytes"][ch]==dict(seen=0,stored=0)
report_raw=read(ARCH/"report.json","2f8ab7ebbc2f22c2b57efbf79dc4561872237dc33d24eea8119e7baa7c627c07");report=json.loads(report_raw)
assert report["status"]=="PASS_COMPLETE_ARCHIVE_AND_EVERY_MEMBER_READBACK"and (report["raw_files"],report["member_count"],report["raw_bytes"])==(4205,4206,375804506)
assert report["all_inputs_byte_mode_physical_unchanged"]and report["all_raw_member_bytes_sha256_mode_and_unique_census_rechecked"]
read(ARCH/"manifest.json","a2647bb59828bc3254a3c03faee8da88fe089acc1e54ae97629ed29ffb05af84")
up=read(UP/"publisher.py","7ba08a37dbe44bf4ff5f5a5c837874031b829358bdce12c97068296ecd457346")
edits=[
 dict(old="codex/hia-index866-full-raw-",new="codex/hia-bf16copy280-full-raw-",count=1),
 dict(old="/home/qian-qi/heptatorch-1b03-index866-publication-v1",new=str(ROOT),count=2),
 dict(old="evidence/common2019-index866-complete/",new=PREFIX,count=1)]
publisher=up.decode()
for e in edits:assert publisher.count(e["old"])==e["count"];publisher=publisher.replace(e["old"],e["new"])
inverse=publisher
for e in reversed(edits):assert inverse.count(e["new"])==e["count"];inverse=inverse.replace(e["new"],e["old"])
assert inverse.encode()==up;ast.parse(publisher);compile(publisher,"publisher.py","exec",dont_inherit=True,optimize=0)
(ROOT/"publisher.py").write_text(publisher);(ROOT/"upstream-index866-publisher.py").write_bytes(up)
dump(ROOT/"publisher-derivation.json",dict(status="PASS_NAMESPACE_ONLY_WHOLE_HTTP11_PUBLISHER_INVERSE",edits=edits,whole_upstream_inverse_exact=True,upstream=dict(bytes=len(up),sha256=sha(up)),producer=dict(bytes=len(publisher.encode()),sha256=sha(publisher.encode())),transport_protocols_unchanged=True,private_index_and_lease_checks_unchanged=True,source_only=True))
for name,pin in(("process.py","5ec0face333b9ca5659285d2e3c26875352f18355a6ffdcfd3c1b3b2e887025e"),("original-process.py","36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),("process-derivation.json","a7cb664338533bc30647450aee5f9129f2520dba762b6ede37de3de586e7eba5")):(ROOT/name).write_bytes(read(UP/name,pin))
a=report["archive"];archive=Path(a["path"]);before=stamp(archive.lstat());assert before==a["physical"]and a["bytes"]==217764580 and a["sha256"]=="e09d362417f5b28a751e7288bc21ccb6f6646eeaa4190204614eff611a856843"
partroot=ROOT/"transport6";partroot.mkdir();parts=[];joined=hashlib.sha256();total=0
with archive.open("rb")as f:
 while b:=f.read(6*1024*1024):
  ordinal=len(parts);p=partroot/("complete.tar.xz.part-%03d"%ordinal);p.open("xb").write(b);assert read(p)==b
  item=entry(p,"transport6/"+p.name);parts.append(dict(ordinal=ordinal,offset=total,**item));joined.update(b);total+=len(b)
assert len(parts)==35 and total==a["bytes"]and joined.hexdigest()==a["sha256"]and stamp(archive.lstat())==before
check=hashlib.sha256();n=0
with archive.open("rb")as f:
 for item in parts:
  b=read(item["source"],item["sha256"]);assert f.read(len(b))==b;check.update(b);n+=len(b)
 assert f.read(1)==b""
assert n==total and check.hexdigest()==a["sha256"]and stamp(archive.lstat())==before
metadata=[]
for p in sorted(ARCH.rglob("*")):
 if p.is_dir():assert not p.is_symlink();continue
 if p.name=="complete.tar.xz"or p.name.startswith("complete.tar.xz.part-"):continue
 metadata.append(entry(p,"archive/"+p.relative_to(ARCH).as_posix()))
source_root=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-archive-source-v1")
for p in sorted(source_root.rglob("*")):
 if p.is_dir():assert not p.is_symlink();continue
 metadata.append(entry(p,"publication-source/archive-source/"+p.relative_to(source_root).as_posix()))
for name in("prepare.py","authority.json","publisher.py","upstream-index866-publisher.py","publisher-derivation.json","process.py","original-process.py","process-derivation.json"):metadata.append(entry(ROOT/name,"publication-source/"+name))
for p,name,expected in(
 (Path("/home/qian-qi/heptatorch-1b03-bf16copy280-current2019-run-v1/driver-report.json"),"qualification/native-driver-report.json","e62df7d5b3f785fc0f128747130c7ba88894f9dd1ae2d1b712e67f5b3b7b2bce"),
 (Path("/home/qian-qi/heptatorch-1b03-bf16copy280-offset-supplement-v2/report.json"),"qualification/additional-finite-offset-report.json","9601b25cfa82f03573ce835cd2f05d6ae4809a0841ee28c9de9e739b6c15ea92")):
 read(p,expected);metadata.append(entry(p,name))
assert len({x["path"]for x in metadata})==len(metadata)
plan=dict(schema="heptatorch.bf16copy280.exact-6MiB-archive-publication.v1",status="PASS_COMPLETE_LOCAL_TRANSPORT_PREPARATION",source_commit="b8fd2ad98508dd19607480ec4042317fccbc7948",branch="codex/hia-bf16copy280-full-raw-20261215",original_archive=a,raw_files=4205,raw_bytes=375804506,member_count=4206,archive_report=dict(bytes=len(report_raw),sha256=sha(report_raw)),parts=parts,metadata=metadata,original4part_archive_plan_retained=True,whole_canonical_archive_byte_join_verified=True,numeric_and_Owner_scope_unchanged=True,native_executed=False,Torch_executed=False,network_executed=False,full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
dump(ROOT/"publication-plan.json",plan);metadata.append(entry(ROOT/"publication-plan.json","publication-plan.json"))
ready=dict(status="PASS35_EXACT_PARTS_AND_ORIGINAL_METADATA_PREPARED",archive_bytes=total,archive_sha256=check.hexdigest(),raw_files=4205,raw_bytes=375804506,archive_members=4206,part_count=35,metadata_files=len(metadata)+1,all_files=35+len(metadata)+1,phases=36,publisher_sha256=sha(publisher.encode()),archive_bytes_not_changed=True,source_inverse_exact=True,network_executed=False,native_executed=False,Torch_executed=False)
dump(ROOT/"preparation-report.json",ready);metadata.append(entry(ROOT/"preparation-report.json","preparation-report.json"))
allfiles=[]
for item in parts:
 row={k:item[k]for k in("path","source","bytes","sha256","git_blob_sha1")};allfiles.append(row);dump(ROOT/("phase-%02d.json"%item["ordinal"]),dict(files=[row]))
assert sum(x["bytes"]for x in metadata)<80000000 and all(x["bytes"]<99999999 for x in metadata)
dump(ROOT/"phase-35.json",dict(files=metadata));allfiles.extend(metadata);assert len(allfiles)==ready["all_files"]and len({x["path"]for x in allfiles})==len(allfiles)
dump(ROOT/"all-files-manifest.json",allfiles)
for row in allfiles:assert entry(Path(row["source"]),row["path"][len(PREFIX):])==row
assert read(ARCH/"report.json")==report_raw and stamp(archive.lstat())==before
print(json.dumps(ready,sort_keys=True),flush=True)
