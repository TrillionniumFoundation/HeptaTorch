"""Read every original inner CI archive member without executing archived code."""
import sys,os,json,hashlib,stat,zipfile,tarfile,traceback
from pathlib import Path,PurePosixPath
from decimal import Decimal
ROOT=Path("/data/heptatorch-1b03-add2281-ci-inner-readback-v1");ROOT.mkdir(exist_ok=False);os.umask(0o077)
raw=sys.stdin.buffer.read();(ROOT/"authority.json").write_bytes(raw);payload=json.loads(raw);(ROOT/"readback.py").write_text(sys.argv[1])
SOURCE=Path("/data/heptatorch-1b03-add2281-ci-artifact-ranges-recovery-v2")
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def stamp(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 h=hashlib.sha256()
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 assert stamp(p.lstat())==stamp(a);return dict(bytes=a.st_size,sha256=h.hexdigest(),physical=stamp(a))
state=json.loads(payload["recovery_status"]);streams=json.loads(payload["recovery_streams"])
assert state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]
assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stderr"]["size"]==0
official=json.loads(payload["official_run"]);assert official["id"]==49600747196 and official["head_sha"]=="5cfc7cc75e2564895c53dfc6c95276a36c7a9aab"and official["run_attempt"]==1 and official["conclusion"]=="success"
producer=payload["archive_producer"].encode();assert hashlib.sha1(b"blob "+str(len(producer)).encode()+b"\0"+producer).hexdigest()==payload["archive_producer_blob"]
(ROOT/"original-archive-producer.py").write_bytes(producer)
archive=SOURCE/"artifact.zip";zip_before=pin(archive)
assert zip_before["bytes"]==1313209533 and zip_before["sha256"]=="bc9e89ee26dacfed0b6e962992d53781216509d42591e7bb8ad6532d68c45989"
manifest_path=SOURCE/"zip-metadata/manifest.json";manifest_before=pin(manifest_path);manifest_raw=manifest_path.read_bytes()
assert manifest_before["bytes"]==11571165 and manifest_before["sha256"]=="87bfa212d598ef2ad7d4fed2e38b0af89c6ebdac6f198574c445de4a5c229c83"
manifest=json.loads(manifest_raw);members=manifest["members"];assert len(members)==33199 and not manifest["missing_inputs"]and manifest["schema"]=="heptatorch-evidence-archive-v1"and manifest["qualification"]=="transport-only"
lookup={x["path"]:x for x in members};assert len(lookup)==len(members)
assert manifest["archive"]==dict(path="native-evidence.tar",size=3520952320,sha256="db10baaaa3117a9d081d7e56bab591cc09ffd31198e954311f6c652461661a8e")
class DigestReader:
 def __init__(self,stream):self.stream=stream;self.hash=hashlib.sha256();self.size=0
 def read(self,n=-1):
  b=self.stream.read(n);self.hash.update(b);self.size+=len(b);return b
report=dict(status="RUNNING",official_run_id=49600747196,official_head=official["head_sha"],artifact_id=16911119395,zip_identity=zip_before,manifest_identity=manifest_before,native_executed=False,Torch_executed=False,archived_code_executed=False,full_pytorch_rewrite_complete=False)

observed=[];seen={};counts={"directories":0,"regular_files":0,"hardlinks":0,"symlinks":0};selected=[];logical_bytes=0;stored_file_bytes=0
def normalized(name):
 path=PurePosixPath(name)
 assert name and "\x00"not in name and not path.is_absolute()and str(path)==name and all(x not in (".","..")for x in path.parts),repr(name)
 return path
try:
 with zipfile.ZipFile(archive)as z:
  names=z.namelist();assert set(names)=={"manifest.json","native-evidence.tar","SHA256SUMS"}and len(names)==3,names
  assert z.read("manifest.json")==manifest_raw
  checksum=z.read("SHA256SUMS")
  expected_checksums=(manifest["archive"]["sha256"]+"  native-evidence.tar\n"+manifest_before["sha256"]+"  manifest.json\n").encode()
  assert checksum==expected_checksums
  (ROOT/"SHA256SUMS").write_bytes(checksum);(ROOT/"manifest.json").write_bytes(manifest_raw)
  with z.open("native-evidence.tar")as raw_tar:
   digest=DigestReader(raw_tar)
   with tarfile.open(mode="r|",fileobj=digest)as tar:
    for ordinal,member in enumerate(tar):
     assert ordinal<len(members),("extra member",member.name)
     expected=members[ordinal];path=normalized(member.name)
     assert member.name==expected["path"]and member.name not in seen,(ordinal,member.name,expected["path"])
     assert member.uid==expected["uid"]and member.gid==expected["gid"]
     assert format(member.mode,"04o")==expected["mode"]
     exact_mtime=Decimal(member.pax_headers["mtime"])*1_000_000_000
     assert exact_mtime==expected["mtime_ns"]
     actual=dict(path=member.name,mode=format(member.mode,"04o"),uid=member.uid,gid=member.gid,mtime_ns=int(exact_mtime))
     assert member.uname==""and member.gname==""
     if member.isdir():
      assert expected["kind"]=="directory"and member.size==0 and not member.linkname
      actual["kind"]="directory";counts["directories"]+=1
     elif member.issym():
      assert expected["kind"]=="symlink"and member.size==0
      actual.update(kind="symlink",target=member.linkname,target_sha256=hashlib.sha256(os.fsencode(member.linkname)).hexdigest());counts["symlinks"]+=1
     elif member.islnk():
      target=normalized(member.linkname)
      assert expected["kind"]=="file"and member.size==0 and str(target)in seen
      prior=seen[str(target)];assert prior["kind"]=="file"
      actual.update(kind="file",size=prior["size"],sha256=prior["sha256"],hardlink_to=str(target))
      counts["hardlinks"]+=1;logical_bytes+=prior["size"]
     elif member.isfile():
      assert expected["kind"]=="file"and "hardlink_to"not in expected and not member.linkname
      assert member.size==expected["size"]
      candidate=(member.name.startswith("runner-temp/hia-cross-family-add2281-ci/evidence/")and member.name.endswith(".json")and any(x in path.name for x in ("qualif","report","result"))and len(path.parts)<=7 and member.size<=2_097_152 and len(selected)<32)
      chunks=[] if candidate else None
      h=hashlib.sha256();n=0
      with tar.extractfile(member)as stream:
       for block in iter(lambda:stream.read(1<<20),b""):
        h.update(block);n+=len(block)
        if candidate:chunks.append(block)
      assert n==member.size
      actual.update(kind="file",size=n,sha256=h.hexdigest());counts["regular_files"]+=1;logical_bytes+=n;stored_file_bytes+=n
      if candidate:
       data=b"".join(chunks);value=json.loads(data)
       target=ROOT/"selected-json"/(str(ordinal).zfill(5)+".json");target.parent.mkdir(exist_ok=True);target.write_bytes(data)
       selected.append(dict(path=member.name,local_path=str(target.relative_to(ROOT)),bytes=n,sha256=h.hexdigest(),top_level_keys=sorted(value)if isinstance(value,dict)else[]))
     else:raise AssertionError(("unsupported member type",member.name,member.type))
     assert actual==expected,("manifest mismatch",ordinal,actual,expected)
     seen[member.name]=actual;observed.append(actual)
     if (ordinal+1)%4000==0:print(json.dumps(dict(members_verified=ordinal+1,stored_file_bytes=stored_file_bytes)),flush=True)
   for _ in iter(lambda:digest.read(1<<20),b""):pass
   assert len(observed)==len(members)==33199
   assert digest.size==manifest["archive"]["size"]and digest.hash.hexdigest()==manifest["archive"]["sha256"]
  report["inner_tar_readback"]=dict(bytes=digest.size,sha256=digest.hash.hexdigest())
 zip_after=pin(archive);manifest_after=pin(manifest_path)
 assert zip_after==zip_before and manifest_after==manifest_before
 dump(ROOT/"complete-member-readback.json",observed);dump(ROOT/"selected-json-index.json",selected)
 report.update(status="PASS",member_count=len(observed),counts=counts,logical_file_bytes=logical_bytes,stored_file_bytes=stored_file_bytes,whole_member_manifest_exact=True,whole_tar_bytes_exact=True,zip_three_entries_exact=True,physical_inputs_unchanged=True,member_index=pin(ROOT/"complete-member-readback.json"),selected_json_index=pin(ROOT/"selected-json-index.json"),source=pin(ROOT/"readback.py"),archive_producer=pin(ROOT/"original-archive-producer.py"),claim="Complete physical readback of the original successful CI artifact; no archived code or numerical workload was executed by this reader.")
 dump(ROOT/"report.json",report);print(json.dumps(dict(status="PASS",members=33199,counts=counts,inner_tar=report["inner_tar_readback"],selected_reports=len(selected))),flush=True)
except BaseException as exc:
 report.update(status="FAIL",members_observed=len(observed),counts=counts,error=repr(exc),traceback=traceback.format_exc());dump(ROOT/"report.json",report);raise
