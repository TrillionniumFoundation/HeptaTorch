import gzip,hashlib,json,shutil,stat,time,traceback
from pathlib import Path
OUT=Path("/tmp/HeptaTorch-training-f32-joint3395-retained96-complete-report-transfer-v1")
SOURCES={
 "native":dict(path="/tmp/HeptaTorch-training-f32-joint3395-retained96-native-v1/execution/report.json",bytes=43102487,sha256="9875a6f0be7e7b8bfbbb1360246d7ac0aeb7a93c2524fa018af651a0ccbe7efc"),
 "pure":dict(path="/tmp/HeptaTorch-training-f32-joint3395-retained96-pure-v1/execution/report.json",bytes=43102504,sha256="04227af1d4c2864ecd8b707b324c83c88d2affcfe00d2ef69201f34851808671")
}
def need(v,m):
 if not v:raise ValueError(m)
def signature(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),"whole regular single-link report")
 return tuple(getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
def identity(p):
 before=signature(p);h=hashlib.sha256();size=0
 with Path(p).open("rb") as stream:
  while True:
   b=stream.read(65536)
   if not b:break
   h.update(b);size+=len(b)
 need(signature(p)==before and size==before[4],"stable whole report")
 return dict(bytes=size,sha256=h.hexdigest())
def save(p,v):
 with Path(p).open("x") as stream:stream.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
OUT.mkdir(parents=True,exist_ok=False);started=time.monotonic()
result=dict(schema="heptatorch.retained96.original3395.complete-report-transfer.v1",status="FAIL_COMPLETE_REPORT_TRANSFER_RETAINED",sources=SOURCES,rows={},native_executed=False,Torch_executed=False,reference_resampled=False,numerical_qualification_transferred=False)
try:
 need(shutil.disk_usage(OUT).free>=512<<20,"archive startup disk reserve")
 for label,want in SOURCES.items():
  source=Path(want["path"]);before=signature(source);expected={k:want[k] for k in ("bytes","sha256")}
  need(identity(source)==expected,"entire actual original report matches the complete native/pure terminal receipt")
  packed=OUT/(label+"-report.json.gz")
  with source.open("rb") as reader,packed.open("xb") as writer:
   with gzip.GzipFile(filename="",mode="wb",fileobj=writer,mtime=0,compresslevel=9) as compressor:
    while True:
     b=reader.read(65536)
     if not b:break
     compressor.write(b)
  need(signature(source)==before and identity(source)==expected,"whole original report unchanged after deterministic compression")
  packed_pin=identity(packed);restored=OUT/(label+"-report.complete.json");h=hashlib.sha256();total=0
  with gzip.open(packed,"rb") as decoder,source.open("rb") as original,restored.open("xb") as destination:
   while True:
    b=decoder.read(65536)
    if not b:break
    need(original.read(len(b))==b,"every decompressed byte equals the entire physical original")
    destination.write(b);h.update(b);total+=len(b)
   need(original.read(1)==b"","whole original and decoded EOF")
  need(dict(bytes=total,sha256=h.hexdigest())==expected and identity(restored)==expected,"entire independent restored report SHA")
  need(identity(packed)==packed_pin and signature(source)==before and identity(source)==expected,"all complete originals and archive unchanged after independent restoration")
  result["rows"][label]=dict(source=str(source),original=expected,gzip=dict(path=str(packed),**packed_pin),independent_restored=dict(path=str(restored),**identity(restored)),all_original_bytes_preserved=True,every_decompressed_byte_compared=True,whole_original_reread=True)
 files=list(OUT.iterdir());need(all(stat.S_ISREG(p.lstat().st_mode) and p.lstat().st_nlink==1 and not p.is_symlink() for p in files),"only ordinary archive products")
 need(sum(p.stat().st_size for p in files)<=256<<20 and shutil.disk_usage(OUT).free>=256<<20,"archive output cap and disk reserve")
 for label,want in SOURCES.items():need(identity(want["path"])=={k:want[k] for k in ("bytes","sha256")},"final full original reread")
 result["status"]="PASS_COMPLETE_ORIGINAL_REPORTS_LOSSLESSLY_ARCHIVED_AND_INDEPENDENTLY_RESTORED"
except BaseException:
 result["traceback"]=traceback.format_exc();raise
finally:
 result["elapsed_seconds"]=time.monotonic()-started;save(OUT/"report.json",result)
print(json.dumps(result),flush=True)
