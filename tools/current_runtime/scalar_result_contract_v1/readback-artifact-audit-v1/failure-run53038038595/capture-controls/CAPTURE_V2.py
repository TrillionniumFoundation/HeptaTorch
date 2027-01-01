#!/usr/bin/env python3
"""Capture the exact official Scalar audit failure ZIP; all members are read, no code is executed."""
import hashlib,json,os,posixpath,resource,signal,stat,sys,time,traceback,urllib.parse,urllib.request,zipfile,zlib
from pathlib import Path
EXPECTED={"bytes":287476493,"sha256":"f2f5e0138be9970ee788d8846fc19be411696735b825efef1d73878156f7b722"}
ROOT=Path("/tmp/heptatorch-scalar-audit-failure-53038038595-v2")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete small output")
def emit(p,x):write(p,(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def whole(p):
 h=hashlib.sha256();n=0
 with p.open("rb")as f:
  a=os.fstat(f.fileno())
  while b:=f.read(1048576):h.update(b);n+=len(b)
  z=os.fstat(f.fileno())
 fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(z)==fields(p.stat())and n==a.st_size,"stable whole artifact")
 return dict(bytes=n,sha256=h.hexdigest(),physical_version=list(fields(z)))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertions enabled")
 need(not ROOT.exists(),"unique fresh recovery");v=os.statvfs("/tmp");need(v.f_bavail*v.f_frsize>=1073741824,"one GiB temporary capture reserve")
 ROOT.mkdir();resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(19);signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("300second pure-capture alarm")));signal.alarm(300)
 report=dict(schema="heptatorch.scalar-audit53038038595.exact-full-failure-capture.v1",status="FAIL",run_id=53038038595,job_id=164230379697,artifact_id=18365639618,source_head="d33816634854e153fbb5802af9fe0f6aec0c5925",archive_expected=EXPECTED,native_executed=False,worker_reexecuted=False,source_urls_saved=False,source_file_reference="file_00000000b55492128e39d581d894516a")
 start=time.monotonic();rows=[];selected=[];path=Path("/workspace/scratch/d5c0a953b5f8/scalar-audit-failure53038038595-v1/input/scalar-audit-53038038595-complete-failure.zip");path.parent.mkdir(parents=True,exist_ok=True)
 try:
  if path.exists():
   existing=whole(path);need({k:existing[k]for k in('bytes','sha256')}==EXPECTED,'existing exact whole archive');report['existing_exact_archive_reused']=True
  else:
   url=Path(sys.argv[1]).read_text().strip();parts=urllib.parse.urlsplit(url);need(parts.scheme=="https","official returned HTTPS file reference")
   request=urllib.request.Request(url,headers={"Accept":"application/zip","User-Agent":"HeptaTorch-exact-failure-custody/1"})
   h=hashlib.sha256();n=0
   with urllib.request.urlopen(request,timeout=60)as response,path.open("xb")as f:
    need(response.status==200,"complete returned file response")
    report["download_http_status"]=response.status
    for key in("Content-Length","Content-Type","ETag","Last-Modified"):
     if key in response.headers:report.setdefault("response_headers",{})[key]=response.headers[key]
    while b:=response.read(1048576):
     n+=len(b);need(n<=EXPECTED["bytes"],"original exact archive length ceiling");h.update(b);f.write(b)
    f.flush();os.fsync(f.fileno())
   need(dict(bytes=n,sha256=h.hexdigest())==EXPECTED,"full downloaded artifact identity")
  actual=whole(path);need({k:actual[k]for k in("bytes","sha256")}==EXPECTED,"independent whole archive reread")
  report["archive"]=actual;seen=set();decoded=0
  with zipfile.ZipFile(path)as z:
   for info in z.infolist():
    name=info.filename;need(name not in seen and "\0"not in name and "\\"not in name and not name.startswith("/"),"unique closed ZIP path");seen.add(name)
    need(all(p not in("","..",".")for p in name.rstrip("/").split("/")),"safe complete ZIP path")
    need(not info.flag_bits&1,"unencrypted full member");mode=info.external_attr>>16;need(stat.S_IFMT(mode)in(0,stat.S_IFREG,stat.S_IFDIR),"no linked or special member")
    decoded+=info.file_size;need(decoded<=2147483648,"original decoded2GiB capture cap")
    hh=hashlib.sha256();gh=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");crc=0;size=0;chunks=[]
    capture=("formal-audit/"in name and info.file_size<=2097152 and not info.is_dir())
    with z.open(info,"r")as stream:
     while b:=stream.read(65536):
      size+=len(b);need(size<=info.file_size,"member size bound");hh.update(b);gh.update(b);crc=zlib.crc32(b,crc)
      if capture:chunks.append(b)
     need(stream.read(1)==b"","member EOF")
    need(size==info.file_size and crc&0xffffffff==info.CRC,"whole member length CRC")
    row=dict(name=name,bytes=size,sha256=hh.hexdigest(),git_blob_sha=gh.hexdigest(),crc32=crc&0xffffffff,compressed_bytes=info.compress_size,compression_type=info.compress_type,flags=info.flag_bits,header_offset=info.header_offset,external_attr=info.external_attr,date_time=list(info.date_time),directory=info.is_dir(),EOF=True)
    rows.append(row)
    if capture:
     body=b"".join(chunks);write(ROOT/"selected"/name,body);selected.append(row)
  need(len(rows)==1336,"all1336 officially uploaded files")
  end=whole(path);need(end==actual,"whole ZIP identity/version unchanged after full member census")
  emit(ROOT/"COMPLETE_MEMBER_CENSUS.json",dict(schema="heptatorch.complete-official-failure-zip-census.v1",archive=actual,members=rows,count=len(rows),decoded_bytes=decoded,all_CRC_SHA_GitSHA_EOF=True))
  emit(ROOT/"SELECTED_COMPLETE_WORKER_FILES.json",dict(files=selected,selection="All formal-audit members <=2MiB; full ZIP and census retain every other byte",original_archive_remains_complete=True))
  report.update(status="PASS_FULL_OFFICIAL_FAILURE_ZIP_CUSTODY",member_count=len(rows),decoded_bytes=decoded,selected_complete_files=selected,all_member_CRC_SHA_GitSHA_EOF=True,original_raw_zip_retained=True)
 except BaseException as e:report["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report["elapsed_seconds"]=time.monotonic()-start;report["actual_executed_controller"]=pin(Path(__file__).read_bytes());report["resources"]=dict(cpu_seconds=120,alarm_seconds=300,address_space_bytes=268435456,nice=os.getpriority(os.PRIO_PROCESS,0),aggregate_resource_qualification=False)
 emit(ROOT/"REPORT.json",report);signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_FULL_OFFICIAL_FAILURE_ZIP_CUSTODY"else 1
if __name__=="__main__":raise SystemExit(main())
