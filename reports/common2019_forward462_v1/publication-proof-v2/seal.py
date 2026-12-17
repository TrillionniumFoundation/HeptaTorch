import base64,hashlib,io,json,lzma,os,re,stat,sys,tarfile,time,traceback
from pathlib import Path
os.umask(0o077)
OUT=Path("/data/heptatorch-1b03-forward462-complete-readback-proof-v1");OUT.mkdir(exist_ok=False)
(OUT/"seal.py").write_text(sys.argv[1]);payload=sys.stdin.buffer.read();(OUT/"authority-input.json").write_bytes(payload);auth=json.loads(payload)
ROOT=Path("/home/qian-qi/heptatorch-1b03-forward462-publication-v1/remote-byte-readback-v1")
COMMIT="c9674539e50fc1c78a816f5cea1118305325da20";PREFIX="evidence/common2019-forward462-complete"
watched={}
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stamp(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path):
 p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();assert stamp(p.lstat())==stamp(s)
 f=dict(**identity(raw),physical=stamp(s))
 assert str(p)not in watched or watched[str(p)]==f
 watched[str(p)]=f;return raw
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
s=json.loads(auth["status"]);streams=json.loads(auth["streams"])
assert s["job_id"]=="1a27baf4c31-10ced-1e975"and s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
for field in("stdout","stderr"):
 q=streams[field];assert q["offset"]==0 and q["eof"]and q["size"]==q["next_offset"]==s["log_bytes"][field]["seen"]==s["log_bytes"][field]["stored"]
 assert bytes.fromhex(q["bytes_hex"])==q["text"].encode()
assert streams["stderr"]["size"]==0
report_raw=read(ROOT/"report.json");report=json.loads(report_raw)
assert report["status"]=="PASS_EVERY_EXPLICIT_REMOTE_MANIFEST_BYTE"and report["actual_count"]==report["expected_count"]==83 and report["whole_remote_bytes"]==226419384
assert report["commit"]==COMMIT and report["prefix"]==PREFIX and report["every_original_input_before_after_equal"]and report["all_actual_remote_bytes_equal_original"]
manifest_raw=read(ROOT/"manifest.json");assert identity(manifest_raw)==report["manifest"]and identity(manifest_raw)["sha256"]=="cb125dee997a755ff19bb7b72b5b91c60e50c79db875026d5880e84ae77eca70"
items=json.loads(manifest_raw);assert len(items)==83
assert read(ROOT/"inputs-before.json")==read(ROOT/"inputs-after.json")
proof=OUT/"proof";proof.mkdir()
for name in("report.json","manifest.json","inputs-before.json","inputs-after.json","http_ranges.py","original-complete-reader.py","unchanged-fetch-fragment.py"):
 (proof/name).write_bytes(read(ROOT/name))
for name,key in(("authority-status.json","status"),("authority-streams.json","streams")):(proof/name).write_text(auth[key]+"\n")
(proof/"seal.py").write_text(sys.argv[1])
rows=[];file_reports=[];expected_requests=set();expected_downloads=set();successes=failures=0;response_bytes=0
for index,(item,result)in enumerate(zip(items,report["files"])):
 assert result["path"]==item["path"]and result["status"]=="PASS_WHOLE_REMOTE_BLOB"
 folder=ROOT/"requests"/("%04d"%index);actual_report=read(folder/"report.json");assert json.loads(actual_report)==result
 expected_requests.add(str(folder/"report.json"));file_reports.append(dict(path=str(folder/"report.json"),raw_utf8=actual_report.decode(),**identity(actual_report)))
 original=read(item["source"]);downloaded=read(result["downloaded"])
 assert original==downloaded and identity(original)=={k:item[k]for k in("bytes","sha256")}and git(original)==item["git_blob_sha1"]
 expected_downloads.add(str(Path(result["downloaded"])))
 origin=dict(commit=COMMIT,path=item["path"],git_blob_sha1=item["git_blob_sha1"],**identity(original))
 offset=0;attempt=0;assembled=bytearray()
 for chunk in result["chunks"]:
  receipt_path=Path(chunk["receipt"]);stem=receipt_path.with_suffix("");body_path=stem.with_suffix(".body");request_path=stem.with_suffix(".request.json")
  assert receipt_path.parent==folder and receipt_path.name==("%012d-attempt-%d.receipt.json"%(offset,attempt))
  expected_requests.update((str(receipt_path),str(body_path),str(request_path)))
  receipt_raw=read(receipt_path);request_raw=read(request_path);body=read(body_path);receipt=json.loads(receipt_raw);request=json.loads(request_raw)
  end=min(item["bytes"],offset+524288)-1
  want=dict(url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+COMMIT+"/"+item["path"],
   range=None if item["bytes"]==0 else"bytes=%d-%d"%(offset,end),expected_total=item["bytes"],method="GET")
  assert request==receipt["request"]==want and chunk["offset"]==offset and chunk["attempt"]==attempt
  assert identity(body)==receipt["body"]=={k:chunk[k]for k in("bytes","sha256")}and chunk["success"]==receipt["success"]
  row=dict(file_index=index,path=item["path"],attempt=attempt,offset=offset,success=chunk["success"],body=identity(body),
   request=dict(source=str(request_path),raw_utf8=request_raw.decode(),**identity(request_raw)),
   receipt=dict(source=str(receipt_path),raw_utf8=receipt_raw.decode(),**identity(receipt_raw)),source_body=str(body_path))
  response_bytes+=len(body)
  if chunk["success"]:
   code=receipt["status_code"];assert code in(200,206)
   if code==206:
    assert receipt["headers"].get("Content-Range")=="bytes %d-%d/%d"%(offset,end,item["bytes"])and len(body)==end-offset+1
   else:assert offset==0 and len(body)==item["bytes"]
   assert item["bytes"]!=0 or code==200
   assert body==original[offset:offset+len(body)]
   row.update(reconstruct_from=origin,byte_offset=offset,full_actual_body_compared_equal=True)
   assembled.extend(body);offset+=len(body);attempt=0;successes+=1
  else:
   row["complete_failed_body_base64"]=base64.b64encode(body).decode();attempt+=1;assert attempt<4;failures+=1
  rows.append(row)
 assert bytes(assembled)==original and offset==item["bytes"]and attempt==0
assert {str(p)for p in(ROOT/"requests").rglob("*")if p.is_file()}==expected_requests
assert {str(p)for p in(ROOT/"files").rglob("*")if p.is_file()}==expected_downloads
assert {p.name for p in(ROOT/"requests").iterdir()}=={"%04d"%i for i in range(83)}
dump(proof/"complete-http-response-evidence.json",dict(status="PASS_ALL_ACTUAL_HTTP_RESPONSES_AND_COMPLETE_FAILED_ATTEMPTS",
 files=83,whole_remote_bytes=226419384,response_count=len(rows),successful_responses=successes,failed_responses=failures,
 actual_response_bytes=response_bytes,all_requests_and_receipts_retained_verbatim=True,all_successful_bodies_compared_byte_for_byte=True,
 failed_response_bodies_retained_in_full=True,original_files_not_removed=True,rows=rows,file_reports=file_reports))
assert os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize>=10<<30
archive_report_raw=read(ROOT/"files/archive/report.json");archive_report=json.loads(archive_report_raw)
assert archive_report["status"]=="PASS_COMPLETE_ARCHIVE_AND_EVERY_MEMBER_READBACK"
archive_manifest_raw=read(ROOT/"files/archive/manifest.json");archive_manifest=json.loads(archive_manifest_raw)
assert identity(archive_manifest_raw)["sha256"]==archive_report["manifest"]["sha256"]=="a0ff4c6c7d8fd40b4f6c0f92a7b67b4bc8a6923faa742d15fe0a2a286f9c2231"
assert archive_manifest["total_files"]==archive_report["raw_files"]==6560 and archive_manifest["total_bytes"]==442868473
parts=sorted([r for r in report["files"]if r["path"].startswith(PREFIX+"/transport6/")],key=lambda x:x["path"])
assert len(parts)==36 and [Path(r["path"]).name for r in parts]==["complete.tar.xz.part-%03d"%i for i in range(36)]
rejoined=OUT/"remote-complete.tar.xz";h=hashlib.sha256();total=0
with rejoined.open("xb")as f:
 for r in parts:
  raw=read(r["downloaded"]);f.write(raw);h.update(raw);total+=len(raw)
assert total==222055788 and h.hexdigest()=="ceb459aa97d76060d411c5c572a72b74cd845f266e603cf6db2a73feefc49cb5"
original_archive=Path(archive_report["archive"]["path"]);assert read(original_archive)==read(rejoined)
tarh=hashlib.sha256();tarbytes=0
with lzma.open(rejoined,"rb")as downloaded,lzma.open(original_archive,"rb")as original:
 while raw:=downloaded.read(1<<20):
  assert original.read(len(raw))==raw;tarh.update(raw);tarbytes+=len(raw)
 assert original.read(1)==b""
wanted={f["archive_name"]:f for f in archive_manifest["files"]};assert len(wanted)==6560
seen=set();extras=[];raw_bytes=0;member_facts=[]
with tarfile.open(rejoined,"r|xz")as t:
 for member in t:
  assert member.isfile()and member.name not in seen and not member.linkname
  seen.add(member.name);stream=t.extractfile(member);assert stream is not None
  if member.name not in wanted:
   assert stream.read()==archive_manifest_raw and member.size==len(archive_manifest_raw);extras.append(member.name);continue
  expected=wanted[member.name];p=Path(expected["path"])
  assert stamp(p.lstat())==expected["physical"]and member.size==expected["bytes"]and member.mode==expected["mode"]
  digest=hashlib.sha256();count=0
  with p.open("rb")as original:
   while raw:=stream.read(1<<20):
    assert original.read(len(raw))==raw;digest.update(raw);count+=len(raw)
   assert original.read(1)==b""
  assert stamp(p.lstat())==expected["physical"]and count==expected["bytes"]and digest.hexdigest()==expected["sha256"]
  raw_bytes+=count
  member_facts.append(dict(name=member.name,bytes=count,sha256=digest.hexdigest(),mode=member.mode,complete_original_bytes_equal=True))
assert len(seen)==6561 and len(extras)==1 and set(wanted)<=seen and raw_bytes==442868473
(proof/"original-archive-report.json").write_bytes(archive_report_raw);(proof/"original-archive-manifest.json").write_bytes(archive_manifest_raw)
archive_proof=dict(status="PASS_REMOTE_ALL36_PARTS_XZ_TAR_AND_EVERY_ORIGINAL_MEMBER_BYTE",
 commit=COMMIT,archive_bytes=total,archive_sha256=h.hexdigest(),tar_bytes=tarbytes,tar_sha256=tarh.hexdigest(),
 original_files=6560,original_bytes=raw_bytes,tar_members=6561,extra_exact_manifest_member=extras,
 complete_remote_xz_equals_original=True,complete_decoded_tar_equals_original=True,all_original_physical_identities_and_modes_unchanged=True,members=member_facts)
dump(proof/"remote-archive-byte-readback.json",archive_proof)
for name,prior in list(watched.items()):assert identity(read(name))=={k:prior[k]for k in("bytes","sha256")}
assert {str(p)for p in(ROOT/"requests").rglob("*")if p.is_file()}==expected_requests
assert {str(p)for p in(ROOT/"files").rglob("*")if p.is_file()}==expected_downloads
dump(proof/"all-input-identities.json",watched)
inventory={p.name:identity(p.read_bytes())for p in sorted(proof.iterdir())if p.is_file()}
dump(proof/"manifest.json",inventory)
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
result=dict(status="PASS_COMPLETE_FORWARD462_REMOTE_BYTES_RESPONSES_AND_ARCHIVE_PROOF",
 commit=COMMIT,files=83,whole_remote_bytes=226419384,response_count=len(rows),successful_responses=successes,failed_responses=failures,
 response_bytes=response_bytes,raw_archive_sha256=h.hexdigest(),raw_original_files=6560,raw_original_bytes=442868473,
 raw_tar_bytes=tarbytes,raw_tar_sha256=tarh.hexdigest(),raw_tar_members=6561,
 proof_files=len(proof_files),proof_archive=dict(path=str(packed_xz),git_blob_sha1=git(whole),**identity(whole)),
 exports=exports,all_original_sources_and_response_censuses_unchanged=True,full_pytorch_rewrite_complete=False,native_reexecuted=False,Torch_executed=False)
dump(OUT/"report.json",result)
print(json.dumps(result,sort_keys=True),flush=True)
