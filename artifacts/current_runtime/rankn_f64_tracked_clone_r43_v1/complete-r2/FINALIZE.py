#!/usr/bin/env python3
"""Finish lossless full restoration through the original direct-archive input."""
import gzip,hashlib,json,os,stat,subprocess,sys,tarfile
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");D=R/"artifacts/current_runtime/rankn_f64_tracked_clone_r43_v1/complete-r2"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,msg):
 if not v:raise ValueError(msg)
def identity(p):return{k:str(getattr(p.lstat(),k))for k in FIELDS}
def put(name,raw):
 p=D/name
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"exact output");return pin(raw)
ixraw=(D/"INDEX.json").read_bytes();ix=json.loads(ixraw);mraw=(D/"ARCHIVE-MANIFEST.json").read_bytes();m=json.loads(mraw)
need(pin(ixraw)=={"bytes":1215,"sha256":"252f53d7a863d73fe914a3730d95cdd2b7fe2f2c0b213713d54efac5f2bd8ea8"},"original index")
need(pin(mraw)==ix["manifest"],"original manifest")
archive=D/"evidence.tar.xz";blob=archive.read_bytes()
need(pin(blob)==ix["archive"]=={"bytes":4227896,"sha256":"018af0d3beadf77ffe90a4e824e82589fafdbd5c81287993a820e4498a5c4a01"},"complete original archive")
rraw=(D/"RESTORE.py").read_bytes();need(pin(rraw)==ix["restore"],"original restorer unchanged")
seen=set();compared=0
with tarfile.open(archive,"r:xz")as tar:
 for item in tar:
  need(item.name not in seen and item.uid==item.gid==item.mtime==0 and item.uname==item.gname=="","unique normalized archive member");seen.add(item.name)
  data=tar.extractfile(item).read()
  if item.name=="META/ARCHIVE-MANIFEST.json":need(data==mraw,"full manifest bytes");continue
  sha=item.name[8:];row=m["payloads"][sha];need(item.name=="payload/"+sha and pin(data)=={"bytes":row["bytes"],"sha256":sha}and item.mode==0o644,"full payload")
  for rel in row["members"]:
   p=R/rel;expected=m["members"][rel];before=identity(p)
   need(before==expected["physical"]and p.read_bytes()==data and identity(p)==before,"every original file and its nine identity fields");compared+=1
need(seen=={"META/ARCHIVE-MANIFEST.json"}|{"payload/"+x for x in m["payloads"]}and compared==ix["original_files"],"complete original population")
output=R/"build/clone-v8-complete-restore-verification-direct"
argv=[sys.executable,"-I","-S","-B",str(D/"RESTORE.py"),"--archive",str(archive),"--output",str(output)]
put("restore-direct.request.json",enc({"argv":argv,"original_restorer_unchanged":True,"previous_attempt":"Original --index path hit a system temporary-file quota before creating the output. Use the unchanged supported --archive path for this single volume."}))
done=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
put("restore-direct.stdout",done.stdout);put("restore-direct.stderr",done.stderr)
need(done.returncode==0,"full original direct restore: "+done.stderr.decode(errors="replace"))
for rel,row in m["members"].items():
 p=output/rel;q=R/rel;need(stat.S_IMODE(p.lstat().st_mode)==row["mode"]and identity(q)==row["physical"],"restored mode and unchanged original")
 if row["type"]=="directory":need(p.is_dir(),"restored directory")
 else:
  a=p.read_bytes();b=q.read_bytes();need(a==b and pin(a)=={k:row[k]for k in("bytes","sha256")}and identity(q)==row["physical"],"exact restored original bytes")
actual=set()
for root in m["selected_roots"]:
 p=R/root;actual.update(str(q.relative_to(R))for q in [p]+(list(p.rglob("*"))if p.is_dir()else[]))
need(actual==set(m["members"]),"exact original member set")
need((output/"META/ARCHIVE-MANIFEST.json").read_bytes()==mraw,"full manifest restored")
put("archive-producer-r2-terminal.json","{\n  \"at_unix_ms\": 1798032429824,\n  \"audit_recorded\": true,\n  \"automatic_retry\": false,\n  \"cancelled\": false,\n  \"exit_code\": 1,\n  \"job_id\": \"1a2a31404eb-d253-1348f\",\n  \"launch_nonce\": \"963819a6673dbae4853a770241befc72\",\n  \"log_bytes\": {\n    \"stderr\": {\n      \"seen\": 1235,\n      \"stored\": 1235\n    },\n    \"stdout\": {\n      \"seen\": 197,\n      \"stored\": 197\n    }\n  },\n  \"log_errors\": {\n    \"stderr\": null,\n    \"stdout\": null\n  },\n  \"log_synced\": {\n    \"stderr\": true,\n    \"stdout\": true\n  },\n  \"log_truncated\": {\n    \"stderr\": false,\n    \"stdout\": false\n  },\n  \"output_complete\": true,\n  \"output_durable\": true,\n  \"state\": \"failed\",\n  \"terminal_publication_confirmed\": true,\n  \"terminal_publication_protocol\": 1,\n  \"timed_out\": false\n}".encode())
put("FINALIZE.py",Path(__file__).resolve().read_bytes())
gz=gzip.compress(mraw,mtime=0);put("ARCHIVE-MANIFEST.json.gz",gz);need(gzip.decompress(gz)==mraw,"complete manifest inverse")
put("MANIFEST-ENCODING.json",enc({"original":pin(mraw),"gzip":pin(gz),"full_original_manifest_in_archive":True,"exact_gzip_roundtrip":True,"plain_outer_copy_kept_on_ai395":True}))
receipt={"schema":"heptatorch.complete-content-dedup-verification.v1","status":"PASS_LOSSLESS_COMPLETE_EVIDENCE","scope":m["scope"],"archive":pin(blob),"index":pin(ixraw),"manifest":pin(mraw),"original_files":ix["original_files"],"original_directories":ix["original_directories"],"original_bytes":ix["original_bytes"],"unique_payloads":ix["unique_payloads"],"unique_payload_bytes":ix["unique_payload_bytes"],"every_original_file_compared_with_archived_payload":True,"all_original_file_bytes_and_modes_restored_and_compared":True,"all_original_nine_physical_fields_unchanged":True,"no_selected_member_omitted":True,"original_restorer_bytes_unchanged":True,"restore_process":{"argv":argv,"exit_code":done.returncode,"stdout":pin(done.stdout),"stderr":pin(done.stderr)},"earlier_archive_and_restore_failures_preserved":True,"raw_originals_preserved":True,"full_pytorch_rewrite_complete":False}
put("VERIFICATION.json",enc(receipt))
readme="""# Complete Clone V8 evidence

Run Python with -I -S -B and RESTORE.py --archive /absolute/evidence.tar.xz --output /absolute/fresh-output. The single 4,227,896-byte archive restores all 6,042 selected original files and 1,151 directories, including exact file modes. Selected content totals 974,324,306 bytes before deduplication. Original outputs remain on AI395.

The complete original manifest is inside the archive and also delivered losslessly as ARCHIVE-MANIFEST.json.gz. MANIFEST-ENCODING.json binds the full original bytes. No selected source member is omitted. The original Torch installation and the published V6 baseline ELF are explicitly external resources.

ARCHIVE.py completed all compression and full original payload comparisons, then its original --index restore failed when the system temporary filesystem refused a concatenation file. The failed request and complete stdout/stderr/terminal remain unchanged. FINALIZE.py used the same original restorer's supported --archive input, then compared all restored bytes, modes and nine original physical identity fields. VERIFICATION.json records that successful full restoration. Neither archive payloads nor original qualification inputs were modified.

Included are the original baseline/V4/V6/V7 Clone16 failures, V8 16/16 with lifetime16/wire16, same-image public10, source/cold/diagnostic failures, all references and controllers, complete cold inputs/objects/link request and native response streams. Archive integrity does not expand the qualified owning tracked F64 rank-N clone scope.
"""
put("README.md",readme.encode())
files={}
for p in sorted(D.iterdir()):
 if not p.is_file()or p.name=="ARCHIVE-MANIFEST.json":continue
 b=p.read_bytes();rel=str(p.relative_to(R));files[rel]={"absolute_path":str(p),"repository_path":rel,**pin(b),"mode":"100644","git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
transfer={"schema":"heptatorch.complete-evidence-publication.v1","status":"PASS","files":files,"counts":{"files":len(files),"bytes":sum(x["bytes"]for x in files.values())},"plain_outer_manifest_not_separately_published":{"path":str(D/"ARCHIVE-MANIFEST.json"),**pin(mraw),"reason":"Exact full manifest bytes are both inside the archive and in the lossless gzip companion; redundant plain copy remains on AI395."},"no_git_commit_or_ref_updated":True}
put("TRANSFER.json",enc(transfer))
print(json.dumps({"status":receipt["status"],"transfer":{"path":str(D/"TRANSFER.json"),**pin((D/"TRANSFER.json").read_bytes())},"archive":pin(blob),"archive_git_blob_sha1":files[str(archive.relative_to(R))]["git_blob_sha1"],"index":pin(ixraw),"verification":pin((D/"VERIFICATION.json").read_bytes()),"source_counts":{"files":ix["original_files"],"directories":ix["original_directories"],"bytes":ix["original_bytes"]},"publication_counts":transfer["counts"],"all_actual_restore_bytes_and_modes_verified":True},sort_keys=True),flush=True)
