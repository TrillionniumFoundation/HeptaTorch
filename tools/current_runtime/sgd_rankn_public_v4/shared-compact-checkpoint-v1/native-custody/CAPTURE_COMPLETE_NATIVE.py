import base64,hashlib,json,os,resource,signal,stat,sys,time,traceback,zipfile
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
st=time.monotonic();cpu=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular actual evidence")
 return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
def read(p):
 before=physical(p);b=p.read_bytes();need(physical(p)==before,"stable entire read");return b,before
def verify(b,w):
 a=pin(b)
 for k in("bytes","sha256","git_blob_sha"):
  if k in w:need(a[k]==w[k],"whole identity "+k)
def save(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"saved full readback");return pin(b)
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded request");q=json.loads(raw);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
save(out/"CAPTURE_REQUEST.json",raw);save(out/"CAPTURE_CONTROLLER.py",q["controller"].encode())
report=dict(schema="heptatorch.complete-native-diagnostic-custody.v1",status="FAIL",native_executed=False,model_executed=False,original_process_rerun=False,native_qualified=False)
try:
 roots=[];paths=[];reports=[]
 for role in q["roles"]:
  root=Path(role["root"]);rb,_=read(root/"REPORT.json");verify(rb,role["report"]);R=json.loads(rb)
  need(R["status"]==role["status"]and R["native_process_started"]is True,"exact actual single-unit compiler role")
  t=R["native_terminal"];need(t["exit_code"]==0 and t["child_reaped"]and t["stdout_EOF"]and t["stderr_EOF"]and not t["timed_out"],"complete actual compiler terminal")
  for name,key in(("stdout.original","stdout"),("stderr.original","stderr")):verify(read(root/"candidate"/name)[0],t[key])
  verify(read(root/"candidate/input.hepta")[0],R["candidate_unit"]);verify(read(root/"candidate/MACHINE.json")[0],R["machine"]);verify(read(root/"candidate/TEXT_SYMBOLS.json")[0],R["text_symbols"])
  need(not read(root/"candidate/stderr.original")[0],"actual empty compiler stderr")
  for name,row in R["inputs"].items():verify(read(root/"fixed-inputs"/(name+".bin"))[0],row)
  names=sorted(str(p.relative_to(root))for p in root.rglob("*")if p.is_file());need(len(names)==len(set(names)),"unique complete source paths")
  for n in names:paths.append((role["name"]+"/"+n,root/n))
  roots.append(root);reports.append(dict(role=role["name"],report=pin(rb),actual_process_count=1,original_status=R["status"],native_terminal=t))
 zpath=out/"complete.zip";census=[]
 with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,p in paths:
   pp=PurePosixPath(name);need(not pp.is_absolute()and ".."not in pp.parts and "\\"not in name and str(pp)==name,"normalized member")
   b,before=read(p);zi=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o600)<<16;z.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
   need(physical(p)==before,"input unchanged after ZIP write");census.append(dict(path=name,**pin(b),physical_before=before,physical_after=physical(p)))
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==[x[0]for x in paths]and len(set(z.namelist()))==len(paths),"all and only full inventory")
  for info,row in zip(z.infolist(),census):
   b=z.read(info);verify(b,row);need(len(b)==info.file_size,"complete member EOF");row["zip_crc32"]=info.CRC
 for (_,p),r in zip(paths,census):need(physical(p)==r["physical_before"],"final unchanged original physical evidence")
 b,physical_zip=read(zpath);pages=[dict(offset=i,**pin(b[i:i+65536]))for i in range(0,len(b),65536)]
 text_parts=[];td=out/"base64-parts";td.mkdir()
 for i in range(0,len(b),49152):
  chunk=b[i:i+49152];encoded=base64.b64encode(chunk);p=td/("%04d.txt"%(i//49152));ep=save(p,encoded)
  need(base64.b64decode(p.read_bytes(),validate=True)==chunk,"complete independent textual transport inverse")
  text_parts.append(dict(index=i//49152,offset=i,decoded=pin(chunk),text_file=str(p),text=ep,physical=physical(p)))
 index=dict(schema="heptatorch.remote.whole_zip.fixed64k_pages.v1",ZIP=pin(b),zip_physical=physical_zip,member_count=len(census),decoded_file_bytes=sum(x["bytes"]for x in census),members=census,pages=pages,base64_parts=text_parts,original_reports=reports,whole_crc_sha_git_eof=True,original_process_rerun=False)
 ip=save(out/"INDEX.json",enc(index));need(time.monotonic()-st<=15 and time.process_time()-cpu<=10,"actual original capture budgets")
 report.update(status="PASS_COMPLETE_NATIVE_DIAGNOSTIC_CUSTODY_ONLY",ZIP=index["ZIP"],INDEX=ip,member_count=len(census),decoded_file_bytes=index["decoded_file_bytes"],original_reports=reports)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
report.update(elapsed_seconds=time.monotonic()-st,cpu_seconds=time.process_time()-cpu,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
save(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True));sys.exit(0 if report["status"]=="PASS_COMPLETE_NATIVE_DIAGNOSTIC_CUSTODY_ONLY"else 1)
