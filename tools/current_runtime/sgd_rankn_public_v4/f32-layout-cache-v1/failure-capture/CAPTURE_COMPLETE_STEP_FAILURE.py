import base64,gzip,hashlib,json,os,resource,signal,stat,sys,time,traceback,zipfile
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(15);os.nice(max(0,19-os.nice(0)));started=time.monotonic();cpu=time.process_time()
request=sys.stdin.buffer.read(1048577);assert len(request)<=1048576
q=json.loads(request);source=Path(q["source"]);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular unique source file")
 return {k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
def read(p):
 before=physical(p);b=p.read_bytes();need(physical(p)==before,"stable complete read");return b,before
def verify(b,w,label):
 actual=pin(b)
 for k in("bytes","sha256","git_blob_sha"):
  if k in w:need(actual[k]==w[k],label+" "+k)
 return actual
def save(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete saved readback");return pin(b)
save(out/"CAPTURE_REQUEST.json",request);save(out/"CAPTURE_CONTROLLER.py",q["controller"].encode())
report=dict(schema="heptatorch.full-source-and-model-failure-evidence-capture.v1",status="FAIL",mode=q["mode"],source=str(source),original_process_rerun=False,native_executed=False,model_executed=False)
try:
 mode=q["mode"];need(mode in("case","source"),"capture mode")
 if mode=="case":
  rb,rp=read(source/"result/REPORT.json");verify(rb,q["report"],"exact completed case report");R=json.loads(rb)
  terminal,tp=read(source/"launch/TERMINAL.json");T=json.loads(terminal);need(T==q["terminal"],"entire original launcher terminal matches separately read actual H stdout")
  need(T["exit_code"]==1 and T["child_reaped"]and T["process_group_gone"]and T["stdout_eof"]and T["stderr_eof"]and not T["timed_out"]and T["retry_count"]==0,"complete actual failed terminal; no retry")
  need(len(R["observations"])==9 and R["status"]=="FAIL"and all(R["observed_original_resource_admission"].values()) and R["observations"][-1]["steps"]==20000001 and R["observations"][-1]["exception"]["type"]=="SourceTrap" and R["observations"][-1]["exception"]["message"]=="source step limit","exact original ninth-frame step refusal; seven later frames unexecuted")
  expected={"result/"+x["path"]:x for x in R["files"]};need(len(expected)==len(R["files"]),"unique report output population")
  expected["result/REPORT.json"]=q["report"];expected["launch/TERMINAL.json"]=pin(terminal)
  for n in("stdout.original.log","stderr.original.log"):expected["launch/"+n]=T[n]
  expected["launch/REQUEST.json"]=T["request"]
 else:
  rb,rp=read(source/"REPORT.json");verify(rb,q["report"],"exact source preparation report");R=json.loads(rb)
  need(R["status"]=="PASS_COMPLETE4512_PACKAGE_AND_ORIGINAL64_SOURCE_CHECK_ONLY","actual full source gate")
  expected=None
 paths=sorted(p.relative_to(source).as_posix()for p in source.rglob("*")if p.is_file())
 need(paths and len(paths)==len(set(paths)),"whole distinct source inventory")
 if expected is not None:need(set(paths)==set(expected),"all and only actual model outputs including all launcher streams")
 census=[];zpath=out/"complete.zip"
 with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name in paths:
   pp=PurePosixPath(name);need(not pp.is_absolute()and str(pp)==name and ".."not in pp.parts and "\\"not in name,"normalized whole member")
   data,before=read(source/name);row=dict(path=name,**pin(data),physical_before=before)
   if expected is not None:
    verify(data,expected[name],"entire original model output "+name)
    if "decoded"in expected[name]:
     decoded=gzip.decompress(data);verify(decoded,expected[name]["decoded"],"complete gzip inverse "+name);row["decoded"]=pin(decoded);del decoded
   zi=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o600)<<16
   z.writestr(zi,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
   row["physical_after"]=physical(source/name);need(row["physical_after"]==before,"input stable through ZIP insertion");census.append(row)
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==paths,"whole capture ZIP exact inventory")
  for row,info in zip(census,z.infolist()):
   b=z.read(info);verify(b,row,"whole capture member CRC/SHA/Git/EOF");need(len(b)==info.file_size,"complete member EOF");row["zip_crc32"]=info.CRC
 if mode=="source":
  raw,phys=read(source/"complete-package.zip");verify(raw,R["complete_package_zip"],"whole complete113 package ZIP");del raw
  bindings=json.loads((source/"ALL113_BINDINGS.json").read_bytes());by={x["path"]:x for x in bindings};need(len(by)==len(bindings)==113,"entire113 package bindings")
  with zipfile.ZipFile(source/"complete-package.zip")as inner:
   need(len(inner.infolist())==113 and set(inner.namelist())==set(by),"all113 inner members")
   for info in inner.infolist():verify(inner.read(info),by[info.filename]["candidate"],"complete113 inner CRC/SHA/Git/EOF")
 for row in census:need(physical(source/row["path"])==row["physical_before"],"final same-version complete input reread")
 raw,zip_physical=read(zpath);pages=[]
 for offset in range(0,len(raw),65536):pages.append(dict(offset=offset,**pin(raw[offset:offset+65536])))
 index=dict(schema="heptatorch.remote.whole_zip.fixed64k_pages.v1",source=str(source),ZIP=pin(raw),zip_physical=zip_physical,member_count=len(census),decoded_file_bytes=sum(x["bytes"]for x in census),members=census,pages=pages,whole_crc_sha_git_eof=True,all_declared_gzip_inverses_verified=(mode=="case"),all_inner113_members_read=(mode=="source"),original_process_rerun=False)
 save(out/"INDEX.json",enc(index))
 need(time.process_time()-cpu<=10 and time.monotonic()-started<=15,"actual capture original10CPU15wall")
 report.update(status="PASS_COMPLETE_FAILED_CASE_CAPTURE_ONLY",ZIP=index["ZIP"],member_count=len(census),INDEX=pin(enc(index)),decoded_file_bytes=index["decoded_file_bytes"])
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,python=sys.version,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
save(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
