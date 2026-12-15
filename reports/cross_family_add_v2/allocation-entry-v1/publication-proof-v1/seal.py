import base64,fcntl,hashlib,io,json,lzma,os,re,stat,sys,tarfile,tempfile,time,traceback
from pathlib import Path
os.umask(0o077)
OUT=Path("/data/heptatorch-1b03-add2281-entry-allocation-complete-readback-proof-v1");OUT.mkdir(exist_ok=False)
(OUT/"seal.py").write_text(sys.argv[1]);payload=sys.stdin.buffer.read();(OUT/"authority-input.json").write_bytes(payload);auth=json.loads(payload)
ROOT=Path("/data/heptatorch-1b03-add2281-entry-allocation-publication-v1/complete-remote-readback-v1")
COMMIT="a7249517ffbd891936059096c392c4aadac005a2";PREFIX="evidence/add2281-entry-allocation-complete"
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
assert s["job_id"]=="1a27be65c90-10ced-1eb6d"and s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
for field in("stdout","stderr"):
 q=streams[field];assert q["offset"]==0 and q["eof"]and q["size"]==q["next_offset"]==s["log_bytes"][field]["seen"]==s["log_bytes"][field]["stored"]
 assert bytes.fromhex(q["bytes_hex"])==q["text"].encode()
assert streams["stderr"]["size"]==0
report_raw=read(ROOT/"report.json");report=json.loads(report_raw)
assert report["status"]=="PASS_EVERY_EXPLICIT_REMOTE_MANIFEST_BYTE"and report["actual_count"]==report["expected_count"]==23 and report["whole_remote_bytes"]==21886220
assert report["commit"]==COMMIT and report["prefix"]==PREFIX and report["every_original_input_before_after_equal"]and report["all_actual_remote_bytes_equal_original"]
manifest_raw=read(ROOT/"manifest.json");assert identity(manifest_raw)==report["manifest"]and identity(manifest_raw)["sha256"]=="dc9f911f6da86741604c60b7d6bc00c9206094440989439a51954d5bbe803f9f"
items=json.loads(manifest_raw);assert len(items)==23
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
assert {p.name for p in(ROOT/"requests").iterdir()}=={"%04d"%i for i in range(23)}
dump(proof/"complete-http-response-evidence.json",dict(status="PASS_ALL_ACTUAL_HTTP_RESPONSES_AND_COMPLETE_FAILED_ATTEMPTS",
 files=23,whole_remote_bytes=21886220,response_count=len(rows),successful_responses=successes,failed_responses=failures,
 actual_response_bytes=response_bytes,all_requests_and_receipts_retained_verbatim=True,all_successful_bodies_compared_byte_for_byte=True,
 failed_response_bodies_retained_in_full=True,original_files_not_removed=True,rows=rows,file_reports=file_reports))
assert os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize>=10<<30
archive_report_raw=read(ROOT/"files/metadata/complete-cas-archive-report.json");archive_report=json.loads(archive_report_raw)
assert archive_report["status"]=="PASS_COMPLETE_CAS_ARCHIVE_ALL_ORIGINAL_PATH_BYTES_AND_XZ_READBACK"
assert archive_report["original_files"]==7029 and archive_report["original_bytes"]==972601066 and archive_report["unique_objects"]==4052
assert archive_report["manifest_sha256"]=="4fa0f46424a7352e3a35dccd17875d430e9264531cbd7e2898337e2c0f32d0f2"
parts=sorted([r for r in report["files"]if r["path"].startswith(PREFIX+"/transport6/")],key=lambda x:x["path"])
assert len(parts)==4 and [Path(r["path"]).name for r in parts]==["complete.tar.xz.part-%03d"%i for i in range(4)]
rejoined=OUT/"remote-complete.tar.xz";h=hashlib.sha256();total=0
with rejoined.open("xb")as f:
 for r in parts:
  raw=read(r["downloaded"]);f.write(raw);h.update(raw);total+=len(raw)
assert total==21696076 and h.hexdigest()=="43d5edb5cd3bd5d992f3c43f381408b2c145cffaf3d3f7162506a996bfd17601"
original_archive=Path("/data/heptatorch-1b03-add2281-entry-allocation-cas-writer-v1/all-original-paths.tar.xz")
assert read(original_archive)==read(rejoined)
tarh=hashlib.sha256();tarbytes=0
with lzma.open(rejoined,"rb")as downloaded,Path("/data/heptatorch-1b03-add2281-entry-allocation-cas-writer-v1/all-original-paths.tar").open("rb")as original:
 while raw:=downloaded.read(1<<20):
  assert original.read(len(raw))==raw;tarh.update(raw);tarbytes+=len(raw)
 assert original.read(1)==b""
assert tarbytes==633569280 and tarh.hexdigest()=="1811d8aaa5d249c6f18e7c302ce5b51c6e18e8bec3c62845a7b357c0126bd897"
assert {k:archive_report["tar"][k]for k in("bytes","sha256")}==dict(bytes=tarbytes,sha256=tarh.hexdigest())
with tarfile.open(rejoined,"r:xz")as t:
 member=t.getmember("control/manifest.json");assert member.isfile()and member.size==15435870
 archive_manifest_raw=t.extractfile(member).read()
assert identity(archive_manifest_raw)["sha256"]==archive_report["manifest_sha256"]
assert archive_manifest_raw==read("/data/heptatorch-1b03-add2281-entry-allocation-cas-plan-v2/manifest.json")
archive_manifest=json.loads(archive_manifest_raw);files=archive_manifest["files"];objects=archive_manifest["objects"]
assert len(files)==7029 and len(objects)==4052 and archive_manifest["original_file_bytes"]==972601066 and archive_manifest["unique_object_bytes"]==614944810
assert archive_manifest["all_current129_build_files_archived"]and archive_manifest["all_original_native_and_pure_results_bound"]and not archive_manifest["missing_inputs"]
controls={
 "control/manifest.json":archive_manifest_raw,
 "control/preparation-report.json":read(ROOT/"files/metadata/complete-input-plan-report.json"),
 "control/writer.py":read(ROOT/"files/metadata/archive-writer.py"),
 "control/authority-input.json":read("/data/heptatorch-1b03-add2281-entry-allocation-cas-writer-v1/authority-input.json"),
 "control/SCHEMA.txt":read("/data/heptatorch-1b03-add2281-entry-allocation-cas-writer-v1/SCHEMA.txt")}
assigned=[]
for key,obj in objects.items():
 assert key==obj["sha256"]and len(key)==64 and obj["file_indices"]
 assert obj["source"]in[files[i]["path"]for i in obj["file_indices"]]
 for i in obj["file_indices"]:
  assert 0<=i<len(files)and files[i]["sha256"]==key and files[i]["bytes"]==obj["bytes"];assigned.append(i)
assert sorted(assigned)==list(range(7029))
lockpath=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private/strict-oracle.lock")
lockfd=os.open(lockpath,os.O_RDONLY|os.O_NOFOLLOW);ls=os.fstat(lockfd)
assert stat.S_ISREG(ls.st_mode)and ls.st_nlink==1 and ls.st_size==0 and stat.S_IMODE(ls.st_mode)==0o644 and ls.st_dev==2067 and ls.st_ino==5111881
fcntl.flock(lockfd,fcntl.LOCK_SH)
def census():
 for r in archive_manifest["roots"]:
  p=Path(r["path"])
  if not r["observed_exists"]:assert not p.exists();continue
  assert p.is_dir()and not p.is_symlink()
  names=set()
  for q in p.rglob("*"):
   assert not q.is_symlink()
   if q.is_file():names.add(str(q))
   else:assert q.is_dir()
  assert names==set(r["files"])|set(r.get("excluded_duplicate_files",[])),str(p)
def same_file(path,expected):
 p=Path(path);st=p.lstat();assert stamp(st)==expected["physical"]and stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not p.is_symlink()
 digest=hashlib.sha256();count=0
 with p.open("rb")as f:
  while raw:=f.read(1<<20):digest.update(raw);count+=len(raw)
 assert stamp(p.lstat())==expected["physical"]and stat.S_IMODE(st.st_mode)==expected["mode"]and count==expected["bytes"]and digest.hexdigest()==expected["sha256"],str(p)
census()
seen=set();raw_bytes=0;path_count=0;member_facts=[]
try:
 with tarfile.open(rejoined,"r|xz")as t:
  for member in t:
   assert member.isfile()and member.name not in seen and not member.linkname and member.mode==0o444 and member.uid==member.gid==member.mtime==0
   seen.add(member.name);stream=t.extractfile(member);assert stream is not None
   if member.name in controls:
    assert member.size==len(controls[member.name])and stream.read()==controls[member.name];continue
   assert member.name.startswith("objects/")and member.name.count("/")==1
   key=member.name[8:];obj=objects[key];assert member.size==obj["bytes"]
   with tempfile.TemporaryFile(dir=OUT)as spool:
    digest=hashlib.sha256();count=0
    while raw:=stream.read(1<<20):spool.write(raw);digest.update(raw);count+=len(raw)
    assert count==obj["bytes"]and digest.hexdigest()==key
    for i in obj["file_indices"]:
     expected=files[i];p=Path(expected["path"]);assert stamp(p.lstat())==expected["physical"]
     assert stat.S_IMODE(p.lstat().st_mode)==expected["mode"]
     spool.seek(0);compared=0
     with p.open("rb")as original:
      while raw:=spool.read(1<<20):assert original.read(len(raw))==raw;compared+=len(raw)
      assert original.read(1)==b""
     assert stamp(p.lstat())==expected["physical"]and compared==expected["bytes"]
     path_count+=1;raw_bytes+=compared
   member_facts.append(dict(name=member.name,bytes=count,sha256=key,original_path_indices=obj["file_indices"],all_original_path_bytes_equal=True))
 assert seen==set(controls)|{"objects/"+k for k in objects}and len(seen)==4057 and path_count==7029 and raw_bytes==972601066
 census()
 for expected in files:same_file(expected["path"],expected)
 for name,expected in archive_manifest["declared_external_inputs"].items():same_file(name,expected)
 assert len(archive_manifest["declared_external_inputs"])==17498
finally:fcntl.flock(lockfd,fcntl.LOCK_UN);os.close(lockfd)
(proof/"original-archive-report.json").write_bytes(archive_report_raw);(proof/"original-archive-manifest.json").write_bytes(archive_manifest_raw)
archive_proof=dict(status="PASS_REMOTE_ALL4_PARTS_XZ_TAR_AND_EVERY_ORIGINAL_CAS_PATH_BYTE",
 commit=COMMIT,archive_bytes=total,archive_sha256=h.hexdigest(),tar_bytes=tarbytes,tar_sha256=tarh.hexdigest(),
 original_files=7029,original_bytes=raw_bytes,unique_objects=4052,tar_members=4057,external_inputs_rechecked=17498,
 complete_remote_xz_equals_original=True,complete_decoded_tar_equals_original=True,
 all_original_physical_identities_modes_and_root_populations_unchanged=True,members=member_facts)
dump(proof/"remote-archive-byte-readback.json",archive_proof)
for name,prior in list(watched.items()):assert identity(read(name))=={k:prior[k]for k in("bytes","sha256")}
assert {str(p)for p in(ROOT/"requests").rglob("*")if p.is_file()}==expected_requests
assert {str(p)for p in(ROOT/"files").rglob("*")if p.is_file()}==expected_downloads
dump(proof/"all-input-identities.json",watched)
inventory={p.name:identity(p.read_bytes())for p in sorted(proof.iterdir())if p.is_file()}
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
result=dict(status="PASS_COMPLETE_ADD2281_ENTRY_ALLOCATION_REMOTE_BYTES_RESPONSES_AND_CAS_ARCHIVE_PROOF",
 commit=COMMIT,files=23,whole_remote_bytes=21886220,response_count=len(rows),successful_responses=successes,failed_responses=failures,
 response_bytes=response_bytes,raw_archive_sha256=h.hexdigest(),raw_original_files=7029,raw_original_bytes=972601066,
 raw_tar_bytes=tarbytes,raw_tar_sha256=tarh.hexdigest(),raw_tar_members=4057,
 proof_files=len(proof_files),proof_archive=dict(path=str(packed_xz),git_blob_sha1=git(whole),**identity(whole)),
 exports=exports,all_original_sources_and_response_censuses_unchanged=True,full_pytorch_rewrite_complete=False,native_reexecuted=False,Torch_executed=False)
dump(OUT/"report.json",result)
print(json.dumps(result,sort_keys=True),flush=True)
