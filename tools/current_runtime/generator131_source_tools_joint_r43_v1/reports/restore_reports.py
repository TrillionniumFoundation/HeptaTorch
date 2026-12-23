#!/usr/bin/env python3
import argparse,base64,gzip,hashlib,json,os,stat
from pathlib import Path,PurePosixPath
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary input path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary input file");b=f.read();z=os.fstat(f.fileno())
  need((a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_uid,a.st_gid,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_nlink,z.st_uid,z.st_gid,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable input")
 return b
ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--output",required=True);ap.add_argument("--report",required=True);a=ap.parse_args()
P=Path(a.package).absolute();O=Path(a.output).absolute();R=Path(a.report).absolute()
idxraw=read(P/"INDEX.json");need(hashlib.sha256(idxraw).hexdigest()==a.inputs_sha256,"complete index");idx=json.loads(idxraw)
need(idx["schema"]=="heptatorch.generator131.complete-report-index.r43.v1","report index schema")
need(not O.exists()and not R.exists()and O not in R.parents,"fresh output and outside report");need(not any(p.is_symlink()for p in(O,*O.parents,R,*R.parents)),"ordinary output paths")
expected={"INDEX.json","restore_reports.py"}|set(idx["files"])
actual=set()
for d,dirs,files in os.walk(P,followlinks=False):
 need(not any((Path(d)/n).is_symlink()for n in dirs),"ordinary package directories")
 actual.update((Path(d)/n).relative_to(P).as_posix()for n in files)
need(actual==expected,"exact report package population")
stored={}
for name,f in idx["files"].items():
 b=read(P/name);need(pin(b)==f,"complete encoded report part");stored[name]=b
O.mkdir(mode=0o700);restored={}
for name,row in idx["reports"].items():
 rel=PurePosixPath(name);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==name,"safe report name")
 b64=b"".join(stored[p]for p in row["parts"]);compressed=base64.b64decode(b"".join(b64.split()),validate=True);need(pin(compressed)==row["compressed"],"whole compressed report")
 raw=gzip.decompress(compressed);need(pin(raw)==row["raw"],"complete original report")
 p=O.joinpath(*rel.parts);p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(raw)==len(raw),"full report write");f.flush();os.fsync(f.fileno())
 need(read(p)==raw,"complete restored report readback");restored[name]=row["raw"]
for name,f in restored.items():need(pin(read(O/name))==f,"all restored reports final readback")
value={"schema":"heptatorch.generator131.complete-report-restore.r43.v1","status":"PASS_ALL_ORIGINAL_REPORT_BYTES_RESTORED","reports":restored,"report_count":len(restored),"native_executed":False,"full35_qualified":False,"full_pytorch_rewrite_complete":False}
raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode();R.parent.mkdir(parents=True,exist_ok=True)
with R.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
need(read(R)==raw,"complete restore report readback")
print(json.dumps({"status":value["status"],"report_count":len(restored),"report":{"path":str(R),**pin(raw)}}),flush=True)
