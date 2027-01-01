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
report=dict(schema="heptatorch.complete_shared_source_relations_custody.v1",status="FAIL",native_executed=False,model_executed=False,original_process_rerun=False,native_qualified=False,full113_ZIP_transported_in_this_capsule=False)
try:
 root=Path(q["source_root"]);Rraw,_=read(root/"evidence/REPORT.json");verify(Rraw,q["source_report"]);R=json.loads(Rraw)
 need(R["status"]=="PASS_COMPLETE_SHARED_SOURCE_PROFILE_ORIGINAL64_GATES_ONLY"and R["all113_file_count"]==113,"exact actual source terminal")
 Zraw,Zphys=read(root/"evidence/complete-package.zip");verify(Zraw,R["complete_package_zip"])
 import io
 with zipfile.ZipFile(io.BytesIO(Zraw))as z:
  Praw=z.read("PROFILE.json");verify(Praw,R["candidate_profile"]);P=json.loads(Praw)
  names=set(P["files"])|{"PROFILE.json",P["builder"]["path"],P["stack_inspector"]["path"]}
  need(len(names)==113 and len(z.namelist())==113 and set(z.namelist())==names,"complete exact original113 population")
  nested=[]
  for zi in z.infolist():
   want=R["candidate_profile"]if zi.filename=="PROFILE.json"else P["builder"]if zi.filename==P["builder"]["path"]else P["stack_inspector"]if zi.filename==P["stack_inspector"]["path"]else P["files"][zi.filename]
   b=z.read(zi);verify(b,want);need(len(b)==zi.file_size,"whole original ZIP member EOF")
   nested.append(dict(path=zi.filename,**pin(b),CRC32=zi.CRC))
 paths=[]
 for p in sorted((root/"evidence").rglob("*")):
  if p.is_file()and p.name!="complete-package.zip":paths.append(("evidence/"+str(p.relative_to(root/"evidence")),p))
 for rel in("PROFILE.json","source82/tools/current_runtime/source/manifest.json","source82/tools/current_runtime/source/units/scan3920v1_24.hepta"):paths.append(("package/"+rel,root/"package"/rel))
 zpath=out/"source-relations.zip";census=[]
 with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,p in paths:
   b,before=read(p);zi=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o600)<<16;z.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
   need(physical(p)==before,"source evidence unchanged");census.append(dict(path=name,**pin(b),physical_before=before,physical_after=physical(p)))
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==[n for n,p in paths],"all declared source relation members")
  for zi,row in zip(z.infolist(),census):b=z.read(zi);verify(b,row);need(len(b)==zi.file_size,"full relation EOF");row["CRC32"]=zi.CRC
 for (_,p),row in zip(paths,census):need(physical(p)==row["physical_before"],"all source evidence physical states stable")
 need(physical(root/"evidence/complete-package.zip")==Zphys,"original full113 ZIP physical unchanged")
 b,ph=read(zpath);td=out/"base64-parts";td.mkdir();parts=[]
 for offset in range(0,len(b),49152):
  chunk=b[offset:offset+49152];encoded=base64.b64encode(chunk);p=td/("%04d.txt"%(offset//49152));ep=save(p,encoded)
  need(base64.b64decode(p.read_bytes(),validate=True)==chunk,"full text transport inverse")
  parts.append(dict(index=offset//49152,offset=offset,decoded=pin(chunk),text_file=str(p),text=ep,physical=physical(p)))
 index=dict(schema="heptatorch.source_relations_only.complete_capture.v1",ZIP=pin(b),zip_physical=ph,member_count=len(census),decoded_file_bytes=sum(x["bytes"]for x in census),members=census,base64_parts=parts,original_full113_ZIP=dict(**pin(Zraw),physical=Zphys,all113_members=nested,all113_CRC_SHA_Git_EOF_verified=True,full_ZIP_bytes_not_transported_here=True),original_source_report=pin(Rraw))
 ip=save(out/"INDEX.json",enc(index));need(time.monotonic()-st<=15 and time.process_time()-cpu<=10,"actual original capture budget")
 report.update(status="PASS_COMPLETE_SOURCE_RELATIONS_CUSTODY_ONLY",ZIP=index["ZIP"],INDEX=ip,member_count=len(census),decoded_file_bytes=index["decoded_file_bytes"],original_source_report=pin(Rraw),original_full113_ZIP=index["original_full113_ZIP"])
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
report.update(elapsed_seconds=time.monotonic()-st,cpu_seconds=time.process_time()-cpu,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
save(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],ZIP=report.get("ZIP"),INDEX=report.get("INDEX"),error=report.get("error")),sort_keys=True))
sys.exit(0 if report["status"]=="PASS_COMPLETE_SOURCE_RELATIONS_CUSTODY_ONLY"else 1)
