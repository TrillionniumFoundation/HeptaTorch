import gzip,hashlib,json,os,stat
from pathlib import Path
OUT=Path("/tmp/heptatorch-e891-ai395-source-success-reports-c10d-v2")
ROWS=[
("parent77-report.json","/tmp/heptatorch-e891-ai395-parent-source-c10d-v1/report.json",134669,"a5b7ec0b9b4b9407f55944539063ef78a14aaab03048e366ca271de19b79517b"),
("source-report.json","/tmp/heptatorch-e891-ai395-successor-source-mode-c10d-v2/report.json",2089809,"0e4a7fc9e9f8bcf462c749f1ac6d78b6d3d98e76e1417119a873a57b213298bf"),
("independent-replay.json","/tmp/heptatorch-e891-ai395-source-mode-verify-c10d-v2.json",2282886,"5c6b72529ec372ab0d502e1aa174777cba0a222c2aff0d16e6b7e99f5b3929f6")]
def need(x,m):
 if not x:raise AssertionError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def st(p):
 s=p.lstat();return {k:getattr(s,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")}
def read(p):
 need(p.resolve(strict=True)==p,"canonical original")
 before=st(p);need(stat.S_ISREG(before["st_mode"]) and stat.S_IMODE(before["st_mode"])==0o644 and before["st_nlink"]==1,"complete exact-mode original")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  f=os.fstat(fd);need((f.st_dev,f.st_ino)==(before["st_dev"],before["st_ino"]),"same physical original")
  with os.fdopen(fd,"rb",closefd=False) as stream:raw=stream.read()
 finally:os.close(fd)
 need(len(raw)==before["st_size"] and st(p)==before,"whole unchanged original")
 return raw,before
need(not OUT.exists() and OUT.parent.resolve(strict=True)==OUT.parent,"fresh output")
values={};original=[]
for name,path,size,sha in ROWS:
 raw,physical=read(Path(path));need(pin(raw)=={"bytes":size,"sha256":sha},"whole caller-pinned actual report")
 values[name]=raw;original.append({"name":name,"path":path,"physical":physical,**pin(raw)})
parent=json.loads(values["parent77-report.json"]);source=json.loads(values["source-report.json"]);replay=json.loads(values["independent-replay.json"])
need(source["complete_original_parent_source_replay"]["complete_original_result"]==parent,"every actual parent77 source report field")
need(replay["complete_original_result"]==source,"every current complete source report field")
need(source["status"]=="PASS_COMPLETE_PORTABLE3478_INT64_SUCCESSOR_SOURCE_ONLY" and replay["status"]=="PASS_COMPLETE_E891_SOURCE_REPLAY_ONLY","actual distinct source outcomes")
need(source["functions"]==3478 and source["units"]==30 and source["actual_admission_callees"]==193,"whole populations retained")
for obj in (source,replay):
 for flag in ("compiler_executed","native_application_executed","Torch_executed","historical_qualification_transferred","runtime_qualified","full_argument_domain_qualification","full_pytorch_rewrite_complete"):need(obj[flag] is False,"source-only scope")
OUT.mkdir(mode=0o700);files=[]
for name,raw in values.items():
 compressed=gzip.compress(raw,compresslevel=6,mtime=0);need(gzip.decompress(compressed)==raw,"full gzip CRC and complete bytes")
 path=OUT/(name+".gz")
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 with os.fdopen(fd,"wb") as f:os.fchmod(f.fileno(),0o644);f.write(compressed);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==compressed,"whole archive readback")
 files.append({"name":name,"gzip_path":str(path),"gzip":pin(compressed),"original":pin(raw)})
for row in original:
 raw,physical=read(Path(row["path"]));need(physical==row["physical"] and pin(raw)=={k:row[k] for k in ("bytes","sha256")},"all original reports remain physically unchanged")
report={"schema":"heptatorch.e891.complete-ai395-source-report-custody.v1","status":"PASS_THREE_COMPLETE_ACTUAL_SOURCE_REPORTS_BOUND_AND_PRESERVED","files":files,"originals":original,"all_original_parent77_and_successor_fields_equal":True,"all_original_report_files_unchanged":True,"native_qualification_transferred":False,"native_build_executed_by_this_job":False,"full_pytorch_rewrite_complete":False}
data=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
fd=os.open(OUT/"manifest.json",os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
with os.fdopen(fd,"wb") as f:os.fchmod(f.fileno(),0o644);f.write(data);f.flush();os.fsync(f.fileno())
print(json.dumps({"status":report["status"],"files":files,"manifest":{"path":str(OUT/"manifest.json"),**pin(data)}},sort_keys=True),flush=True)
