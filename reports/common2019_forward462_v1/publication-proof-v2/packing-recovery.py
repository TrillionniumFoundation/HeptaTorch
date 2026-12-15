import base64,hashlib,io,json,lzma,os,stat,sys,tarfile
from pathlib import Path
os.umask(0o077)
OUT=Path("/data/heptatorch-1b03-forward462-complete-readback-proof-v2");OUT.mkdir(exist_ok=False)
payload=sys.stdin.buffer.read();auth=json.loads(payload);(OUT/"authority-input.json").write_bytes(payload);(OUT/"seal.py").write_text(sys.argv[1])
OLD=Path("/data/heptatorch-1b03-forward462-complete-readback-proof-v1");PRIOR=OLD/"proof";proof=OUT/"proof";proof.mkdir()
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def stamp(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();assert stamp(a)==stamp(p.lstat());return b
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2)+"\n")
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
assert read(OLD/"seal.py")==auth["original_seal"].encode()
s=json.loads(auth["failure_status"]);streams=json.loads(auth["failure_streams"])
assert s["job_id"]=="1a27bdc9dfc-10ced-1eb18"and s["state"]=="failed"and s["exit_code"]==1 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
for name in("stdout","stderr"):
 q=streams[name];assert q["offset"]==0 and q["eof"]and q["size"]==q["next_offset"]==s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]
 assert bytes.fromhex(q["bytes_hex"])==q["text"].encode()
assert streams["stdout"]["size"]==0 and "FileExistsError"in streams["stderr"]["text"]and str(PRIOR/"manifest.json")in streams["stderr"]["text"]
names={"report.json","manifest.json","inputs-before.json","inputs-after.json","http_ranges.py","original-complete-reader.py","unchanged-fetch-fragment.py",
 "authority-status.json","authority-streams.json","seal.py","complete-http-response-evidence.json","original-archive-report.json",
 "original-archive-manifest.json","remote-archive-byte-readback.json","all-input-identities.json"}
assert {p.name for p in PRIOR.iterdir()}==names
copied={}
for name in sorted(names):
 b=read(PRIOR/name);(proof/name).write_bytes(b);copied[name]=identity(b)
r=json.loads(read(proof/"report.json"));http=json.loads(read(proof/"complete-http-response-evidence.json"));arc=json.loads(read(proof/"remote-archive-byte-readback.json"))
assert r["status"]=="PASS_EVERY_EXPLICIT_REMOTE_MANIFEST_BYTE"and r["actual_count"]==83 and r["whole_remote_bytes"]==226419384
assert http["status"]=="PASS_ALL_ACTUAL_HTTP_RESPONSES_AND_COMPLETE_FAILED_ATTEMPTS"and http["files"]==83 and http["whole_remote_bytes"]==226419384
assert arc["status"]=="PASS_REMOTE_ALL36_PARTS_XZ_TAR_AND_EVERY_ORIGINAL_MEMBER_BYTE"and arc["original_files"]==6560 and arc["original_bytes"]==442868473 and arc["tar_members"]==6561
assert arc["complete_remote_xz_equals_original"]and arc["complete_decoded_tar_equals_original"]and arc["all_original_physical_identities_and_modes_unchanged"]
assert arc["archive_sha256"]=="ceb459aa97d76060d411c5c572a72b74cd845f266e603cf6db2a73feefc49cb5"
for name,key in(("failed-packing-status.json","failure_status"),("failed-packing-streams.json","failure_streams")):(proof/name).write_text(auth[key]+"\n")
(proof/"packing-recovery.py").write_text(sys.argv[1])
dump(proof/"packing-recovery-binding.json",dict(status="RECOVER_ONLY_FINAL_PROOF_PACKAGING_AFTER_COMPLETE_BYTE_READBACK",
 preceding_files=copied,prior_failure_retained=True,old_range_manifest_not_overwritten=True,
 raw_byte_readback_report=identity(read(proof/"remote-archive-byte-readback.json")),HTTP_report=identity(read(proof/"complete-http-response-evidence.json")),
 original_numeric_tests_reexecuted=False,new_network_requests=False))
inventory={p.name:identity(read(p))for p in sorted(proof.iterdir())}
dump(proof/"proof-inventory.json",inventory)
packed_tar=OUT/"complete-readback-proof.tar";packed_xz=OUT/"complete-readback-proof.tar.xz"
proof_files=sorted(proof.iterdir());assert all(p.is_file()and not p.is_symlink()for p in proof_files)
with tarfile.open(packed_tar,"x",format=tarfile.PAX_FORMAT)as t:
 for p in proof_files:
  raw=p.read_bytes();info=tarfile.TarInfo("proof/"+p.name);info.mode=0o444;info.size=len(raw);info.mtime=0;info.uid=info.gid=0
  t.addfile(info,io.BytesIO(raw))
seen=set()
with tarfile.open(packed_tar,"r:")as t:
 for member in t:
  assert member.isfile()and member.name not in seen and member.name.startswith("proof/")
  seen.add(member.name);assert t.extractfile(member).read()==(proof/Path(member.name).name).read_bytes()
assert seen=={"proof/"+p.name for p in proof_files}
with packed_tar.open("rb")as original,lzma.open(packed_xz,"xb",preset=6)as output:
 while raw:=original.read(1<<20):output.write(raw)
with packed_tar.open("rb")as original,lzma.open(packed_xz,"rb")as output:
 while raw:=output.read(1<<20):assert original.read(len(raw))==raw
 assert original.read(1)==b""
whole=packed_xz.read_bytes();encoded=base64.b64encode(whole).decode();export=OUT/"export";export.mkdir();exports=[]
for i in range(0,len(encoded),49152):
 p=export/("part-%03d.b64"%(i//49152));p.write_text(encoded[i:i+49152]);exports.append(dict(path=str(p),**identity(p.read_bytes())))
assert base64.b64decode("".join(Path(x["path"]).read_text()for x in exports),validate=True)==whole
for name,w in copied.items():
 assert identity(read(PRIOR/name))==w and read(proof/name)==read(PRIOR/name)
result=dict(status="PASS_COMPLETE_FORWARD462_REMOTE_BYTES_RESPONSES_AND_ARCHIVE_PROOF",
 commit=r["commit"],files=83,whole_remote_bytes=226419384,response_count=http["response_count"],
 successful_responses=http["successful_responses"],failed_responses=http["failed_responses"],response_bytes=http["actual_response_bytes"],
 raw_archive_sha256=arc["archive_sha256"],raw_original_files=6560,raw_original_bytes=442868473,
 raw_tar_bytes=arc["tar_bytes"],raw_tar_sha256=arc["tar_sha256"],raw_tar_members=6561,
 proof_files=len(proof_files),proof_archive=dict(path=str(packed_xz),git_blob_sha1=git(whole),**identity(whole)),exports=exports,
 original_complete_readback_reused=True,preceding_final_packaging_failure_retained=True,all_prior_proof_files_unchanged=True,
 full_pytorch_rewrite_complete=False,native_reexecuted=False,Torch_executed=False)
dump(OUT/"report.json",result)
print(json.dumps(result,sort_keys=True),flush=True)
