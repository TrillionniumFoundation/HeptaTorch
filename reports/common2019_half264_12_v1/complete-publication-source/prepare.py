"""Prepare exact Half264-and-Half12 archive slices and a namespace-only HTTP/1.1 publisher; no network execution."""
import ast,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-half264-12-publication-v1")
ARCH=Path("/home/qian-qi/heptatorch-1b03-half264-12-archive-v1")
UP=Path("/home/qian-qi/heptatorch-1b03-index866-publication-v1/serial-http11-v3")
PREFIX="evidence/common2019-half264-12-complete/"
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
(ROOT/"upstream-bf16-prepare.py").write_text(payload["upstream_prepare"])
inverse=sys.argv[1]
for e in reversed(payload["prepare_edits"]):
 assert inverse.count(e["new"])==e["count"]
 inverse=inverse.replace(e["new"],e["old"])
assert inverse==payload["upstream_prepare"] and sha(inverse.encode())==payload["upstream_prepare_sha256"]
dump(ROOT/"preparation-derivation.json",dict(status="PASS_EXACT_BF16_PREPARATION_SOURCE_INVERSE",whole_upstream_inverse_exact=True,edits=payload["prepare_edits"],upstream_sha256=payload["upstream_prepare_sha256"],new_sha256=sha(sys.argv[1].encode()),no_numerical_or_Owner_predicate_changed=True,scope_changes="two original Half groups; actual archive and reference identities; all four final reports;37 transport pieces"))
state=unwrap(payload["archive_status"]);streams=unwrap(payload["archive_streams"])
assert state["job_id"]==streams["job_id"]=="1a27bd237cd-10ced-1eaa9"and state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]
for ch in("stdout","stderr"):assert streams[ch]["offset"]==streams[ch]["next_offset"]==streams[ch]["size"]==0 and streams[ch]["eof"]and state["log_bytes"][ch]==dict(seen=0,stored=0)
report_raw=read(ARCH/"report.json","f6924379c5a6c8b17d144d8bb11e498b9ae16f4280c81c73c7882a1e3e6c8403");report=json.loads(report_raw)
assert report["status"]=="PASS_COMPLETE_ARCHIVE_AND_EVERY_MEMBER_READBACK"and (report["raw_files"],report["member_count"],report["raw_bytes"])==(4529,4530,387548101)
assert report["all_inputs_byte_mode_physical_unchanged"]and report["all_raw_member_bytes_sha256_mode_and_unique_census_rechecked"]
read(ARCH/"manifest.json","3d15809a5a257cc0e4d12c45c232233e467f91dab44e9983f8ead169fce814bb")
up=read(UP/"publisher.py","7ba08a37dbe44bf4ff5f5a5c837874031b829358bdce12c97068296ecd457346")
edits=[
 dict(old="codex/hia-index866-full-raw-",new="codex/hia-half264-12-full-raw-",count=1),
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
a=report["archive"];archive=Path(a["path"]);before=stamp(archive.lstat());assert before==a["physical"]and a["bytes"]==227727432 and a["sha256"]=="2b6ab1a38113486a73bf844ab81dce2f8a54f95c04cbc936f088ba3c9412c1b4"
partroot=ROOT/"transport6";partroot.mkdir();parts=[];joined=hashlib.sha256();total=0
with archive.open("rb")as f:
 while b:=f.read(6*1024*1024):
  ordinal=len(parts);p=partroot/("complete.tar.xz.part-%03d"%ordinal);p.open("xb").write(b);assert read(p)==b
  item=entry(p,"transport6/"+p.name);parts.append(dict(ordinal=ordinal,offset=total,**item));joined.update(b);total+=len(b)
assert len(parts)==37 and total==a["bytes"]and joined.hexdigest()==a["sha256"]and stamp(archive.lstat())==before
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
source_root=Path("/home/qian-qi/heptatorch-1b03-half264-12-archive-source-v1")
for p in sorted(source_root.rglob("*")):
 if p.is_dir():assert not p.is_symlink();continue
 metadata.append(entry(p,"publication-source/archive-source/"+p.relative_to(source_root).as_posix()))
for name in("upstream-bf16-prepare.py","preparation-derivation.json","prepare.py","authority.json","publisher.py","upstream-index866-publisher.py","publisher-derivation.json","process.py","original-process.py","process-derivation.json"):metadata.append(entry(ROOT/name,"publication-source/"+name))
for p,name,expected in(
 (Path("/home/qian-qi/heptatorch-1b03-half_logical264-current2019-run-v2/driver-report.json"),"qualification/half264-native-driver-report.json","800b6114668937e38c762d50bb5dfba51c59ce7a85041c02f568ccabf90c82ab"),
 (Path("/home/qian-qi/heptatorch-1b03-half_transactions12-current2019-run-v3/driver-report.json"),"qualification/half12-native-driver-report.json","ff457b29ddc91c2b06c0b33faef1b5e2c13fc1307ba150553917819cf25aaf18"),
 (Path("/home/qian-qi/heptatorch-1b03-half264-offset-supplement-v2/report.json"),"qualification/half264-additional-finite-offset-report.json","94757383fbaa39a2f99cda3332c2952df33ab09099b30e3ca0bd717f15b557e9"),
 (Path("/home/qian-qi/heptatorch-1b03-half12-offset-supplement-v2/report.json"),"qualification/half12-additional-finite-offset-report.json","cbac422f357ac7893bb73880c2d30a6ae1baa43603ddd25a1b1e26a4bd429e91")):
 read(p,expected);metadata.append(entry(p,name))
assert len({x["path"]for x in metadata})==len(metadata)
plan=dict(schema="heptatorch.half264-12.exact-6MiB-archive-publication.v1",status="PASS_COMPLETE_LOCAL_TRANSPORT_PREPARATION",source_commit="f3ed04fc9d3e5b1e1e7cc525ad2a6059ccc93761",branch="codex/hia-half264-12-full-raw-20261215",original_archive=a,raw_files=4529,raw_bytes=387548101,member_count=4530,archive_report=dict(bytes=len(report_raw),sha256=sha(report_raw)),parts=parts,metadata=metadata,original4part_archive_plan_retained=True,whole_canonical_archive_byte_join_verified=True,numeric_and_Owner_scope_unchanged=True,native_executed=False,Torch_executed=False,network_executed=False,full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
dump(ROOT/"publication-plan.json",plan);metadata.append(entry(ROOT/"publication-plan.json","publication-plan.json"))
ready=dict(status="PASS37_EXACT_PARTS_AND_ORIGINAL_METADATA_PREPARED",archive_bytes=total,archive_sha256=check.hexdigest(),raw_files=4529,raw_bytes=387548101,archive_members=4530,part_count=37,metadata_files=len(metadata)+1,all_files=37+len(metadata)+1,phases=38,publisher_sha256=sha(publisher.encode()),archive_bytes_not_changed=True,source_inverse_exact=True,network_executed=False,native_executed=False,Torch_executed=False)
dump(ROOT/"preparation-report.json",ready);metadata.append(entry(ROOT/"preparation-report.json","preparation-report.json"))
allfiles=[]
for item in parts:
 row={k:item[k]for k in("path","source","bytes","sha256","git_blob_sha1")};allfiles.append(row);dump(ROOT/("phase-%02d.json"%item["ordinal"]),dict(files=[row]))
assert sum(x["bytes"]for x in metadata)<80000000 and all(x["bytes"]<99999999 for x in metadata)
dump(ROOT/"phase-37.json",dict(files=metadata));allfiles.extend(metadata);assert len(allfiles)==ready["all_files"]and len({x["path"]for x in allfiles})==len(allfiles)
dump(ROOT/"all-files-manifest.json",allfiles)
for row in allfiles:assert entry(Path(row["source"]),row["path"][len(PREFIX):])==row
assert read(ARCH/"report.json")==report_raw and stamp(archive.lstat())==before
print(json.dumps(ready,sort_keys=True),flush=True)
