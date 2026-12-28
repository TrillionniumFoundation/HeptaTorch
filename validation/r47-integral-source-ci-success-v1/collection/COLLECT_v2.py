import sys,os,json,time,hashlib,resource,signal,urllib.request,zipfile,stat
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(60)
root=Path(sys.argv[2]);root.mkdir(parents=True,exist_ok=False)
(root/"COLLECT.py").write_text(sys.argv[3],encoding="utf-8")
start=time.time_ns();t=time.monotonic()
import concurrent.futures
archive_size=31938195
ranges=[(i,min(i+4194304,archive_size))for i in range(0,archive_size,4194304)]
def fetch_range(bounds):
 a,z=bounds;request=urllib.request.Request(sys.argv[1],headers={"Range":"bytes=%d-%d"%(a,z-1)})
 with urllib.request.urlopen(request,timeout=35)as response:
  assert response.status==206 and response.headers.get("Content-Range")=="bytes %d-%d/%d"%(a,z-1,archive_size),"exact partial response"
  raw=response.read(z-a+1)
 assert len(raw)==z-a,"complete fixed range"
 with(root/("range-%08d.bin"%a)).open("xb")as f:f.write(raw)
 return a,raw
with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:
 parts=list(pool.map(fetch_range,ranges))
assert [a for a,b in parts]==[a for a,z in ranges]
data=b"".join(b for a,b in parts)
assert len(data)==31938195 and hashlib.sha256(data).hexdigest()=="12ccbe814b945fcf28859c66b70e0f061c251eeecaa8834ae64408e85d7434a6"
with (root/"artifact.zip").open("xb") as f:f.write(data)
rows=[];seen=set();total=0
with zipfile.ZipFile(root/"artifact.zip") as z:
 declared_files=sum(not i.is_dir()for i in z.infolist());assert 0<declared_files<=2000
 for i in z.infolist():
  p=PurePosixPath(i.filename);assert not p.is_absolute() and ".." not in p.parts and str(p)==i.filename.rstrip("/") and str(p) not in seen
  seen.add(str(p));assert not stat.S_ISLNK(i.external_attr>>16)
  if i.is_dir():continue
  total+=i.file_size;assert total<=536870912
  b=z.read(i);assert len(b)==i.file_size
  out=root/"files"/str(p);out.parent.mkdir(parents=True,exist_ok=True)
  with out.open("xb") as f:f.write(b)
  assert out.read_bytes()==b
  rows.append({"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
assert len(rows)==declared_files
report={"schema":"r47.integral-ci.success-artifact-collection.v1","status":"COMPLETE_ARCHIVE_READ_SOURCE_RESULT_REVIEW_PENDING","artifact_id":18040637056,"run_id":52267258930,"job_id":161635214880,"commit":"19bb99bc794cd5a4d4d9d3611080e14460039491","archive":{"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()},"files":rows,"file_count":len(rows),"total_member_bytes":total,"started_ns":start,"ended_ns":time.time_ns(),"elapsed_seconds":time.monotonic()-t,"source_executed_by_collector":False,"native_executed_by_collector":False}
raw=json.dumps(report,indent=2,sort_keys=True)+"\n"
(root/"REPORT.json").write_text(raw,encoding="utf-8")
print(json.dumps({"status":report["status"],"files":len(rows),"member_bytes":total,"elapsed_seconds":report["elapsed_seconds"],"report_bytes":len(raw.encode()),"report_sha256":hashlib.sha256(raw.encode()).hexdigest()}))
