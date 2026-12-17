"""Recover only failed ranges of one immutable official Actions artifact."""
import concurrent.futures,hashlib,json,os,re,selectors,shutil,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path("/data/heptatorch-1b03-add2281-ci-artifact-ranges-recovery-v2")
OLD=Path("/home/qian-qi/heptatorch-1b03-add2281-ci-artifact-ranges-v1")
PARTIAL=Path("/home/qian-qi/heptatorch-1b03-add2281-ci-artifact-readback-v1/artifact.zip")
TOTAL=1313209533;EXPECTED="bc9e89ee26dacfed0b6e962992d53781216509d42591e7bb8ad6532d68c45989"
ARCHIVE="db10baaaa3117a9d081d7e56bab591cc09ffd31198e954311f6c652461661a8e";CHUNK=8<<20
ROOT.mkdir(exist_ok=False);os.umask(0o077);(ROOT/"reader.py").write_text(sys.argv[1])
raw=sys.stdin.buffer.read();(ROOT/"authority.json").write_bytes(raw);authority=json.loads(raw)
state=json.loads(authority["original_status"]);streams=json.loads(authority["original_streams"])
assert state["job_id"]=="1a27ae669c7-10ced-1e347"and state["state"]=="failed"and state["exit_code"]==1 and state["output_complete"]and state["output_durable"]
assert streams["stdout"]["offset"]==streams["stderr"]["offset"]==0 and streams["stdout"]["size"]==12609 and streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stderr"]["size"]==0
space=os.statvfs(ROOT);assert space.f_bavail*space.f_frsize>6*(1<<30)
gh=shutil.which("gh");assert gh
upstream=(OLD/"reader.py").read_bytes();assert hashlib.sha256(upstream).hexdigest()=="b269f4d1a412d4506a59d164984b0e1b3c3e3484d4c19fa4e276ad78eb62d408"
(ROOT/"original-reader.py").write_bytes(upstream)
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def pin(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 h=hashlib.sha256();size=0
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b);size+=len(b)
 z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),device=a.st_dev,inode=a.st_ino,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns)
def attempt(ordinal,start,end,number):
 directory=ROOT/("range-%04d"%ordinal)/("attempt-%02d"%number);directory.mkdir(parents=True,exist_ok=False)
 argv=[gh,"api","repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/16911119395/zip","--include","-H","Range: bytes=%d-%d"%(start,end)]
 began=time.monotonic();header=bytearray();parsed=None;error=None;count=0;h=hashlib.sha256();eof=False
 report=dict(start=start,end=end,expected_bytes=end-start+1,attempt=number,argv=argv,status="FAIL")
 with(directory/"stderr.raw").open("xb")as stderr,(directory/"body.bin").open("xb")as body:
  process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=stderr)
  selector=selectors.DefaultSelector();selector.register(process.stdout,selectors.EVENT_READ)
  def receive(data):
   nonlocal parsed,count
   if parsed is None:
    header.extend(data);offset=bytes(header).find(b"\r\n\r\n");width=4
    if offset<0:offset=bytes(header).find(b"\n\n");width=2
    if offset<0:
     assert len(header)<=65536,"range header exceeded64KiB"
     return
    raw=bytes(header[:offset]);lines=raw.decode("iso-8859-1").splitlines()
    m=re.fullmatch(r"HTTP/\S+\s+(\d{3})(?:\s+.*)?",lines[0]);assert m,lines[0]
    headers={}
    for line in lines[1:]:
     k,sep,v=line.partition(":");assert sep;headers[k.lower().strip()]=v.strip()
    (directory/"headers.raw").write_bytes(raw)
    assert int(m.group(1))==206,("range status",m.group(1))
    assert headers.get("content-range")=="bytes %d-%d/%d"%(start,end,TOTAL),headers.get("content-range")
    parsed=dict(http_status=206,content_range=headers["content-range"],content_length=headers.get("content-length"),etag=headers.get("etag"))
    data=bytes(header[offset+width:]);header.clear()
   assert count+len(data)<=end-start+1,"bounded body overflow"
   body.write(data);h.update(data);count+=len(data)
  try:
   while not eof:
    if time.monotonic()-began>300:raise TimeoutError("bounded range300-second deadline")
    ready=selector.select(.25)
    if ready:
     data=os.read(process.stdout.fileno(),65536)
     if data:receive(data)
     else:eof=True
    elif process.poll()is not None:
     data=process.stdout.read()
     if data:receive(data)
     eof=True
   process.wait(timeout=10)
  except BaseException as e:error=dict(type=type(e).__name__,message=str(e))
  finally:
   if process.poll()is None:
    process.terminate()
    try:process.wait(timeout=10)
    except subprocess.TimeoutExpired:process.kill();process.wait(timeout=10)
   selector.close()
 report.update(returncode=process.returncode,stdout_EOF=eof,seconds=time.monotonic()-began,received_bytes=count,
  sha256=h.hexdigest(),headers=parsed,error=error,stderr=pin(directory/"stderr.raw"))
 if error is None and parsed and eof and process.returncode==0 and count==end-start+1 and report["stderr"]["bytes"]==0:
  report["status"]="PASS_EXACT_RANGE_TRANSPORT"
 dump(directory/"report.json",report)
 return report,directory/"body.bin"
def worker(ordinal,start,end):
 tries=[]
 for number in range(1,4):
  report,path=attempt(ordinal,start,end,number);tries.append(report)
  if report["status"]=="PASS_EXACT_RANGE_TRANSPORT":
   return dict(ordinal=ordinal,start=start,end=end,bytes=end-start+1,sha256=report["sha256"],path=str(path),attempts=tries,status="PASS")
 return dict(ordinal=ordinal,start=start,end=end,attempts=tries,status="FAIL")
def census(root):
 result={}
 for p in sorted(root.rglob("*")):
  if p.is_file():result[p.relative_to(root).as_posix()]=pin(p)
 return result
prior_census=census(OLD);dump(ROOT/"original-range-directory-before.json",prior_census)
original=json.loads((OLD/"report.json").read_bytes())
assert original["status"]=="FAIL_OR_INCOMPLETE_ARTIFACT_RANGE_RECOVERY"and original["ranges_completed"]==151 and original["ranges_passed"]==146 and not original["independent_artifact_readback_complete"]
prefix=json.loads((OLD/"original-partial-identity.json").read_bytes());assert pin(PARTIAL)==prefix and prefix["bytes"]==51576832
dump(ROOT/"original-partial-identity.json",prefix)
oldrows=json.loads((OLD/"complete-range-receipts.json").read_bytes())
assert len(oldrows)==151
results={};failed=[]
for i,row in enumerate(oldrows):
 start=prefix["bytes"]+i*CHUNK;end=min(start+CHUNK,TOTAL)-1
 assert row["ordinal"]==i and row["start"]==start and row["end"]==end
 if row["status"]=="PASS":
  p=Path(row["path"]);assert p.is_relative_to(OLD)
  identity=pin(p);assert identity["bytes"]==row["bytes"]==end-start+1 and identity["sha256"]==row["sha256"]
  assert row["attempts"][-1]["status"]=="PASS_EXACT_RANGE_TRANSPORT"
  results[i]=row
 else:
  assert row["status"]=="FAIL"and len(row["attempts"])==3
  failed.append((i,start,end))
assert len(results)==146 and [x[0]for x in failed]==[84,86,147,148,149]
dump(ROOT/"original-complete-range-receipts.json",oldrows)
final=dict(status="RUNNING",artifact_id=16911119395,expected_sha256=EXPECTED,expected_bytes=TOTAL,original_partial=prefix,
 required_ranges=151,recovered_original_successful_ranges=146,only_failed_ranges_retried=[x[0]for x in failed],workers=4,range_bytes=CHUNK,
 original_prefix_preserved=True,original_failed_download_modified=False,native_executed=False,Torch_executed=False,independent_artifact_readback_complete=False)
try:
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  futures={pool.submit(worker,*row):row[0]for row in failed}
  for f in concurrent.futures.as_completed(futures):
   row=f.result();row["original_failed_receipt"]=oldrows[row["ordinal"]];results[row["ordinal"]]=row
   dump(ROOT/"progress.json",dict(completed_recoveries=len(results)-146,remaining=151-len(results),latest_ordinal=row["ordinal"],latest_status=row["status"]))
   print(json.dumps(dict(ordinal=row["ordinal"],status=row["status"],attempts=len(row["attempts"]))),flush=True)
 ordered=[results[i]for i in range(151)];dump(ROOT/"complete-range-receipts.json",ordered)
 assert all(row["status"]=="PASS"for row in ordered),"one or more failed ranges remain untransferred"
 assert pin(PARTIAL)==prefix,"original partial file changed"
 h=hashlib.sha256();written=0
 with(ROOT/"artifact.zip").open("xb")as output:
  def append(path,expected_bytes,expected_sha):
   local_hash=hashlib.sha256();size=0
   with Path(path).open("rb")as f:
    for data in iter(lambda:f.read(1<<20),b""):
     output.write(data);h.update(data);local_hash.update(data);size+=len(data)
   assert size==expected_bytes and local_hash.hexdigest()==expected_sha,str(path)
   return size
  written+=append(PARTIAL,prefix["bytes"],prefix["sha256"])
  cursor=prefix["bytes"]
  for row in ordered:
   assert row["start"]==cursor
   written+=append(row["path"],row["bytes"],row["sha256"]);cursor=row["end"]+1
 assert written==cursor==TOTAL and h.hexdigest()==EXPECTED,"complete official artifact size and SHA"
 entries=[];archive_matches=[];metadata_dir=ROOT/"zip-metadata";metadata_dir.mkdir()
 with zipfile.ZipFile(ROOT/"artifact.zip")as archive:
  items=archive.infolist();assert len({v.filename for v in items})==len(items)
  for item in items:
   if item.is_dir():continue
   hasher=hashlib.sha256();size=0;small=bytearray()if item.file_size<=32<<20 and item.filename.endswith(".json")else None
   with archive.open(item)as f:
    for data in iter(lambda:f.read(1<<20),b""):
     hasher.update(data);size+=len(data)
     if small is not None:small.extend(data)
   assert size==item.file_size
   digest=hasher.hexdigest();entries.append(dict(name=item.filename,bytes=size,sha256=digest,crc32=item.CRC,compressed_bytes=item.compress_size))
   if digest==ARCHIVE:archive_matches.append(item.filename)
   if small is not None:
    name=PurePosixPath(item.filename).name
    assert name and not(metadata_dir/name).exists(),"unique extracted metadata basename"
    (metadata_dir/name).write_bytes(small)
 assert len(archive_matches)==1,"inner complete CI archive agrees with original official job log"
 dump(ROOT/"complete-zip-entry-readback.json",entries)
 assert census(OLD)==prior_census,"all original range files and physical metadata unchanged"
 final.update(status="PASS_COMPLETE_OFFICIAL_CI_ARTIFACT_RANGE_RECOVERY_AND_ZIP_READBACK",ranges_completed=len(ordered),ranges_passed=len(ordered),
  complete_zip_bytes=written,complete_zip_sha256=h.hexdigest(),all_zip_entries_full_CRC_and_SHA256_verified=True,
  zip_entries=len(entries),complete_inner_archive_sha256=ARCHIVE,inner_archive_member=archive_matches[0],
  all_original_failed_range_attempts_retained=True,independent_artifact_readback_complete=True,
  range_receipts=pin(ROOT/"complete-range-receipts.json"),zip_entry_readback=pin(ROOT/"complete-zip-entry-readback.json"))
except BaseException as e:
 final.update(status="FAIL_OR_INCOMPLETE_ARTIFACT_RANGE_RECOVERY",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 dump(ROOT/"partial-range-receipts.json",[results[k]for k in sorted(results)])
finally:
 dump(ROOT/"report.json",final)
 print(json.dumps({k:v for k,v in final.items()if k not in("original_partial",)},sort_keys=True),flush=True)
raise SystemExit(0 if final["independent_artifact_readback_complete"]else 1)
