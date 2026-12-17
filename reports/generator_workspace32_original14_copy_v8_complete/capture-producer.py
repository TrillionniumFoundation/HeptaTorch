import base64,gzip,hashlib,json,os,stat
from pathlib import Path
root=Path("/data/heptatorch-generator131-r3-v8")
out=Path("/data/heptatorch-generator131-r3-v8-ready-report-v1");out.mkdir(parents=True,exist_ok=False)
paths=["source-stage/report.json","source-authority/request.json","source-authority/runner.json","source-authority/runner.stdout","source-authority/runner.stderr"]
files=[]
for name in paths:
 path=root/name;before=path.stat();raw=path.read_bytes();after=path.stat()
 fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 assert all(getattr(before,k)==getattr(after,k) for k in fields) and stat.S_ISREG(after.st_mode) and after.st_nlink==1
 files.append(dict(path=name,original_path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(after.st_mode),content_base64=base64.b64encode(raw).decode()))
report=json.loads(base64.b64decode(files[0]["content_base64"]))
assert report["status"]=="PASS_COMPLETE_ORIGINAL14_SOURCE_AND_EXACT2662_CAPSULE" and report["derived_files"]==14 and report["original_qualifier_files"]==63 and report["native_executed"] is False and report["Torch_executed"] is False
receipt=json.loads(base64.b64decode(files[2]["content_base64"]))
assert receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stdout_bytes"]==147 and receipt["stderr_bytes"]==0
body=json.dumps(dict(schema="heptatorch.original14.actual-v8-complete-report-files.v1",files=files,original_root=str(root),file_count=len(files)),sort_keys=True,indent=2).encode()+b"\n"
compressed=gzip.compress(body,mtime=0)
encoded=base64.b64encode(compressed)+b"\n"
(out/"bundle.json.gz.b64").write_bytes(encoded)
manifest=dict(schema="heptatorch.original14.actual-v8-complete-report-bundle.v1",files=[{k:v for k,v in r.items() if k!="content_base64"} for r in files],file_count=len(files),total_original_bytes=sum(r["bytes"] for r in files),
 bundle=dict(bytes=len(body),sha256=hashlib.sha256(body).hexdigest()),
 compressed=dict(bytes=len(compressed),sha256=hashlib.sha256(compressed).hexdigest()),
 encoded=dict(bytes=len(encoded),sha256=hashlib.sha256(encoded).hexdigest()),
 actual_source_stage_status=report["status"],original_qualifier_files=63,derived_files=14,
 native_executed=False,Torch_executed=False,complete_source14_stage_qualified=True,original131_qualified=False,
 original35_qualified=False,all_capsule207_original_bodies_rearchived_here=False)
(out/"bundle-manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
print(json.dumps(manifest,sort_keys=True),flush=True)
