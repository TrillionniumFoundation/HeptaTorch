#!/usr/bin/env python3
import gzip,hashlib,json,os,stat,sys,zipfile
from pathlib import Path
OUT=Path("/tmp/heptatorch-overlap-viewbounds216-preservation-c10d-v1")
ROOT=Path("/tmp/heptatorch-typed-overlap-viewbounds216-reference-c10d-v1")
INPUTS=[
 ("report.json",ROOT/"report.json",13201322,"2a61277f61790714f4b74003458e73057dd3d9ee8f6d9004de9fad5a80928132"),
 ("executed.py",ROOT/"executed.py",15543,"4aab94e5ff635d6ce7ccc4967fb5889b0fc7c6701ffd490c7fe2d082aa76874f"),
 ("source-inverse.json",Path("/tmp/heptatorch-overlap-viewbounds216-source-c10d-v1/prepared-v1/source-inverse.json"),14159,"c6c46ae037ca3e8c5aa06ed3a794ae241d16fca209b15a241d4bca7c5dcee4cb")]
def need(ok,msg):
 if not ok:raise ValueError(msg)
def digest(path):
 with path.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def identity(path):
 need(path.resolve(strict=True)==path,"canonical input")
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one regular input")
 row=dict(path=str(path),bytes=a.st_size,sha256=digest(path),mode=stat.S_IMODE(a.st_mode),physical={n:getattr(a,n)for n in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")})
 need({n:getattr(path.lstat(),n)for n in row["physical"]}==row["physical"],"unchanged full read")
 return row
def save(path,data):
 with path.open("xb")as f:f.write(data)
def enc(obj):return(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
need(not OUT.exists(),"one new archive operation")
OUT.mkdir(mode=0o700)
before={}
for name,path,size,sha in INPUTS:
 row=identity(path);need(row["bytes"]==size and row["sha256"]==sha,"fixed exact original "+name);before[name]=row
compressed=OUT/"report.json.gz"
with compressed.open("xb")as raw:
 with gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0,compresslevel=6)as dest:
  with INPUTS[0][1].open("rb")as source:
   while True:
    block=source.read(1<<20)
    if not block:break
    dest.write(block)
full=hashlib.sha256();n=0
with gzip.open(compressed,"rb")as source:
 while True:
  block=source.read(1<<20)
  if not block:break
  full.update(block);n+=len(block)
need(n==INPUTS[0][2]and full.hexdigest()==INPUTS[0][3],"full gzip CRC EOF original bytes")
for name,path,size,sha in INPUTS[1:]:save(OUT/name,path.read_bytes());os.chmod(OUT/name,before[name]["mode"])
payload=json.load(sys.stdin)
for name,text in payload["exact_text_observations"].items():
 need("/"not in name and name not in(".","..")and isinstance(text,str),"safe observation filename")
 save(OUT/name,text.encode("utf-8"));os.chmod(OUT/name,0o600)
after={name:identity(path)for name,path,size,sha in INPUTS}
need(after==before,"every original unchanged after archive read")
observed=json.loads(INPUTS[0][1].read_bytes())
need(observed["status"]=="PASS_FIXED_TORCH_TYPED_OVERLAP_VIEWBOUNDS216_OBSERVATIONS_ONLY"and observed["cases_count"]==len(observed["cases"])==216,"original success population")
need(sum(len(r["steps"])for r in observed["cases"])==648,"complete three rounds")
members={p.name:identity(p)for p in sorted(OUT.iterdir())}
report=dict(schema="heptatorch.overlap-viewbounds216.reference-preservation.v1",status="PASS_COMPLETE_ORIGINAL_REFERENCE_GZIP_AND_INPUT_READBACK",originals_before=before,originals_after=after,members=members,original_report_bytes=n,original_report_sha256=full.hexdigest(),full_gzip_CRC_and_EOF_read=True,actual_reference_cases=216,actual_reference_backwards=648,Torch_or_HIA_reexecuted_by_this_task=False,source_and_original_report_modified=False,Library_created_by_this_task=False)
save(OUT/"manifest.json",enc(report))
archive=OUT/"HeptaTorch_OverlappingLeaf_AlteredViews216_FixedTorch_Originals_v1.zip"
paths=sorted(p for p in OUT.iterdir()if p!=archive)
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_STORED)as z:
 for p in paths:z.write(p,p.name)
zip_members=[]
with zipfile.ZipFile(archive,"r")as z:
 need(z.testzip()is None,"whole ZIP CRC")
 need(len(z.infolist())==len(paths)and len({i.filename for i in z.infolist()})==len(paths),"exact archive namespace")
 for p,info in zip(paths,z.infolist()):
  raw=z.read(info);need(info.filename==p.name and len(raw)==p.stat().st_size and hashlib.sha256(raw).hexdigest()==digest(p),"whole ZIP member")
  need(stat.S_IMODE(info.external_attr>>16)==stat.S_IMODE(p.stat().st_mode),"original mode")
  zip_members.append(dict(name=p.name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(p.stat().st_mode)))
summary=dict(status=report["status"],archive=identity(archive),gzip=identity(compressed),manifest=identity(OUT/"manifest.json"),all_zip_members=zip_members,original_report_bytes=n,original_report_sha256=full.hexdigest(),actual_reference_cases=216,actual_reference_backwards=648)
save(OUT/"verification.json",enc(summary))
print(json.dumps(summary,sort_keys=True),flush=True)
